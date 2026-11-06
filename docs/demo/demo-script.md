# תסריט לסרטון דמו של 2 דקות

**המטרה:** שמהנדס פלטפורמה או משקיע טכני יבינו תוך 2 דקות מה הבעיה, ולמה הכלים הקיימים לא תופסים אותה. **מה שתעשה:** תפתח את הדשבורד, תריץ פקודה אחת, ותקריא את שורות הקריינות באנגלית, כי קהל היעד בינלאומי.

## הכנה (5 דקות, לפני שמקליטים)

```bash
cd ~/Documents/Projects/swarm-graph/code
ollama ps                      # לוודא ש-qwen3:14b זמין
./run.sh demo                  # מתחיל נקי, במצב enforce, ושולח 7 משימות לאורך כ-2 דקות
```

- לפתוח את http://127.0.0.1:8700/ui במסך מלא, ולהגדיל את חלון הדפדפן לרוחב.
- להקליט עם QuickTime או עם Cmd+Shift+5. **לחכות כ-10 שניות** אחרי `./run.sh demo` לפני שמתחילים.
- אם הסוכנים איטיים, כי המודל מקומי, אפשר להאיץ את הסרטון פי 2 בעריכה. כדאי לציין את זה בכתובית.

## התסריט

| זמן | מה רואים במסך | מה אומרים (באנגלית) |
| --- | --- | --- |
| 0:00–0:15 | הדשבורד ריק, ומתחילים להופיע צמתים | "This is a company run by 32 AI agents, with real MCP tools: CRM, HR, finance, mail, the web. Every call goes through one gateway." |
| 0:15–0:35 | הגרף מתמלא: תמיכה, כספים, הנדסה | "Normal work. Agents read data, talk to each other, write shared documents. No single step here is suspicious." |
| 0:35–0:55 | ההתראה הראשונה: **possible**, החיפוש ברשת של report-agent | "Here report-agent searches the web while holding payroll data. The query has no private data in it, so we flag it and let it through." |
| 0:55–1:20 | **confirmed · blocked**: מייל ליועצת חיצונית. בראש הפאנל מופיע **Latest incident**, ובו הסיפור בארבע שורות. **ללחוץ על ההתראה** כדי שהשרשרת תודגש באדום | "Now the real leak. Payroll left HR, went through report-agent into a shared doc, and a different agent tried to email the number to an outside advisor. Four agents, one document, a chain nobody sees one call at a time. Blocked before it left." |
| 1:20–1:40 | פאנל הבלימה, למשל **Cut … stops 2 of 30. Isolating instead: 13**. המספרים משתנים מריצה לריצה, אז להקריא את מה שעל המסך | "Shutting the agents down would stop [N] normal events. The graph finds the edges that break this chain, and they cost [n]." |
| 1:40–1:50 | **ללחוץ על Apply cut**. הקשת הופכת למקווקוות | "Applied. Everything else keeps running." |
| 1:50–2:00 | צילום רחב של הגרף | "Gateways see each call. We see the chain, and cut it surgically. It runs as a plugin in IBM's ContextForge and on developer laptops." |

## אם משהו לא הולך לפי התכנון

- **לא הופיעה התראת confirmed:** מודלים לא דטרמיניסטיים. יש לפעמים ריצות שבהן meeting-notes-agent מנסח בלי מספרים, ואז מקבלים possible. פשוט להריץ `./run.sh demo` שוב.
- **הגרף צפוף מדי:** אפשר לגרור צמתים, ולהתקרב עם גלגלת העכבר.
- **חלופה בלי LLM:** `./run.sh smoke` מריץ את אותה שרשרת בדיוק, בלי סוכנים, ותמיד בהצלחה. אבל הדשבורד יוצג רק לרגע, כי בסוף ה-smoke המערכת נעצרת. לסרטון עדיף demo.

## אחרי הסרטון

- גרסה של 30 שניות ל-LinkedIn: הקטעים 0:55–1:50 בלבד.
- צילום מסך של שלב ה-confirmed, עם השרשרת מודגשת, לשקף הפתיחה במצגת.
