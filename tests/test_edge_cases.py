"""Edge cases and failure modes (the dimension Assignment 1 lost points on)."""
import pytest

from src.config import settings
from src.scheduler import SchedulerAgent
from src.calendar_client import CalendarClient, parse_dt


def _meeting(**over):
    label = {"is_meeting": True, "date": "2026-06-22", "start_time": "09:00",
             "end_time": None, "participants": [], "location": None, "title": "M"}
    label.update(over)
    return {"id": "e", "from": "a@b.com", "subject": "s", "body": "b", "label": label}


def test_empty_email_does_not_crash():
    res = SchedulerAgent().process({"id": "z", "label": {"is_meeting": False}})
    assert res.action == "ignored"


def test_no_end_time_uses_default_duration():
    res = SchedulerAgent().process(_meeting(end_time=None))
    ev = res.detail["event"]
    assert ev["start"] == "2026-06-22T09:00:00"
    assert ev["end"] == "2026-06-22T10:00:00"  # +60 min default


def test_explicit_end_time_respected():
    res = SchedulerAgent().process(_meeting(start_time="09:00", end_time="09:20"))
    assert res.detail["event"]["end"] == "2026-06-22T09:20:00"


def test_midnight_crossing_slot_is_handled():
    cal = CalendarClient()
    a = cal.check_availability(parse_dt("2026-06-22", "23:30"), parse_dt("2026-06-23", "00:30"))
    assert a.free is True  # nothing booked then


def test_live_mode_without_keys_raises():
    object.__setattr__(settings, "mock_mode", False)
    try:
        with pytest.raises(RuntimeError):
            SchedulerAgent().run()
    finally:
        object.__setattr__(settings, "mock_mode", True)


def test_participants_preserved_on_event():
    res = SchedulerAgent().process(_meeting(participants=["x@y.com", "z@y.com"]))
    assert res.detail["event"]["attendees"] == ["x@y.com", "z@y.com"]
