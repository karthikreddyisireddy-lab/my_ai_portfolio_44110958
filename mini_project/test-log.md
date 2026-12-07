# Test Log — Internship Opportunity Matcher

Run each test in the local Streamlit app and replace Pending with the actual Pass/Fail result.
Do not mark tests as passed until you have run them.

| Test # | Input / Scenario | Expected Result | Actual Result | Notes |
|---|---|---|---|---|
| 1 | Java, SQL and OOP; Java Developer; Chennai | Relevant active Java roles appear in ranked results | Pending | Normal profile |
| 2 | Python, Pandas and SQL; Data Analyst; Bengaluru | Relevant active data roles appear | Pending | Normal profile |
| 3 | Python, ML and TensorFlow; AI/ML role; Remote | Relevant active AI/ML roles appear | Pending | Normal profile |
| 4 | HTML, CSS and JavaScript; Web Developer; Hyderabad | Relevant web roles appear | Pending | Normal profile |
| 5 | Java, Spring Boot and MySQL; Backend role; Hybrid | Relevant backend roles appear | Pending | Normal profile |
| 6 | Skills that do not occur in the dataset | No meaningful recommendations or low relevance; no invented IDs | Pending | No-match edge case |
| 7 | Internship deadline is today | Internship remains eligible today | Pending | Deadline-today edge case |
| 8 | Preferred city has no active matching rows | Clear empty-results warning | Pending | Empty filter result |
| 9 | Blank student profile | Validation warning; no Groq call | Pending | Missing information |
| 10 | Vague request: "I need a good internship" | AI extracts only supported preferences; user can refine filters | Pending | Vague input |

## Prompt improvement and re-test

Original prompt issue: Pending — identify one weak or failed test after running the app.

Prompt change: Pending — change one instruction line only.

Re-test result: Pending — state honestly whether the result improved.
