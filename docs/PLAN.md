# PLAN — implementation milestones

Built PRD-first (lecture 2/5 method: write the requirements, then have the agent
build to them). Milestones, in order:

| # | Milestone | Deliverable | Status |
|---|-----------|-------------|--------|
| M1 | Project skeleton + config + secrets hygiene | `src/config.py`, `.env.example`, `.gitignore` | ✅ |
| M2 | Labeled mock dataset (emails + calendar) | `experiments/datasets/*.json` | ✅ |
| M3 | Rules baseline detector | `src/rules.py` | ✅ |
| M4 | LLM detect+extract (mock sim + live Claude) | `src/llm.py` | ✅ |
| M5 | Gmail & Calendar clients (mock + live) | `src/gmail_client.py`, `src/calendar_client.py` | ✅ |
| M6 | Hybrid fusion | `src/extractor.py` | ✅ |
| M7 | Agent loop + boundary policy + CLI | `src/scheduler.py` | ✅ |
| M8 | Skills + orchestrator agent | `.claude/skills/*`, `.claude/agents/*` | ✅ |
| M9 | Test suite (unit + edge + CLI) | `tests/` (32 tests, 93 %) | ✅ |
| M10 | Experiments + charts | `experiments/exp_0*.py`, `output/*` | ✅ |
| M11 | Static HTML report | `src/static_report.py`, `output/report.html` | ✅ |
| M12 | Docs, prompts journal, README | `docs/`, `prompts/`, `README.md`, `report/` | ✅ |
| M13 | (live) OAuth wiring + real run | `docs/LIVE_SETUP.md`, `token.json` | ⏳ needs Google creds |

## Order of dependencies
config → dataset → (rules ∥ llm) → clients → extractor → scheduler → {skills, tests, experiments, report}.

## Definition of done
All of M1–M12 complete and verified by `pytest` + a clean `--mock` run.
M13 is the live verification each group member performs with their own Gmail.
