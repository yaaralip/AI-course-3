"""The agent loop: scan inbox -> detect meetings -> check calendar -> act.

This is the orchestrator's deterministic core (the Python "Tools" layer). The
free-text understanding is delegated to the LLM (src/llm.py); the booking logic
and the boundary-case policy live here so they are testable.

Actions per email:
  ignored     - not a meeting request
  needs_info  - a meeting, but a mandatory field is missing -> reply asking
  created     - slot was free -> event created (possibly tentative)
  declined    - slot was busy -> reply "can't make it"
"""
from __future__ import annotations

import argparse
import json
from dataclasses import dataclass, field
from datetime import timedelta

from .calendar_client import CalendarClient, parse_dt
from .config import settings
from .extractor import detect
from .gmail_client import GmailClient


# ---- reply templates ------------------------------------------------------
def _decline_body(info, conflicts) -> str:
    clash = ", ".join(c.summary for c in conflicts) or "another commitment"
    return (
        f"Thanks for the invite to '{info.title}'. Unfortunately I'm not "
        f"available on {info.date} at {info.start_time} ({clash}). "
        f"Could we find another slot?"
    )


def _ask_time_body(info) -> str:
    return (
        f"Happy to meet about '{info.title}' on {info.date}. "
        f"What time works for you? I'll send a calendar invite once confirmed."
    )


def _ask_date_body(info) -> str:
    return (
        f"Sounds good - I'd like to set up '{info.title or 'a meeting'}'. "
        f"Which date (and time) suits you? Then I'll add it to the calendar."
    )


@dataclass
class Result:
    email_id: str
    subject: str
    sender: str
    is_meeting: bool
    action: str
    detail: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return self.__dict__.copy()


@dataclass
class SchedulerAgent:
    gmail: GmailClient = field(default_factory=GmailClient)
    calendar: CalendarClient = field(default_factory=CalendarClient)

    def process(self, email: dict, reference_date: str = "2026-06-08") -> Result:
        det = detect(email, reference_date)
        info = det.info
        base = dict(
            email_id=det.email_id,
            subject=email.get("subject", ""),
            sender=email.get("from", ""),
        )

        if not info.is_meeting:
            return Result(**base, is_meeting=False, action="ignored",
                          detail={"confidence": info.confidence, "rule_agreement": det.agreement})

        # --- meeting, but no date at all -> can't schedule (date is mandatory)
        if not info.date:
            self.gmail.send(email.get("from", ""), f"Re: {email.get('subject','')}",
                            _ask_date_body(info))
            return Result(**base, is_meeting=True, action="needs_info",
                          detail={"reason": "missing date", "missing_fields": info.missing_fields})

        # --- boundary case: date present, time missing -> policy decides
        if not info.start_time:
            if settings.missing_time_policy == "reply":
                self.gmail.send(email.get("from", ""), f"Re: {email.get('subject','')}",
                                _ask_time_body(info))
                return Result(**base, is_meeting=True, action="needs_info",
                              detail={"reason": "missing time (policy=reply)"})
            # policy == tentative: hold a flagged slot at a default time
            start = parse_dt(info.date, "09:00")
            end = start + timedelta(minutes=settings.default_meeting_minutes)
            event = self.calendar.create_event(
                info.title or "Meeting", start, end, info.participants, info.location,
                tentative=True,
            )
            self.gmail.send(email.get("from", ""), f"Re: {email.get('subject','')}",
                            _ask_time_body(info))
            return Result(**base, is_meeting=True, action="created",
                          detail={"tentative": True, "assumed_time": "09:00", "event": event})

        # --- full meeting: resolve slot and check availability
        start = parse_dt(info.date, info.start_time)
        end = (parse_dt(info.date, info.end_time) if info.end_time
               else start + timedelta(minutes=settings.default_meeting_minutes))
        avail = self.calendar.check_availability(start, end)

        if avail.free:
            event = self.calendar.create_event(
                info.title or "Meeting", start, end, info.participants, info.location,
            )
            return Result(**base, is_meeting=True, action="created",
                          detail={"tentative": False, "event": event})

        self.gmail.send(email.get("from", ""), f"Re: {email.get('subject','')}",
                        _decline_body(info, avail.conflicts))
        return Result(**base, is_meeting=True, action="declined",
                      detail={"conflicts": [c.__dict__ for c in avail.conflicts]})

    def run(self, query: str | None = None, reference_date: str = "2026-06-08") -> dict:
        settings.require_live_keys()
        emails = self.gmail.scan(query)
        results = [self.process(e, reference_date) for e in emails]
        summary: dict[str, int] = {}
        for r in results:
            summary[r.action] = summary.get(r.action, 0) + 1
        return {
            "mode": "mock" if settings.mock_mode else "live",
            "scanned": len(emails),
            "summary": summary,
            "results": [r.to_dict() for r in results],
            "sent_emails": self.gmail.sent,
        }


# ---- CLI ------------------------------------------------------------------
def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Meeting Scheduler Agent (Gmail -> Calendar)")
    p.add_argument("--query", default=None, help="Gmail search query (default from .env)")
    p.add_argument("--mock", action="store_true", help="force mock mode for this run")
    p.add_argument("--json", action="store_true", help="print full JSON instead of a summary")
    args = p.parse_args(argv)

    if args.mock:
        # settings is a frozen singleton built at import time; override defensively.
        object.__setattr__(settings, "mock_mode", True)

    report = SchedulerAgent().run(args.query)

    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0

    print(f"\n  Mode: {report['mode']}   |   Scanned: {report['scanned']} emails\n")
    icon = {"created": "✅", "declined": "⛔", "needs_info": "✉️ ", "ignored": "·"}
    for r in report["results"]:
        line = f"  {icon.get(r['action'], '?')} [{r['action']:<10}] {r['subject']}"
        if r["action"] == "created" and r["detail"].get("tentative"):
            line += "  (tentative — asked for time)"
        if r["action"] == "declined":
            line += "  (busy)"
        print(line)
    print("\n  Summary:", dict(report["summary"]), "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
