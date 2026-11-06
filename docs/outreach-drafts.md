# טיוטות לפנייה: לא נשלח כלום

**כל מה שכאן הוא טיוטה.** אתה מחליט למי, מתי, ואם בכלל. המטרה בשלב הזה היא **שיחות של 20 דקות** עם אנשים שבונים מערכות multi-agent, ולא מכירה. שאלה אחת שחשובה יותר מכל השאר: **"הייתם מתקינים את זה?"**

## איפה למצוא אותם

| ערוץ | למה שם | מה לחפש |
| --- | --- | --- |
| GitHub discussions ו-issues של [ContextForge](https://github.com/IBM/mcp-context-forge) | הם כבר מריצים gateway. התוסף שלנו הוא הוספה של שורה אחת | אנשים ששואלים על plugins, A2A, DLP, multi-agent |
| GitHub של Lasso MCP Gateway ושל agentgateway | אותו דבר: gateway פתוח עם plugins | issues על אבטחה ועל PII |
| קהילת A2A וה-AAIF (Linux Foundation) | מי שמריץ A2A בייצור | community calls, ו-adopters שמציגים שם |
| מחברי כתבות "multi-agent in production" | למשל [המאמר ב-InfoQ על SOC בגרעין 5G](https://www.infoq.com/articles/multi-agent-security-operations/) | מחברים ו-tech leads |
| LinkedIn | מהנדסי AI platform ו-SOC automation | "AI platform", "agentic", "MCP" בכותרת |
| קהילות בארץ | הכי קל להשיג שיחה | חברים, מפגשי AI ו-cyber, בוגרי 8200 שעובדים על פלטפורמות סוכנים |

## טיוטה 1: הודעה קצרה (LinkedIn או מייל) למהנדס פלטפורמה

> Hi {name}, I saw {their post / talk / repo} on running agents with {MCP/A2A}. I'm building a security layer for agent networks: it tracks private data across agents and shared docs, and blocks the multi-hop leak that per-call checks miss. It runs as a ContextForge plugin today.
>
> Could I get 20 minutes of your view? Not a sales pitch. I want to know if this problem is real for you, and what would make you install something like it. Here's a 2-minute demo: {link}

## טיוטה 2: הודעה בקהילה או ב-GitHub discussion (ContextForge)

> **Plugin: taint tracking across tools, A2A hops and shared docs**
>
> I built a cpex plugin that tracks sensitive data through `tool_post_invoke` and `agent_pre_invoke`, and blocks egress in `tool_pre_invoke` when the actual private values are in the payload. In a live 1.1.0 gateway it blocked an email carrying payroll data that had passed HR, then a shared doc, then another agent.
>
> Two questions for people running multi-agent setups on ContextForge:
> 1. Is cross-agent leakage something you worry about today, or later?
> 2. Would you rather have this as a plugin, or in a separate service?
>
> Code and test: {repo link, if you decide to make it public}

**שים לב:** ה-repo כרגע **פרטי**. הודעה ציבורית עם קישור תדרוש להחליט מה פותחים. אפשר לפתוח רק את התוסף ולהשאיר את השאר פרטי.

## טיוטה 3: עברית, לחברים או לאנשי קשר ישירים

> היי {שם}, אני בונה משהו בתחום אבטחה לרשתות של סוכני AI. הוא עוקב אחרי מידע רגיש שעובר בין סוכנים ומסמכים משותפים, וחוסם דליפה שמתפרסת על כמה צעדים, כזו שכלים שבודקים כל קריאה בנפרד לא רואים. יש לי דמו של 2 דקות.
>
> מכיר מישהו שמריץ אצלו כמה סוכנים בייצור? אשמח ל-20 דקות שיחה. לא מוכר כלום, רוצה להבין אם הבעיה אמיתית.

## שאלות לשיחה (20 דקות)

1. כמה סוכנים אתם מריצים היום, ואיך הם מדברים: MCP, A2A, framework פנימי?
2. איפה עובר המידע הרגיש? האם סוכנים כותבים לאחסון משותף שסוכנים אחרים קוראים ממנו?
3. מה קורה היום כשמשהו נראה חשוד? מי מחליט לעצור סוכן, ומה זה עולה?
4. יש לכם gateway? איזה? מי הבעלים שלו?
5. **הייתם מתקינים את זה בפיילוט? מה היה עוצר אתכם?**
6. מה היה גורם לכם לשלם על זה, ומי היה משלם?

## טיוטה 4: issue ל-Lasso על הבאג שמצאתי (אם תחליט)

זו פתיחה טבעית: תיקון אמיתי ל-repo שלהם, ובמקביל היכרות עם הצוות. כדי לפתוח issue או PR צריך חשבון GitHub ציבורי. ההחלטה שלך.

> **Blocked tool calls return an invalid CallToolResult (`outputs` instead of `content`)**
>
> In `mcp_gateway/gateway.py` (v1.2.1), when a guardrail blocks a call (`SanitizationError`), the handler returns `types.CallToolResult(outputs=[{"type": "error", ...}])`. `CallToolResult` has no `outputs` field, so the client gets a pydantic validation error instead of the policy message. The same pattern appears in the generic exception branch below it.
>
> Fix: `types.CallToolResult(content=[types.TextContent(type="text", text=f"Gateway policy violation: {se}")], isError=True)`.
>
> Also: 1.2.1 imports `mcp.server.fastmcp`, which MCP SDK 2.x removed. Installing with a current `mcp` fails at startup unless `mcp<2` is pinned.
>
> Found while writing a guardrail plugin that tracks sensitive data across servers in one session. Happy to send a PR.
