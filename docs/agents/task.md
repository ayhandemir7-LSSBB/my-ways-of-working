# Task format

For every task that one agent gives to another. At most 25 lines, no history, no "see above".

```
Card: NEWS-03, part 1 of 2
Goal: one sentence that says what is true afterwards
Read: backend/news.py, specs/NEWS-03_filter.md
Change: backend/news.py, tests/test_news.py. Nothing else
Rules: only those that matter for this task
Check: python3 tests/run.py news
Report: changed files, result of the check, open points. At most 10 lines
```

- **Goal:** the result, not the way.
- **Read:** files or sections by name. The agent reads nothing else unless a file points to it.
- **Change:** the only files the agent may touch.
- **Rules:** the agent does not know the talk with the owner. What it must not get wrong belongs here.
- **Stuck** after three real attempts: the report starts with BLOCKED and says what was tried and what is missing.
