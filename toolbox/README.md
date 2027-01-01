# Toolbox

One folder per tool: a short guide and ready files. Most lessons in the guides come from finished projects.

- **At the kick-off** the project keeps only the folders it uses. The others are deleted.
- **The first card that uses a tool** moves its files to their place. Every guide says where that is. The guide stays here.
- **Later** an agent reads only `guide.md` of the tool that its card touches.

## Which tool for what

| The job | Take | Because |
| --- | --- | --- |
| Screens that people use | [gradio](gradio/guide.md) | Python and our own screens in one app |
| One clear question to an AI model | [ai_model](ai_model/guide.md) | One function, one cost limit, no agent needed |
| Fixed steps between apps, with a person who approves | [n8n](n8n/guide.md) | Ready nodes, and everybody can see the way on one canvas |
| Steps that go back, remember or wait for a person, inside Python | [langgraph](langgraph/guide.md) | The state is kept between the steps |
| Answers from many or long documents | [rag](rag/guide.md) | Few short texts? Choose them with a rule, that is simpler and safer |
| Is the new prompt or model really better? | [evaluation](evaluation/guide.md) | The same cases before and after, with LangSmith or without |
| Try something out, clean data, explain step by step | [notebooks](notebooks/guide.md) | In VS Code, with checks and undo |
| Is the difference real? Numbers for a decision | [analysis](analysis/guide.md) | Statistics, one chart, one page for the client. Tableau for dashboards |
| A table that people also open and change by hand | [airtable](airtable/guide.md) | |
| Private data of one app | [neon](neon/guide.md) | A real database, free to start |
| Reports and pages that people read | [notion](notion/guide.md) | |
| Put the app online | [docker_render](docker_render/guide.md) | Render, with Docker only when it has to be |
| Show it without a server and without real data | [demo_page](demo_page/guide.md) | The real screens on GitHub Pages |
| README, slides, video, questions and answers | [presenting](presenting/guide.md) | |

Two tools could do it? Take the one with fewer parts. Write the choice and the reason into the decision log.

## For every tool
- Keys live in `.env` on your computer (`app.py` loads it) and in the settings of the host or of n8n. Never in a file of the repo, never in a chat.
- Names, emails and notes of people go to another service only when the owner has said yes. `compliance/privacy_and_ai.md` names every service.
- Prices, free limits and model names change. Look them up at the kick-off and write down the day.
- Every outside service can fail. Decide before: does the app stop with a clear text, or does it go on without it?
