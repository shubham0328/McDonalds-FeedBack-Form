# app/schemas/feedback.py
from typing import List, Optional
from pydantic import BaseModel, Field, EmailStr
from datetime import datetime

class FeedbackBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=255)
    phone: str = Field(..., min_length=10, max_length=15)
    email: Optional[EmailStr] = None
    visiting_first_time: bool = False
    food_liked: List[str] = Field(default_factory=list)
    preferred_time: Optional[str] = None

class FeedbackCreate(FeedbackBase):
    pass

class FeedbackOut(FeedbackBase):
    id: int
    serial_number: str
    image_url: Optional[str] = None
    created_at: datetime

    class Config:
        orm_mode = True

class FeedbackListResponse(BaseModel):
    data: List[FeedbackOut]
    total: int
    total_pages: int
    page: int
    page_size: int
