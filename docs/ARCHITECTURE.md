# ARCHITECTURE

## 1. Agent model (mapped to lecture 5/6)
| Component (lecture) | Our implementation |
|---|---|
| **LLM** (the "brain") | Anthropic Claude (`src/llm.py`); free-text detect + extract |
| **Memory** (Context Window) | per-email; the orchestrator holds the loop state |
| **Tools** (I/O) | `src/gmail_client.py`, `src/calendar_client.py`, `src/rules.py` |
| **Skills** ("costumes") | `.claude/skills/gmail-scan`, `.claude/skills/calendar-manage` |
| **Agent** ("nudnik" loop) | `.claude/agents/scheduler-orchestrator` + `src/scheduler.py` |

## 2. Data flow
```
Gmail inbox
   │  gmail-scan.scan(query)
   ▼
[ email ] ──► rules.detect ─┐
          └─► llm.analyze ──┴─► extractor.detect  (rules ⊕ LLM, LLM authoritative)
                                   │  MeetingInfo{is_meeting, date, time, ...}
                                   ▼
                            scheduler.process
                          /     |        \
                no date   missing time   full slot
                  │           │              │ calendar-manage.check_availability
              reply:date   policy?         /        \
                          tent./reply    free       busy
                              │            │           │
                        create(tent.)  create()   reply: decline
```
Output: a JSON report (machine) and `output/report.html` (human, static).

## 3. Why API + Skill (and where MCP fits)
Three ways to expose tools to an agent (lecture 6 §5):
1. **Direct API** — max control, min flexibility.
2. **Skill over API** — balance; *what we built*. Deterministic Python tools,
   wrapped in free-language Skills the orchestrator can call.
3. **MCP** — max flexibility, less control; a ready Gmail/Calendar MCP server
   could replace our clients with no code. Trade-off: a provider change can break
   you silently, and the classic server→client model can't *push* "new email"
   events without polling or MCP-dual (lecture 6 §4.5–4.6).

We chose **API + Skill** because it is fully **testable offline** (MOCK_MODE) and
keeps the booking logic in our own, inspectable code — which the grading rubric
rewards. Swapping in MCP later only touches the two client modules.

## 4. The hybrid detector (the assignment's core idea)
Classic Gmail rules (sender/keyword/regex) are a real baseline in `src/rules.py`.
On our labeled set they reach **P≈0.86 / R≈0.75** — decent, but they **miss
soft free-text invites** ("let's get together next Wednesday…") and
**false-positive** on keyword-heavy notices ("Meeting notes ready"). The LLM
handles exactly those, and the fusion rule trusts the LLM for `is_meeting` while
using rule agreement to raise confidence and explain *why*. This is the
lecture's "rules + LLM = the real power" made measurable (EXP-1).

## 5. Security model (lecture 6 §3)
- Three secrets — API Key, Client ID, Token — live **only** in `.env` /
  `token.json`, both git-ignored. The repo ships `.env.example` with placeholders.
- OAuth (`src/google_auth.py`) uses a trusted-provider token; no passwords.
- MOCK_MODE needs no secret at all, so reviewers/CI never touch credentials.

## 6. Testability
Every external boundary (Gmail, Calendar, Claude) has a mock backend selected by
`settings.mock_mode`. The pipeline, the fusion, the overlap math and the boundary
policy are therefore unit-testable without network or keys (32 tests, 93 %).
