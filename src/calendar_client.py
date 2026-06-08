"""Google Calendar access — the second Skill.

Responsibilities: tell the agent whether a proposed slot is free, and create the
event when it is. MOCK_MODE checks against the bundled busy-slots fixture and
records created events in memory; live mode uses the Calendar API.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime, timedelta

from .config import settings, CALENDAR_FIXTURE


@dataclass
class Conflict:
    summary: str
    start: str
    end: str


@dataclass
class Availability:
    free: bool
    conflicts: list[Conflict] = field(default_factory=list)


def parse_dt(date: str, time_: str) -> datetime:
    return datetime.strptime(f"{date} {time_}", "%Y-%m-%d %H:%M")


@dataclass
class CalendarClient:
    created: list[dict] = field(default_factory=list)  # mock record of new events
    _service: object | None = None

    def _busy(self) -> list[Conflict]:
        if settings.mock_mode:
            data = json.loads(CALENDAR_FIXTURE.read_text(encoding="utf-8"))
            return [Conflict(**b) for b in data["busy"]]
        return self._busy_live()

    # ---- availability -----------------------------------------------------
    def check_availability(self, start: datetime, end: datetime) -> Availability:
        conflicts = []
        for b in self._busy():
            b_start = datetime.fromisoformat(b.start)
            b_end = datetime.fromisoformat(b.end)
            if start < b_end and b_start < end:  # half-open overlap
                conflicts.append(b)
        return Availability(free=not conflicts, conflicts=conflicts)

    # ---- create -----------------------------------------------------------
    def create_event(
        self,
        summary: str,
        start: datetime,
        end: datetime,
        attendees: list[str] | None = None,
        location: str | None = None,
        tentative: bool = False,
    ) -> dict:
        event = {
            "summary": ("[Tentative] " if tentative else "") + summary,
            "start": start.isoformat(),
            "end": end.isoformat(),
            "attendees": attendees or [],
            "location": location,
            "status": "tentative" if tentative else "confirmed",
        }
        if settings.mock_mode:
            self.created.append(event)
            return {"backend": "mock", **event}
        return self._create_live(event)

    # ---- live -------------------------------------------------------------
    def _busy_live(self) -> list[Conflict]:  # pragma: no cover (needs creds)
        svc = self._svc()
        resp = (
            svc.events()
            .list(calendarId="primary", singleEvents=True, orderBy="startTime", maxResults=50)
            .execute()
        )
        out = []
        for e in resp.get("items", []):
            s = e["start"].get("dateTime") or e["start"].get("date")
            en = e["end"].get("dateTime") or e["end"].get("date")
            out.append(Conflict(summary=e.get("summary", "(busy)"), start=s, end=en))
        return out

    def _create_live(self, event: dict) -> dict:  # pragma: no cover (needs creds)
        svc = self._svc()
        body = {
            "summary": event["summary"],
            "location": event["location"],
            "start": {"dateTime": event["start"], "timeZone": "Asia/Jerusalem"},
            "end": {"dateTime": event["end"], "timeZone": "Asia/Jerusalem"},
            "attendees": [{"email": a} for a in event["attendees"]],
        }
        created = svc.events().insert(calendarId="primary", body=body).execute()
        return {"backend": "google", "id": created.get("id"), "htmlLink": created.get("htmlLink"), **event}

    def _svc(self):  # pragma: no cover (needs creds)
        if self._service is None:
            from .google_auth import build_service

            self._service = build_service("calendar", "v3")
        return self._service
