import logging
from typing import Literal, TypedDict

from langgraph.graph import END, START, StateGraph
from sqlalchemy.orm import Session

from app.tools.edit_interaction_tool import edit_interaction_tool
from app.tools.get_history_tool import get_history_tool
from app.tools.log_interaction_tool import log_interaction_tool
from app.tools.search_hcp_tool import search_hcp_tool
from app.tools.suggest_next_action_tool import suggest_next_action_tool
from app.utils.parser import parse_json_response
from app.services.llm_service import call_groq_llm

logger = logging.getLogger(__name__)


class AgentState(TypedDict, total=False):
    user_input: str
    db: Session
    intent: str
    tool_result: dict
    response: dict


SUPPORTED_INTENTS = {"log", "edit", "fetch", "suggest", "search"}


def _is_greeting_only(user_input: str) -> bool:
    normalized = " ".join(user_input.lower().strip().split())
    return normalized in {
        "hi",
        "hello",
        "hey",
        "good morning",
        "good afternoon",
        "good evening",
    }


def _keyword_intent(user_input: str) -> str | None:
    text = user_input.lower()

    if any(keyword in text for keyword in ["change", "update", "edit", "modify"]) and any(
        token in text for token in ["interaction", "id ", "record", "entry"]
    ):
        return "edit"
    if any(keyword in text for keyword in ["history", "show all", "list", "fetch", "get all"]):
        return "fetch"
    if any(keyword in text for keyword in ["next action", "follow up", "follow-up", "suggest"]):
        return "suggest"
    if any(keyword in text for keyword in ["find", "search", "lookup", "look up"]):
        return "search"
    if any(keyword in text for keyword in ["met", "discussed", "visited", "spoke with", "log"]):
        return "log"

    return None


def classify_intent_node(state: AgentState) -> AgentState:
    heuristic_intent = _keyword_intent(state["user_input"])

    prompt = f"""
    Classify the user's request for a healthcare CRM assistant.

    Supported intents:
    - log: add a new interaction from natural language
    - edit: update an existing interaction
    - fetch: return interaction history
    - suggest: suggest a next action based on an interaction
    - search: search for a doctor or HCP in interaction history

    User input: {state["user_input"]}

    Return JSON only in this format:
    {{
      "intent": "log|edit|fetch|suggest|search"
    }}
    """.strip()

    try:
        raw = call_groq_llm(
            prompt=prompt,
            system_prompt="You are an intent classifier for a healthcare CRM workflow. Return strict JSON only.",
            temperature=0,
        )
        parsed = parse_json_response(raw)
        intent = parsed.get("intent", "").strip().lower()
    except Exception as exc:
        logger.warning("LLM intent classification failed: %s", exc)
        intent = heuristic_intent or ""

    if intent not in SUPPORTED_INTENTS:
        if heuristic_intent in SUPPORTED_INTENTS:
            intent = heuristic_intent
        else:
            raise ValueError(
                "Could not determine the request type. Try phrasing it as log, edit, fetch, suggest, or search."
            )

    logger.info("Agent classified intent as '%s'", intent)
    return {"intent": intent}


def route_intent(state: AgentState) -> Literal["log", "edit", "fetch", "suggest", "search"]:
    return state["intent"]  # type: ignore[return-value]


def log_node(state: AgentState) -> AgentState:
    return {"tool_result": log_interaction_tool(state["user_input"], state["db"])}


def edit_node(state: AgentState) -> AgentState:
    return {"tool_result": edit_interaction_tool(state["user_input"], state["db"])}


def fetch_node(state: AgentState) -> AgentState:
    return {"tool_result": get_history_tool(state["db"])}


def suggest_node(state: AgentState) -> AgentState:
    return {"tool_result": suggest_next_action_tool(state["user_input"], state["db"])}


def search_node(state: AgentState) -> AgentState:
    return {"tool_result": search_hcp_tool(state["user_input"], state["db"])}


def finalize_node(state: AgentState) -> AgentState:
    tool_result = state["tool_result"]
    return {
        "response": {
            "message": tool_result.get("message", "Request processed successfully"),
            "intent": state.get("intent"),
            "data": tool_result.get("data"),
        }
    }


def build_agent():
    graph = StateGraph(AgentState)
    graph.add_node("classify_intent", classify_intent_node)
    graph.add_node("log", log_node)
    graph.add_node("edit", edit_node)
    graph.add_node("fetch", fetch_node)
    graph.add_node("suggest", suggest_node)
    graph.add_node("search", search_node)
    graph.add_node("finalize", finalize_node)

    graph.add_edge(START, "classify_intent")
    graph.add_conditional_edges(
        "classify_intent",
        route_intent,
        {
            "log": "log",
            "edit": "edit",
            "fetch": "fetch",
            "suggest": "suggest",
            "search": "search",
        },
    )
    graph.add_edge("log", "finalize")
    graph.add_edge("edit", "finalize")
    graph.add_edge("fetch", "finalize")
    graph.add_edge("suggest", "finalize")
    graph.add_edge("search", "finalize")
    graph.add_edge("finalize", END)

    return graph.compile()


agent = build_agent()


def run_interaction_agent(user_input: str, db: Session) -> dict:
    if _is_greeting_only(user_input):
        return {
            "message": (
                "Hi! Share an interaction like 'Met Dr. Rao, discussed insulin, follow-up next week' "
                "or ask me to fetch, search, edit, or suggest a next action."
            ),
            "intent": "chat",
            "data": None,
        }

    try:
        result = agent.invoke({"user_input": user_input, "db": db})
        return result["response"]
    except Exception as exc:
        logger.exception("LangGraph agent failed")
        error_text = str(exc)

        if "GROQ_API_KEY" in error_text:
            friendly_message = "AI service is not configured. Add GROQ_API_KEY to backend/.env and restart the backend."
        elif "Connection error" in error_text or "timeout" in error_text.lower():
            friendly_message = "The AI provider could not be reached. Check your internet connection and Groq service availability."
        elif "Could not determine the request type" in error_text:
            friendly_message = error_text
        else:
            friendly_message = f"Unable to process the request: {error_text}"

        return {
            "message": friendly_message,
            "intent": None,
            "data": {"error": str(exc)},
        }
