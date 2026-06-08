---
name: calendar-manage
description: Check Google Calendar availability and create events. Use whenever the task needs to know if a date/time is free, or to book/hold a meeting on the calendar. Wraps the Google Calendar API.
---

# Calendar Manage Skill

A free-language wrapper over `src/calendar_client.py` (the Calendar API "Tool").
Separate Skill from `gmail-scan` because Calendar is a separate Google API.

## When to use
- "Is June 22 at 09:00 free for an hour?"
- "Book a 30-minute event with these attendees."
- "Put a tentative hold on Thursday while I confirm the time."

## How to use
```python
from src.calendar_client import CalendarClient, parse_dt
cal = CalendarClient()

# 1) availability — half-open overlap against existing events
a = cal.check_availability(parse_dt("2026-06-22", "09:00"),
                           parse_dt("2026-06-22", "10:00"))
a.free          # bool
a.conflicts     # list of clashing events

# 2) create — book the event (set tentative=True for an unconfirmed hold)
cal.create_event("Kickoff", parse_dt("2026-06-22", "09:00"),
                 parse_dt("2026-06-22", "10:00"),
                 attendees=["client@x.com"], location="Zoom")
```

## Notes
- `MOCK_MODE=true` checks against `experiments/datasets/calendar.json` and records
  created events in memory.
- Adjacent slots do **not** conflict (a 14:30–15:30 booking is fine next to a
  15:30–16:30 event).
- Time zone for live events is `Asia/Jerusalem`.
