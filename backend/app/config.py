"""Settings, read from environment variables (or a .env file loaded by the shell)."""
import os
from dataclasses import dataclass, field


def _list(name: str, default: str) -> list[str]:
    return [x.strip() for x in os.getenv(name, default).split(",") if x.strip()]


@dataclass(frozen=True)
class Settings:
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./bondhu.db")
    jwt_secret: str = os.getenv("JWT_SECRET", "dev-only-secret-change-me-before-deploying-0000")
    jwt_days: int = int(os.getenv("JWT_DAYS", "30"))
    cors_origins: list[str] = field(default_factory=lambda: _list("CORS_ORIGINS", "*"))
    # AI provider: "none" works fully offline with template sentences.
    llm_provider: str = os.getenv("LLM_PROVIDER", "none").lower()
    gemini_api_key: str = os.getenv("GEMINI_API_KEY", "")
    gemini_model: str = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
    gemini_embed_model: str = os.getenv("GEMINI_EMBED_MODEL", "gemini-embedding-001")
    # Retrieval: minimum score for an NCTB passage to count as a real match.
    search_min_score: float = float(os.getenv("SEARCH_MIN_SCORE", "0.3"))
    check_length: int = int(os.getenv("CHECK_LENGTH", "10"))
    plan_minutes: int = int(os.getenv("PLAN_MINUTES", "25"))
    # Free detailed learning help on new questions for students without a personal plan.
    # PROPOSED (not yet confirmed): 3 per account in total, never reset ("lifetime").
    # Set FREE_HELP_RESET to "monthly" or "daily" to switch to a resetting allowance.
    free_help_credits: int = int(os.getenv("FREE_HELP_CREDITS", "3"))
    free_help_reset: str = os.getenv("FREE_HELP_RESET", "lifetime").lower()


settings = Settings()

# Feature switches. Default on; set e.g. FEATURE_EXAM=0 (or false/off/no) to turn one off without touching code.
# Read on every call, so a test (or a restarted server) sees a change at once.
FEATURES = ("review", "xp", "heatmap", "exam")


def feature_on(name: str) -> bool:
    return os.getenv(f"FEATURE_{name.upper()}", "1").strip().lower() not in ("0", "false", "off", "no", "")
