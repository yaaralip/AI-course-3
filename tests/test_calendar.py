"""Availability overlap logic + event creation (mock backend)."""
from datetime import datetime

from src.calendar_client import CalendarClient, parse_dt


def test_parse_dt():
    assert parse_dt("2026-06-12", "16:00") == datetime(2026, 6, 12, 16, 0)


def test_overlap_detected():
    cal = CalendarClient()
    # Dentist is 2026-06-12 15:30-16:30 in the fixture.
    a = cal.check_availability(parse_dt("2026-06-12", "16:00"), parse_dt("2026-06-12", "16:30"))
    assert a.free is False
    assert a.conflicts and a.conflicts[0].summary == "Dentist"


def test_no_overlap_when_free():
    cal = CalendarClient()
    a = cal.check_availability(parse_dt("2026-06-22", "09:00"), parse_dt("2026-06-22", "10:00"))
    assert a.free is True
    assert a.conflicts == []


def test_adjacent_slot_is_not_a_conflict():
    # Half-open intervals: ending exactly when another starts must NOT clash.
    cal = CalendarClient()
    a = cal.check_availability(parse_dt("2026-06-12", "14:30"), parse_dt("2026-06-12", "15:30"))
    assert a.free is True


def test_create_event_records_and_flags_tentative():
    cal = CalendarClient()
    ev = cal.create_event("X", parse_dt("2026-06-22", "09:00"),
                          parse_dt("2026-06-22", "10:00"), tentative=True)
    assert ev["status"] == "tentative"
    assert ev["summary"].startswith("[Tentative]")
    assert len(cal.created) == 1
