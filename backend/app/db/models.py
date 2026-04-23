from datetime import datetime

from sqlalchemy import Column, Date, DateTime, Integer, String, Text, Time

from app.db.database import Base


class Interaction(Base):
    __tablename__ = "interactions"

    id = Column(Integer, primary_key=True, index=True)
    doctor_name = Column(String(255), nullable=False, index=True)
    date = Column(Date, nullable=False)
    interaction_time = Column(Time, nullable=True)
    interaction_type = Column(String(100), nullable=True)
    attendees_names = Column(Text, nullable=True)
    sentiment = Column(String(20), nullable=True)
    product = Column(String(255), nullable=False)
    notes = Column(Text, nullable=False)
    summary = Column(Text, nullable=True)
    outcome = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
