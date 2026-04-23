import logging

from sqlalchemy.orm import Session

from app.db.models import Interaction
from app.schemas.interaction_schema import InteractionResponse

logger = logging.getLogger(__name__)


def get_history_tool(db: Session) -> dict:
    logger.info("Running get_history_tool")

    interactions = (
        db.query(Interaction)
        .order_by(Interaction.created_at.desc(), Interaction.id.desc())
        .all()
    )

    return {
        "message": "Interaction history fetched successfully",
        "data": [
            InteractionResponse.model_validate(record).model_dump(mode="json")
            for record in interactions
        ],
    }
