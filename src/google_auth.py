"""Google OAuth helper (live mode only).

Builds an authorized Gmail/Calendar service from a saved token. The token is
produced once by the OAuth consent flow described in docs/GOOGLE_SETUP.md
(Dr. Segal's video covers creating the Client ID / secret / token). Secrets come
from environment variables / files that are git-ignored — never hard-coded.
"""
from __future__ import annotations

from .config import settings

SCOPES = [
    "https://www.googleapis.com/auth/gmail.modify",
    "https://www.googleapis.com/auth/calendar",
]


def build_service(api: str, version: str):  # pragma: no cover (needs creds + network)
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build

    creds = Credentials.from_authorized_user_file(settings.google_token_path, SCOPES)
    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())
    return build(api, version, credentials=creds, cache_discovery=False)
