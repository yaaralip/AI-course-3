# 05 — Gmail/Calendar clients + Skills

**Intent:** two separate API wrappers (Gmail ≠ Calendar API) each behind a Skill.

**Prompt (paraphrased):**
> Write a `GmailClient` (scan by query, send reply) and a `CalendarClient`
> (check_availability with half-open overlap, create_event with a tentative
> flag). Each must have a **mock backend** (read the fixtures / in-memory outbox)
> and a **live backend** (google-api-python-client) chosen by `settings.mock_mode`.
> Then write two `.claude/skills/*/SKILL.md` files that wrap them in free
> language, and an orchestrator agent that composes them.

**Outcome:** `src/gmail_client.py`, `src/calendar_client.py`,
`.claude/skills/gmail-scan`, `.claude/skills/calendar-manage`,
`.claude/agents/scheduler-orchestrator.md`. The SKILL `description:` lines were
written carefully — the lecture stresses the description is what makes the agent
pick the right skill.
