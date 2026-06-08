# דוח מטלה 03 — Meeting Scheduler Agent (Gmail → Calendar)

> קבוצת **noamayar** (יערה ליפשיץ, נעה שטיינברג)
> קורס בינה מלאכותית, אוניברסיטת בר־אילן • ד״ר יורם סגל
> מטלה 03 — MCP & API for agents • תאריך: 2026-06-08

---

## 1. תקציר מנהלים

בנינו **סוכן AI** שסורק תיבת Gmail, מזהה בקשות לפגישה **בטקסט חופשי** (לא רק
Calendar Invite פורמלי), מחלץ את פרטי הפגישה באמצעות LLM, בודק זמינות ב-Google
Calendar, ואז **יוצר אירוע** אם פנוי או **שולח מייל סירוב** אם תפוס. המערכת בנויה
משני **Skills** נפרדים (Gmail ו-Calendar הם שני API נפרדים) שמנוהלים ע״י
**Orchestrator** יחיד.

המערכת רצה במלואה ב-**MOCK_MODE** ללא שום מפתח (כך שניתן להריץ `pytest` ואת ה-CLI
מיד), עם מעבר מתועד ל-API האמיתיים של Google ו-Anthropic.

---

## 2. ארכיטקטורה (לפי הרצאות 5–6)

| רכיב הסוכן (הרצאה) | המימוש שלנו |
|---|---|
| **LLM** (המוח) | Anthropic Claude (`claude-haiku-4-5`) — זיהוי וחילוץ בטקסט חופשי |
| **Memory** | Context Window לכל מייל; ה-Orchestrator מנהל את הזרימה |
| **Tools** (I/O) | `gmail_client.py`, `calendar_client.py`, `rules.py` |
| **Skills** ("תחפושות") | `gmail-scan`, `calendar-manage` |
| **Agent** ("נודניק") | `scheduler-orchestrator` + `src/scheduler.py` |

בחרנו במסלול **API + Skill** (מקסימום שליטה, ניתן לבדיקה אופליין) ותיעדנו את חלופת
ה-**MCP** ב-`docs/ARCHITECTURE.md`.

---

## 3. הניסויים והממצאים

### EXP-1 — עד כמה כללים קלאסיים לבד מספיקים?

זיהוי `is_meeting` מול דאטהסט מתויג של 13 מיילים:

| גלאי | Precision | Recall | F1 | Accuracy |
|---|---|---|---|---|
| **rules** (כללים בלבד) | 0.857 | **0.75** | 0.80 | 0.769 |
| llm (mock = ground truth) | 1.0 | 1.0 | 1.0 | 1.0 |
| hybrid | 1.0 | 1.0 | 1.0 | 1.0 |

![EXP-1](../output/exp_01_detection_accuracy.png)

**תובנה:** הכללים הקלאסיים **מפספסים** הזמנות בטקסט חופשי ("נתראה רביעי הבא…" — ללא
מילת מפתח ותאריך מפורש, מיילים m11/m12) **ומזהים בטעות** הודעה אוטומטית עתירת מילות
מפתח ("Meeting notes ready", m13). זה בדיוק מה שהמרצה אמר: כללים לבד תופסים חלק
מהמקרים, והכוח האמיתי הוא **שילוב כללים + LLM**. ⚠ ב-mock ה-LLM מסומלץ מהתוויות ולכן
מדויק 100% מעצם הבנייה — שורת ה-rules היא המדידה האמיתית; הרצה live (MOCK_MODE=false)
תיתן מספרי LLM אמיתיים.

### EXP-2 — מצב גבול: שעה חסרה

| מייל | policy=tentative | policy=reply | הערה |
|---|---|---|---|
| m03 | created (hold) | needs_info | "interview… sometime in the afternoon" |
| m12 | created (hold) | needs_info | "quick chat Thursday afternoon" |

**תובנה:** שיקול הדעת שהמרצה ביקש מומש כמדיניות מפורשת. ב-`tentative` הסוכן יוצר hold
מסומן `[Tentative]` ב-09:00 **וגם** שולח מייל לשאול מה השעה; ב-`reply` הוא לא קובע
כלום ושואל קודם. מייל **ללא תאריך** לעולם לא נקבע (תאריך = מנדטורי).

### EXP-3 — התפלגות הפעולות + הבחנה בין סוגי מיילים

| פעולה | כמות |
|---|---|
| created | 7 |
| declined | 1 (m07 מתנגש עם "Dentist") |
| ignored | 5 |

![EXP-3](../output/exp_03_action_distribution.png)

הבחנה meeting / non-meeting נכונה ב-**13/13**. m07 מדגים את מסלול ה"תפוס → סירוב
במייל".

---

## 4. סיכום ומסקנות

| ממצא | אישור |
|---|---|
| כללים קלאסיים לא מספיקים לטקסט חופשי | ✅ EXP-1 (recall 0.75, + false-positive) |
| מצב גבול הוא החלטה, לא באג | ✅ EXP-2 (שתי מדיניויות) |
| המערכת מבחינה בין סוגי מיילים | ✅ EXP-3 (13/13) |
| לא לקבוע פגישה כשתפוס | ✅ m07 → declined + מייל |
| מספרי LLM אמיתיים | ⏳ דורש הרצת live |

**מסקנה כללית:** הסוכן עובד מקצה לקצה ומקבל את ההחלטה הנכונה בכל אחד מ-4 המסלולים
(created / declined / needs_info / ignored). הפער היחיד שנותר הוא הרצת live מול
Gmail/Calendar אמיתיים — והתשתית בנויה כך שהמעבר הוא דגל `.env` יחיד.

---

## 5. ההבדל ממטלה 2 — מה שיפרנו

| ממד | מטלה 3 |
|---|---|
| Project Planning | PRD מלא + PLAN (13 milestones) + ARCHITECTURE + TODO |
| Testing & Quality | 32 בדיקות, כיסוי backend 93%, edge cases (ריק/חוצה-חצות/בלי מפתחות) |
| Research & Analysis | 3 ניסויים מתועדים עם CSV+גרפים והיפותזות מדידות |
| UI & UX | דוח HTML סטטי (output/report.html) |
| Configuration & Security | `.env.example`, 3 סודות git-ignored, MOCK_MODE כברירת מחדל |
| Version Management | תיקיית `prompts/` עם 7 שלבים + LESSONS_LEARNED |

**גרסה:** 1.0 • **תאריך:** 2026-06-08
