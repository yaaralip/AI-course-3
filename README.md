# 📅 Meeting Scheduler Agent — Gmail → Calendar

> **קבוצה:** noamayar (יערה ליפשיץ, נעה שטיינברג)
> **קורס:** בינה מלאכותית • אוניברסיטת בר־אילן • ד״ר יורם סגל
> **מטלה:** 03 — MCP & API for agents (חיבור Gmail + Calendar)
> **ציון עצמי מבוקש:** 88

---

## תקציר (TL;DR)

סוכן AI שסורק תיבת Gmail, מזהה בקשות לפגישה **בטקסט חופשי**, מחלץ את הפרטים
באמצעות LLM, בודק זמינות ב-Google Calendar, ואז **יוצר אירוע** (פנוי) או **שולח
מייל סירוב** (תפוס). שני **Skills** נפרדים (Gmail ≠ Calendar API) מנוהלים ע״י
**Orchestrator** יחיד. רץ מקצה־לקצה ב-**MOCK_MODE ללא שום מפתח** — כך ש-`pytest`
וה-CLI עובדים מיד — עם מעבר מתועד ל-API האמיתיים.

```
✅ created     7      ⛔ declined   1      ✉️  needs_info  (לפי מדיניות)      ·  ignored  5
32 בדיקות עוברות · כיסוי backend 93% · 3 ניסויים מתועדים · דוח HTML סטטי
```

---

## איך מריצים (Quick Start)

```bash
# 1. שכפול
git clone https://github.com/yaaralip/AI-course-3.git
cd AI-course-3

# 2. (מומלץ) סביבה וירטואלית + תלויות
python -m venv .venv && .venv\Scripts\activate     # Windows
pip install -r requirements.txt

# 3. הרצת הסוכן על הדאטהסט המובנה (mock — בלי מפתחות)
python -m src.scheduler --mock                      # סיכום קריא
python -m src.scheduler --mock --json               # JSON מלא

# 4. דוח HTML סטטי (נפתח בכל דפדפן)
python -m src.static_report --mock                  # -> output/report.html

# 5. בדיקות
pytest --cov=src

# 6. ניסויים (CSV + PNG ל-output/)
python experiments/run_all.py
```

להרצה **אמיתית** מול Gmail/Calendar: ראו [`docs/LIVE_SETUP.md`](docs/LIVE_SETUP.md)
ו-[`docs/GOOGLE_SETUP.md`](docs/GOOGLE_SETUP.md) (יצירת API Key / Client ID / Token).

### דוח ההרצה (HTML סטטי)

![Run report](screenshots/report_full.png)

הדוח הוא **HTML סטטי בודד** — בלי JavaScript, בלי שרת. נפתח בכל דפדפן, ניתן לשליחה
במייל או לאירוח ב-GitHub Pages. הצילומים מופקים אוטומטית ע״י
`tools/take_screenshots.py` (Playwright + Chromium, headless).

---

## מה הסוכן עושה (לכל מייל)

```
scan(Gmail)  →  detect (rules ⊕ LLM)  →  extract (date/time/who/where)  →  decision:
                                                       ├─ לא פגישה            → ignored
                                                       ├─ אין תאריך           → needs_info (מבקש תאריך)
                                                       ├─ אין שעה             → MISSING_TIME_POLICY
                                                       │                         tentative: hold + שואל שעה
                                                       │                         reply: לא קובע, שואל
                                                       └─ סלוט מלא → check_availability:
                                                                       פנוי → created (Calendar)
                                                                       תפוס → declined (מייל סירוב)
```

---

## מבנה הפרויקט

```
.
├── README.md                    ← הקובץ הזה (הדוח הראשי)
├── requirements.txt · .env.example · .gitignore · pytest.ini
├── docs/
│   ├── PRD.md                   ← דרישות, מטרות, מדיניות מצב-גבול, קריטריוני קבלה
│   ├── PLAN.md · TODO.md        ← 13 milestones + סטטוס
│   ├── ARCHITECTURE.md          ← מודל הסוכן, API/Skill/MCP, אבטחה, הגלאי ההיברידי
│   ├── GOOGLE_SETUP.md          ← OAuth: Client ID + Token (לפי מדריך הרצאה 6)
│   └── LIVE_SETUP.md            ← הרצה אמיתית
├── .claude/
│   ├── agents/scheduler-orchestrator.md   ← Level-4 orchestrator
│   └── skills/
│       ├── gmail-scan/SKILL.md            ← API ראשון
│       └── calendar-manage/SKILL.md       ← API שני (נפרד)
├── src/
│   ├── config.py                ← settings + .env + MOCK_MODE
│   ├── rules.py                 ← baseline כללי Gmail קלאסיים
│   ├── llm.py                   ← Claude detect+extract (+ סימולציית mock)
│   ├── gmail_client.py          ← Gmail API (scan + send) — mock & live
│   ├── calendar_client.py       ← Calendar API (availability + create) — mock & live
│   ├── google_auth.py           ← OAuth (live בלבד)
│   ├── extractor.py             ← היתוך rules ⊕ LLM
│   ├── scheduler.py             ← לולאת הסוכן + מדיניות + CLI
│   └── static_report.py         ← מחולל דוח HTML סטטי (no JS, no server)
├── experiments/
│   ├── datasets/emails.json     ← 13 מיילים מתויגים (5 התנהגויות)
│   ├── datasets/calendar.json   ← סלוטים תפוסים (אחד מתנגש בכוונה)
│   ├── exp_01_detection_accuracy.py   ← rules מול LLM מול hybrid
│   ├── exp_02_boundary_cases.py       ← מצב גבול × 2 מדיניויות
│   ├── exp_03_action_distribution.py  ← התפלגות פעולות + הבחנת סוגים
│   └── run_all.py
├── output/                      ← report.html + exp_*.{csv,png}
├── report/report.md             ← דוח מורחב של הניסויים (עברית)
├── prompts/                     ← יומן פרומפטים (7 שלבים) + LESSONS_LEARNED
└── submission/                  ← תבנית ההגשה + הוראות
```

---

## מה חדש לעומת מטלה 2 (המשך תיקון הפידבק)

מטלה 2 כבר תיקנה את 6 החולשות של מטלה 1; מטלה 3 שומרת על אותו רף בנושא חדש:

| ממד | המענה במטלה 3 |
|---|---|
| **Project Planning** | `docs/PRD.md` (10 פרקים) + PLAN (13 milestones) + ARCHITECTURE + TODO |
| **Configuration & Security** | `.env.example`, 3 סודות (API Key/Client ID/Token) **git-ignored**, MOCK_MODE כברירת מחדל |
| **Testing & Quality** | 32 בדיקות, כיסוי backend **93%**, edge cases (ריק, בלי end-time, חוצה-חצות, live בלי מפתחות → שגיאה) |
| **Research & Analysis** | 3 ניסויים מתועדים עם CSV+גרפים; מדידת ה-baseline במקום להניח אותו |
| **UI & UX** | דוח HTML סטטי בודד ([`output/report.html`](output/report.html)) |
| **Version Management** | `prompts/` עם 7 שלבים + `LESSONS_LEARNED.md` |

---

## הדגשים שהמרצה ביקש (הרצאה 6 §6)

- **זיהוי בטקסט חופשי, לא כללים קשיחים** — מימשנו את שניהם ו**מדדנו** את הפער
  (EXP-1: כללים לבד = recall 0.75 + false-positive; ה-LLM סוגר את הפער).
- **לפחות שני סוגי מיילים** — הבחנה meeting/non-meeting נכונה ב-13/13 (EXP-3).
- **מצב גבול (שעה חסרה)** — מדיניות מפורשת `tentative | reply` (EXP-2); תאריך הוא
  מנדטורי.
- **שני API נפרדים** → שני Skills נפרדים (`gmail-scan`, `calendar-manage`).

---

## קישורים

- **GitHub:** https://github.com/yaaralip/AI-course-3  *(להפוך לציבורי לפני ההגשה)*
- **שיתוף עם המרצה:** rmisegal@gmail.com (לא חובה אם הריפו ציבורי)
- **קוד קבוצה:** `noamayar`

**גרסת מסמך:** 1.0 • **עדכון אחרון:** 2026-06-08
