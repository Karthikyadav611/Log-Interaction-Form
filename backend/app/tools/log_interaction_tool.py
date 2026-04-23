import logging
from datetime import date, datetime

from sqlalchemy.orm import Session

from app.db.models import Interaction
from app.schemas.interaction_schema import InteractionResponse
from app.services.llm_service import call_groq_llm
from app.utils.parser import coerce_to_text, parse_json_response

logger = logging.getLogger(__name__)


def log_interaction_tool(raw_text: str, db: Session) -> dict:
    logger.info("Running log_interaction_tool")

    prompt = f"""
    Extract the following fields from the text:
    doctor_name, interaction_time, interaction_type, attendees_names, sentiment, product, outcome, notes.
    Return JSON only.

    Text: {raw_text}
    """.strip()

    extraction = parse_json_response(
        call_groq_llm(
            prompt=prompt,
            system_prompt="You extract structured CRM data from HCP interaction notes.",
            temperature=0,
        )
    )

    doctor_name = coerce_to_text(extraction.get("doctor_name"))
    interaction_time_raw = coerce_to_text(extraction.get("interaction_time"))
    interaction_type = coerce_to_text(extraction.get("interaction_type"), "meeting")
    attendees_names = coerce_to_text(extraction.get("attendees_names"))
    sentiment = coerce_to_text(extraction.get("sentiment"), "neutral").lower()
    product = coerce_to_text(extraction.get("product"))
    outcome = coerce_to_text(extraction.get("outcome"))
    notes = coerce_to_text(extraction.get("notes"), raw_text)

    missing_fields = [
        field_name
        for field_name, field_value in {
            "doctor_name": doctor_name,
            "product": product,
            "outcome": outcome,
        }.items()
        if not field_value
    ]

    if missing_fields:
        missing_text = ", ".join(missing_fields)
        return {
            "message": (
                "I need a few more details before I can log that interaction. "
                f"Please include: {missing_text}."
            ),
            "data": {
                "missing_fields": missing_fields,
                "example": "Met Dr. Rao, discussed insulin, outcome was interested and requested a follow-up.",
            },
        }

    summary = call_groq_llm(
        prompt=f"Summarize this interaction in 2 concise sentences:\n{raw_text}",
        system_prompt="You summarize healthcare sales rep interactions for a CRM.",
        temperature=0.2,
    )

    interaction_time = None
    if interaction_time_raw:
        for time_format in ("%H:%M", "%H:%M:%S", "%I:%M %p"):
            try:
                interaction_time = datetime.strptime(interaction_time_raw, time_format).time()
                break
            except ValueError:
                continue

    interaction = Interaction(
        doctor_name=doctor_name,
        date=date.today(),
        interaction_time=interaction_time,
        interaction_type=interaction_type,
        attendees_names=attendees_names or None,
        sentiment=sentiment if sentiment in {"positive", "negative", "neutral"} else "neutral",
        product=product,
        notes=notes,
        summary=summary,
        outcome=outcome,
    )

    try:
        db.add(interaction)
        db.commit()
        db.refresh(interaction)
    except Exception:
        db.rollback()
        raise

    return {
        "message": "Interaction logged successfully",
        "data": InteractionResponse.model_validate(interaction).model_dump(mode="json"),
    }
