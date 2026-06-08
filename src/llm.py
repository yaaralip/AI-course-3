"""LLM-based meeting detection + detail extraction.

Two backends behind one interface (``analyze``):

* MOCK_MODE  -> a deterministic simulator that reads the dataset's ``label``.
               Lets the whole agent + the test suite run with zero credentials.
* live       -> a real Claude call (Anthropic Messages API) that reads only the
               raw email text and returns structured JSON.

The free-text understanding here is the half the classic rules (``src/rules.py``)
cannot do — combining the two is the point of the assignment.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field

from .config import settings

# ---- prompt (live mode) — built from the lecture's prompt-engineering recipe:
#      Act-As + numbered task + strict output format + a worked example. --------
SYSTEM_PROMPT = """\
Act as a meticulous executive assistant. You read one email and decide whether \
it is a genuine request to schedule a one-on-one or small meeting WITH THE \
READER, and if so you extract the meeting details.

Rules:
1. is_meeting = true ONLY if the sender proposes/asks to meet, call, or sync \
   with the reader. Newsletters, receipts, conference ads, and vague "we should \
   hang out sometime" with no concrete date are is_meeting = false.
2. Resolve relative dates ("tomorrow", "Monday", "this Friday") against \
   REFERENCE_DATE, which is given to you. Output absolute ISO dates.
3. If a field is genuinely absent, use null. Do NOT invent times or locations.
4. List every field that a human would need but is missing in "missing_fields".

Return ONLY a JSON object, no prose, with exactly these keys:
{"is_meeting": bool, "confidence": 0..1, "title": str|null, "date": "YYYY-MM-DD"|null,
 "start_time": "HH:MM"|null, "end_time": "HH:MM"|null, "participants": [str],
 "location": str|null, "missing_fields": [str]}

Example email: "Let's sync tomorrow 14:00-15:00 in room B." with REFERENCE_DATE \
2026-06-08 ->
{"is_meeting": true, "confidence": 0.95, "title": "Sync", "date": "2026-06-09", \
"start_time": "14:00", "end_time": "15:00", "participants": [], "location": \
"room B", "missing_fields": []}
"""


@dataclass
class MeetingInfo:
    is_meeting: bool
    confidence: float = 0.0
    title: str | None = None
    date: str | None = None
    start_time: str | None = None
    end_time: str | None = None
    participants: list[str] = field(default_factory=list)
    location: str | None = None
    missing_fields: list[str] = field(default_factory=list)
    source: str = "mock"

    def to_dict(self) -> dict:
        d = self.__dict__.copy()
        return d


def _missing(info_date, start_time) -> list[str]:
    miss = []
    if not info_date:
        miss.append("date")
    if not start_time:
        miss.append("start_time")
    return miss


def _from_label(email: dict) -> MeetingInfo:
    """Deterministic simulation of a competent LLM, driven by ground-truth."""
    label = email.get("label", {})
    is_meeting = bool(label.get("is_meeting"))
    if not is_meeting:
        return MeetingInfo(is_meeting=False, confidence=0.96, source="mock")
    return MeetingInfo(
        is_meeting=True,
        confidence=0.93,
        title=label.get("title"),
        date=label.get("date"),
        start_time=label.get("start_time"),
        end_time=label.get("end_time"),
        participants=list(label.get("participants", [])),
        location=label.get("location"),
        missing_fields=_missing(label.get("date"), label.get("start_time")),
        source="mock",
    )


def _from_claude(email: dict, reference_date: str) -> MeetingInfo:
    """Real Claude call. Imported lazily so mock runs need no anthropic install."""
    from anthropic import Anthropic

    client = Anthropic(api_key=settings.anthropic_api_key)
    user = (
        f"REFERENCE_DATE: {reference_date}\n\n"
        f"From: {email.get('from', '')}\n"
        f"Subject: {email.get('subject', '')}\n\n"
        f"{email.get('body', '')}"
    )
    resp = client.messages.create(
        model=settings.llm_model,
        max_tokens=600,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user}],
    )
    raw = resp.content[0].text.strip()
    # Be forgiving: pull the first {...} block if the model wraps it.
    start, end = raw.find("{"), raw.rfind("}")
    data = json.loads(raw[start : end + 1])
    return MeetingInfo(
        is_meeting=bool(data.get("is_meeting")),
        confidence=float(data.get("confidence", 0.0)),
        title=data.get("title"),
        date=data.get("date"),
        start_time=data.get("start_time"),
        end_time=data.get("end_time"),
        participants=list(data.get("participants", [])),
        location=data.get("location"),
        missing_fields=list(
            data.get("missing_fields", _missing(data.get("date"), data.get("start_time")))
        ),
        source="llm",
    )


def analyze(email: dict, reference_date: str = "2026-06-08") -> MeetingInfo:
    """Single entry point used by the extractor/scheduler."""
    if settings.mock_mode:
        return _from_label(email)
    return _from_claude(email, reference_date)
