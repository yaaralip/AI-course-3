"""Gmail access — Skill-shaped wrapper over the Gmail API.

Gmail and Calendar are two separate Google APIs (lecture 6, §6), so they live in
two separate clients / two separate Skills. This client does two things the
agent needs: *scan* inbox emails and *send* a reply.

In MOCK_MODE both operate on the bundled fixture and an in-memory outbox, so the
full pipeline is exercised offline. Live mode uses google-api-python-client.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field

from .config import settings, EMAILS_FIXTURE


@dataclass
class GmailClient:
    sent: list[dict] = field(default_factory=list)  # mock outbox
    _service: object | None = None

    # ---- scan -------------------------------------------------------------
    def scan(self, query: str | None = None) -> list[dict]:
        """Return a list of email dicts matching the search query."""
        query = query or settings.gmail_query
        if settings.mock_mode:
            data = json.loads(EMAILS_FIXTURE.read_text(encoding="utf-8"))
            return data["emails"]
        return self._scan_live(query)

    def _scan_live(self, query: str) -> list[dict]:  # pragma: no cover (needs creds)
        svc = self._svc()
        resp = svc.users().messages().list(userId="me", q=query, maxResults=25).execute()
        out = []
        for ref in resp.get("messages", []):
            msg = svc.users().messages().get(userId="me", id=ref["id"], format="full").execute()
            out.append(_parse_gmail_message(msg))
        return out

    # ---- send -------------------------------------------------------------
    def send(self, to: str, subject: str, body: str) -> dict:
        """Send a reply email (used for declines / clarification requests)."""
        record = {"to": to, "subject": subject, "body": body}
        if settings.mock_mode:
            self.sent.append(record)
            return {"status": "mock-sent", **record}
        return self._send_live(record)

    def _send_live(self, record: dict) -> dict:  # pragma: no cover (needs creds)
        import base64
        from email.mime.text import MIMEText

        svc = self._svc()
        mime = MIMEText(record["body"])
        mime["to"] = record["to"]
        mime["subject"] = record["subject"]
        raw = base64.urlsafe_b64encode(mime.as_bytes()).decode()
        sent = svc.users().messages().send(userId="me", body={"raw": raw}).execute()
        return {"status": "sent", "id": sent.get("id"), **record}

    # ---- live service -----------------------------------------------------
    def _svc(self):  # pragma: no cover (needs creds)
        if self._service is None:
            from .google_auth import build_service

            self._service = build_service("gmail", "v1")
        return self._service


def _parse_gmail_message(msg: dict) -> dict:  # pragma: no cover (needs creds)
    import base64

    headers = {h["name"].lower(): h["value"] for h in msg["payload"].get("headers", [])}
    body = ""
    parts = msg["payload"].get("parts") or [msg["payload"]]
    for part in parts:
        data = part.get("body", {}).get("data")
        if data and part.get("mimeType", "").startswith("text/plain"):
            body = base64.urlsafe_b64decode(data).decode("utf-8", "ignore")
            break
    return {
        "id": msg["id"],
        "from": headers.get("from", ""),
        "to": headers.get("to", ""),
        "subject": headers.get("subject", ""),
        "body": body or msg.get("snippet", ""),
        "date_received": headers.get("date", ""),
    }
