import logging

from sqlalchemy.orm import Session

from app.db.models import Interaction
from app.schemas.interaction_schema import InteractionResponse
from app.services.llm_service import call_groq_llm
from app.utils.parser import coerce_to_text, parse_json_response

logger = logging.getLogger(__name__)


def suggest_next_action_tool(user_input: str, db: Session) -> dict:
    logger.info("Running suggest_next_action_tool")

    extraction_prompt = f"""
    Extract the doctor_name from the user's request if present.
    Return JSON only in this schema:
    {{
      "doctor_name": "name or empty string"
    }}

    Text: {user_input}
    """.strip()

    parsed = parse_json_response(
        call_groq_llm(
            prompt=extraction_prompt,
            system_prompt="You extract doctor names from CRM requests.",
            temperature=0,
        )
    )

    doctor_name = coerce_to_text(parsed.get("doctor_name"))

    query = db.query(Interaction)
    if doctor_name:
        query = query.filter(Interaction.doctor_name.ilike(f"%{doctor_name}%"))

    interaction = query.order_by(Interaction.created_at.desc(), Interaction.id.desc()).first()
    if not interaction:
        raise ValueError("No interaction history is available to suggest a next action.")

    suggestion = call_groq_llm(
        prompt=f"""
        Based on this HCP interaction, suggest the next best action for a medical sales representative.
        Keep the answer practical and concise.

        Doctor: {interaction.doctor_name}
        Date: {interaction.date}
        Product: {interaction.product}
        Notes: {interaction.notes}
        Summary: {interaction.summary}
        Outcome: {interaction.outcome}
        """.strip(),
        system_prompt="You are a CRM assistant that recommends the next follow-up action after doctor visits.",
        temperature=0.2,
    )

    return {
        "message": "Next action suggested successfully",
        "data": {
            "interaction": InteractionResponse.model_validate(interaction).model_dump(mode="json"),
            "suggested_next_action": suggestion,
        },
    }
