from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, Union
from datetime import date as DateType, datetime, time as TimeType


class InteractionBase(BaseModel):
    doctor_name: str = Field(..., min_length=1, max_length=255)
    date: DateType
    interaction_time: Optional[TimeType] = None
    interaction_type: Optional[str] = Field(default=None, min_length=1, max_length=100)
    attendees_names: Optional[str] = None
    sentiment: Optional[str] = Field(default=None, pattern="^(positive|negative|neutral)$")
    product: str = Field(..., min_length=1, max_length=255)
    notes: str = Field(..., min_length=1)
    outcome: str = Field(..., min_length=1, max_length=255)


class InteractionCreate(InteractionBase):
    generate_summary: bool = True


class InteractionUpdate(BaseModel):
    doctor_name: Optional[str] = None
    date: Optional[DateType] = None
    interaction_time: Optional[TimeType] = None
    interaction_type: Optional[str] = None
    attendees_names: Optional[str] = None
    sentiment: Optional[str] = Field(default=None, pattern="^(positive|negative|neutral)$")
    product: Optional[str] = None
    notes: Optional[str] = None
    outcome: Optional[str] = None


class InteractionResponse(InteractionBase):
    id: int
    summary: Optional[str] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1)


class ChatResponse(BaseModel):
    message: str
    intent: Optional[str] = None
    data: Optional[Union[dict, list]] = None
