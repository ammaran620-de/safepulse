import os
from pathlib import Path
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field
from dotenv import load_dotenv

# Load backend/.env first (highest priority — real API keys for development)
_backend_env = Path(__file__).parent / ".env"
load_dotenv(dotenv_path=_backend_env, override=True)
# Load root .env for any vars not covered by backend/.env (APP_URL, PORT, etc.)
load_dotenv(override=False)

class Settings(BaseModel):
    # App Settings
    ENVIRONMENT: str = Field(default="development")
    APP_URL: str = Field(default="http://localhost:8081")
    PORT: int = Field(default=8000)

    # Database (SQLAlchemy async URL — used in mock/local mode with SQLite)
    # Standard format: postgresql+asyncpg://user:password@host:port/dbname
    DATABASE_URL: str = Field(default="postgresql+asyncpg://postgres:postgres@localhost:5432/postgres")

    # Supabase — Auth and direct Postgres access via Supabase client
    SUPABASE_URL: str = Field(default="https://your-project.supabase.co")
    SUPABASE_ANON_KEY: str = Field(default="your-anon-key")
    # service_role key bypasses Row Level Security — backend only, NEVER expose to frontend
    SUPABASE_SERVICE_ROLE_KEY: str = Field(default="your-service-role-key")

    # Security — AES-256-GCM encryption key
    # Must be a 64-char hex string (32 bytes).
    # Generate with: python -c "import os; print(os.urandom(32).hex())"
    ENCRYPTION_KEY: str = Field(default="0000000000000000000000000000000000000000000000000000000000000000")

    # Email Service (Resend)
    RESEND_API_KEY: Optional[str] = Field(default=None)
    # FROM field shown to guardian — must match a verified Resend domain
    RESEND_FROM_EMAIL: str = Field(default="noreply@safepulse.app")
    RESEND_FROM_NAME: str = Field(default="SafePulse Emergency")
    # Legacy alias kept for backward compat with health check
    SYSTEM_EMAIL_SENDER: str = Field(default="noreply@safepulse.app")

    # Push Notification Service (Firebase Cloud Messaging)
    # Path to firebase service account JSON file, or the JSON content as a string
    FIREBASE_CREDENTIALS_JSON: Optional[str] = Field(default=None)

    model_config = ConfigDict(frozen=True)


# Instantiate settings singleton, reading from environment
settings = Settings(
    ENVIRONMENT=os.getenv("ENVIRONMENT", "development"),
    APP_URL=os.getenv("APP_URL", "http://localhost:8081"),
    PORT=int(os.getenv("PORT", "8000")),
    DATABASE_URL=os.getenv("DATABASE_URL", "postgresql+asyncpg://postgres:postgres@localhost:5432/postgres"),
    SUPABASE_URL=os.getenv("SUPABASE_URL", "https://your-project.supabase.co"),
    SUPABASE_ANON_KEY=os.getenv("SUPABASE_ANON_KEY", "your-anon-key"),
    SUPABASE_SERVICE_ROLE_KEY=os.getenv(
        "SUPABASE_SERVICE_ROLE_KEY",
        # also accept old key name for backward compat
        os.getenv("SUPABASE_SERVICE_KEY", "your-service-role-key")
    ),
    ENCRYPTION_KEY=os.getenv("ENCRYPTION_KEY", "0000000000000000000000000000000000000000000000000000000000000000"),
    RESEND_API_KEY=os.getenv("RESEND_API_KEY"),
    RESEND_FROM_EMAIL=os.getenv("RESEND_FROM_EMAIL", "noreply@safepulse.app"),
    RESEND_FROM_NAME=os.getenv("RESEND_FROM_NAME", "SafePulse Emergency"),
    SYSTEM_EMAIL_SENDER=os.getenv("SYSTEM_EMAIL_SENDER", "noreply@safepulse.app"),
    FIREBASE_CREDENTIALS_JSON=os.getenv("FIREBASE_CREDENTIALS_JSON"),
)
