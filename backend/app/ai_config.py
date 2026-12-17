"""Every knob of Bondhu's Gemini helper layer, in one place.

Rule of the layer: AI reads and explains, the symbolic engine computes and verifies; AI never decides an answer.

The key lives only in backend/.env (GEMINI_API_KEY=...), never in code or chat. Each value below can be
changed in .env without touching code; the defaults are what ships.

    AI_LAYER=1                    switch the helper layer on (needs GEMINI_API_KEY). 0 = off, the app works as before
    AI_MODEL                      Gemini model id (default: GEMINI_MODEL, else gemini-3.5-flash-lite)
    AI_TEMPERATURE                0.2: low, so wording stays close to the engine's steps
    AI_MAX_OUTPUT_TOKENS          700: hard cap on every reply
    AI_DAILY_LIMIT                20 AI helps per student per day (Bangladesh day). Refusals never count
    AI_CACHE_HOURS                168: a repeated explanation is served from the cache for 7 days, at no cost
    AI_TIMEOUT_SECONDS            20: after this the app falls back to the plain engine answer
"""
import os


def _env(name: str, default: str) -> str:
    v = os.getenv(name)
    return v if v not in (None, "") else default


def _on(name: str, default: str = "1") -> bool:
    return _env(name, default).strip().lower() not in ("0", "false", "off", "no")


class AIConfig:
    """Read on every use, so a test (or a restarted server) sees a change at once."""

    @property
    def api_key(self) -> str:
        return os.getenv("GEMINI_API_KEY", "").strip()

    @property
    def switched_on(self) -> bool:
        return _on("AI_LAYER", "0")

    @property
    def enabled(self) -> bool:
        return self.switched_on and bool(self.api_key)

    @property
    def model(self) -> str:
        return _env("AI_MODEL", _env("GEMINI_MODEL", "gemini-3.5-flash-lite"))

    @property
    def temperature(self) -> float:
        return float(_env("AI_TEMPERATURE", "0.2"))

    @property
    def max_output_tokens(self) -> int:
        return int(_env("AI_MAX_OUTPUT_TOKENS", "700"))

    @property
    def daily_limit(self) -> int:
        return int(_env("AI_DAILY_LIMIT", "20"))

    @property
    def cache_hours(self) -> int:
        return int(_env("AI_CACHE_HOURS", "168"))

    @property
    def timeout(self) -> float:
        return float(_env("AI_TIMEOUT_SECONDS", "20"))

    # Longest student text sent to the model. Longer text is cut, so a pasted essay can't run up the bill.
    max_input_chars = 1200
    endpoint = "https://generativelanguage.googleapis.com/v1beta/models"


ai_config = AIConfig()
