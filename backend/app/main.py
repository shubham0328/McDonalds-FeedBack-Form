"""
FastAPI main application
Entry point for the backend API
"""
import logging
from pathlib import Path

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.database import init_db
from app.routers import feedback

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)


app = FastAPI(title="Feedback API")

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

# Ensure uploads folder exists and mount static files to serve images
uploads = Path("uploads")
uploads.mkdir(parents=True, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=str(uploads)), name="uploads")

app.include_router(feedback.router, prefix="/api/feedback", tags=["feedback"])

@app.on_event("startup")
def startup():
    async def startup_event() -> None:
        """Initialize database and perform startup tasks."""
        try:
            init_db()
            logger.info("Database initialized successfully")
        except Exception as exc:  # pragma: no cover
            logger.exception("Failed to initialize database: %s", exc)
            # In production you might want to fail the startup by re-raising

    return app




@app.get("/health", tags=["health"])
async def health_check():
    """API health check endpoint."""
    return {"status": "healthy", "service": "mcdonalds-feedback-api", "version": settings.APP_PORT and "1.0.0"}


@app.get("/", tags=["root"])
async def root():
    """Root endpoint with API information."""
    return {
        "message": "McDonald's Feedback API",
        "version": "1.0.0",
        "docs": "/api/docs",
        "health": "/health",
    }


if __name__ == "__main__":  # pragma: no cover
    # NOTE: In production, do NOT use `reload=True` and run under a proper ASGI server/process manager.
    uvicorn.run("app.main:app", host=settings.APP_HOST, port=settings.APP_PORT, reload=True)
