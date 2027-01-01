# n8n: workflows that connect apps

**Use it for** fixed steps between apps, with retries, alerts and a person who approves. **Not for** steps that go in circles (LangGraph) or heavy calculation (Python).

| File | What it does |
| --- | --- |
| `error_handler.json` | Every workflow that stops ends here: what, where, when, with a link. Alert and table are ready to switch on |
| `main_flow.json` | Request from the app, secret, check of the input, model with fixed fields, check by code, reply, log |

Both go into `n8n/` of your repo. They ran in n8n 2.50 on 1 January 2027, with a played model instead of OpenAI. Slack and Airtable are switched off in them and were not tested.

## Start
1. In n8n: Workflows > Import from file. First the error handler, then the main flow. The notes on the canvas say what to choose.
2. Press **Test by hand**, then **Publish**.
3. The app calls the address of the webhook with `POST` and the header `X-App-Secret`. Address and secret stand in `.env` as `N8N_URL` and `N8N_SECRET`.
4. After every change: publish, then export the file into `n8n/`. Take out ids of credentials, bases and workflows before the commit.

## Rules that saved hours
| Rule | Why |
| --- | --- |
| Publish after every change | Saving changes only the draft. The app calls the published version |
| A changed credential does not switch on Publish | Make a new credential, choose it, publish |
| All keys stay in n8n. The app knows only the address and the secret | The screen in front needs no AI key |
| One webhook per button: `POST`, header secret, "Respond to Webhook" | Without the secret the answer is 403 |
| Reply first, then write logs, pages and messages | A full table never costs the person the answer |
| Every run has a reference, `RUN-` and its number, in the reply and in the log | "It did not work" becomes one click |
| Three tries with three seconds for every node that calls a service | A short break of a service does not stop the run |
| Nodes that must work stop the run. Nodes that may fail go on ("Continue") | A hard failure reaches the error handler, a soft one stays small |
| The model is GPT-6 Luna with **Model Supports Reasoning** on and **Reasoning Effort** low. No temperature | OpenAI refuses a temperature when the model thinks. Without the switch n8n leaves the effort out |
| The model fills a schema with allowed words. Code checks the rest | n8n wants the fields inside `output`. An empty answer means that the model left it out |
| Wrong format? Open the model node and read the raw answer before you touch the prompt | The message of the parser seldom names the cause |
| A flow started by another flow cannot use "Respond to Webhook" | Let the webhook answer with the last node |
| "Execute Command" runs only on your own n8n: `NODES_EXCLUDE="[]" n8n start` | n8n Cloud does not have it |
| One note per part of the canvas. Change it with the rule | In a demo people read the notes first |

Research sources that worked: Tavily (web), OpenAlex (papers), GNews (news, two to four plain words, no quotes or signs).

## Done when
1. `python3 tests/run.py tools` finds no wrong connection, no id and no key in the file.
2. By hand, with the secret and without it, with an empty text: every answer is as expected.
3. You broke each important node once on purpose: the person saw a clear text, and the alert named the node.
