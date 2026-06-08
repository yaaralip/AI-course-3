# Prompt journal

This folder documents **how the project was built with an LLM** — itself a
graded deliverable in this course (Assignment-1 feedback called out that our
"AI-assisted workflow was not visible"). Each file is a real prompt/intent step,
in order. The recurring method is the lecture's: **write a PRD/spec first, then
have the agent build to it**, then tighten with tests.

| # | File | What it drove |
|---|------|---------------|
| 01 | `01-prd-and-scope.md` | the PRD, goals, boundary-case policy |
| 02 | `02-mock-dataset.md` | the labeled email + calendar fixtures |
| 03 | `03-rules-baseline.md` | the classic-rules detector (the baseline) |
| 04 | `04-llm-detect-extract.md` | the Claude detect/extract + mock simulator |
| 05 | `05-clients-and-skills.md` | Gmail/Calendar clients + the two Skills |
| 06 | `06-scheduler-orchestrator.md` | the agent loop + policy + CLI |
| 07 | `07-tests-and-experiments.md` | test suite + the 3 experiments + report |

See `LESSONS_LEARNED.md` for what worked, what didn't, and the prompt-engineering
techniques (Act-As, numbered steps, strict output format) we relied on.
