# Swarm Graph: השוק, ולמה הוא מסוכן לנו או לא

Nov 6, 2026 · @bar

## השורה התחתונה

1. **השוק אמיתי וגדל מהר, אבל רובו עוד לא רשתות.** ל-Microsoft יש היום יותר מ-500,000 סוכנים בתוך החברה, ו-Gartner מעריכה שלחברת Fortune 500 יהיו עד 150,000 סוכנים ב-2028. רובם סוכנים אישיים שעובדים לבד. שרשראות של סוכנים שמעבירים מידע זה לזה רק מתחילות עכשיו.
2. **המקום שלנו פנוי היום, והוא מתחיל להיסגר.** אף אחד לא מציג בפומבי מעקב אחרי מידע בין סוכנים יחד עם חיתוך שמחושב לפי מחיר. אבל Salt כבר מציגה גרף של סוכנים, שרתי MCP ו-APIs עם בלימה אוטומטית (28 באוקטובר 2026), וזה האיום הקרוב ביותר.
3. **המסקנה:** הסכנה היא תזמון, ופלטפורמות שבולעות את היכולת. זו לא תחרות ישירה. ננצח אם נהיה הצד הנייטרלי שרואה את השרשרת בין כל ה-gateways והפלטפורמות, ואם נגיע ללקוחות דרך ה-gateways שלהם לפני ש-Salt, Microsoft או Palo Alto יגיעו לשם.

## ביקוש ותזמון

| אות | מה נמצא | מה זה אומר לנו |
| --- | --- | --- |
| Microsoft, בתוך החברה | רואה יותר מ-500,000 סוכנים דרך Agent 365. מתארת סוכנים בלי בעלים, סוכני צל וחשיפת מידע, וסוכנים שמתחילים לעבוד יחד ([Inside Track](https://www.microsoft.com/insidetrack/blog/implementing-agent-365-how-were-governing-and-managing-ai-agents-at-microsoft/), 6 באוגוסט 2026) | העומס קיים כבר עכשיו. אבל אין שם ספירה של סוכנים פעילים, ולא של כמה מדברים זה עם זה |
| UBS | יותר מ-12,700 סוכנים אישיים ו-608 שימושי AI בפרודקשן (דוח רבעון 3, אוקטובר 2026, ממקור משני) | בנקים פורסים בהיקף גדול. אלה סוכנים אישיים, עוד לא רשת |
| Gartner, תחזית | עד 150,000 סוכנים לחברת Fortune 500 ב-2028, מול כ-15 ב-2025. הערכה גסה ([Computerworld](https://computerworld.com/article/4165686/gartner-sees-untamed-growth-in-agentic-ai.html), 30 באפריל 2026) | הכיוון ברור, המספר עצמו לא מדויק |
| KPMG, רבעון 2, 2026 | מי שמתזמר כמה סוכנים קפץ מ-9% ל-18% ברבעון אחד. מי שבונה מערכות multi-agent נשאר על 6% | התזמור מהיר, הרשתות עוד לא |
| A2A | יותר מ-150 ארגונים תומכים, ו-Microsoft ו-AWS שילבו אותו. אף לקוח פרודקשן לא נזכר בשמו (אפריל 2026) | התשתית מוכנה, והפריסות עדיין לא פומביות |
| מקרים עם שמות | מערכת SOC של כמה סוכנים בליבת רשת 5G של טלקו (A2A ו-MCP, [InfoQ](https://www.infoq.com/articles/multi-agent-security-operations/)). דיווח של מיישם על 14 סוכנים בפרודקשן | רשתות אמיתיות קיימות, אבל מעטות מהן פומביות |

**ההבחנה שחשובה לנו:** מספר הסוכנים הוא לא מספר השרשראות. מאות אלפי סוכנים אישיים יוצרים בעיה של מלאי ושל סוכנים בלי בעלים (agent sprawl). הבעיה שלנו מתחילה כשהם מעבירים מידע זה לזה, דרך הודעות, מסמכים משותפים או כלים. את המספר הזה אף אחד לא מפרסם. Microsoft רק כותבת שזה מתחיל.

**איך ממפים שרשראות, כשלא הכל עובר ב-A2A:** משלושה מקורות. קריאות MCP ו-A2A שעוברות ב-gateway, traces של OpenTelemetry, וכלים או מסמכים שסוכן אחד כותב אליהם וסוכן אחר קורא מהם. קריאת API ישירה, שלא עוברת באף אחד מהם, לא נראית. זה פער ידוע.

**תזמון:** ב-2026 הכאב הוא מלאי, בעלות והרשאות. ב-2027 הכאב יהיה שרשראות. כדי שנהיה שם בזמן, מתחילים עכשיו עם מה שכואב היום: הגרף של מי מדבר עם מי. מעקב השרשראות מצטרף כשהרשתות מגיעות.

## מפת השחקנים

| קבוצה | מה היא בודקת | שחקנים |
| --- | --- | --- |
| DLP | תוכן בכל קריאה, קובץ או הודעה | Cyberhaven, Nightfall, Microsoft Purview, Netskope |
| gateways ו-SSE | כל קריאה לכלי, ומדיניות גישה | Zscaler, Netskope, IBM ContextForge, Lasso, agentgateway |
| discovery ו-posture | אילו סוכנים וכלים קיימים, ומה התצורה שלהם | Zenity, Noma, Microsoft Agent 365 |
| guardrails בזמן ריצה | הסשן של סוכן אחד: prompt injection ותשובות | Lasso, Straiker, Pillar, Prompt Security, Aim, Protect AI, Invariant Labs |
| פלטפורמות סוכנים | ההגנות המובנות של הפלטפורמה, רק לסוכנים שלה | Microsoft, Salesforce, ServiceNow |
| גרף ומסלולים בין סוכנים | המסלול בין סוכנים, כלים ו-APIs, ותגובה עליו | Salt, Operant, **Swarm Graph** |

**השורה התחתונה במפה היא שדה הקרב.** Salt מגיעה מאבטחת APIs. הגרף שלה מחבר סוכנים, שרתי MCP, כלים ו-APIs ומזהה מסלולים מסוכנים. Autonomous Defense מבטל גישה של סוכנים, דוחף חסימות ל-WAF ול-API gateways, ומסתיר מידע רגיש ([PR Newswire](https://www.prnewswire.com/news-releases/salt-security-extends-agentic-security-platform-with-autonomous-defense-302921621.html), 28 באוקטובר 2026). בהודעה אין טענה על מעקב אחרי המידע עצמו בין סוכנים. ההבדל שלנו צריך להיות חד: איזה ערך עבר באיזו שרשרת, וכמה עולה לחתוך אותה.

Koi נמצאת היום בתוך Palo Alto, ו-Prompt Security בתוך SentinelOne. Cato קנתה את Aim, ו-Snyk קנתה את Invariant Labs. ContextForge, Lasso ו-agentgateway הם קוד פתוח, ואנחנו כבר רצים כתוסף בשניים מהם.

**חסר במפה: זהויות של סוכנים (NHI).** Okta, Entra ID ו-Astrix מנהלים מי הסוכן ומה מותר לו. הם לא רואים את המידע שעובר בשרשרת, והם השותפים שלנו לבלימה: החיתוך שלנו נעשה דרכם, כשמבטלים הרשאה.

## למה זה מסוכן לנו

מהחזק לחלש. "כמה קרוב" היא הערכה שלי לפי מה שפורסם, לא מדידה.

| איום | מה ראינו | למה זה מסוכן | כמה קרוב |
| --- | --- | --- | --- |
| **Salt Security** | Agentic Security Graph (מרץ 2026) שמחבר סוכנים, שרתי MCP, כלים ו-APIs, ו-Autonomous Defense (אוקטובר 2026) שמבטל גישה ודוחף חסימות | אותו סיפור בדיוק, לאותו קונה, עם כסף ולקוחות קיימים | גבוה |
| **לכולם כבר יש גרף** | Noma: Agentic Risk Map עם blast radius. Wiz (היום ב-Google): Security Graph עם toxic combinations ו-attack paths, שמורחב לסוכנים ול-MCP. Backslash: Agentic Fabric Graph (יולי 2026). HiddenLayer: אבטחה לסוכנים בזמן ריצה | "יש לנו גרף" כבר לא מבדל. הקונה רואה גרף אצל כל ספק, ולא מבין למה שלנו שונה | גבוה, לבידול. נמוך, ליכולת עצמה |
| **פלטפורמות שבולעות את זה** | Microsoft מנהלת יותר מ-500,000 סוכנים פנימיים עם Agent 365. AWS, Salesforce, ServiceNow ו-Google משלבות אבטחה בפלטפורמות שלהן | לקוח שכל הסוכנים שלו אצל ספק אחד אולי לא יצטרך אותנו | גבוה בארגונים עם פלטפורמה אחת, נמוך במעורבים |
| **ה-gateways שאנחנו יושבים עליהם** | מסגרת התוספים של ContextForge (cpex) כבר מעבירה שדות של שושלת סוכנים ותוויות אבטחה (ראינו בקוד). Zscaler מציגה AI Broker ו-Access Graph | הפלטפורמה שאנחנו מתחברים אליה בונה את המוח בעצמה | בינוני |
| **אבטחת מידע שנכנסת לסוכנים** | Cyberhaven מציגה lineage "לאורך כל פעולה וכל תהליך", וגם Purview נכנס לסוכנים | הקונה מבלבל "מידע בין סוכנים" עם lineage של DLP, וקונה ממי שכבר יש לו | בינוני |
| **ריכוז של השוק** | Palo Alto קנתה את Protect AI ואת Koi, Cato קנתה את Aim, SentinelOne קנתה את Prompt Security ו-Snyk קנתה את Invariant Labs | הפלטפורמות הגדולות מוכרות חבילה, וקשה יותר למוצר נקודתי לקבל תקציב | קורה עכשיו |
| **תקנים** | SEP-1913 (תוויות אמון ורגישות ב-MCP) עדיין טיוטה פתוחה, והכללים שלה להעברה ברמת session הוסרו | תקן שמעביר תוויות בין סוכנים הופך מעקב בסיסי לחינמי | נמוך היום |
| **תזמון** | רשתות multi-agent נשארו על 6% לפי KPMG, ומקרים פומביים מעטים | אם השרשראות מגיעות רק ב-2028, הכסף ייגמר לפני שהשוק מגיע | אמיתי |

**שני סיכונים שנוספו עם הכיוון המאוחד:**

- **סיכון מצטבר מקרב אותנו ל-Salt.** Autonomous Defense כבר מזהה מסלולים מסוכנים בגרף ובולם דרך WAF ו-API gateways. ההבדל שלנו צריך להיות הערך עצמו לאורך השרשרת, הרעל, והגבולות העסקיים על workflow שלם.
- **תלות במקורות של אחרים.** אנחנו רוכבים על DLP, discovery ו-IdP. אם פלטפורמה גדולה, למשל Microsoft, תסגור API או תבנה את זה בעצמה, נאבד מקור. לכן לכל מקור יש תחליף, ויש לנו נקודת אכיפה משלנו. הפירוט במסמך האפיון (`product-spec.md`).

### גרף כבר לא מבדל: מה כן

**מה כולם עושים:** כמעט כל הגרפים בשוק עונים על השאלה "מי **יכול** להגיע לאן": נכסים, הרשאות ותצורה. זה מפה של פוטנציאל. Salt הכי קרובה אלינו, עם חיישן בזמן ריצה ותגובה אוטומטית, אבל עם דגש על APIs.

**מה אנחנו עושים:** עונים על "מה **באמת** זרם, באיזו משימה, ודרך מי". הגרף נבנה מהתעבורה בזמן ריצה, כל קשת נושאת מידע אמיתי, ועליו מריצים ניתוח של רשת מורכבת (complex network):

- **זיהוי קהילות ו-containability:** אשכולות של סוכנים מול המבנה הארגוני. כך מצאנו ארבעה סוכני תמיכה שעובדים בפועל בתוך אשכול המכירות.
- **centrality:** המסמכים והשרתים שכל השרשראות עוברות דרכם.
- **min-cut עם מחיר:** חיתוך לפי התעבורה הרגילה שעוברת בכל קשת. 9 אירועים רגילים נעצרו מול 183 בבידוד.

לא מצאנו אצל אף מתחרה טענה פומבית על זיהוי קהילות או על חיתוך לפי מחיר.

**שלוש הבחנות כנות:**

1. **הבידול קיים.** גרף של זרימה בזמן ריצה, עם ניתוח רשת, שונה מגרף של הרשאות.
2. **הבידול הזה לא חפיר.** ל-Salt כבר יש את התעבורה. להריץ עליה זיהוי קהילות (כמו Louvain) ו-min-cut זה שבועות של עבודה, כי האלגוריתמים ידועים.
3. **הלקוח לא קונה "complex network".** זו השיטה. הוא קונה את התוצאה: "עצרנו רק את הצעד המסוכן, והשאר המשיך לעבוד".

**איפה זה כן יכול להפוך לחפיר: התפשטות השפעה.** רעל שנכתב לזיכרון משותף מתנהג כמו הדבקה ברשת. הוא עובר בין סוכנים לאורך זמן, ולא כל סוכן שנחשף "נדבק". זה תחום מחקרי אמיתי: רשתות שמשתנות בזמן (temporal networks), מודלים של הדבקה, ואיתור המקור. יחד עם הוכחה קריפטוגרפית של המקור (context חתום ו-provenance) נוכל לענות על שלוש שאלות: אילו החלטות הושפעו ממקור מורעל, מה הסיכוי שסוכן אימץ את ההוראה ולא רק נחשף אליה, ומאיפה ההתפשטות התחילה. לספק גדול זה לוקח שנים, לא רבעון. וכאן שני המייסדים משלימים זה את זה: הרשת מצד אחד, הקריפטוגרפיה מצד שני.

**בשורה התחתונה:** גרף כבר לא מבדל. גרף זרימה עם ניתוח רשת מבדל היום, אבל אפשר להעתיק אותו. החפיר האפשרי הוא ניתוח של התפשטות השפעה בזמן, יחד עם הוכחת מקור. כל זה מבוסס על מה שהספקים מפרסמים, לא על בדיקה של המוצרים.

## למה זה לא מסוכן לנו

1. **אף אחד לא מציג בפומבי את מה שאנחנו עושים.** גם בהודעה של Salt אין מעקב אחרי המידע עצמו בין סוכנים, ואין חיתוך שמחושב לפי המחיר בתעבורה רגילה.
2. **נייטרליות.** ארגון גדול מריץ סוכנים של Microsoft, Salesforce, ServiceNow וסוכנים שכתב בעצמו, דרך כמה gateways. כל פלטפורמה רואה רק את הסוכנים שלה, וכל gateway רואה רק את התעבורה שלו. השרשרת עוברת ביניהם.
3. **ה-gateways הפתוחים רוצים תוספים.** ל-ContextForge ול-Lasso יש מסגרת תוספים, ואנחנו כבר רצים בתוכנה. זה ערוץ הפצה, לא תחרות.
4. **הרעל פנוי.** DLP לא מסתכל על סוכן שמגייס סוכן אחר, כמו במקרה של ServiceNow. שם אותו מנוע שלנו עובד בכיוון ההפוך.
5. **הפלטפורמה הגדולה בעולם מודה בבעיה.** Microsoft כותבת על סוכנים בלי בעלים, סוכני צל וחשיפת מידע, ועל סוכנים שמתחילים לעבוד יחד. לא צריך לשכנע את השוק שיש בעיה.
6. **יש דרך יציאה.** Koi נמכרה ל-Palo Alto בכ-400 מיליון דולר (לפי גלובס), ו-Aim ל-Cato בכ-350 מיליון (על פי דיווחים). הריכוז שמסוכן לנו הוא גם מי שיקנה אותנו.
7. **קל להתחיל איתנו.** תוסף, מצב ניטור, ושום מידע לא יוצא מהלקוח. קשה להגיד לזה לא.

## אותות אזהרה מוקדמים

כדאי לעבור על הרשימה הזו פעם בחודש.

| אות | איפה רואים אותו | מה עושים |
| --- | --- | --- |
| Salt מכריזה על מעקב מידע בין סוכנים | ההודעות של Salt ב-PR Newswire | מחדדים על מה שהם לא עושים: בדיקת ערכים, חיתוך לפי מחיר, ומודל של תוסף |
| Agent 365 מוסיף מעקב זרימת מידע בין סוכנים | הבלוג של Microsoft Security, וכנס Ignite | מתמקדים בלקוחות עם כמה פלטפורמות, ומקבלים את Agent 365 כמקור מידע |
| ContextForge מוסיף עוקב taint משלו | ה-releases של ContextForge ושל cpex ב-GitHub | הופכים לתוסף הרשמי או לתורמים, ומעבירים את הערך לגרף שחוצה gateways |
| SEP-1913, או תקן דומה, מתקבל עם העברת תוויות | מאגר המפרט של MCP | משתמשים בתוויות כקלט, ומבדילים בבדיקת הערכים ובבלימה |
| Zscaler משיקה מעקב של כמה קפיצות | Zenith Live, והבלוג של Zscaler | נמנעים מלקוחות שיושבים על Zscaler, ומדגישים את ה-gateways הפתוחים |
| מתחרה מכריז על זיהוי קהילות, חיתוך לפי מחיר, או provenance של השפעה בין סוכנים | ההודעות של Salt, Noma, Wiz ו-Zenity | הבידול של השיטה נסגר. עוברים להוביל עם התפשטות השפעה והוכחת מקור, ועם הנתונים מהפיילוטים |
| בחמש השיחות אף אחד לא מריץ רשת סוכנים | השיחות עצמן | מוקדם מדי. שומרים את הפרוטוטייפ, בודקים את שוק המלאי (sprawl) כנקודת כניסה, וחוזרים בעוד חודשיים |
| ספק gateway או פלטפורמה מציעים שותפות או רכישה | פנייה ישירה | זה סימן לערך. מחליטים ביחד עם יועצים, ולא מתחייבים בפגישה הראשונה |

## מה עוד לא יודעים

| שאלה | איפה כנראה התשובה |
| --- | --- |
| מי מריץ באמת רשתות של סוכנים שמעבירים מידע זה לזה, ולא סתם הרבה סוכנים | חמש השיחות, ופרק A בפרומפט המחקר |
| כמה מ-500,000 הסוכנים של Microsoft מדברים זה עם זה | לא פומבי. לשאול כל design partner מה היחס אצלו |
| מי בעל התקציב | השיחות, ופרק B בפרומפט |
| האם Salt עוקבת אחרי מידע בין סוכנים | דמו של Salt, או שיחה עם לקוח שלהם |
| מה Zscaler ו-Cyberhaven עושות בפועל | דמו של כל מוצר, ופרק C בפרומפט |
| כמה זה שווה, ולפי איזו יחידה | פרק F בפרומפט, והשאלה הישירה בשיחות |
| האם רגולציה דורשת להראות איך מידע זרם בין סוכנים | פרק I בפרומפט: EU AI Act, DORA, תיקון 13 לחוק הגנת הפרטיות |

## מקורות

**נפתחו ונבדקו במקור הראשוני:**

- [Microsoft Inside Track: הניהול של הסוכנים בתוך Microsoft עם Agent 365](https://www.microsoft.com/insidetrack/blog/implementing-agent-365-how-were-governing-and-managing-ai-agents-at-microsoft/), 6 באוגוסט 2026
- [Salt Security: Autonomous Defense](https://www.prnewswire.com/news-releases/salt-security-extends-agentic-security-platform-with-autonomous-defense-302921621.html), 28 באוקטובר 2026
- [Salt Security: Agentic Security Platform](https://salt.security/press-releases/salt-security-launches-industrys-first-agentic-security-platform-for-the-ai-stack-across-llms-mcp-servers-and-apis), 18 במרץ 2026
- [AppOmni: second-order prompt injection ב-ServiceNow](https://appomni.com/ao-labs/ai-agent-to-agent-discovery-prompt-injection/), 19 בנובמבר 2025
- [Snyk: ToxicSkills](https://snyk.io/blog/toxicskills-malicious-ai-agent-skills-clawhub/), 5 בפברואר 2026
- [Linux Foundation: A2A עם יותר מ-150 ארגונים](https://linuxfoundation.org/press/a2a-protocol-surpasses-150-organizations-lands-in-major-cloud-platforms-and-sees-enterprise-production-use-in-first-year), 9 באפריל 2026
- [KPMG AI Pulse, רבעון 2, 2026](https://kpmg.com/kpmg-us/content/dam/kpmg/pdf/2026/aipulsesurvey-q2.pdf)
- מסגרת התוספים של ContextForge (cpex 0.1.4): נבדק בקוד, בזמן שכתבנו את התוסף

**ממקור משני (לבדוק לפני שמצטטים מול משקיע):**

- [Computerworld על התחזית של Gartner](https://computerworld.com/article/4165686/gartner-sees-untamed-growth-in-agentic-ai.html), 30 באפריל 2026
- [CyberScoop על רכישת Koi על ידי Palo Alto](https://cyberscoop.com/palo-alto-networks-acquires-koi-agentic-ai-security/), 17 בפברואר 2026. המחיר מגלובס, לא רשמי
- [The Hacker News על 341 ה-skills הזדוניים ב-ClawHub](https://thehackernews.com/2026/02/researchers-find-341-malicious-clawhub.html). הבלוג המקורי של Koi כבר לא זמין
- [UBS: 12,700 סוכנים אישיים](https://aiweekly.co/alerts/ubs-reports-12700-employee-ai-agents-608-live-use-cases), דוח רבעון 3, 2026
- [InfoQ: מערכת SOC של כמה סוכנים בטלקו](https://www.infoq.com/articles/multi-agent-security-operations/)
- [Futurum על Zscaler AI Broker](https://futurumgroup.com/insights/zscaler-bets-on-agentic-ai-security-at-zenith-live-2026/)
- [Cyberhaven, השקת אביב 2026](https://www.cyberhaven.com/product-launch/spring-2026) (דף שיווקי של הספק)
- [Help Net Security על רכישת Aim על ידי Cato](https://www.helpnetsecurity.com/2025/09/04/cato-networks-aim-security/)
- [Salt: Building the Agentic Security Graph](https://content.salt.security/BuildingAgenticSecurityGraph_LP.html) (דף שיווקי של הספק)
- [Salt מול Noma](https://content.salt.security/rs/352-UXR-417/images/salt-vs-noma-external-brief.pdf). נכתב על ידי Salt, ולכן הטענות על Noma דורשות בדיקה
- [Wiz: אינטגרציות לסוכנים דרך MCP](https://www.wiz.io/blog/wiz-mcp-agent-integrations), ו-[Futurum על Wiz ו-MCP](https://futurumgroup.com/insights/wiz-bets-on-mcp-to-make-win-the-ai-security-integration-layer/)
- [Backslash: Agentic Fabric Graph (VMblog)](https://vmblog.com/news/backslash-introduces-agentic-fabric-graph-to-visualize-and-assess-endpoint-ai-risks/), 29 ביולי 2026
- [HiddenLayer: agentic runtime security](https://hiddenlayer.com/news/hiddenlayer-unveils-new-agentic-runtime-security-capabilities-for-securing-autonomous-ai-execution), מרץ 2026

כשאין לנו טענה פומבית על יכולת, כתבנו "לא מצאנו טענה פומבית", ולא "הם לא עושים את זה".
