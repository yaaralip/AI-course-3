# Running live (real Gmail + Calendar + Claude)

MOCK_MODE is the default and needs nothing. To run for real:

```bash
# 1. install deps
pip install -r requirements.txt

# 2. secrets
cp .env.example .env          # then edit:
#    MOCK_MODE=false
#    ANTHROPIC_API_KEY=sk-ant-...
# and follow docs/GOOGLE_SETUP.md to produce token.json

# 3. run the agent on your real inbox
python -m src.scheduler --query "newer_than:2d"

# 4. regenerate the experiments with the REAL LLM
#    (EXP-1 will now show genuine LLM/hybrid recall vs the rules baseline)
python experiments/run_all.py

# 5. regenerate the static report
python -m src.static_report
```

## What changes vs mock
- `src/llm.py` calls Claude instead of reading labels → real free-text
  understanding (and real, non-perfect accuracy numbers).
- `src/gmail_client.py` / `src/calendar_client.py` hit the Google APIs.
- Declines and clarification emails are actually **sent**; events are actually
  **created** on your primary calendar (TZ Asia/Jerusalem).

## Safety
- Test on a **dedicated** Gmail, not your main/company account (lecture 6).
- Start with a narrow query (`newer_than:1d`) so the agent acts on few emails.
- Review `output/report.html` before trusting it on a busy inbox.
