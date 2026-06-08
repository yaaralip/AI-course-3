"""Central configuration. Reads .env (if present) and exposes typed settings.

Importing this module never fails when keys are absent — that is what makes
MOCK_MODE the safe default for tests, CI and grading.
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

try:
    from dotenv import load_dotenv

    load_dotenv()
except Exception:  # python-dotenv not installed -> rely on real env vars
    pass


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATASET_DIR = PROJECT_ROOT / "experiments" / "datasets"
OUTPUT_DIR = PROJECT_ROOT / "output"
EMAILS_FIXTURE = DATASET_DIR / "emails.json"
CALENDAR_FIXTURE = DATASET_DIR / "calendar.json"


def _as_bool(value: str | None, default: bool) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    mock_mode: bool = _as_bool(os.getenv("MOCK_MODE"), True)
    anthropic_api_key: str = os.getenv("ANTHROPIC_API_KEY", "")
    llm_model: str = os.getenv("LLM_MODEL", "claude-haiku-4-5-20251001")
    google_token_path: str = os.getenv("GOOGLE_TOKEN_PATH", "token.json")
    # "tentative" -> book a flagged hold when time is missing; "reply" -> ask back
    missing_time_policy: str = os.getenv("MISSING_TIME_POLICY", "tentative")
    default_meeting_minutes: int = int(os.getenv("DEFAULT_MEETING_MINUTES", "60"))
    gmail_query: str = os.getenv("GMAIL_QUERY", "newer_than:2d")

    def require_live_keys(self) -> None:
        """Raise a clear error if live mode is requested without credentials."""
        if self.mock_mode:
            return
        missing = []
        if not self.anthropic_api_key:
            missing.append("ANTHROPIC_API_KEY")
        if not Path(self.google_token_path).exists():
            missing.append(f"Google token ({self.google_token_path})")
        if missing:
            raise RuntimeError(
                "Live mode requires: "
                + ", ".join(missing)
                + ". See docs/GOOGLE_SETUP.md, or set MOCK_MODE=true."
            )


settings = Settings()
