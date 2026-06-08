"""Rule-based baseline behaviour."""
from src import rules


def test_explicit_invite_fires():
    sig = rules.detect({"subject": "Sync", "body": "Let's meet June 16 at 10:00."})
    assert sig.is_meeting
    assert sig.has_time and sig.has_explicit_date
    assert sig.confidence > 0


def test_soft_freetext_invite_is_missed():
    # No rule keyword, relative date only -> the classic baseline fails here.
    sig = rules.detect({"subject": "the deck",
                        "body": "Let's get together next Wednesday at 11:00."})
    assert sig.is_meeting is False


def test_keyword_heavy_notice_is_false_positive():
    # 'meeting' + 'call' + a date but not an invitation -> rules wrongly fire.
    sig = rules.detect({"subject": "Meeting notes ready",
                        "body": "Notes from the June 5 call are ready."})
    assert sig.is_meeting is True  # documents the known FP that the LLM fixes


def test_newsletter_with_noise_hint_blocked():
    sig = rules.detect({"subject": "Your ticket", "body": "DevConf on Sep 3. ticket attached."})
    assert sig.is_meeting is False


def test_empty_email_is_safe():
    sig = rules.detect({"subject": "", "body": ""})
    assert sig.is_meeting is False
    assert sig.fired == []
