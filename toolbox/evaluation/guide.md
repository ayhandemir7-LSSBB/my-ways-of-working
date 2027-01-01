# Evaluation: is it really better?

**Use it** before and after every change of a prompt, a model or a rule. Without the same cases before and after, "better" is a feeling.

| File | Goes to |
| --- | --- |
| `golden_set.csv` | `data/`, real cases into `private/` |
| `evaluate.py` | the root of the repo. Change `answer()` so that it calls your app, and the path of the set |

`python evaluate.py "prompt v2"` prints the score, the score per kind and every mistake. With `LANGSMITH_API_KEY` in `.env` the run is also in LangSmith, where two versions stand side by side. **The texts of the cases go there too**, so real ones only with the owner's yes. Accounts in the EU also need `LANGSMITH_ENDPOINT`.

## The golden set
- 20 to 50 real cases with the right answer **and the reason**. A person writes them, never the model that is tested.
- Easy, hard and unclear ones, and some that the app must refuse.
- Every mistake from real use becomes a new case.
- Cases that helped to tune the prompt look better than new ones. Keep some aside and use them only for the final number.

## Compare
1. Change one thing: the prompt or the model, never both.
2. Same cases, same way to judge.
3. Look at the cost per right answer, not only at the score. In one study a bigger model went from 79% to 96% and cost five times more per right answer. A better prompt reached 88% for the same money.
4. Read the mistakes. Three mistakes of the same kind are a rule that is missing.
5. Write result, version and day into the decision log.

## When a model judges
- Code first: language, length, numbers, forbidden words, the right field. Only the rest needs a judge.
- The judge gets the rules, the right answer and one clear question: yes or no, with a reason. A score from 1 to 10 only in addition.
- Check the judge with answers you know are good or bad before you trust it. Compare it with a person from time to time.
- A confidence score of the model says little. In one study it hardly moved with the truth (r = 0.35), and two of five "high" answers were wrong.

## Done when
The pull request names the score before and after, the number of cases and what is still wrong.
