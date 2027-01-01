# Testing

```bash
python3 tests/run.py app     # while you work: only the part you change
python3 tests/run.py design  # after a change of a screen: measures all screens, pictures in outputs/look/
python3 tests/run.py         # once before the push: everything
```

## A good test
- **It can fail.** Break the code on purpose once and watch the test turn red. A test that stays green is useless.
- It checks what a person notices: a wrong number, a missing row, private data that leaks, a screen that does not open.
- Its name says what must be true, so that a red test explains itself.
- It uses invented data only.

## Write it when
- Rules, money and dates: the test first, then the code.
- A bug: first a test that fails because of the bug, then the fix.
- A screen: `tests/test_design.py` finds new tabs by itself and measures them. Write one more test for the main path. Then look at the pictures yourself.

## Do not write
- Tests of Gradio, Python or another library. Test only our own part.
- The same check a second time in another file.
- A test that a removed feature is still gone.
- A test of words that may change any day.

## Keep them fast
- Never wait for a fixed time. Wait until something is there.
- Skip pretended delays, and replace slow things such as password hashing or the internet. One test keeps the real thing.
- New slow file? Name it in `ALONE` in `tests/run.py`, so that it runs next to the others.

## When a test is red
- Find the cause. Never just run it again: a test that is sometimes red is a bug in the test or in the code.
- Never weaken a test to get it green. If the rule changed, say so in the pull request.

## Once in a while
Prove that the tests still notice mistakes: put small errors into the code, one at a time, and count how many the tests find. Before you delete a test, show that the others find the same errors without it.
