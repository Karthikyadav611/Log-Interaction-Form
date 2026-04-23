from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import Interaction
from app.schemas.interaction_schema import (
    ChatRequest,
    ChatResponse,
    InteractionCreate,
    InteractionResponse,
    InteractionUpdate,
)
from app.services.langgraph_agent import run_interaction_agent
from app.services.llm_service import call_groq_llm

router = APIRouter(tags=["interactions"])


@router.post("/log-form", response_model=ChatResponse, status_code=status.HTTP_201_CREATED)
def log_form_interaction(payload: InteractionCreate, db: Session = Depends(get_db)) -> ChatResponse:
    summary = None
    if payload.generate_summary:
        try:
            summary_prompt = f"""
            Summarize this healthcare rep interaction in 2 concise sentences.

            Doctor: {payload.doctor_name}
            Date: {payload.date}
            Time: {payload.interaction_time}
            Interaction Type: {payload.interaction_type}
            Attendees: {payload.attendees_names}
            Sentiment: {payload.sentiment}
            Product: {payload.product}
            Notes: {payload.notes}
            Outcome: {payload.outcome}
            """.strip()
            summary = call_groq_llm(summary_prompt)
        except Exception:
            summary = None

    interaction = Interaction(
        doctor_name=payload.doctor_name,
        date=payload.date,
        interaction_time=payload.interaction_time,
        interaction_type=payload.interaction_type,
        attendees_names=payload.attendees_names,
        sentiment=payload.sentiment,
        product=payload.product,
        notes=payload.notes,
        summary=summary,
        outcome=payload.outcome,
    )

    db.add(interaction)
    db.commit()
    db.refresh(interaction)

    return ChatResponse(
        message="Interaction logged successfully",
        intent="log",
        data=InteractionResponse.model_validate(interaction).model_dump(mode="json"),
    )


@router.post("/chat", response_model=ChatResponse)
def chat_entry(payload: ChatRequest, db: Session = Depends(get_db)) -> ChatResponse:
    result = run_interaction_agent(payload.message, db)
    return ChatResponse(**result)


@router.get("/interactions", response_model=list[InteractionResponse])
def get_interactions(db: Session = Depends(get_db)) -> list[InteractionResponse]:
    interactions = (
        db.query(Interaction)
        .order_by(Interaction.created_at.desc(), Interaction.id.desc())
        .all()
    )
    return [InteractionResponse.model_validate(record) for record in interactions]


@router.put("/interaction/{interaction_id}", response_model=ChatResponse)
def update_interaction(
    interaction_id: int,
    payload: InteractionUpdate,
    db: Session = Depends(get_db),
) -> ChatResponse:
    interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()

    if not interaction:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Interaction not found")

    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(interaction, field, value)

    db.commit()
    db.refresh(interaction)

    return ChatResponse(
        message="Interaction updated successfully",
        intent="edit",
        data=InteractionResponse.model_validate(interaction).model_dump(mode="json"),
    )
