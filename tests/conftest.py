"""Test fixtures. Force MOCK_MODE so the whole suite runs with zero credentials."""
import os
import sys
from pathlib import Path

os.environ["MOCK_MODE"] = "true"
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import pytest

from src.config import settings


@pytest.fixture(autouse=True)
def _force_mock():
    object.__setattr__(settings, "mock_mode", True)
    object.__setattr__(settings, "missing_time_policy", "tentative")
    object.__setattr__(settings, "default_meeting_minutes", 60)
    yield


@pytest.fixture
def emails():
    import json
    from src.config import EMAILS_FIXTURE
    return json.loads(EMAILS_FIXTURE.read_text(encoding="utf-8"))["emails"]


@pytest.fixture
def by_id(emails):
    return {e["id"]: e for e in emails}
