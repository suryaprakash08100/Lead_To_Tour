from functools import lru_cache
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # ========================
    # App
    # ========================
    app_name: str = "Lead-to-Tour Conversion Agent"
    environment: str = Field(..., alias="APP_ENV")
    debug: bool = False

    # ========================
    # Database
    # ========================
    database_url: str = Field(..., alias="DATABASE_URL")

    # ========================
    # Redis
    # ========================
    redis_url: str = Field(..., alias="REDIS_URL")

    # ========================
    # Messaging (Twilio)
    # ========================
    twilio_account_sid: str | None = Field(None, alias="TWILIO_ACCOUNT_SID")
    twilio_auth_token: str | None = Field(None, alias="TWILIO_AUTH_TOKEN")
    twilio_whatsapp_from: str | None = Field(None, alias="TWILIO_WHATSAPP_FROM")

    # ========================
    # Google Calendar
    # ========================
    google_client_id: str | None = Field(None, alias="GOOGLE_CLIENT_ID")
    google_client_secret: str | None = Field(None, alias="GOOGLE_CLIENT_SECRET")

    # ========================
    # CRM
    # ========================
    hubspot_api_key: str | None = Field(None, alias="HUBSPOT_API_KEY")
    zoho_client_id: str | None = Field(None, alias="ZOHO_CLIENT_ID")

    # ========================
    # LLM (Agno)
    # ========================
    llm_api_key: str | None = Field(None, alias="OPENAI_API_KEY")

    # ========================
    # Google (Calendar & Sheets)
    # ========================

    google_project_id: str | None = Field(None, alias="GOOGLE_PROJECT_ID")
    google_credentials_path: str | None = Field(None, alias="GOOGLE_CREDENTIALS_PATH")
    google_token_path: str | None = Field(
        default="credentials/token.json",
        alias="GOOGLE_TOKEN_PATH",
    )

    google_calendar_id: str = Field("primary", alias="GOOGLE_CALENDAR_ID")

    tour_duration_minutes: int = Field(45, alias="TOUR_DURATION_MINUTES")
    calendar_buffer_minutes: int = Field(15, alias="CALENDAR_BUFFER_MINUTES")

    google_sheet_id: str | None = Field(None, alias="GOOGLE_SHEET_ID")
    google_sheet_tab: str = Field("Leads", alias="GOOGLE_SHEET_TAB")

    # ========================
    # Email / SMTP
    # ========================

    smtp_host: str | None = Field(None, alias="SMTP_HOST")
    smtp_port: int | None = Field(None, alias="SMTP_PORT")
    smtp_username: str | None = Field(None, alias="SMTP_USERNAME")
    smtp_password: str | None = Field(None, alias="SMTP_PASSWORD")
    email_from: str | None = Field(None, alias="EMAIL_FROM")

    # ========================
    # Observability
    # ========================
    enable_tracing: bool = True
    enable_metrics: bool = True

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="forbid"
    )


@lru_cache
def get_settings() -> Settings:
    """
    Cached settings object.
    Ensures settings are loaded once per process.
    """
    return Settings()
