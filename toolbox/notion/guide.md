# Notion: pages that people read

**Use it for** reports, use cases and notes that others read in Notion anyway. **Not for** data an app needs to work (Neon or Airtable).

## Start
1. Make a page or a database by hand, with the exact columns and their types. Write them down in `docs/`.
2. In the settings of Notion make a connection of your own for this one project. Rights: insert and read content. No right to change or to see people, unless the card needs it.
3. **Share the page with the connection:** open it, then the three dots > Connections. Without this step every call says "object not found". This one cost the most time.
4. The secret goes into the credentials of n8n or into `.env`.

## With n8n
- One row or page per case, never one long page that grows.
- Write it **after** the reply to the person, with three tries and "Continue": a page that fails must not stop the run.
- Percent columns want a fraction: 0.85 shows as 85%.
- Short texts go into columns. A long report goes into the page itself, cut into blocks of at most 2,000 letters.
- Put the reference of the run into the page, so that it can be found in the log.

## Rules
- Before real data: who can open this page, also as a guest or with the public link?
- Reports about work show teams, not people. With fewer than five cases show no percentage.
- A page is a copy for readers. The truth stays in the database or the table.

## Done when
A test case shows up once, with all columns filled, and only the right people can open it.
