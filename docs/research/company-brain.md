# Company brain: השכבה שדרכה סוכנים "מדברים" היום

Nov 11, 2026 · מחקר ראשוני מתוך מקורות פומביים. רוב המקורות הם תיעוד של ספקים ובלוגים. מאמרי המחקר הם בחלקם preprints שלא עברו ביקורת עמיתים.

## השורה התחתונה

1. **רוב הקשר בין סוכנים היום הוא עקיף.** סוכן אחד כותב סיכום, החלטה או תווית לזיכרון ארגוני משותף, וסוכן אחר קורא את זה אחר כך. הודעות ישירות בין סוכנים (A2A) עדיין נדירות.
2. **השכבה הזו נקראת "company brain"**, או "context layer", "enterprise brain", "teamwork graph". היא מאחדת ידע מכל המערכות, ואנשים וסוכנים קוראים ממנה וכותבים אליה.
3. **זו נקודת התורפה הכי גדולה.** פריט אחד שגוי או מורעל מגיע לכל סוכן שקורא אותו. המחקר של 2026 מראה שמספיקה הרשאה להעלות מסמך כדי להרעיל זיכרון משותף, ושהרעלה כזו גורמת לסוכן להיראות "לא מיושר" בלוגים, כך שבדיקה של המודל מפספסת אותה.
4. **זו גם נקודת המדידה הכי טובה לנו.** במקום לרדוף אחרי כל קריאה בין סוכנים, עוקבים אחרי מה נכתב ל-brain, מאיזה מקור, ומי קרא את זה אחר כך. חלק מהלוגים האלה כבר קיימים, ב-Microsoft Purview וב-Atlassian.

## מי הם השחקנים

| שחקן | מה הוא | מה ידוע על לוגים של קריאה וכתיבה |
| --- | --- | --- |
| **Microsoft 365 Copilot ו-Agent 365** | Copilot וסוכנים שקוראים מ-SharePoint, מייל, Teams ו-Graph | **הכי בשל.** Microsoft Purview רושם כל אינטראקציה של Copilot ושל סוכן. השדה `AccessedResources` מפרט אילו קבצים, הודעות ואתרים נקראו, עם תווית הרגישות ועם סוג הפעולה: קריאה, יצירה או שינוי. יש פעילויות נפרדות לסוכני Agent 365. ברירת המחדל לשמירה היא 180 יום. התוכן עצמו לא נמצא בשורת הלוג |
| **Atlassian Rovo ו-Teamwork Graph** | גרף שמחבר Jira, Confluence וכלים חיצוניים. נפתח לחיצוניים במאי 2026 | Atlassian אומרים שכל פעולה של AI נרשמת בלוג, ושאפשר לייצא ל-Splunk. ל-Rovo יש זיכרון מפורש ומרומז, והסשנים של הסוכנים נכנסים לגרף. לא מצאתי פירוט על לוג של כתיבה לזיכרון |
| **Glean** | חיפוש ארגוני ו-"Work AI" שחיבר ידע מכל האפליקציות | יש לוג פעולות אדמין, ולוג אירועים של משתמשים (חיפושים, צ'אטים, workflows). **לא מצאתי** תיעוד שמראה אילו מסמכים סוכן קרא או כתב |
| **WRITER Enterprise Brain** | שכבת הקשר משותפת לסוכנים, עם Agent Memory ברמת הצוות. הוכרז בספטמבר 2026, early access | לא מצאתי פירוט |
| **שכבות זיכרון לסוכנים** (Mem0, Zep, Letta ועוד) | זיכרון לטווח ארוך שמפתחים מחברים לסוכנים שלהם | לא מצאתי תכונות של provenance (מקור הפריט). המחקר תוקף בדיוק אותן |

## מה המחקר של 2026 אומר על הרעלת זיכרון

| מחקר | מה הוא מראה |
| --- | --- |
| **Misattribution Gap** (arXiv, מאי 2026) | פריט מורעל בזיכרון משותף גורם ללוגים של הסוכן להיראות זהים לסוכן שהמודל שלו באמת "לא מיושר". בדיקה ברמת המודל מפספסת את זה. ההתקפה דורשת רק הרשאה להעלות מסמך |
| **התפשטות בזיכרון משותף** (preprint, פברואר 2026) | מודל של הרעלה שמתפשטת בין סוכנים דרך מאגר משותף. זיהוי ותיקון הורידו התנהגות שגויה מ-15.6% ל-2.3%, והתפשטות בין סוכנים ב-78% |
| **MINJA והמשכים** (EMNLP 2026 Findings) | הזרקה לזיכרון דרך שאילתות בלבד, נבדקה מול Mem0, A-MEM ו-MemoryOS |
| **MemPoison** | תוקף את התהליך שבו מערכות כמו Mem0 מחלצות ומשכתבות זיכרון. ה-backdoor שורד את השכתוב |
| **מקרים אמיתיים** | Radware פרסמו את ZombieAgent נגד ה-connectors של Deep Research של OpenAI (ינואר 2026). GhostWriter (preprint, יולי 2026) מדווח על כ-98% הצלחה בהזרקה לחמישה סוכנים עם זיכרון |

**הגנות שקיימות:** OWASP הוציאו ב-1 ביוני 2026 את **Agent Memory Guard**, שכבה בקוד פתוח עם בדיקות שלמות, מדיניות, ניטור, snapshots ו-rollback. הוא עובד ברמת הזיכרון של סוכן. לא מצאתי מוצר שעוקב אחרי פריט מורעל **בין סוכנים** ובין מערכות.

## מה זה אומר ל-Swarm Graph

**1. הגרף מתחיל מהזיכרון, לא מ-A2A.** כל פריט ב-brain הוא צומת בגרף: מי כתב אותו (אדם או סוכן), מאיזה מקור, ומי קרא אותו אחר כך. זו שרשרת שקיימת היום אצל כל ארגון עם Copilot, Rovo או Glean.

**2. ארבע בדיקות על הזיכרון המשותף:**

| בדיקה | מה היא שואלת | דוגמה |
| --- | --- | --- |
| **מקור (provenance)** | הפריט נגזר מקלט מהימן או לא מהימן? | סיכום שסוכן כתב מתוך מייל חיצוני |
| **שלמות הקשר (Context Integrity)** | התווית או הסיכום תואמים לראיות? | `verified` בלי פעולת אימות במעקב |
| **היסטוריה** | מישהו דרס פריט במקום להוסיף עליו? | הערה בתיק שנכתבה מחדש |
| **התפשטות** | אילו החלטות קראו את הפריט הזה? | רשימה של החלטות לבדיקה מחדש כשפריט מתגלה כמורעל |

**3. "רוכבים, לא נוגסים" מתאים כאן במיוחד.** לא צריך לבנות brain. צריך לקרוא את הלוגים שהוא כבר מייצר:

| מקור | מה מקבלים | מצב |
| --- | --- | --- |
| **Microsoft Purview** | אילו קבצים כל סוכן קרא, יצר או שינה, עם תווית רגישות | קיים ומתועד. זה המקור הראשון לבדוק |
| **Atlassian audit log** | כל פעולה של AI, עם ייצוא ל-Splunk | קיים לפי Atlassian. צריך לבדוק את רמת הפירוט |
| **Glean** | לא ברור אם יש פירוט ברמת מסמך לסוכנים | צריך לברר מול לקוח או מול Glean |
| **שכבות זיכרון של מפתחים** | בדרך כלל אין לוג של מקור | כאן צריך הוק משלנו, או תוסף |

**4. המסר ל-CISO:** "המוח המשותף של הארגון כבר משמש עובדים וסוכנים. אף אחד לא שומר על מה שנכנס אליו, ופריט אחד מורעל מגיע לכולם. אנחנו מראים מאיפה כל פריט הגיע, מי פעל לפיו, ומה צריך לבדוק מחדש".

## סיכונים

- **הספקים של ה-brain יכולים לבנות את זה בעצמם.** Microsoft כבר רושמת קריאות. Atlassian מדברים על "governance של הקשר". מנתח של Atlassian כתב שהרשאה למה שסוכנים כותבים היא "החובה הבאה". היתרון שלנו: חוצה ספקים, ומחבר את ה-brain לפעולות שקרו בעקבותיו.
- **לוג של קריאה הוא לא הוכחה של השפעה.** שסוכן קרא פריט לא אומר שפעל לפיו. זה הסולם E0 עד E4 של השותף.
- **OWASP Agent Memory Guard** פותר חלק מהבעיה ברמת הסוכן הבודד, וזה בחינם.
- **הקטגוריה לא בשלה.** אחד המקורות כותב שכמעט אף ספק לא מימש company brain לעומק. ייתכן שהשכבה תשתנה הרבה בשנה הקרובה.

## מה לבדוק עכשיו

1. **Purview בפועל:** לבקש מלקוח עם Copilot לראות שורות אמיתיות של `AccessedResources`. האם אפשר לבנות מהן שרשרת של כתיבה ואחריה קריאה?
2. **בשיחות:** "יש לכם Copilot, Rovo או Glean? מי יכול לכתוב לשם? מה קורה אם מסמך שגוי נכנס?"
3. **ניסוי במעבדה:** מסמך מורעל ב-brain משותף, כמה סוכנים קוראים אותו, ומודדים אם אנחנו מוצאים את כל ההחלטות שהושפעו ממנו.

## מקורות

- [Microsoft Learn: Audit Copilot interactions with Purview](https://learn.microsoft.com/en-us/purview/audit-copilot)
- [Microsoft Learn: Purview and Agent 365](https://learn.microsoft.com/en-us/purview/ai-agent-365)
- [Auditing Microsoft 365 Copilot: what's logged](https://www.aguidetocloud.com/blog/auditing-microsoft-365-copilot/) (בלוג)
- [Glean docs: admin audit logs](https://docs.glean.com/administration/management/audit-logs/admin-audit-logs)
- [Glean release notes, May 2026](https://docs.glean.com/release-notes/releases/2026-05-06-may-release)
- [Atlassian: humans and agents under the same rules (Team '26 Europe)](https://www.atlassian.com/blog/company-news/team26-europe-ai-platform)
- [SiliconANGLE: Atlassian opens Teamwork Graph](https://siliconangle.com/2026/05/06/atlassian-opens-teamwork-graph-pushes-rovo-agentic-execution-team-26)
- [NAND Research on Team '26 Europe](https://nand-research.com/atlassian-team-26-europe-announcements-context-governance-at-the-center-of-agentic-work/)
- [WRITER Enterprise Brain (AI Magazine)](https://aimagazine.com/news/writer-enterprise-brain-unifying-context-across-ai-agents)
- [Merge: what is a company brain](https://www.merge.dev/blog/what-is-a-company-brain-how-it-gives-enterprise-ai-company-context)
- [Spinach: what a company brain still can't do](https://www.spinach.ai/blog/company-brain-still-cant-do)
- [arXiv 2605.22842: the misattribution gap](https://arxiv.org/html/2605.22842v1)
- [Preprints.org: shared-memory poisoning propagation](https://www.preprints.org/manuscript/202602.1188/v1/download)
- [EMNLP 2026 Findings: memory injection](https://aclanthology.org/2026.findings-emnlp.1312.pdf)
- [GhostWriter (Let's Data Science)](https://letsdatascience.com/news/ghostwriter-poisons-long-term-ai-agent-memory-99ac8292)
- [Kiteworks: memory poisoning and the OWASP defense](https://kiteworks.substack.com/p/ai-agent-memory-poisoning-owasp-defense)
