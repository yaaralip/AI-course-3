# Google API setup (live mode)

Follow Dr. Segal's demo video + the lecture-6 guide
("main-google-api-installtion-guid.pdf"). Summary of the OAuth steps:

1. **Google Cloud Console** → create a project (e.g. `noamayar-ex03`).
2. **APIs & Services → Enable APIs**: enable **Gmail API** and **Google
   Calendar API** (two separate APIs → that's why we have two Skills).
3. **Google Auth Platform → Audience**: choose **External**; add your dedicated
   Gmail as a **test user**.
4. **Credentials → Create credentials → OAuth client ID** → type **Desktop app**.
   Download the JSON as `credentials.json` (git-ignored).
5. **First run** triggers the consent screen in the browser; approve it. The
   flow writes `token.json` (the **Token**). After that, runs are headless.

The three secret values the lecture names:
| Secret | Where it lives | Git? |
|---|---|---|
| API Key (Anthropic) | `.env` → `ANTHROPIC_API_KEY` | ignored |
| Client ID / secret (Google) | `credentials.json` | ignored |
| Token (Google OAuth) | `token.json` | ignored |

> One-time bootstrap helper (writes `token.json` from `credentials.json`):
> ```bash
> python - <<'PY'
> from google_auth_oauthlib.flow import InstalledAppFlow
> SCOPES = ["https://www.googleapis.com/auth/gmail.modify",
>           "https://www.googleapis.com/auth/calendar"]
> creds = InstalledAppFlow.from_client_secrets_file("credentials.json", SCOPES).run_local_server(port=0)
> open("token.json","w").write(creds.to_json())
> print("token.json written")
> PY
> ```

Never commit `credentials.json`, `token.json`, or `.env` — they are in
`.gitignore`. If a secret leaks, rotate it in the Console immediately.
