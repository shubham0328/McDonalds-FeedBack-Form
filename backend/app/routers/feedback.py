# app/routers/feedback.py
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, Query, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from typing import Optional, List
import json
import traceback

from app.database import get_db
from app.schemas.feedback import FeedbackCreate, FeedbackOut, FeedbackListResponse
from app.services.validation_service import ValidationService
from app.services.feedback_service import FeedbackService
from app.config import settings

router = APIRouter()

@router.post("/", response_model=FeedbackOut, status_code=status.HTTP_201_CREATED)
async def create_feedback(
    name: str = Form(...),
    phone: str = Form(...),
    email: Optional[str] = Form(None),
    visiting_first_time: bool = Form(False),
    food_liked: Optional[str] = Form("[]"),  # expected as JSON string '["Burger","Fries"]'
    preferred_time: Optional[str] = Form(None),
    file: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
):
    # Parse food_liked JSON string into list
    try:
        items = json.loads(food_liked) if isinstance(food_liked, str) else (food_liked or [])
        if not isinstance(items, list):
            items = []
    except Exception:
        items = []

    # Build FeedbackCreate schema (will be validated by Pydantic when used if desired)
    payload = FeedbackCreate(
        name=name,
        phone=phone,
        email=email,
        visiting_first_time=(str(visiting_first_time).lower() in ("1", "true", "yes")),
        food_liked=items,
        preferred_time=preferred_time,
    )

    image_url = None

    # Validate and save file if present
    if file is not None:
        validation = await ValidationService.validate_image_file(file, max_size=settings.MAX_FILE_SIZE)
        if not validation.get("valid", False):
            # Return all error messages aggregated
            detail = "; ".join(validation.get("errors", [])) or "Invalid file"
            raise HTTPException(status_code=400, detail=f"File validation failed: {detail}")

        # Save file. Use FeedbackService.save_uploaded_file with upload_dir set to settings.upload_path
        try:
            # pass UploadFile and upload_dir as path string
            image_url = FeedbackService.save_uploaded_file(file, upload_dir=str(settings.upload_path))
        except Exception as exc:
            traceback.print_exc()
            raise HTTPException(status_code=500, detail="Failed to save uploaded file")

    # Create DB record
    try:
        db_feedback = FeedbackService.create_feedback(db, payload, image_url=image_url)
    except Exception as exc:
        # If serial uniqueness or DB error occurs, return 500 with message
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Failed to create feedback")

    # Return Pydantic model (FeedbackOut)
    return db_feedback


@router.get("/", response_model=FeedbackListResponse)
def list_feedbacks(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    search: Optional[str] = Query(None),
    sort_by: str = Query("created_at"),
    sort_order: str = Query("desc"),
    db: Session = Depends(get_db),
):
    result = FeedbackService.get_feedback_list(db, page=page, page_size=page_size, search=search, sort_by=sort_by, sort_order=sort_order)

    # result may be dict {items, total, total_pages, page, page_size}
    if isinstance(result, dict):
        items = result.get("items", [])
        total = int(result.get("total", len(items)))
        total_pages = int(result.get("total_pages", 1))
        page = int(result.get("page", page))
        page_size = int(result.get("page_size", page_size))
    else:
        # fallback to old tuple (items, total)
        items, total = result if isinstance(result, tuple) else ([], 0)
        total_pages = (total + page_size - 1) // page_size if page_size else 1

    return {
        "data": items,
        "total": total,
        "total_pages": total_pages,
        "page": page,
        "page_size": page_size,
    }
