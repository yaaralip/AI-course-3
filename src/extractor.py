"""Hybrid detection: fuse the classic rules with the LLM.

The lecture's thesis: rules alone solve ~40% (the obvious, anchored emails);
the LLM understands the free-text rest; *combining* them is the real power.
We make the fusion explicit and inspectable so the experiments can measure it.

Fusion policy:
* The LLM is the authority on the final structured fields (it resolves relative
  dates, pulls participants/location, fills missing_fields).
* The rules act as a cheap corroborator that raises confidence and gives a
  human-readable "why". When rules and LLM disagree on is_meeting, we trust the
  LLM but record the disagreement.
"""
from __future__ import annotations

from dataclasses import dataclass

from . import rules
from .llm import MeetingInfo, analyze


@dataclass
class Detection:
    email_id: str
    info: MeetingInfo
    rule_fired: list[str]
    rule_says_meeting: bool
    agreement: bool  # did rules and LLM agree on is_meeting?

    @property
    def is_meeting(self) -> bool:
        return self.info.is_meeting


def detect(email: dict, reference_date: str = "2026-06-08") -> Detection:
    rule = rules.detect(email)
    info = analyze(email, reference_date)

    agreement = rule.is_meeting == info.is_meeting
    # Corroboration bump: if both agree it's a meeting, nudge confidence up.
    if agreement and info.is_meeting:
        info.confidence = round(min(1.0, info.confidence + 0.05), 2)

    return Detection(
        email_id=email.get("id", "?"),
        info=info,
        rule_fired=rule.fired,
        rule_says_meeting=rule.is_meeting,
        agreement=agreement,
    )
