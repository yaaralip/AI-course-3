"""Classic, deterministic Gmail-style rules.

This is the *baseline* the lecture warns about: keyword / sender / regex rules
catch only the obvious cases (~40% in Dr. Segal's framing). We keep it as a
real, independent detector so the experiments can quantify exactly how far
rules get you on their own — and how much the LLM adds on top.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

# Phrases that signal an intent to schedule a 1:1 / small meeting.
_MEETING_PHRASES = [
    r"\bmeet(ing)?\b", r"\bsync\b", r"\bcall\b", r"\bcatch up\b",
    r"\bgrab a coffee\b", r"\bkickoff\b", r"\binterview\b",
    r"\bavailable\b", r"\bschedule\b", r"\bhop on\b", r"\bsession\b",
]
# Words that look meeting-ish but routinely appear in non-meetings (newsletters,
# receipts, conference ads). Used to explain false positives, not to hard-block.
_NOISE_HINTS = [r"\bnewsletter\b", r"\bstatement\b", r"\bticket\b", r"\bunsubscribe\b"]

_TIME_RE = re.compile(r"\b([01]?\d|2[0-3]):([0-5]\d)\b")
_DATE_RE = re.compile(
    r"\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+\d{1,2}"
    r"|\b\d{1,2}(st|nd|rd|th)?\s+(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)",
    re.IGNORECASE,
)


@dataclass
class RuleSignal:
    is_meeting: bool
    has_time: bool
    has_explicit_date: bool
    fired: list[str] = field(default_factory=list)

    @property
    def confidence(self) -> float:
        # Crude score: how many independent signals agree.
        return round(min(1.0, 0.34 * len(self.fired)), 2)


def detect(email: dict) -> RuleSignal:
    """Rule-only verdict on a single email dict ({subject, body, ...})."""
    text = f"{email.get('subject', '')}\n{email.get('body', '')}".lower()
    fired: list[str] = []

    for pat in _MEETING_PHRASES:
        if re.search(pat, text):
            fired.append(f"phrase:{pat}")

    has_time = bool(_TIME_RE.search(text))
    has_date = bool(_DATE_RE.search(text))
    if has_time:
        fired.append("time")
    if has_date:
        fired.append("date")

    noise = [n for n in _NOISE_HINTS if re.search(n, text)]
    # A rule fires "meeting" only if there is a scheduling phrase AND at least
    # one concrete anchor (a time or a date). This is intentionally strict —
    # it is exactly why rules alone miss soft, free-text invites.
    phrase_hit = any(f.startswith("phrase:") for f in fired)
    is_meeting = phrase_hit and (has_time or has_date) and not noise

    return RuleSignal(
        is_meeting=is_meeting,
        has_time=has_time,
        has_explicit_date=has_date,
        fired=fired,
    )
