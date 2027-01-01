# Performance: time, computing power and tokens

Every rule here was measured on a real project, [Career Desk](https://github.com/ayhandemir7-LSSBB/CareerDesk), on 1 January 2027, the ones about sessions, the reviewer and the limit of steps while this repo was made and tried out.

| Rule | What the measurement showed |
| --- | --- |
| GitHub checks a pull request once, and main after the merge. A newer push stops the older run | 73 of 193 runs had tested the same commit twice |
| Run only the checks of the part you change. Everything once before the push | 1 to 5 seconds instead of 27 |
| Run the checks side by side and keep one processor free | Using all of them was slower |
| Install with `uv` | 14 seconds became 3 to 8 |
| Read the log of every setup step once | One step installed a font that was already there, for 22 minutes in 193 runs |
| Deploy only when a file of the live app changed | 6 of 66 deploys brought the same app online again |
| Do not wait for checks that main has already passed | In 43 of 45 merges main was exactly the tested version |
| Tests never wait for a pretended delay | Skipping such waits and other brakes made the checks 23% faster |
| Read the section you need, not the whole file | One long README was about 9,700 tokens |
| A fresh session for every card. Board, specs and decisions hold what the next one needs | In one long session 97% of 18.7 million tokens were the same text, read again with every step |
| One reviewer per card, with the plan and the list of files | It found ten real mistakes that 39 green checks had missed, for 124,000 tokens and in less than four minutes |
| Every agent has a limit of steps | A builder without one made 108 steps, 336,000 tokens in 51 minutes. With a limit of 50 the next two stayed at about 215,000 tokens and 30 minutes. That is still above the goal of 150,000, so cut tasks small |
| Few agents with enough work each | 16 small agents used 1.76 million tokens. One that made only two calls still used 101,000 |

## Before you make something faster
1. Measure first. The part that looks slow is often not the slow one.
2. Change one thing.
3. Compare old and new on the same machine, in turn, several times. GitHub's machines differ by up to half in speed.
4. Show that the result is the same: same numbers, same checks, same errors found.
5. No clear gain? Take it back. Every extra line has to earn its place.

## Is a deploy needed?
```bash
git diff --name-only <live commit> origin/main -- app.py backend frontend requirements.txt
```
No output means no deploy. Add the other files that your live app uses.
