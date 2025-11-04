"""
Configuration settings for the FastAPI application
Implements environment-based configuration (robust parsing + .env)
"""
from __future__ import annotations
from typing import List, Optional, Any
import json

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings
from pydantic import ConfigDict


class Settings(BaseSettings):
    # Database settings (individual parts)
    DB_HOST: str = Field("localhost", description="DB host")
    DB_PORT: int = Field(3306, description="DB port")
    DB_USER: str = Field("root", description="DB user")
    DB_PASSWORD: str = Field("", description="DB password")
    DB_NAME: str = Field("mcdonalds_feedback", description="DB name")

    # Optional full URL (if you prefer to pass a single DATABASE_URL env var)
    DATABASE_URL: Optional[str] = Field(None, description="Optional full SQLAlchemy DB URL")

    # Application settings
    APP_HOST: str = Field("0.0.0.0", description="App host")
    APP_PORT: int = Field(8000, description="App port")
    SECRET_KEY: str = Field("your-secret-key-change-in-production", description="Secret key")

    # File upload settings
    UPLOAD_DIR: str = Field("uploads", description="Upload directory")
    MAX_FILE_SIZE: int = Field(5 * 1024 * 1024, description="Max file size in bytes")
    ALLOWED_EXTENSIONS: List[str] = Field(
        default_factory=lambda: [".jpg", ".jpeg", ".png", ".gif"],
        description="Allowed file extensions"
    )

    # CORS settings - accepts: JSON array (["a","b"]) OR comma-separated string (a,b)
    CORS_ORIGINS: List[str] = Field(
        default_factory=lambda: ["http://localhost:4200", "http://localhost:3000"],
        description="List of allowed CORS origins"
    )

    # pydantic v2 settings: read .env, ignore unknown env vars (prevents extra errors)
    model_config = ConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",             # ignore unexpected env keys rather than raising
        validate_assignment=True
    )

    # Validator to accept either JSON list or comma-separated string for CORS_ORIGINS
    @field_validator("CORS_ORIGINS", mode="before")
    def _parse_cors_origins(cls, v: Any) -> List[str]:
        if v is None:
            return []
        # Already a list -> fine
        if isinstance(v, list):
            return [str(x) for x in v]
        # If string: try JSON then comma-split
        if isinstance(v, str):
            s = v.strip()
            if not s:
                return []
            # JSON-like
            if s.startswith("[") or s.startswith("{"):
                try:
                    parsed = json.loads(s)
                    if isinstance(parsed, list):
                        return [str(x) for x in parsed]
                except json.JSONDecodeError:
                    # fallthrough to comma-split
                    pass
            # comma-separated fallback
            return [item.strip() for item in s.split(",") if item.strip()]
        # Fallback: try to coerce to list
        try:
            return list(v)
        except Exception:
            return []

    @property
    def database_url(self) -> str:
        """
        Construct database URL for SQLAlchemy.
        Prefer DATABASE_URL if provided; otherwise build from parts.
        Example: mysql+pymysql://user:pass@host:port/dbname
        """
        if self.DATABASE_URL:
            return self.DATABASE_URL
        # escape values if needed in production; this simple builder is fine for local/dev
        return f"mysql+pymysql://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"


# single settings instance to import/use across the app
settings = Settings()
