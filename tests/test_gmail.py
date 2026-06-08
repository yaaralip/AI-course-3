"""Gmail mock backend: scan + outbox."""
from src.gmail_client import GmailClient


def test_scan_returns_dataset():
    emails = GmailClient().scan()
    assert len(emails) >= 10
    assert {"id", "from", "subject", "body"} <= set(emails[0])


def test_send_records_to_outbox():
    g = GmailClient()
    out = g.send("a@b.com", "Re: hi", "body")
    assert out["status"] == "mock-sent"
    assert g.sent == [{"to": "a@b.com", "subject": "Re: hi", "body": "body"}]
