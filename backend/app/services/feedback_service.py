# app/services/feedback_service.py
from pathlib import Path
from datetime import date, datetime
from typing import Optional, Tuple, List
from sqlalchemy.orm import Session
from sqlalchemy import or_, desc, func
from werkzeug.utils import secure_filename

from app.models.feedback import Feedback
from app.schemas.feedback import FeedbackCreate

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

class FeedbackService:
    @staticmethod
    def generate_serial_number(db: Session) -> str:
        today = date.today()
        prefix = today.strftime("%Y%m%d")
        start = datetime.combine(today, datetime.min.time())
        end = datetime.combine(today, datetime.max.time())
        today_count = db.query(func.count(Feedback.id)).filter(Feedback.created_at >= start, Feedback.created_at <= end).scalar() or 0
        return f"{prefix}-{today_count+1:03d}"

    @staticmethod
    def save_uploaded_file(upload_file, upload_dir: Optional[str] = None) -> str:
        upload_path = Path(upload_dir or UPLOAD_DIR)
        upload_path.mkdir(parents=True, exist_ok=True)
        original = getattr(upload_file, "filename", "") or "upload"
        safe = secure_filename(original)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        filename = f"{stamp}_{safe}"
        dest = upload_path / filename
        try:
            try:
                upload_file.file.seek(0)
            except Exception:
                pass
            with dest.open("wb") as out:
                while True:
                    chunk = upload_file.file.read(1024 * 64)
                    if not chunk:
                        break
                    out.write(chunk)
        finally:
            try:
                upload_file.file.close()
            except Exception:
                pass
        return f"/uploads/{filename}"

    @staticmethod
    def create_feedback(db: Session, feedback: FeedbackCreate, image_url: Optional[str] = None) -> Feedback:
        serial = FeedbackService.generate_serial_number(db)
        db_feedback = Feedback(
            serial_number=serial,
            name=feedback.name,
            phone=feedback.phone,
            email=feedback.email,
            visiting_first_time=feedback.visiting_first_time,
            food_liked=[i.value if hasattr(i, "value") else i for i in feedback.food_liked],
            preferred_time=(feedback.preferred_time.value if hasattr(feedback.preferred_time, "value") else feedback.preferred_time),
            image_url=image_url,
        )
        try:
            db.add(db_feedback)
            db.commit()
            db.refresh(db_feedback)
            return db_feedback
        except Exception:
            db.rollback()
            raise

    @staticmethod
    def get_feedback_list(db: Session, page: int = 1, page_size: int = 10, search: Optional[str] = None, sort_by: str = "created_at", sort_order: str = "desc") -> Tuple[List[Feedback], int]:
        query = db.query(Feedback)
        if search:
            like = f"%{search}%"
            query = query.filter(or_(Feedback.name.ilike(like), Feedback.email.ilike(like), Feedback.phone.like(like)))
        total = query.count()
        sort_col = getattr(Feedback, sort_by, Feedback.created_at)
        if str(sort_order).lower() == "desc":
            query = query.order_by(desc(sort_col))
        else:
            query = query.order_by(sort_col)
        offset = max((page - 1), 0) * max(page_size, 1)
        return query.offset(offset).limit(page_size).all(), total

    @staticmethod
    def get_feedback_by_id(db: Session, fid: int):
        return db.query(Feedback).filter(Feedback.id == fid).first()
