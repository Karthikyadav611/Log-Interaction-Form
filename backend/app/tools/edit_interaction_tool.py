import logging
from datetime import datetime

from sqlalchemy.orm import Session

from app.db.models import Interaction
from app.schemas.interaction_schema import InteractionResponse
from app.services.llm_service import call_groq_llm
from app.utils.parser import coerce_to_text, parse_json_response

logger = logging.getLogger(__name__)

ALLOWED_FIELDS = {"doctor_name", "date", "product", "notes", "summary", "outcome"}


def edit_interaction_tool(instruction: str, db: Session) -> dict:
    logger.info("Running edit_interaction_tool")

    prompt = f"""
    Extract the interaction edit request from the text.

    Return JSON only using this schema:
    {{
      "id": 0,
      "field": "doctor_name|date|product|notes|summary|outcome",
      "value": "new value"
    }}

    Text: {instruction}
    """.strip()

    parsed = parse_json_response(
        call_groq_llm(
            prompt=prompt,
            system_prompt="You extract structured edit instructions for a CRM interaction record.",
            temperature=0,
        )
    )

    interaction_id = int(parsed["id"])
    field = coerce_to_text(parsed.get("field"))
    value = parsed.get("value")

    if interaction_id <= 0:
        return {
            "message": (
                "I couldn't identify a valid interaction id to update. "
                "Try something like: 'Change product to insulin for interaction 2'."
            ),
            "data": {
                "example": "Change product to insulin for interaction 2",
                "parsed_id": interaction_id,
            },
        }

    if field not in ALLOWED_FIELDS:
        return {
            "message": (
                f"I couldn't update that field. Supported fields are: {', '.join(sorted(ALLOWED_FIELDS))}."
            ),
            "data": {"parsed_field": field},
        }

    interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
    if not interaction:
        return {
            "message": (
                f"Interaction {interaction_id} was not found. "
                "Check the interaction list and try again with a valid id."
            ),
            "data": {"interaction_id": interaction_id},
        }

    if field == "date":
        value = datetime.strptime(coerce_to_text(value), "%Y-%m-%d").date()
    else:
        value = coerce_to_text(value)

    setattr(interaction, field, value)
    db.commit()
    db.refresh(interaction)

    return {
        "message": f"Interaction {interaction_id} updated successfully",
        "data": InteractionResponse.model_validate(interaction).model_dump(mode="json"),
    }
