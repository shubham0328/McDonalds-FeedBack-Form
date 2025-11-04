# app/services/validation_service.py
from pathlib import Path
from typing import Dict
from fastapi import UploadFile

ALLOWED_EXT = {".jpg", ".jpeg", ".png", ".gif", ".avif"}

class ValidationService:
    @staticmethod
    async def validate_image_file(file: UploadFile, max_size: int = 5 * 1024 * 1024) -> Dict:
        result = {"valid": True, "errors": []}
        filename = getattr(file, "filename", "") or ""
        if not filename:
            result["valid"] = False
            result["errors"].append("No file selected.")
            return result
        ext = Path(filename).suffix.lower()
        if ext not in ALLOWED_EXT:
            result["valid"] = False
            result["errors"].append(f"Invalid extension: {ext}")
            return result
        content = await file.read()
        try:
            await file.seek(0)
        except Exception:
            pass
        if len(content) > max_size:
            result["valid"] = False
            result["errors"].append("File too large.")
            return result
        return result
