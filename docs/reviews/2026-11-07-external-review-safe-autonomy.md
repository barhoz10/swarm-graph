# ביקורת חיצונית: האסטרטגיה מול `safe-autonomy-strategy.md`

**מקור:** מודל אחר, שקיבל את פרומפט הביקורת המלא על מסמכי האסטרטגיה · 7 בנובמבר 2026
**סטטוס:** נשמר כמו שהתקבל, ועדיין לא יושם. אלה ממצאים לדיון בין שני המייסדים, לא החלטות.

---

עכשיו, כשרואים את `safe-autonomy-strategy.md` המקורי, כל הפאזל מסתדר. המסמך הזה חושף בדיוק למה הרגשתם אי-נוחות ולמה ביקשתם ביקורת חיצונית קשוחה.

הנה האמת בלי פילטרים, כמייסד סייבר, CISO ומשקיע Seed:

### 1. האבחנה המרכזית: `safe-autonomy-strategy.md` הוא לא "יכולת 3" — הוא תזה מתחרה (Pivot) שהודבקה בכוח על הפרוטוטייפ הקיים

במסמכים המאוחדים בעברית (`strategy-definition.md` ו-`product-spec.md`), ניסיתם לעשות "שלום בית" בין שני המייסדים על ידי הפיכת המוצר ל-3 יכולות:

1. שרשרת דליפה (הפרוטוטייפ של מייסד א')
2. רעל (הרחבה של מייסד א' + השראה מ-Influence Provenance של מייסד ב')
3. סיכון מצטבר (המסמך `safe-autonomy-strategy.md` של מייסד ב')

אבל כשקוראים את `safe-autonomy-strategy.md` במקור, רואים שמייסד ב' **לא הציע "יכולת שלישית" לצד דליפה ורעל**. הוא הציע **להחליף את בעיית הליבה של החברה**:

* בעוד הפרוטוטייפ פותר **Data Exfiltration דרך סוכנים**, המסמך `safe-autonomy-strategy.md` קובע בשורה הראשונה:
  > *"The opportunity is broader than detecting data leaks: enterprises need to run high-impact AI-agent workflows without losing control of collective risk."*
* יותר מזה: גם בתוך תרחיש המבחן הבודד של `safe-autonomy-strategy.md` ("Tomorrow-Morning Scenario: Autonomous Incident Response"), **"רעל" ו"סיכון מצטבר" הם לא שתי יכולות נפרדות — הם שני שלבים של אותו אירוע אחד!** (כרטיס תמיכה לא מהימן ← מרעיל Runbook משותף ← מוביל 4 סוכנים לבצע שינויים שמחלישים את ה-WAF).
* בגלל שניסיתם לשמר גם את הפרוטוטייפ הקיים וגם את המסמך של השותף, פירקתם תרחיש אחד של השותף לשתי רובריקות מלאכותיות ("רעל" ו"סיכון מצטבר"), והדבקתם אותן ל"דליפת שכר מ-HR". התוצאה במסמכים המאוחדים היא **מפלצת תלת-ראשית** שמבלבלת את הקורא.

---

### 2. איפה `safe-autonomy-strategy.md` מבריק (וחזק יותר מהכיוון המקורי)

כמשקיע וכ-CISO, יש ב-`safe-autonomy-strategy.md` ארבעה דברים שהם **עליית מדרגה דרמטית** לעומת פרוטוטייפ ה-DLP המקורי:

1. **הפסיכולוגיה של הקונה (Unlock Autonomy vs. Catch Leaks):**
   > *"CISO's decision: Can I authorize this agent workflow to act on production systems, and can I bound the damage if its agents interact in unexpected ways?"*

   זה ניסוח מדויק של איך CISO קונה ב-2026. CISO לא קם בבוקר לקנות "עוד DLP לסוכנים" (כי הוא בטוח ש-Purview/Cyberhaven כבר יעשו את זה). אבל ה-CEO וה-VP R&D יושבים לו על הצוואר כי צוות ה-AI בנה סוכנים והאבטחה לא מאשרת להם לגעת בפרודקשן. מוצר שמוכר **"Safe Autonomy Envelope שמאפשר להגיד כן לפרודקשן"** פותח תקציב גם אצל ה-CISO וגם אצל ה-VP AI Platform.

2. **המדד המרכזי (North-Star Metric):**
   > *"more successfully completed autonomous business tasks at the same acceptable risk level — not more alerts or prettier graphs."*

   זה מדד שמונע מכם להיתפס כ"עוד כלי התראות ל-SOC".

3. **הגדרת המוצר כגרף רב-שכבתי (Multi-Layer Graph) ולא רק גרף קריאות:**
   > *"a temporal, multi-layer view of agent interactions, capability delegation, trust/influence, shared data/memory, and business workflow dependencies — connected to enforceable policies."*

   כאן נמצאת התשובה לשאלה הקודמת שלך ("האם הגרף הוא המפתח?"): אם הגרף הוא **רב-שכבתי** (שכבה 1: מי מדבר עם מי; שכבה 2: מאיזה מקור אמון הגיעה ההשפעה; שכבה 3: אילו הרשאות הואצלו לאורך המסלול; שכבה 4: מה תקציב הפעולות של ה-Workflow), אז **הגרף הוא אכן המנוע המאחד**.

4. **המשמעת המדעית (שער A/B/C והכנות על מה קיים):**
   ההתעקשות להוכיח ש-(C) עוצר מה ש-(A: IAM/Guardrails קיימים) מפספס ושומר יותר עבודה מ-(B: כיבוי מלא), והמשפט בסוף: *"Influence provenance, cumulative business-risk policy... are proposals, not implemented"*, הם חשיבה של מייסד בוגר שלא מרמה את עצמו.

---

### 3. איפה החורים הקשים בתוך `safe-autonomy-strategy.md` עצמו (הביקורת על התזה של השותף)

אם אני עכשיו עושה Red-Teaming ישירות למסמך של השותף (`safe-autonomy-strategy.md`), יש בו **4 בעיות קשות מאוד** שאתם חייבים לפתור לפני שאתם בונים שורת קוד אחת:

#### חור 1: בעיית ה-State הסמנטי ("מלכודת ה-WAF")

ב-`safe-autonomy-strategy.md` כתוב:

> *"The proposed response involves several configuration changes that may each be permissible individually but collectively weaken the production WAF's coverage."*

ובמקביל תחת Proposed defenses:

> *"Business-level safety envelope: define shared budgets and constraints over the workflow (security-policy coverage, change scope, blast radius, privileges, approvals)"*

**למה זו מלכודת מוות לסטארטאפ של שני אנשים?**
כי יש הבדל תהומי בין שני סוגים של "גבול עסקי מצטבר":

* **סוג א' — גבול כמותי/מבני על הגרף (Graph-Semantic / Syntax-level):** למשל: *"ב-Workflow אחד מותר לשנות עד 2 חוקי Firewall"*, או *"אסור ששרשרת שהתחילה מכרטיס חיצוני לא מהימן תיגע ביותר משירות פרודקשן אחד"*, או *"סך התשלומים בעץ המשימה לא יעלה על $1,000"*. את זה **אפשר לבנות כמנוע גנרי אחד** שרץ על הגרף של כל לקוח!
* **סוג ב' — גבול סמנטי תלוי-מערכת-יעד (Domain-Semantic State):** *"האם 3 שינויים שונים בחוקי Regex של Cloudflare WAF מחלישים יחד את הכיסוי מול SQLi מתחת ל-80%?"*. כדי לחשב את זה, Swarm Graph צריכה להבין את השפה הפנימית של Cloudflare WAF, של AWS Security Groups, של Kubernetes RBAC, של Okta Policies ושל SAP ERP! **אין שום סטארטאפ בעולם שיכול לבנות סימולטור מצב סמנטי לכל מערכת יעד בפרודקשן.**
* **התיקון החד:** תגדירו ש-"Business-level safety envelope" שלכם מודד **פרמטרים אוניברסליים של הגרף והפעולות** (מספר שינויים מצטבר ב-Workflow, Blast Radius בגרף, ניקוד סיכון מצטבר של פעולות, סכימת סכומים/רשומות, וצירופי הרשאות אסורים — Segregation of Duties), **ולא** סימולציה פנימית של חוקי ה-WAF עצמו.

#### חור 2: הפער בין "Observed Exposure" לבין "Inferred Adoption"

ב-`safe-autonomy-strategy.md` כתוב:

> *"1. Influence provenance: preserve the source and trust level of instructions across agents, shared memory, and tools; distinguish observed exposure from inferred adoption."*

קל לכתוב את המשפט הזה ב-Markdown; **קשה בטירוף לממש אותו באלפית שנייה.**
כשסוכן קורא Runbook משותף (שנערך קודם על ידי סוכן שקרא כרטיס תמיכה לא מהימן), ואז הסוכן מחליט לקרוא ל-`update_waf_rule(rule_id=42, action="allow")` — איך המנוע שלכם יודע להבדיל בין:

* **מקרה 1 (Exposure בלבד):** הסוכן קרא את הכרטיס הלא-מהימן, התעלם מההצעה הזדונית שבו, ושינה את חוק 42 מסיבה לגיטימית לגמרי שכתובה בלוגים הפנימיים.
* **מקרה 2 (Adoption):** הסוכן שינה את חוק 42 *בגלל* ההוראה בכרטיס הלא-מהימן.

בפרוטוטייפ הדליפה פתרתם את זה על ידי חיפוש מחרוזת הערך (`42` או מספר חשבון). אבל בהחלטות קונפיגורציה (כמו `action="allow"` או `disable_logging=true`), הערכים הם בוליאניים או מזהים פנימיים שכבר קיימים במערכת! אם תסתמכו רק על Exact Value Match — תפספסו את ה-Adoption. אם תסתמכו על כך שכל סוכן שקרא קלט לא מהימן נחשב "מורעל" (Tainted) — תקבלו 99% התראות שווא כי כל סוכן תמיכה/SOC קורא קלט לא מהימן בתחילת המשימה.

* **התיקון החד:** כאן בדיוק צריך להיכנס המייסד הקריפטוגרף/אלגוריתמאי: להגדיר איך מוכיחים *Causal Influence* (למשל השוואת ה-Arguments של הפעולה ל-Entities שחולצו מהקלט הלא-מהימן, או הפרדת סוכן ה-Reader הלא-מהימן מסוכן ה-Planner דרך סכמה מובנית ומוגבלת — Dual-LLM / CaMeL pattern על גבי הגרף).

#### חור 3: בעיית הביצה והתרנגולת של ה-ICP ב-2026

תסתכל על ה-Initial ICP שמוגדר ב-`safe-autonomy-strategy.md`:

> *"Initial ICP: enterprises deploying agent teams that can modify production configuration, identity, infrastructure, or other high-impact business systems."*

בוא נהיה כנים ב-100%: **כמה חברות בעולם היום (נובמבר 2026) נותנות לצוות של מספר סוכני AI אוטונומיים לשנות קונפיגורציית פרודקשן, זהויות או חוקי WAF בלי אדם שמאשר כל PR/שינוי?**
כמעט אפס! אפילו במאמר של [InfoQ על ה-5G Core SOC](https://www.infoq.com/articles/multi-agent-security-operations/) שאתם מצטטים כדוגמה המובילה בעולם, כתוב במפורש:

> *"gate expensive LLM inference behind classical anomaly detection, and keep a human in the loop by design rather than by accident."*

כלומר, אפילו בטלקו המתקדם ביותר בעולם, סוכנים **מייצרים הצעה לחוק (Rule Draft)** ובן אדם מאשר אותה, או שהם פותחים Pull Request ב-GitOps!

לעומת זאת, איפה סוכנים **כן** פועלים היום באוטונומיה מלאה ומשנים דברים?

1. **גישה למידע רגיש, כתיבה למסמכים/כרטיסים/CRM ושליחת תקשורת** (שזה תרחיש הדליפה והרעל הקלאסי).
2. **סביבות פיתוח ו-Software Factories** (ציים של סוכני קוד שפותחים PRs, מריצים טסטים, משנים סביבות Staging/Preview ונוגעים בסודות).

אם תגבילו את ה-ICP רק ל-"סוכנים שמשנים קונפיגורציית פרודקשן של WAF וענן באופן אוטונומי", ב-5 השיחות הקרובות תשמעו מכולם: *"אנחנו בכלל לא נותנים לסוכנים לשנות פרודקשן לבד, הכל עובר דרך Git PR ואישור של מהנדס DevOps"*.

#### חור 4: הניסיון להציג 3 יכולות נפרדות במקום "משפך סיכון אחד"

כשקוראים את `safe-autonomy-strategy.md` מול `product-spec.md`, מבינים שאתם לא צריכים למכור "3 יכולות" (1. דליפה, 2. רעל, 3. סיכון מצטבר).
בעצם יש לכם **מנוע גרף אחד (The Swarm Safety Graph)** שעוקב אחרי שני דברים שזורמים ברשת הסוכנים:

1. **Sensitivity Flow (זרימת סודיות):** מידע רגיש שנשאב ממקור פנימי ואסור שיגיע ליציאה לא מורשית או יצטבר לכדי דליפה מסיבית (Bulk Exfiltration).
2. **Authority & Trust Flow (זרימת סמכות ואמון):** קלט לא מהימן או סדרת פעולות של סוכנים שאסור שיתורגמו יחד לפעולה עסקית חריגה (בין אם בקריאה אחת כמו `approve_payment` לחשבון תוקף, ובין אם ב-5 קריאות מצטברות שחורגות מתקציב ה-Workflow).

---

### 4. איך מאחדים את `safe-autonomy-strategy.md` ואת הפרוטוטייפ לסיפור אחד מנצח (בלי פשרות פוליטיות)

במקום שמסמכי האסטרטגיה ייראו כמו "פרק א' של בר + פרק ב' של השותף", זה הסינתזה הנכונה שתיקח את הטוב משני העולמות:

| רכיב | מה לוקחים מ-`safe-autonomy-strategy.md` (השותף) | מה לוקחים מהפרוטוטייפ הקיים (בר) | איך זה מתחבר למוצר אחד אמיתי |
| --- | --- | --- | --- |
| **המיצוב והקונה** | **Unlock Autonomy for the CISO:** המטרה היא לאשר לסוכנים לעבוד בפרודקשן תחת מעטפת בטיחות (Safety Envelope), ולא "עוד כלי התראות". | **Ride on MCP Gateways & OTel:** התקנה ב-15 דקות כפלאגין ב-ContextForge / Lasso / Proxy מקומי עם פחות מ-1ms Latency. | CISO מאשר ל-Platform Team להעלות סוכנים לפרודקשן כי הפלאגין של Swarm Graph יושב בגייטוויי ותוחם את הסיכון בזמן אמת. |
| **המנוע המתמטי** | **Multi-layer Influence & Capability Graph + Workflow Budgets:** מעקב אחרי רמת אמון (Trust) ותקציב פעולות מצטבר לכל Workflow. | **Exact/Encoded Value Fingerprinting + Min-Cut Containment:** אימות דטרמיניסטי של ערכים שמונע התראות שווא, וחיתוך הקשת הזולה ביותר בגרף. | **מנוע דו-כיווני אחד על אותו גרף:** כל קשת בגרף נושאת `(Sensitivity Tags, Trust Level, Value Fingerprints, Cumulative Action Cost)`. |
| **הדמו והתרחישים** | **שער ההשוואה A/B/C** והמדד המרכזי (משימות שהושלמו בהצלחה באותה רמת סיכון). | **דמו חי של 32 סוכנים אמיתיים** שכבר עובד היום ומראה חיתוך של 9 אירועים מול 183 בבידוד. | **2 דמואים משלימים על אותה חברה מדומה:** דמו 1 (Data Out: דליפת שכר דרך מסמך משותף) + דמו 2 (Poison In & Cumulative Action: כרטיס תמיכה לא מהימן שגורם לסוכנים לבצע סדרת החזרים/שינויים שחורגת מתקציב ה-Workflow). |

### השורה התחתונה לתשובה שלך לשותף

תגיד לשותף שלך כך:

1. **המסגור של `safe-autonomy-strategy.md` מנצח:** הסיפור של *"לעזור ל-CISO לאשר אוטונומיה בפרודקשן תוך תחימת הנזק"* והמדד של *"יותר משימות אוטונומיות שהושלמו בבטחה"* חזקים פי 10 מלמכור "DLP לסוכנים", ואנחנו מאמצים אותם ככותרת העל של החברה.
2. **אבל אסור לנו להציג 3 יכולות נפרדות או לבנות סימולטור WAF:** אנחנו מאחדים את "רעל" ו"סיכון מצטבר" ליכולת אחת שיושבת **באמת על הגרף שלנו** — **Influence & Cumulative Action Control** (מעקב אחרי קלט לא מהימן + תקציב פעולות מצטבר על עץ המשימה בגרף), לצד **Sensitive Data Lineage** שכבר עובד.
3. **ב-5 השיחות הקרובות בודקים את שני התרחישים יחד:** שואלים כל CISO ו-AI Platform Lead: *"איזה Workflow סוכנים תקוע אצלכם היום בגלל אישור אבטחה — האם בגלל פחד מדליפת מידע רגיש בין סוכנים, או בגלל פחד מפעולות פרודקשן מצטברות שקלט חיצוני יכול להשפיע עליהן?"* התשובות מהשטח ב-5 השיחות יקבעו איזה משני הכיוונים על הגרף בונים קודם.
