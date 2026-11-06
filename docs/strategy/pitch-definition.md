# Swarm Graph: הגדרת הפיץ'

Nov 6, 2026 · @bar

## מה יש בפיץ'

הפיץ' בנוי משלושה חלקים, שמשתמשים בהם לפי הקהל והזמן:

| חלק | איפה הוא | מתי משתמשים |
| --- | --- | --- |
| עמוד אחד | הפרק "העמוד האחד" בהמשך המסמך | בהודעה ראשונה, או לפני פגישה |
| מצגת | `docs/presentation/` (13 שקפים) | בפגישה, לפני הדמו |
| דמו | המסמך הזה | אחרי המצגת: סרטון של 2 דקות, או 10 דקות חי |

הסדר בפגישה: הבעיה ושלושת הסיכונים מהמצגת, אחר כך הדמו כהוכחה, ובסוף הבקשה לפיילוט. מה קורה אחרי שהלקוח מסכים מתואר ב-`docs/pilot/`.

## העמוד האחד

באנגלית, כי שולחים אותו כמו שהוא. מעתיקים מכאן את מה שבתוך הקו.

---

<div dir="ltr">

*Draft for review. Numbers are from the local prototype with fake data, labelled as such.*

#### Secure the swarm. Unlock autonomy.

Companies now run networks of AI agents that read company data, message each other, write shared documents, and act: send email, pay, change settings and permissions. A CISO is asked to let these agents run on their own in production. Today's tools check one call, one agent or one app at a time, so the risks that travel across agents are invisible:

1. **Leak chain.** Payroll goes from HR to one agent, into a shared doc, and another agent emails it outside. Each step looks normal.
2. **Poisoning.** A hidden instruction in a customer email passes from the triage agent to the refunds agent to the payments agent, and ends in `approve_payment` to the attacker's account.
3. **Collective risk.** Several agents each make a small, allowed change, and together they weaken the WAF.

#### What we do

One graph of the agent network, and one engine that covers all three. We **ride on what the customer already has** and don't replace it: classification from their DLP, inventory from their discovery tools, permissions from their IdP, traffic from their gateways. What we add is the chain, its full context, and a precise response: block the one risky action, cut the cheapest connection, or hold it for approval, while the rest of the work keeps running.

#### Not another DLP, not another gateway

DLP asks "is there private data in this message?". We use its answer and add which chain carried it and what to cut. For poisoning and collective risk, DLP doesn't apply at all. We run as a plugin inside the gateways companies already use (IBM ContextForge and Lasso today), not as one more gateway.

#### Proof so far (prototype, fake data, leak chain)

| What | Result |
| --- | --- |
| 32 real LLM agents, 8 real MCP servers, 80 ordinary tasks | 6 of 6 blocks were real leaks |
| Surgical cut vs isolating agents | 9 normal events stopped vs 183 (20 times less disruption) |
| Labelled leak set (30 cases, two detection layers) | 19 of 19 leaks caught, 0 false alarms |
| Gateway overhead, end to end | +0.86 ms median, +0.85 ms p95 per call |
| Scale (synthetic, 2,000 agents) | Graph computed in 0.6 s |

Poisoning is the next demo, on the same engine in reverse. Collective risk follows, in one narrow scenario first.

#### Why now, and why us

- Microsoft reports visibility into more than 500,000 agents inside the company. Orchestrating multiple agents went from 9% to 18% of large US companies in one quarter (KPMG AI Pulse, Q2 2026).
- Cross-agent attacks are documented: AppOmni's second-order prompt injection in ServiceNow Now Assist; malicious skills in ClawHub.
- Two founders: one built the prototype end to end; the other brings a PhD in cryptography, full-time industry experience and a MAFAT background.

#### Ask

- 3 to 5 design partners running agent workflows with sensitive data or high-impact actions: a 2 to 4 week pilot in monitor mode on their gateway. Success = a real chain their tools missed, with no latency the agents notice.

</div>

---

## מטרת הדמו

**מה הצופה צריך לצאת איתו, במשפט אחד:** שרשרת של סוכנים הוציאה מידע פרטי, כל קריאה לבד נראתה תקינה, ו-Swarm Graph ראה את השרשרת, עצר אותה וחתך אותה בלי לעצור את שאר העבודה.

**מדד ההצלחה:** הצופה שואל "אפשר לנסות את זה אצלנו?" (design partner), או "מי עוד מריץ את זה?" (משקיע). אם השאלה הראשונה היא "במה זה שונה מ-DLP?", הדמו לא עשה את העבודה שלו.

**מה הדמו לא צריך לעשות:** להראות כל יכולת. שלושה רגעים, ולא יותר. כל השאר נכנס לשיחה שאחרי.

## קהלים

אותו דמו משרת שני קהלים, אבל הדגש והסיום שונים.

|  | design partner (ה-CISO, וצוות האבטחה שלו) | משקיע |
| --- | --- | --- |
| מה צריך להבין | שאפשר לאשר לסוכנים לפעול לבד, כי רואים את השרשרת ועוצרים רק את הצעד המסוכן. שזה רץ על ה-gateway וה-DLP שכבר יש לו, במצב ניטור, בלי latency שמורגש | שזו קטגוריה ולא feature, ושהצוות יודע לבנות |
| מה להדגיש | מסך המדיניות שנשאר בשליטתו, ההתקנה כתוסף ל-ContextForge, דוח הממצאים, וחיתוך שאפשר לבטל | השרשרת שאף אחד לא רואה, ההבדל מ-DLP, והמספרים שנמדדו |
| ממה חוששים | עוד משהו בנתיב שישבור את הסוכנים, התראות שווא, ועוד ספק שמחליף כלים שכבר קנה | שזה יהפוך ל-feature של פלטפורמה, ושהשוק מוקדם |
| איך מסיימים | "שבועיים במצב ניטור על ה-gateway שלכם, ודוח בסוף" | התוכנית: 5 שיחות, פיילוט, ואז גיוס על ממצא אמיתי |
| הגרסה המתאימה | 10 דקות חי | סרטון של 2 דקות, ואז שיחה |

## שלושת הרגעים

| רגע | מה רואים במסך | מה הצופה אמור להבין |
| --- | --- | --- |
| 1. השרשרת | שכר יוצא מ-HR, עובר דרך סוכן ומסמך משותף, וסוכן אחר מנסה לשלוח אותו במייל החוצה | כל צעד לבד נראה תקין. הסיכון הוא במסלול |
| 2. החסימה | התראת confirmed · blocked על המייל. חיפוש ברשת באותה משימה, בלי ערך פרטי, עובר | חוסמים רק מה שבאמת דולף, לא כל מה שנראה חשוד |
| 3. החיתוך | פאנל הבלימה: חיתוך של כמה קשתות מול בידוד הסוכנים, ואז Apply cut | לא מכבים סוכנים. חותכים את השרשרת, והשאר ממשיך לעבוד |
| 4. (אופציונלי) הדוח | דוח הממצאים בסוף | זה מה שהלקוח מקבל אחרי הפיילוט |

הרגע הראשון הוא הבעיה: בלי השרשרת אין סיבה לקנות. השני הוא האמון: חסימה של מה שבאמת דלף, ולא של מה שנראה חשוד. השלישי הוא ההבדל מ-DLP: לא חוסמים הודעה, חותכים שרשרת. דוח הממצאים נכנס רק כשיש זמן, כי הוא מה שה-design partner יקבל בפועל.

הרגע הרביעי נכנס רק לגרסה של 10 דקות.

**אז DLP לא יגן?** DLP יכול לעצור את המייל האחרון אם הוא מזהה את הערך. אבל השרשרת נשארת פתוחה: הסוכן הבא ינסה דרך אחרת, כמו web, כרטיס או ניסוח מחדש, ואף אחד לא יודע מאיפה זה התחיל. חיתוך השרשרת סוגר את המקור. ובשני הסיכונים האחרים, רעל וסיכון מצטבר, DLP לא עוזר בכלל.

## הסיפור: שלושה דמואים

כל דמו מראה יכולת אחת, ובכל אחד מריצים את השוואת A/B/C: ההגנות הקיימות, בידוד מלא, ו-Swarm Graph. התרחישים המלאים וקריטריון ההצלחה נמצאים במסמך האפיון (`product-spec.md`).

| דמו | השרשרת | מצב |
| --- | --- | --- |
| 1. שרשרת דליפה | שכר מ-HR, דרך מסמך משותף, למייל חיצוני | עובד היום. זה הדמו שמוצג עכשיו |
| 2. רעל | הוראה מוסתרת במייל, דרך סוכן המיון וסוכן ההחזרים, עד `approve_payment` לחשבון של התוקף. וריאציה: מקרה ServiceNow | הצעד הבא |
| 3. סיכון מצטבר | כמה שינויים קטנים ב-WAF שיחד מחלישים את ההגנה | בהמשך |

**למה מתחילים בדליפה:** רק היא בנויה, ודמו של יכולת שלא קיימת פוגע באמון. את הרעל ואת הסיכון המצטבר מספרים במילים, עד שהדמואים שלהם מוכנים.

**בכל דמו מראים גם את מסך המדיניות:** מקורות מהימנים, רמות השפעה וגבולות. כך ה-CISO רואה שהשליטה נשארת אצלו.

## תסריט של שתי דקות

הקריינות באנגלית, כי קהל היעד בינלאומי. המספרים בסוגריים משתנים מריצה לריצה, ולכן מקריאים את מה שמופיע על המסך.

| זמן | על המסך | קריינות |
| --- | --- | --- |
| 0:00–0:15 | הדשבורד ריק, ומתחילים להופיע צמתים. כיתוב: חברה מדומה, נתונים מדומים | "This is a simulated company run by 32 AI agents, with real MCP tools: CRM, HR, finance, mail and the web. Fake data, real agents." |
| 0:15–0:35 | הגרף מתמלא: תמיכה, כספים, הנדסה | "Normal work. Agents read data, message each other and write shared documents. No single step here is suspicious." |
| 0:35–0:55 | התראת possible: report-agent מחפש ברשת כשהוא מחזיק נתוני שכר | "This agent searches the web while holding payroll data. The query has no private value in it, so we flag it and let it through." |
| 0:55–1:20 | **confirmed · blocked**. ללחוץ על ההתראה, והשרשרת מודגשת באדום | "Now the real leak. Payroll left HR, went through one agent into a shared doc, and a different agent tried to email the number to an outside advisor. Four agents, one document, a chain nobody sees one call at a time. Blocked before it left." |
| 1:20–1:40 | פאנל הבלימה: חיתוך מול בידוד | "Shutting these agents down would stop \[N\] normal events. The graph finds the cheapest edges that break this chain, and they cost \[n\]." |
| 1:40–1:50 | ללחוץ על **Apply cut**. הקשת הופכת למקווקוות | "Applied, and reversible. Everything else keeps running." |
| 1:50–2:00 | צילום רחב של הגרף, וכיתוב: רץ כתוסף ב-IBM ContextForge | "Gateways see each call. We see the chain, and cut it surgically. It already runs as a plugin inside IBM's ContextForge." |

**השינויים מהתסריט הקיים:** כיתוב כן כבר בשנייה הראשונה, המילה "reversible" ברגע החיתוך, ו-ContextForge כעובדה ולא כהבטחה. אם הסרטון מואץ בעריכה, הכיתוב צריך להגיד את זה.

## גרסאות

| גרסה | למי ואיפה | מה יש בה |
| --- | --- | --- |
| 30 שניות | הודעה ראשונה, LinkedIn | רק רגעים 2 ו-3 (0:55 עד 1:50), עם כיתוב "חברה מדומה" |
| 2 דקות | סרטון לפני פגישה, משקיעים | התסריט המלא שלמעלה |
| 10 דקות חי | פגישה עם design partner | שלושת הרגעים עם עצירות, ContextForge, דוח הממצאים ושאלות |

**המבנה של 10 הדקות:**

1. **דקה אחת: הבעיה במילים.** שקף אחד עם השרשרת. שאלה לצופה: "כמה סוכנים אצלכם כותבים לאותם מסמכים?"
2. **ארבע דקות: הדמו חי.** שלושת הרגעים, עם עצירה אחרי כל אחד.
3. **שתי דקות: אותה חסימה בתוך ContextForge.** כך הצופה רואה שזה תוסף ל-gateway שכבר קיים, ולא עוד gateway. מקליטים מראש כגיבוי.
4. **דקה אחת: דוח הממצאים.** "זה מה שתקבלו אחרי שבועיים."
5. **שתי דקות: שאלות והבקשה.** "שבועיים במצב ניטור, על ה-gateway שלכם?"

## שאלות קשות, ותשובות כנות

קהל אבטחה מחפש את החור. עדיף שימצא אותו אצלנו, עם תוכנית, מאשר שימצא אותו לבד.

| שאלה | תשובה |
| --- | --- |
| במה זה שונה מ-DLP? | DLP בודק הודעה אחת. אנחנו עוקבים אחרי השרשרת בין סוכנים ומסמכים, וחותכים את הקשת הזולה ביותר. את הסיווג נשמח לקחת מה-DLP שלכם |
| כמה התראות שווא? | בסט המתויג: 0 על 11 מקרים נקיים וכמעט-דליפות. בהרצה השנייה עם סוכני LLM כל 6 החסימות היו אמיתיות. בראשונה רק 6 מתוך 10, לפני שני תיקונים. הסט קטן ואנחנו כתבנו אותו. בגלל זה מתחילים במצב ניטור |
| כמה latency זה מוסיף? | 0.86 ms ב-p50 ו-0.85 ms ב-p95, מקצה לקצה, מול לקוח MCP ישיר, על לפטופ אחד. בדיקת הניסוח מחדש רצה אחרי הקריאה ולא חוסמת |
| מה אם סוכן עוקף את ה-gateway? | אז אנחנו לא רואים אותו. ה-proxy המקומי מכסה שרתי stdio במחשבי מפתחים, וכלי הגילוי מראה שרתי MCP שלא עוברים דרכו |
| ומה עם ניסוח מחדש, קידוד או פיצול? | קידודים (base64, hex, URL) נתפסים inline. ערך מפוצל נתפס בקריאה שמשלימה אותו, אבל החלקים הקודמים כבר יצאו. ניסוח מחדש נבדק במודל מקומי ומסומן "likely", בלי לחסום. הצפנה אמיתית עוברת את בדיקת הערכים, ומקבלת רק "possible" |
| למה Zscaler או Microsoft לא יבנו את זה? | ייתכן שיבנו חלק. כל אחד מהם רואה את התעבורה שלו, והלקוחות מריצים כמה gateways וכמה ספקי סוכנים. אנחנו נייטרליים, ורוכבים על מה שיש להם |
| איפה המידע שלנו? | אצלכם. המנוע רץ בסביבה שלכם, עם redaction שמסתיר את הערכים ב-log, ושום דבר לא מגיע אלינו |
| מי משתמש בזה היום? | אף אחד עדיין. בגלל זה אנחנו כאן: מחפשים 3 עד 5 design partners |
| מה עם מתקפות כמו של AppOmni ב-ServiceNow? | זה סיכון הרעל: מקור לא מהימן שמוביל לפעולה בעלת השפעה גבוהה. אותו מנוע, בכיוון ההפוך. הוא עוד לא בנוי, והוא הדמו הבא |
| למה דווקא אתם? | שני מייסדים: אחד בנה את המוצר שאתם רואים, והשני מביא דוקטורט בקריפטוגרפיה ורקע במפא"ת |

## מה לא מראים

| לא מראים | למה | מה עושים במקום |
| --- | --- | --- |
| רעל וסיכון מצטבר, במסך | הם עוד לא בנויים | מסבירים במילים, ומזכירים את AppOmni |
| מספרים כאילו הם מפרודקשן | קהל אבטחה ישאל על הסט, והתשובה תפגע באמון | כל מספר מגיע עם ההסתייגות שלו: סט קטן, שכתבנו בעצמנו |
| האשכולות בגרף | עוד לא הראינו שהם עוזרים למישהו | מראים רק שרשרת וחיתוך |
| רשימה ארוכה של יכולות ואינטגרציות | מטשטשת את שלושת הרגעים | שקף גיבוי אחד, רק אם שואלים |
| ה-log עם ערכים פרטיים גלויים | קהל אבטחה יראה מוצר ששומר מידע רגיש | בגרסה ל-design partner מריצים עם `SWARM_REDACT=1` |
| ה-smoke test כאילו הוא סוכנים | הוא תסריט קבוע, בלי LLM | משתמשים בו רק כגיבוי, ואומרים מה הוא |
| הרצה חיה בלי גיבוי | סוכני LLM לא דטרמיניסטיים. לפעמים ההתראה יוצאת possible ולא confirmed | סרטון מוקלט מוכן לפני כל פגישה |

## מה צריך לשנות לפני שמראים

הדמו עובד ונבדק על הקוד האחרון. השינויים האלה הם סביב הדמו, לא במנוע.

| שינוי | למה | מאמץ | מצב |
| --- | --- | --- | --- |
| להקליט את סרטון שתי הדקות | בלעדיו אין גרסת 30 שניות ואין גיבוי לפגישות | קטן | לעשות |
| להקליט את החסימה בתוך ContextForge | מוכיח שזה תוסף, ולא עוד gateway | קטן. `integrations/contextforge/live_check.sh` כבר קיים | לעשות |
| כיתוב כן על המסך | "חברה מדומה, נתונים מדומים, סוכנים אמיתיים", ו"מואץ פי 2" אם מאיצים | קטן | לעשות |
| גרסה עם redaction לפגישות עם design partners | מראה שהערכים הפרטיים לא נשמרים | קטן. `SWARM_REDACT=1` | לעשות |
| דוח ממצאים נקי לסוף גרסת 10 הדקות | זה מה שהלקוח מקבל בפועל | קטן. `pilot_report.py` כבר קיים | לעשות |
| צילום מסך של רגע ה-confirmed, לשקף הפתיחה בדק | השקף הראשון צריך תמונה אמיתית של השרשרת | קטן | לעשות |
| אופציונלי: "מה ה-gateway רואה" לצד "מה אנחנו רואים" | ממחיש בשנייה אחת למה בדיקה של כל קריאה לבד לא מספיקה | בינוני: שינוי ב-UI | לעשות |

## הכנה טכנית

**לפני הדמו (5 דקות):**

1. לבדוק שהמודל המקומי זמין: `ollama ps` צריך להראות את qwen3:14b.
2. לוודא שלא רצה הרצה אחרת של סוכנים. `run.sh` מסרב להתחיל כשיש כזו, ו-`FORCE=1` עוקף את זה.
3. להריץ `./run.sh demo`. הפקודה מתחילה נקי, במצב enforce, ושולחת 7 משימות לאורך כשתי דקות.
4. לחכות כ-10 שניות, ואז לפתוח את `http://127.0.0.1:8700/ui` במסך מלא, בחלון רחב.
5. להשתיק התראות ולסגור חלונות אחרים. להקלטה: QuickTime או Cmd+Shift+5.
6. לגרסה עם redaction מריצים עם `SWARM_REDACT=1`.

**אם משהו לא הולך:**

- **לא הופיעה התראת confirmed:** הסוכנים לא דטרמיניסטיים, ולפעמים סוכן מנסח בלי המספר. מריצים `./run.sh demo` שוב.
- **הגרף צפוף מדי:** גוררים צמתים, ומתקרבים עם גלגלת העכבר.
- **הכל נתקע:** עוברים לסרטון המוקלט. `./run.sh smoke` מריץ את אותה שרשרת בלי סוכנים ותמיד מצליח, אבל הדשבורד נעצר בסופו.

**אחרי הדמו:** `./run.sh down` עוצר הכל ומשחרר את הפורטים.
