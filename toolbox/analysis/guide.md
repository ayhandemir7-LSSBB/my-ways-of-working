# Analysis: numbers for a decision

**Use it** to compare groups, to find out whether a difference is real, and to answer "what should we do now?".

| File | Goes to | Packages |
| --- | --- | --- |
| `analysis.ipynb` | `notebooks/` | `pandas`, `scipy`, `matplotlib`, `ipykernel` |

It loads and checks the data, compares every pair, draws one chart and writes one page for the client. It runs at once with invented data.

## The way
1. **The question first**, with the decision behind it and what a wrong answer costs.
2. **Look at the data** before you calculate: what is a row, what is missing, what is impossible? Count what you take out and say why.
3. **Is it real?** Welch's t-test for means, Fisher's test for rates. Many comparisons at once need a correction, else luck finds something.
4. **Does it matter?** Read p together with the size of the effect. With hundreds of thousands of rows a tiny gap is "significant" and still not worth a euro.
5. **Is there enough data?** Say which gap you could not have seen.
6. **One chart per finding.** The title says the finding. Light background, names at the bars, at most five colours, red only for the problem.
7. **One page for the client:** recommendation, reason, how sure we are, what we do not know, the next step.

## Rules
- A formula may rank something first that hardly has data. Say so and suggest a small test.
- Costs and savings: state every assumption, give a careful, an expected and a high number, and the time until it pays back.
- Say for every number whether it is measured, calculated, estimated or invented.
- Numbers in the text come from the table by code, never typed by hand.
- Somebody else can run it: source with link and day, fixed start, files in `outputs/`.

## Tableau
For a dashboard that business people open themselves. Prepare the data in the notebook and save one clean table with plain column names, one row per thing. One screen answers one question: the main number at the top, then the reason, then the detail. Filters stand on one line. Keep the workbook as `.twbx`, so that the data are inside, and publish only invented or open data on Tableau Public.

## Done when
A person who knows the business has read the page and can say what to do on Monday.
