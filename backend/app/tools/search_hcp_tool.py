import logging

from sqlalchemy.orm import Session

from app.db.models import Interaction
from app.schemas.interaction_schema import InteractionResponse
from app.services.llm_service import call_groq_llm
from app.utils.parser import coerce_to_text, parse_json_response

logger = logging.getLogger(__name__)


def search_hcp_tool(user_input: str, db: Session) -> dict:
    logger.info("Running search_hcp_tool")

    prompt = f"""
    Extract the doctor_name from the text.
    Return JSON only using this schema:
    {{
      "doctor_name": "doctor name"
    }}

    Text: {user_input}
    """.strip()

    parsed = parse_json_response(
        call_groq_llm(
            prompt=prompt,
            system_prompt="You extract doctor names from healthcare CRM search requests.",
            temperature=0,
        )
    )

    doctor_name = coerce_to_text(parsed.get("doctor_name"))
    interactions = (
        db.query(Interaction)
        .filter(Interaction.doctor_name.ilike(f"%{doctor_name}%"))
        .order_by(Interaction.created_at.desc(), Interaction.id.desc())
        .all()
    )

    return {
        "message": f"Found {len(interactions)} interaction(s) for {doctor_name}",
        "data": [
            InteractionResponse.model_validate(record).model_dump(mode="json")
            for record in interactions
        ],
    }
