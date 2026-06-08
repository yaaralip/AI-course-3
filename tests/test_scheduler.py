"""End-to-end agent decisions."""
from src.config import settings
from src.scheduler import SchedulerAgent


def test_free_slot_creates_event(by_id):
    res = SchedulerAgent().process(by_id["m09"])  # June 22 09:00, free
    assert res.action == "created"
    assert res.detail["tentative"] is False
    assert res.detail["event"]["status"] == "confirmed"


def test_busy_slot_declines_and_emails(by_id):
    agent = SchedulerAgent()
    res = agent.process(by_id["m07"])  # Fri 16:00 collides with dentist
    assert res.action == "declined"
    assert res.detail["conflicts"][0]["summary"] == "Dentist"
    assert agent.gmail.sent and "not available" in agent.gmail.sent[0]["body"]


def test_non_meeting_ignored(by_id):
    res = SchedulerAgent().process(by_id["m06"])  # bank statement
    assert res.action == "ignored"
    assert res.is_meeting is False


def test_missing_date_asks_back(by_id):
    # m10 is labelled non-meeting, so craft a meeting with no date instead:
    email = {"id": "x", "from": "x@y.com", "subject": "meet",
             "label": {"is_meeting": True, "date": None, "start_time": None,
                       "end_time": None, "participants": [], "location": None,
                       "title": "Catch up"}}
    agent = SchedulerAgent()
    res = agent.process(email)
    assert res.action == "needs_info"
    assert res.detail["reason"] == "missing date"
    assert agent.gmail.sent


def test_missing_time_policy_tentative_books_hold(by_id):
    object.__setattr__(settings, "missing_time_policy", "tentative")
    agent = SchedulerAgent()
    res = agent.process(by_id["m03"])  # date present, time missing
    assert res.action == "created"
    assert res.detail["tentative"] is True
    assert res.detail["assumed_time"] == "09:00"
    assert agent.gmail.sent  # also asked for the real time


def test_missing_time_policy_reply_books_nothing(by_id):
    object.__setattr__(settings, "missing_time_policy", "reply")
    agent = SchedulerAgent()
    res = agent.process(by_id["m03"])
    assert res.action == "needs_info"
    assert agent.calendar.created == []
    object.__setattr__(settings, "missing_time_policy", "tentative")  # restore


def test_full_run_summary_adds_up():
    report = SchedulerAgent().run()
    assert report["scanned"] == sum(report["summary"].values())
    assert report["mode"] == "mock"
