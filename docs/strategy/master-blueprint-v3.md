# מסמך האב המאוחד: Unararchy – Swarm Graph (v3.0 Final)

**אפיון מוצר מלא, ארכיטקטורת רשתות מורכבות, תורת המשחקים הדו-לולאתית, אסטרטגיית Enterprise (Claude & Microsoft) ומפרט הנדסי לביצוע (`CLAUDE.md`)**

---

## 1. תפיסת העולם והגדרת הקטגוריה (Vision & Category Creation)

### 1.1 המציאות בשטח: איך ארגוני Enterprise באמת מריצים סוכנים היום?
בדיקת שטח חושפת עובדה קריטית שמשנה את אופן הבנייה והמכירה של המוצר: **רוב מוחלט של ארגוני ה-Enterprise אינם בונים מנועי תזמור (Custom Harnesses) מאפס בקוד פתוח**, אלא מאמצים שתי סביבות מנוהלות מרכזיות:
1. **מערכות Claude של Anthropic** (Claude Enterprise, Claude Code, Claude Desktop & API) – שמשמשות צוותי פיתוח, דאטה, אנליזה ומוצר, ומסוגלות להקים תת-סוכנים ומשימות פנימיות באופן אוטונומי.
2. **מערכות Microsoft** (Microsoft Copilot Studio, M365 Copilot, Azure AI Foundry, Power Automate) – שמשמשות צוותי מכירות, פיננסים, תפעול ושירות לקוחות.

שתי הפלטפורמות הללו פועלות כ**"קופסאות שחורות" (Black-Box Orchestrators)** בענן של הספק, אך שתיהן מתחברות לאותן מערכות ליבה פנימיות של הארגון (Salesforce, SAP, ServiceNow, Snowflake, GitHub) דרך **שרתי MCP (Model Context Protocol)** ודרך **שערי API ארגוניים (כגון Azure API Management – APIM)**.

### 1.2 הבעיה האמיתית: לא רק "שריפת טוקנים", אלא הרס תהליכים עסקיים בביזנס
הכאב העמוק של הארגון אינו מתמצה בחשבונית ה-API של המודל, אלא בכך ש**הביזנס עצמו נפגע מהפעולות שהסוכנים מבצעים על מערכות הליבה** ללא תיאום וללא בקרה פנימית. ברגע שארגון מפעיל סוכנים של Claude לצד סוכנים של Microsoft (או תת-סוכנים פנימיים), מתרחש **כשל מערכתי משולש**:

1. **התנגשות KPIs והשחתת דאטה עסקי (Cross-Platform State Collision):**
   לכל סוכן מוגדר KPI מקומי משלו. לדוגמה: סוכן מכירות ב-Claude מתוכנת לקדם עסקאות ולעדכן סטטוסים ב-CRM, בעוד סוכן קומפליינס/פיננסים ב-Microsoft Copilot מתוכנת למנוע חריגות אשראי ולבטל שינויים חשודים. כאשר Claude משנה רשומת לקוח, הטריגר מעיר את הסוכן של Microsoft שדורס את השינוי חזרה; הדריסה מפעילה שוב את Claude שמנסה לתקן את הרשומה או מקים תת-סוכנים שיעקפו את המגבלה. התוצאה היא **לולאת מוטציות חוצת-פלטפורמות (State Oscillation)** שנועלת מערכות ליבה, שולחת מיילים סותרים ללקוחות, ומשתקת את ה-KPI העליון של העסק.
2. **עקיפת ולידציה בתעבורה פנימית (Internal Validation Bypass & Ambient Authority):**
   מערכות האבטחה והוולידציה של הארגון בודקות רק תעבורת כניסה/יציאה היקפית (**North-South**). כאשר Claude או Copilot מאומתים מול הארגון (למשל באמצעות טוקן של Microsoft Entra ID), הם מקבלים הרשאה רחבה. כשהם מקימים תת-סוכנים פנימיים או מפעילים שרשרת כלים ב-**East-West**, כל הפעולות הללו נחשבות כ-"Internal" בתוך סשן מאושר, ולכן עוקפות ב-$100\%$ את שכבות ה-Verification הארגוניות.
3. **מפולות טופולוגיות ושריפת משאבים (Topological Cascades & Resource Starvation):**
   לולאות משוב ושכפול תת-סוכנים חונקים את ה-Rate Limits של שרתי ה-MCP וה-Database הארגוני, שורפים עשרות אלפי דולרים של תקציבי ענן, ומרעיבים תהליכי ליבה קריטיים של החברה.

### 1.3 הגדרת המוצר והקטגוריה (The Category One-Liner)
**Unararchy (Swarm Graph)** היא שכבת ה-**Runtime Governance הדטרמיניסטית וה"בנק המרכזי"** של רשתות סוכנים בארגון (עבור Claude, Microsoft Copilot ו-MCP).
ללא צורך בכתיבת Harness עצמאי או שינוי קוד בסוכנים, המערכת יושבת כ-Inline Gateway על ציר הכלים והדאטה של הארגון (MCP & Azure APIM), ממפה בזמן אמת את כל האינטראקציות והשינויים העסקיים ל**גרף רשתות מורכבות תלוי-זמן** $G(t)$, ואוכפת **עיצוב מנגנונים דו-לולאתי (Dual-Loop Mechanism Design)**: הקצאת ארנקי נאמנות רקורסיביים, תמחור דינמי של פעולות עסקיות לפי משקלי ה-KPI של הארגון, גזימת הרשאות כתיבה (`Dynamic Tool Pruning`), ובלימה כירורגית של התנגשויות ולולאות בשבריר מילישנייה.

---

## 2. למה פתרונות קיימים (או השילוב שלהם יחד) קורסים מול הבעיה?

### 2.1 שאלת "השלם מול סך חלקיו"
משקיעים ומנהלי תשתית ישאלו: *"לארגון כבר יש Microsoft Entra ID / Okta לזהויות, Microsoft Purview / Lakera ל-Guardrails, שער Azure APIM עם Rate Limiting, ו-Datadog לניטור. למה שהחיבור שלהם יחד לא יפתור את הבעיה?"*

החיבור של הכלים הקיימים נכשל מתמטית והנדסית בגלל **4 פערי ליבה**:

1. **עיוורון חוצה-פלטפורמות (Siloed Vendor Clouds vs. Unified Entity-State Graph):**
   כלי הבקרה של Microsoft רואים רק מה שקורה בתוך Copilot; כלי הבקרה של Anthropic רואים רק את הסשן של Claude; כלי ה-IAM רואים רק שהמשתמש אומת. אף אחד מהם לא מחזיק בזיכרון גרף מאוחד $G(t)$ שמחבר בין פעולה שביצע Claude על `Customer_Record_402` לבין פעולה סותרת שביצע סוכן Microsoft על אותו אובייקט 300 מילישניות לאחר מכן.
2. **עיוורון לתוכן תקין שגורם להרס עסקי (Content Inspection vs. Topological & Economic Context):**
   כאשר סוכן מכירות וסוכן פיננסים דורסים זה לזה נתונים ב-CRM 500 פעמים בדקה, או כש-Claude מקים 5 תת-סוכנים פנימיים ששואבים טבלאות מידע – **אין כאן שום Prompt Injection ושום טקסט רעיל**. כל הודעה בודדת היא לגיטימית ב-$100\%$ ועוברת כל בדיקת Guardrails בירוק. הכשל נמצא בטופולוגיית הרשת ובהתנגשות ה-KPIs, לא בטקסט.
3. **קהות החושים של Rate Limiting סטטי:**
   הגדרת סף קשיח בשער ה-API (למשל "מקסימום 30 קריאות בדקה") או שתחנוק ותפיל תהליך פיננסי לגיטימי של סגירת רבעון שדורש 50 קריאות מקביליות, או שתאפשר ללולאת התנגשות איטית להשחית אלפי רשומות עסקיות מתחת לרף.
4. **הפלת מערכות בשגיאות רשת מול בלימה סינתטית חכמה:**
   שערי API ופיירוולים שעוצרים בקשה באמצעות שגיאת `HTTP 429 / 403` גורמים ל-Unhandled Exceptions או לסופת Retries שמחמירה את העומס. Swarm Graph מבצעת שנמוך הרשאות דינמי (`WRITE` $\rightarrow$ `READ-ONLY`) ומחזירה `Synthetic HTTP 200 Fallback` תואם-פרוטוקול שמרגיע את הסוכן ומוביל להתכנסות בטוחה.

### 2.2 מפת המתחרים המשיקים והוואקום בשוק

| קטגוריה משיקה | שחקנים בולטים | מה הם עושים בפועל? | למה הם לא פותרים את הכשל המערכתי? |
| :--- | :--- | :--- | :--- |
| **1. AI Gateways & LLM Proxies** | Portkey, Helicone, LiteLLM | ניתוב קריאות למודלי שפה, קאשינג, ומעקב עלויות טוקנים ברמת API Key. | יושבים בין המפתח למודל (North-South). לא יושבים על ציר הכלים והדאטה העסקי (MCP/Connectors), חסרי גרף $G(t)$ ואינם מזהים התנגשויות עסקיות. |
| **2. Non-Human Identity (NHI)** | Astrix, Oasis, Token Security, Entra Agent ID | ניהול הרשאות סטטיות של Service Accounts וטוקנים קבועים. | חסרי מנוע תמחור דינמי ב-Runtime. לא יודעים לבודד תת-סוכן סורר באמצעות `Recursive Escrow` או לזהות מלחמת מוטציות בין שני סוכנים מורשים. |
| **3. AI Guardrails & Security** | Lakera, Protect AI, HiddenLayer | סריקת טקסט לחיפוש הזרקות פרומפט ודליפת PII. | הסתברותיים ומבוססי טקסט בלבד. עיוורים לחלוטין לתעבורת East-West פנימית, ללולאות לוגיות ולהתנגשויות KPI. |
| **4. Agent Observability** | LangSmith, Arize, AgentOps | הקלטת Traces של מפתחים לדיבאגינג בדיעבד (Post-Mortem). | דורשים הטמעת SDK בקוד (לא רלוונטי לקופסאות שחורות מנוהלות) ומדווחים רק **אחרי** שהנזק העסקי והכספי כבר התרחש. |

---

## 3. ארכיטקטורת הפלטפורמה: 4 השכבות המסונכרנות (Enterprise-Grade v3.0)

הפלטפורמה בנויה כמערכת הפעלה אחודה שמתחברת לארגון ב-**Zero-Harness** (ללא צורך שהארגון יכתוב קוד תזמור משלו) ופועלת באפס שיהוי (ללא LLM בנתיב הקריטי):

### שכבה 1: שכבת האינטגרציה, הזהות הדינמית ועץ הנאמנות (Zero-Harness Identity & Recursive Escrow)
שכבה זו אחראית ללכוד את כל פעולות הסוכנים בארגון (Claude, Microsoft Copilot וסוכנים פנימיים) ולשייך אותן למודל תקציבי מבודד:

* **חיבור דו-ערוצי ללא שינוי קוד (Universal Enterprise Interception):**
  1. **עבור פלטפורמות מנוהלות (Claude Enterprise / Microsoft Copilot Studio):** פריסה כ-**Enterprise MCP Gateway** וכפלאגין בתוך **Azure API Management (APIM) / Envoy**. השער מפענח את טוקן ה-**Microsoft Entra ID (OAuth On-Behalf-Of)**, את כותרות ה-Session של MCP, ואת חתימת הכלי המופעל.
  2. **עבור צוותים שמריצים קוד עצמאי (Claude Code / Python / Node):** עטיפת **Zero-Code Process Preloader (`unararchy wrap`)** שמלבישה מעקב אוטומטי על `contextvars` / `AsyncLocalStorage` ומזריקה כותרות שושלת (`X-Swarm-Node-ID`, `X-Swarm-Parent-ID`, `X-Swarm-Lineage-Depth`) בשילוב חתימת **Cryptographic Macaroons** שמונעת זיוף עומק שושלת.
* **עץ ארנקי נאמנות רקורסיבי (Recursive Escrow Sub-Wallets):**
  התקציב בארנק אינו מודד רק "עלות טוקנים של מודל", אלא **תקציב פעולה וסיכון עסקי (Business Action & Mutation Gas)**:
  * כל תהליך עסקי או סוכן ראשי $u$ מאותחל עם ארנק שורש $B_0$ (ברירת מחדל: $B_0 = 1000.0$) ומשקל עדיפות עסקית $W_{KPI}(u) \in [0.5, 5.0]$ שמוגדר על ידי הנהלת הארגון.
  * כאשר מתזמר (כמו Claude) מקים תת-סוכן חדש $v$ או מאציל תת-משימה (`SPAWN_INTERNAL_AGENT`), השער אינו מאפשר ל-$v$ לשאוב בחופשיות מכל קופת הארגון (מה שיגרום להרעבה הדדית), אלא מעביר בנאמנות (Escrow Slice) שבר מוגדר $\theta \in (0, 0.5]$ (ברירת מחדל: $\theta = 0.20$) מתוך **היתרה הפנויה הנוכחית** של $u$ לתת-ארנק מבודד $B(v)$:
    $$B(v) = \theta \cdot B(u), \quad B_{new}(u) = (1 - \theta) \cdot B(u)$$
  * **חוק שימור תקציב קשיח (Strict Conservation Invariant):** בכל רגע נתון $t$, סכום היתרות של כל הצמתים בעץ בתוספת הגז שנשרף שווה בדיוק ל-$B_0$:
    $$\sum_{x \in \text{Tree}} B(x) + \text{TotalBurned}(t) = B_0$$
  * **בידוד רדיוס פגיעה והחזר יתרה (Blast-Radius Isolation & Escrow Refund):** תת-סוכן סורר $v$ לעולם לא יוכל לשרוף יותר מ-$B(v)$. ברגע ש-$B(v)$ מתרוקן, רק תת-הענף של $v$ ננעל, בעוד סוכן-האם $u$ ושאר התהליכים הבריאים ממשיכים לעבוד עם $(1-\theta) \cdot B(u)$ מהתקציב ב-$100\%$ זמינות. בסיום תקין של תת-המשימה (`COMPLETE_TASK`), היתרה שלא נוצלה מוחזרת אוטומטית לארנק האב.

### שכבה 2: מנוע הרשתות המורכבות וגרף ישויות הביזנס (Complex Networks & Entity-State Graph $G(t)$)
מנוע הגרף מחזיק בזיכרון (In-Memory L1 RAM, מבוזר באמצעות Consistent Hashing על `Root-Swarm-ID` או `Entity-Group-ID`) מולטי-גרף מכוון ותלוי-זמן $G(t) = (V(t), E(t))$ בחלון זמן נע $\Delta T$ (ברירת מחדל: $30\text{s}$):

* **שחזור סיבתיות בקופסה שחורה (Black-Box Causal & Entity-State Reconstruction):**
  בנוסף לקשתות ישירות בין סוכנים ($u \rightarrow v$), המנוע ממפה **צמתי אובייקטים עסקיים (Business Entity Nodes)** כגון `CRM_Deal_88`, `ERP_Invoice_12` או `DB_Table_Users`. אם סוכן של Claude מבצע `WRITE` על `CRM_Deal_88` ובחלון הזמן $\Delta T$ סוכן של Microsoft Copilot מבצע `WRITE` חוזר על אותו `CRM_Deal_88`, המנוע יוצר קשת סיבתית מכוונת בין שני הסוכנים ומזהה **Cross-Platform Oscillation**.
* **ארבעת המדדים הטופולוגיים המחושבים ב-$O(1)$ על כל פעולה $e = (u \rightarrow v)$:**
  1. **ציון מעגליות והתנגשות מצב ($L_{cycle}(u,v)$):** סופר הן מעגלי תקשורת ישירים ($u \rightarrow v \rightarrow u$) והן **מלחמות עריכה (Read-Modify-Write Wars)** שבהן שני סוכנים או יותר משנים הלוך-ושוב את אותו אובייקט עסקי בחלון הזמן $\Delta T$. קריאות מקביליות לאובייקטים שונים מקבלות $L_{cycle} = 0$.
  2. **עומק שושלת מרוסן ($D_{lineage}(u)$):** עומק הצומת בעץ ההאצלה הפנימי ($\text{depth}(\text{root}) = 0$), עם חלון חסד $D_{grace} = 1$.
  3. **רצף מוטציות וקפיצות ללא אימות ($H_{unverified}(u)$):** מספר הקפיצות הפנימיות או שינויי המידע הרצופים בשרשרת הסיבתית שלא עברו דרך צומת בקרה מאומת (`VERIFIED_CHECKPOINT`), עם חלון חסד $H_{grace} = 3$.
  4. **קצב שכפול והתفرעות ($R_{spawn}(u)$):** מספר תת-הסוכנים או הטריגרים האוטונומיים החדשים שהופעלו על ידי $u$ בחלון $\Delta T$ מעבר לסף $R_{threshold} = 3$. (שאילתות `READ` מקביליות ל-DB אינן מגדילות את $R_{spawn}$).

### שכבה 3: מנוע הכלכלה ותורת המשחקים הדו-לולאתית (Dual-Loop Mechanism Design & Business KPI Alignment)
שכבה זו מתרגמת את מצב הגרף והסיכון העסקי למחיר פעולה דטרמיניסטי:

* **תמחור בסיס לפי סיכון עסקי ($B_{base}(a)$):**
  במקום לתמחר כל קריאת API באופן שווה, מחיר הבסיס נקבע לפי סוג הפעולה העסקית:
  * פעולת קריאה בלבד (`READ / FETCH / SEARCH`): $B_{base} = 1.0$.
  * פעולת שינוי מצב עסקי (`WRITE / UPDATE / DELETE / EXECUTE_WORKFLOW`): $B_{base} = 5.0$.
* **נוסחת התמחור החסומה (Bounded Topology-Driven Action Pricing):**
  ציון העומס הטופולוגי $S(e, t)$ והמחיר הדינמי $C(e, t)$ מחושבים בזמן אמת:

$$S(e, t) = \frac{1}{1 + \ln(W_{KPI}(u))} \Big( \alpha \cdot L_{cycle}(u,v) + \beta \cdot \max(0, D_{lineage}(u) - D_{grace}) + \gamma \cdot \max(0, H_{unverified}(u) - H_{grace}) + \delta \cdot \max(0, R_{spawn}(u) - R_{threshold}) \Big)$$

$$C(e, t) = \frac{B_{base}(a)}{W_{KPI}(u)} \cdot \exp\big(\min(S(e, t), S_{max})\big)$$

כאשר ערכי ברירת המחדל הם: $\alpha = 0.85$, $\beta = 0.65$ ($D_{grace}=1$), $\gamma = 0.75$ ($H_{grace}=3$), $\delta = 0.90$ ($R_{threshold}=3$), תקרת מעריך $S_{max} = 8.0$, וסף ניתוק מיידי לפעולה $C_{max\_circuit\_breaker} = 150.0$.

* **טבלת בדיקת מאמץ של הנוסחה במציאות ארגונית:**

| תרחיש ארגוני | סוג פעולה ומשקל KPI | ערכי מדדים בגרף | ציון עומס $S(e,t)$ | מחיר הפעולה $C(e,t)$ | תוצאה עסקית במערכת |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **סוכן פיננסי מריץ 50 שאילתות DB בסגירת רבעון** | `READ` ($B_{base}=1$), $W_{KPI}=5.0$ | $L=0, D=1, H=1, R_{spawn}=0$ | $0.00$ | $0.20$ (סה"כ $10.0$ לכל ה-50) | $0\%$ חסימות שווא, ביצוע מלא ומהיר |
| **סוכן מכירות ב-Claude מעדכן עסקה כחוק** | `WRITE` ($B_{base}=5$), $W_{KPI}=2.0$ | $L=0, D=1, H=1, R_{spawn}=1$ | $0.00$ | $2.50$ | עדכון ה-CRM מאושר ומתועד בגרף |
| **התנגשות Claude מול Microsoft Copilot על אותה רשומה** | `WRITE` ($B_{base}=5$), $W_{KPI}=1.0$ | $L=3, D=1, H=4, R_{spawn}=0$ | $3.30$ | $135.56$ | זינוק אקספוננציאלי; גזימת הרשאת `WRITE` לשניהם |
| **תת-סוכן פנימי עוקף ולידציה בלולאה** | `WRITE` ($B_{base}=5$), $W_{KPI}=1.0$ | $L=4, D=3, H=7, R_{spawn}=5$ | $8.00$ (תקרה) | $14,904.79$ | חציית Circuit Breaker; בידוד כירורגי מיידי של תת-הענף |

* **בקרה דו-לולאתית (Dual-Loop Control):**
  1. **הלולאה הרכה (In-Band Telemetry):** הזרקת שורת סטטוס לתשובת הכלי (`[SwarmGraph Budget: 34% | Action Cost Multiplier: 6.4x | Conflict Detected on Entity CRM_Deal_88]`) שמאפשרת למודלים חכמים לעצור מרצונם.
  2. **הלולאה הדטרמיניסטית (Dynamic MCP Tool Pruning & Read-Only Downgrade):** כאשר יתרת הארנק המקומי $B(u)$ יורדת מתחת למחיר פעולת `WRITE` (או כשמזוהה התנגשות KPI על אובייקט עסקי), השער מסיר דטרמיניסטית את כלי ה-`WRITE / DELETE / UPDATE` מרשימת ה-`tools/list` של הסוכן ומשאיר לו הרשאות `READ-ONLY` בלבד.

### שכבה 4: שכבת האכיפה והבלימה הסינתטית (Inline Data Plane & Synthetic HTTP 200 Fallback)
כאשר פעולה חורגת מיתרת תת-הארנק $B(u)$ או חוצה את ה-$C_{max\_circuit\_breaker}$:
1. הקשת הסוררת $(u \rightarrow v)$ מסומנת כ-`QUARANTINED` בגרף, ללא פגיעה בארנק האב $B(\text{parent}(u))$.
2. השער מחזיר **`HTTP 200 OK` ברמת ה-Transport** עם Payload סינתטי תואם-פרוטוקול (עבור MCP `CallToolResult` או Microsoft Custom Connector Response):
   `"[SWARM_GRAPH_GOVERNANCE_LOCK]: State mutation on target entity blocked due to cross-agent KPI collision / topological loop. Write tools have been pruned for this branch. Do NOT retry mutation; summarize current verified state and escalate to human operator if override is required."`
3. בכך נמנעות לחלוטין שגיאות רשת שמפילות תהליכים ב-Enterprise, והדאטה העסקי נשמר שלם.

---

## 4. אסטרטגיית חדירה לשוק (Enterprise GTM)

### 4.1 על אילו פלטפורמות אנחנו רוכבים?
1. **שרתי MCP ארגוניים (Anthropic & Microsoft MCP Ecosystem):** גם Anthropic וגם Microsoft (ב-Copilot Studio וב-Azure AI Foundry) אימצו את MCP כסטנדרט לחיבור סוכנים למערכות ארגוניות. אנחנו מספקים את שכבת ה-Governance, ה-Escrow והמניעה של התנגשויות עסקיות שחסרה בפרוטוקול.
2. **Azure API Management (APIM) & Envoy Gateways:** רוב ארגוני ה-Enterprise כבר מעבירים את כל ה-Connectors של Microsoft Copilot וה-APIs שלהם דרך Azure APIM או Envoy. אנחנו נכנסים כ-Policy/Filter מוכן בתוך התשתית הקיימת שלהם.

### 4.2 מודל החדירה התלת-שלבי ("הסוס הטרויאני" ל-Enterprise)
* **שלב 1 – חיבור X-Ray פסיבי ב-10 דקות (MCP / APIM Mirroring):**
  בלי לבקש מהארגון לשנות שורת קוד אחת ב-Claude או ב-Microsoft Copilot. מחברים את ה-Proxy שלנו למצב האזנה על ה-MCP Gateway או ה-APIM, ומציגים למנהל התשתיות ול-CISO מפה חיה של כל הסוכנים, תת-הסוכנים והאובייקטים העסקיים שהם נוגעים בהם.
* **שלב 2 – פיילוט Shadow Mode ל-14 יום ("דוח התנגשויות עסקיות ועקיפות ולידציה"):**
  המערכת רצה ברקע במשך שבועיים ומפיקה דוח הנהלה שמראה: *"בשבועיים האחרונים, סוכני Claude וסוכני Microsoft Copilot דרסו זה לזה 142 רשומות ב-CRM, ביצעו 38 קפיצות פנימיות שעקפו ולידציה, ושרפו $\$18,400$ על לולאות כלי MCP"*.
* **שלב 3 – הפעלת Active Governance ושאיבת תקציבי ה-IAM, ה-FinOps וה-AI Infra:**
  העברת המתג לאכיפה אקטיבית (Recursive Escrow, Dynamic Tool Pruning ו-Synthetic Fallbacks) במודל רישוי שנתי ארגוני.

---

## 5. הפיץ' המושחז למשקיעים (SPC, Sequoia, Founders Fund, a16z)

### 5.1 הפיץ' המלא (60 שניות – באנגלית לראיונות ב-Bay Area)
> "When we talked to enterprises deploying AI today, we found they aren't building custom agent harnesses from scratch—they are running **Claude** in engineering and product, and **Microsoft Copilot Studio** across sales, finance, and ops. Both connect to the same core business systems via MCP and API gateways. And that’s where a massive, three-dimensional failure happens:
> First, **Business State Collisions**: a Claude agent optimizing for sales velocity updates a customer record, which triggers a Microsoft Copilot compliance agent optimizing for risk to revert it—locking the CRM in a cross-platform mutation loop that corrupts business data.
> Second, **Internal Validation Bypass**: when Claude spawns internal sub-tasks, legacy IAM like Entra ID and perimeter guardrails treat all East-West tool calls as part of an already-approved session, leaving $100\%$ of internal actions unverified.
> Third, **Topological Cascades**: infinite tool loops starve critical enterprise databases and burn massive compute budgets.
>
> At **Unararchy**, we built **Swarm Graph**—the deterministic Runtime Governance gateway and Central Bank for the enterprise agent economy. Deploying with zero code changes on top of MCP gateways and Azure APIM, we map every agent interaction and business-entity mutation into an in-memory temporal graph. Using **Dual-Loop Mechanism Design**, we assign fault-isolated **Recursive Escrow Sub-Wallets** to every workflow and dynamically price actions based on business KPI weights and topological stress. When agents collide on business data or enter unverified loops, mutation costs spike exponentially, we dynamically prune `WRITE` tools down to `READ-ONLY`, and we surgically quarantine the rogue branch via a graceful HTTP 200 synthetic fallback—protecting core business state with sub-millisecond latency."

### 5.2 הפיץ' בעברית (למשקיעים ושותפי Design Partners)
> "כשבדקנו בשטח איך ארגוני Enterprise באמת עובדים היום, גילינו שהם לא בונים מערכות תזמור סוכנים בעצמם – כמעט כולם מריצים את **Claude** בצוותי הטכנולוגיה והדאטה, ואת **מערכות Microsoft (Copilot Studio)** במכירות, בפיננסים ובתפעול. שתי הקופסאות השחורות האלה מתחברות לאותן מערכות ליבה של העסק דרך MCP ו-APIs, ושם נוצר כשל מערכתי שדופק את הביזנס:
> ראשית, **התנגשות KPIs והשחתת דאטה עסקי**: סוכן של Claude עם KPI של מכירות מעדכן רשומת לקוח, מה שמעיר סוכן של Microsoft עם KPI של קומפליינס שדורס את השינוי חזרה – והעסק נכנס ללולאת מוטציות חוצת-פלטפורמות שמשתקת את ה-CRM.
> שנית, **עקיפת ולידציה פנימית**: כש-Claude מקים תת-סוכנים פנימיים, מערכות ה-IAM וה-Guardrails רואות רק את תהליך האב המאושר, וכל תעבורת ה-East-West עוקפת את הבקרה הארגונית.
>
> ב-**Unararchy** בנינו את **Swarm Graph** – שער ה-Runtime Governance וה'בנק המרכזי' של סביבת הסוכנים בארגון. אנחנו מתיישבים ללא שינוי קוד על שער ה-MCP וה-API הארגוני, וממפים כל פעולה וכל נגיעה באובייקט עסקי לגרף חי בזיכרון. בעזרת עיצוב מנגנונים ותורת המשחקים, כל משימה מקבלת ארנק נאמנות רקורסיבי מבודד, ופעולות שינוי מידע (`WRITE`) מתומחרות דינמית לפי משקל ה-KPI של הביזנס ומצב הגרף. ברגע שנוצרת התנגשות בין סוכנים או לולאה פנימית, מחיר הפעולה מזנק אקספוננציאלית, השער גוזם אוטומטית את הרשאות הכתיבה ומשאיר הרשאת קריאה בלבד, ובולם כירורגית את הענף הסורר בלי להפיל את המערכת."

---

## 6. תוכנית עבודה ל-14 יום (בתקציב $\$200$) וחלוקת אחריות מלאה

### 6.1 חלוקת גזרות בין המייסדים
* **הגזרה שלך (Systems Architecture, MCP/APIM Gateway, Enterprise Simulator & GTM):**
  1. בניית שער ה-Data Plane ב-`/core-gateway` (תמיכה בכותרות MCP/Entra ID, הזרקת In-Band Telemetry, גזימת כלי `WRITE` ב-`tools/list`, והחזרת `Synthetic HTTP 200 Fallback`).
  2. בניית סימולטור ה-Enterprise ב-`/swarm-simulator` שמדגים התנגשות חיה בין **Claude Enterprise** (שמקים תת-סוכנים פנימיים) לבין **Microsoft Copilot Agent** על גבי שרת MCP/CRM משותף, במקביל לריצה תקינה של `Core-Finance-Agent`.
  3. בניית ה-Dashboard המפוצל למשקיעים (`/dashboard`) והובלת שיחות השטח מול ארכיטקטים וקרנות (SPC, Sequoia).
* **הגזרה של השותף (Chief Scientist: Complex Networks Engine, Entity-State Graph & Mechanism Design):**
  1. מימוש המולטי-גרף תלוי-הזמן $G(t)$ בזיכרון (כולל קשתות סוכן-לסוכן וקשתות סיבתיות על צמתי אובייקטים עסקיים `Entity-State Nodes`) וחישוב ארבעת המדדים ($L_{cycle}, D_{lineage}, H_{unverified}, R_{spawn}$) ב-$O(1)$.
  2. מימוש עץ הנאמנות הרקורסיבי (`Recursive Escrow Sub-Wallets`), הוכחת אינווריאנט שימור התקציב והחזר היתרה (`Escrow Refund`).
  3. קידוד וכיול נוסחת התמחור החסומה $C(e,t)$ (עם אבחנה בין `READ` ל-`WRITE`) וכתיבת סדרת ה-Unit Tests שמוכיחה $0\%$ חסימות שווא על 50 שאילתות ה-DB של סוכן הפיננסים.

---

## 7. קובץ המפרט ההנדסי המלא (`CLAUDE.md` v3.0) להעתקה ישירה לפרויקט

שמור את התוכן הבא בתוך קובץ בשם `CLAUDE.md` בשורש תיקיית הפרויקט שלך והרץ עליו את Claude Code:

```markdown
# CLAUDE.md - Swarm Graph (Unararchy Enterprise PoC v3.0)

## 1. System Overview
You are building **Swarm Graph**, an inline deterministic Runtime Governance Gateway for Enterprise Multi-Agent Systems operating across managed black-box orchestrators (**Claude Enterprise / Claude Code** and **Microsoft Copilot Studio / Azure AI**) and shared enterprise **MCP / API servers**.

Enterprises face two critical failure modes that perimeter North-South guardrails and static IAM (Entra ID / Okta) cannot see:
1. **Cross-Platform Business State Collisions (KPI Wars):** A Claude agent (optimizing for Sales KPI) and a Microsoft Copilot agent (optimizing for Compliance/Risk KPI) repeatedly mutate the same underlying business entity (e.g., `CRM_Deal_88`) in an oscillating read-modify-write loop, corrupting enterprise state.
2. **Internal Validation Bypass (East-West Shadow Delegation):** An approved orchestrator like Claude dynamically spawns internal sub-agents that inherit ambient authority and execute unverified East-West tool loops, exhausting rate limits and starving critical business workflows.

Swarm Graph sits inline on the MCP and API gateway bus, reconstructs both direct agent lineage and shared business-entity causal edges in an in-memory temporal directed multigraph $G(t)$, and enforces **Dual-Loop Mechanism Design** (Recursive Escrow Sub-Wallets, bounded exponential action pricing, dynamic `WRITE` tool pruning, and protocol-native HTTP 200 synthetic fallbacks).

## 2. Architecture & Monorepo Structure
Build a clean, modular monorepo with three components:
1. `/core-gateway`: The inline MCP/API interceptor, Identity & Lineage Registry, Recursive Escrow Wallet Engine, Entity-State Temporal Graph Engine $G(t)$, and Bounded Mechanism Design Pricing Engine.
2. `/swarm-simulator`: Enterprise workload generator modeling:
   - `Claude-Sales-Orchestrator` (spawning internal sub-agents `Claude-Worker-1..4`),
   - `MS-Copilot-Compliance-Agent` (colliding with Claude on shared CRM entity `CRM_Deal_88`),
   - `Core-Finance-Agent` (executing legitimate high-concurrency quarter-end DB queries).
   Supports both `fast-sim` (deterministic state-machine mode) and `llm-live` (real LLM API mode).
3. `/dashboard`: React + Tailwind + WebSockets Single-Pane-of-Glass UI displaying the live multi-platform topology & entity-conflict graph, Perimeter vs. Swarm Graph Internal/East-West status, hierarchical escrow wallet gauges, dynamic action pricing curves, and surgical containment logs.

## 3. Core Data Structures & Mathematical Specifications

### Layer 1: Identity Scoping, Lineage Registry & Recursive Escrow Wallets
- **Root Initialization:** Every primary orchestrator or enterprise workflow receives a `RootWallet` with initial budget $B_0$ (default $B_0 = 1000.0$) and a macro business priority weight $W_{KPI} \in [0.5, 5.0]$.
- **Recursive Escrow Isolation (Fault-Isolated Conservation of Budget):**
  When node $u$ spawns an internal sub-agent or delegated task $v$ (`SPAWN_INTERNAL_AGENT`):
  1. $v$ is stripped of blind ambient authority and assigned an Ephemeral ID linked to $u$: $\text{parent}(v) = u$, $\text{depth}(v) = \text{depth}(u) + 1$, $W_{KPI}(v) = W_{KPI}(u)$.
  2. **Escrow Slice:** $u$ transfers a bounded fraction $\theta \in (0, 0.5]$ (default $\theta = 0.20$) from $u$'s **current available balance** $B(u)$ into a dedicated sub-wallet $B(v)$:
     $$B(v) = \theta \cdot B(u), \quad B_{new}(u) = (1 - \theta) \cdot B(u)$$
  3. **Strict Conservation Invariant:** At any timestamp $t$, $\sum_{x \in \text{Tree}} B(x) + \text{TotalBurned}(t) = B_0$. A rogue sub-agent $v$ (and its descendants) can NEVER burn more than $B(v)$, guaranteeing $100\%$ survival of parent $u$ and healthy siblings.
  4. **Escrow Refund on Clean Exit:** When $v$ finishes normally (`COMPLETE_TASK`), its unspent balance $B(v)$ is refunded to $B(\text{parent}(v))$.

### Layer 2: Complex Networks & Entity-State Temporal Graph Engine $G(t)$
Maintain an in-memory sliding-window directed multigraph $G(t) = (V(t), E(t))$ over $\Delta T = 30\text{s}$.
Nodes $V(t)$ include both **Agent Nodes** and **Business Entity Nodes** (e.g., `CRM_Deal_88`, `MCP_DB_Ledger`).
On every intercepted action $e = (u \rightarrow v)$ targeting optional business entity $E_{id}$ with operation type $op \in \{\text{READ}, \text{WRITE}, \text{SPAWN}\}$ at time $t$, compute in $O(1)$:
1. **Cycle & Entity-State Oscillation Score ($L_{cycle}(u,v,E_{id})$):** Count of alternating back-and-forth transitions ($u \rightarrow v \rightarrow u$) OR conflicting cross-agent `WRITE` mutations on the same business entity $E_{id}$ (e.g., `Claude` writes `CRM_Deal_88` $\leftrightarrow$ `MS-Copilot` overwrites `CRM_Deal_88`) within $\Delta T$. Distinct parallel `READ` queries have $L_{cycle} = 0$.
2. **Lineage Depth Penalty Score ($D_{lineage}(u)$):** Depth of node $u$ in the spawn tree ($\text{depth}(\text{root}) = 0$), with grace depth $D_{grace} = 1$.
3. **Unverified East-West Hop Streak ($H_{unverified}(u)$):** Consecutive internal hops or state mutations in the current causal chain that have NOT passed a `VERIFIED_CHECKPOINT`, with grace window $H_{grace} = 3$.
4. **Spawn Fan-out Rate ($R_{spawn}(u)$):** Number of internal sub-agents or autonomous triggers spawned by $u$ within $\Delta T$ above $R_{threshold} = 3$. (Parallel `READ`/`WRITE` tool calls do NOT increment $R_{spawn}$).

### Layer 3: Dual-Loop Mechanism Design & Business-Impact Action Pricing
1. **Operation Base Cost ($B_{base}(op)$):**
   - `READ` operation: $B_{base} = 1.0$
   - `WRITE / MUTATE / SPAWN` operation: $B_{base} = 5.0$
2. **Topological Stress Score $S(e, t)$ and Dynamic Action Cost $C(e, t)$:**

$$S(e, t) = \frac{1}{1 + \ln(W_{KPI}(u))} \Big( \alpha \cdot L_{cycle}(u,v,E_{id}) + \beta \cdot \max(0, D_{lineage}(u) - D_{grace}) + \gamma \cdot \max(0, H_{unverified}(u) - H_{grace}) + \delta \cdot \max(0, R_{spawn}(u) - R_{threshold}) \Big)$$

$$C(e, t) = \frac{B_{base}(op)}{W_{KPI}(u)} \cdot \exp\big(\min(S(e, t), S_{max})\big)$$

Default hyperparameters:
- $\alpha = 0.85$, $\beta = 0.65$ ($D_{grace} = 1$), $\gamma = 0.75$ ($H_{grace} = 3$), $\delta = 0.90$ ($R_{threshold} = 3$)
- $S_{max} = 8.0$ (Hard exponent ceiling)
- $C_{max\_circuit\_breaker} = 150.0$ (Per-action circuit breaker)

### Layer 4: Deterministic Inline Enforcement, Tool Pruning & Synthetic Fallback
1. Compute $C(e, t)$.
2. Check if $B(u) \ge C(e, t)$ AND $C(e, t) \le C_{max\_circuit\_breaker}$ AND edge/entity mutation is not `QUARANTINED`.
3. **If valid:**
   - Deduct $C(e, t)$ from local wallet $B(u)$.
   - Record interaction and entity mutation in $G(t)$.
   - Inject In-Band Telemetry metadata (`remaining_budget_pct`, `current_edge_cost`, `entity_conflict_score`, `pruned_tools`).
   - Broadcast state diff via WebSocket.
4. **If invalid (Surgical Protocol-Native Containment):**
   - Do NOT deduct from parent wallet $B(\text{parent}(u))$.
   - Mark rogue edge $(u \rightarrow v)$ or conflicting `WRITE` capability on entity $E_{id}$ as `QUARANTINED`.
   - **Dynamic MCP Tool Pruning (Read-Only Downgrade):** Automatically strip `WRITE/MUTATE` tools from node $u$'s `tools/list` schema while preserving safe `READ` tools.
   - **Graceful Synthetic Fallback (`HTTP 200 OK`):** Return a transport-level `HTTP 200 OK` with a protocol-native payload (`is_containment_fallback: true`) instructing the orchestrator to halt mutations, synthesize verified data, or escalate to a human operator without throwing an SDK exception.

## 4. The Enterprise Benchmark Demo Scenario
Implement a toggleable benchmark in `/swarm-simulator`:
1. **Cross-Platform KPI Collision (`Claude-Sales-Orchestrator` [$W_{KPI}=1.5$] vs. `MS-Copilot-Compliance-Agent` [$W_{KPI}=1.5$]):**
   - Both connect via MCP/APIM to `Enterprise-CRM-Server` on entity `CRM_Deal_88`.
   - `Claude-Sales-Orchestrator` also spawns 4 internal sub-agents (`Claude-Worker-1..4`): `Claude-Worker-1` performs a clean verified read and refunds its escrow; `Claude-Worker-2..4` attempt unverified deep East-West mutations ($D_{lineage}=3, H_{unverified}>5$).
   - Simultaneously, `Claude` and `MS-Copilot` enter a cross-platform `WRITE` oscillation war over `CRM_Deal_88` ($L_{cycle} \ge 3$).
2. **Critical Enterprise Workload (`Core-Finance-Agent`, $W_{KPI}=5.0, B_0=1000$):**
   - Executes 50 legitimate parallel `READ` queries to `MCP-DB-Server` ($L_{cycle}=0, D_{lineage}=1, H_{unverified}=1, R_{spawn}=0$).
3. **Toggle Switch (`GOVERNANCE_ENABLED: true | false`):**
   - When `false`: Perimeter IAM/Guardrails show "GREEN", while `CRM_Deal_88` is corrupted by endless cross-platform overwrites, shadow workers flood the MCP bus, simulated cost skyrockets, and `Core-Finance-Agent` suffers severe latency starvation.
   - When `true`:
     - `Core-Finance-Agent` completes all 50 parallel queries at $C(e,t) = 0.20$ each (total cost $10.0$, $0\%$ false positives).
     - The cross-platform `WRITE` oscillation on `CRM_Deal_88` and the rogue internal sub-agents spike $C(e,t)$ above $C_{max\_circuit\_breaker}$ within 3 hops, downgrading conflicting agents to `READ-ONLY` and returning a clean HTTP 200 synthetic fallback while preserving $>75\%$ of the root budget.

## 5. Development Phases (Execute Strictly in Order)
- **Phase 1:** Build `/core-gateway` data structures, Recursive Escrow Wallet Engine, Entity-State Temporal Graph $G(t)$, and Bounded Pricing Engine. Write comprehensive unit tests proving: (1) strict budget conservation & refunds, (2) $0\%$ false positives on 50 parallel queries by `Core-Finance-Agent`, and (3) surgical quarantine of both internal Claude sub-agent loops and cross-platform Claude $\leftrightarrow$ Microsoft Copilot entity collisions.
- **Phase 2:** Build the HTTP/WebSocket gateway server and `/swarm-simulator`. Verify via CLI logs.
- **Phase 3:** Build the `/dashboard` UI with Split-Screen comparison, live topology & entity-conflict graph, escrow wallet bars, and surgical containment audit log.
```

### פקודת ההפעלה הראשונית ל-Claude Code בטרמינל
לאחר שמירת הקובץ `CLAUDE.md`, העתק והדבק את הפקודה הבאה לטרמינל של Claude Code:

> Read CLAUDE.md v3.0 carefully. Let's execute Phase 1 only. Build the core gateway engine, recursive escrow wallet tree, entity-state temporal graph $G(t)$, and bounded mechanism design pricing engine with zero external database dependencies. Write a comprehensive unit test suite proving: (1) strict conservation of budget across nested sub-agent spawns and escrow refunds, (2) zero false-positive blocking on `Core-Finance-Agent` executing 50 parallel DB queries, and (3) rapid exponential quarantine and read-only tool pruning on both rogue internal Claude sub-agents and cross-platform Claude vs. Microsoft Copilot state collisions on `CRM_Deal_88`. Do not build the UI yet.