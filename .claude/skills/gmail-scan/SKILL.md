---
name: gmail-scan
description: Scan the user's Gmail inbox and send replies. Use whenever the task involves reading recent emails, finding messages that match a search query, or sending a reply/decline/clarification email. Wraps the Gmail API.
---

# Gmail Scan Skill

A free-language wrapper over `src/gmail_client.py` (the Gmail API "Tool").
Gmail and Calendar are **separate Google APIs**, so this is a separate Skill
from `calendar-manage`.

## When to use
- "Check my inbox for meeting requests from the last two days."
- "Reply to the sender that I can't make it."
- "Find emails matching `from:boss newer_than:7d`."

## How to use
The underlying tool is Python:

```python
from src.gmail_client import GmailClient
g = GmailClient()

# 1) scan — returns a list of {id, from, to, subject, body, date_received}
emails = g.scan("newer_than:2d")          # any Gmail search query

# 2) send — reply / decline / ask for missing info
g.send(to="dana@x.com", subject="Re: Coffee", body="...")
```

## Notes
- In `MOCK_MODE=true` it reads `experiments/datasets/emails.json` and writes to
  an in-memory outbox — no credentials needed (great for testing/grading).
- In live mode it uses OAuth (`docs/GOOGLE_SETUP.md`). Secrets live in `.env` /
  `token.json`, which are git-ignored — never inline keys.
- This Skill only *fetches and sends*. Deciding whether an email is a meeting is
  the LLM's job (see the orchestrator), not a hard rule here.
