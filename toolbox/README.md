# Toolbox

One folder per tool: a short guide and ready files. Most lessons in the guides come from finished projects.

- **At the kick-off** the project keeps only the folders it uses: `python3 toolbox/keep.py gradio neon` deletes all others.
- **The first card that uses a tool** moves its files to their place. Every guide says where that is. The guide stays here.
- **Later** an agent reads only `guide.md` of the tool that its card touches. A tool is needed that is not here any more? Copy its folder and its rows from the [template](https://github.com/ayhandemir7-LSSBB/my-ways-of-working/tree/main/toolbox).

## Which tool for what

| The job | Take | Because |
| --- | --- | --- |
| Three looks to choose from, at the kick-off | [looks](looks/guide.md) | One command draws and measures them |
| Screens that people use | [gradio](gradio/guide.md) | Python and our own screens in one app |
| One clear question to an AI model | [ai_model](ai_model/guide.md) | One function, one cost limit, no agent needed |
| Fixed steps between apps, with a person who approves | [n8n](n8n/guide.md) | Ready nodes, and everybody can see the way on one canvas |
| Steps that go back, remember or wait for a person, inside Python | [langgraph](langgraph/guide.md) | The state is kept between the steps |
| Answers from many or long documents | [rag](rag/guide.md) | Few short texts? Choose them with a rule, that is simpler and safer |
| Is the new prompt or model really better? | [evaluation](evaluation/guide.md) | The same cases before and after, with LangSmith or without |
| Try something out, clean data, explain step by step | [notebooks](notebooks/guide.md) | In VS Code, with checks and undo |
| Is the difference real? Numbers for a decision | [analysis](analysis/guide.md) | Statistics, one chart, one page for the client. Tableau for dashboards |
| Keep the data of an app | [neon](neon/guide.md) | A real database, free to start, also in Frankfurt. Airtable is the second choice |
| A list that people also open and change by hand | [airtable](airtable/guide.md) | Like a spreadsheet. It can also keep the data of a small app |
| Reports and pages that people read | [notion](notion/guide.md) | |
| Put the app online | [docker_render](docker_render/guide.md) | Render, with Docker only when it has to be |
| Show it without a server and without real data | [demo_page](demo_page/guide.md) | The real screens on GitHub Pages |
| README, slides, video, questions and answers | [presenting](presenting/guide.md) | |

Two tools could do it? Take the one with fewer parts. Write the choice and the reason into the decision log.

## What they cost
Looked up on 1 January 2027. Older than three months? Look again before you plan with it.

| Tool | Free | The next step | Look here |
| --- | --- | --- | --- |
| [docker_render](docker_render/guide.md) | 750 hours a month, enough for one app. It sleeps after 15 quiet minutes and needs about a minute to wake up. Files are lost | From 7 $ a month it stays awake | [render.com](https://render.com/pricing) |
| [neon](neon/guide.md) | 1 GB and 100 computing hours a month for each project | You pay what you use: 0.106 $ for a computing hour | [neon.com](https://neon.com/pricing) |
| [n8n](n8n/guide.md) | On your own computer or server, without a limit | From 20 € a month, paid for a year, for 2,500 runs | [n8n.io](https://n8n.io/pricing) |
| [airtable](airtable/guide.md) | 1,000 rows in a base and 1,000 requests of your code a month | 20 $ a month for each person, paid for a year | [airtable.com](https://airtable.com/pricing) |
| [notion](notion/guide.md) | For one person. New workspaces have a limit of 5,000 blocks, with two or more people 1,000 | From 10 $ a month for each person | [notion.com](https://www.notion.com/pricing) |
| [ai_model](ai_model/guide.md) | | GPT-6 Luna of OpenAI, the standard here: 0.10 $ for a million tokens in, 0.50 $ out | [openai.com](https://developers.openai.com/api/docs/models/gpt-6-luna) |
| [rag](rag/guide.md) | Pinecone: 2 GB | 20 $ a month | [pinecone.io](https://www.pinecone.io/pricing/) |
| [evaluation](evaluation/guide.md) | LangSmith: one person, 5,000 traces a month | 39 $ a month for each person | [langchain.com](https://www.langchain.com/pricing) |

GitHub: in a public repo the checks are free. In a private one 12 $ of computing a month are included, and a demo page needs a public repo ([plans](https://docs.github.com/en/get-started/learning-about-github/githubs-plans)).

## For every tool
- Keys live in `.env` on your computer (`app.py` loads it) and in the settings of the service that runs it. Never in a file of the repo, never in a chat.
- Names, emails and notes of people go to another service only when the owner has said yes. `compliance/privacy_and_ai.md` names every service.
- Every outside service can fail. Decide before: does the app stop with a clear text, or does it go on without it?
