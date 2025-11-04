# app/models/feedback.py
from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, JSON, UniqueConstraint
from sqlalchemy.orm import declarative_base
from app.database import Base as BaseModel  # re-use Base defined in app.database

# If import path differs, adjust accordingly. Using Base alias for clarity.
Base = BaseModel

class Feedback(Base):
    __tablename__ = "feedbacks"
    __table_args__ = (UniqueConstraint("serial_number", name="uq_feedback_serial"),)

    id = Column(Integer, primary_key=True, index=True)
    serial_number = Column(String(64), unique=True, index=True, nullable=False)
    name = Column(String(255), nullable=False)
    phone = Column(String(32), nullable=False, index=True)
    email = Column(String(255), nullable=True, index=True)
    visiting_first_time = Column(Boolean, nullable=False, default=False)
    # store as JSON array of strings
    food_liked = Column(JSON, nullable=False, default=[])
    preferred_time = Column(String(64), nullable=True)
    image_url = Column(String(1024), nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)
