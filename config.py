import os


class Settings:
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./rumourshield.db")
    secret_key: str = os.getenv("SECRET_KEY", "change-me-in-production")
    token_hours: int = int(os.getenv("TOKEN_HOURS", "24"))
    google_factcheck_key: str = os.getenv("GOOGLE_FACTCHECK_API_KEY", "")
    use_transformers: bool = os.getenv("USE_TRANSFORMERS", "false").lower() == "true"
    embed_model: str = os.getenv("EMBED_MODEL", "paraphrase-multilingual-MiniLM-L12-v2")
    # similarity above which a new message is treated as the same rumour
    match_threshold: float = float(os.getenv("MATCH_THRESHOLD", "0.55"))
    # early warning: reports in the last window vs the window before it
    warn_window_hours: int = int(os.getenv("WARN_WINDOW_HOURS", "6"))
    warn_min_reports: int = int(os.getenv("WARN_MIN_REPORTS", "5"))
    warn_growth: float = float(os.getenv("WARN_GROWTH", "2.0"))
    admin_emails: list = [e.strip().lower() for e in os.getenv("ADMIN_EMAILS", "").split(",") if e.strip()]
    cors_origins: list = [o.strip() for o in os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")]


settings = Settings()
