# An LLM Judge Is Measured Against Proven Labels Before It Gates

> Before an LLM judge's verdict can block or pass any change, measure it on cases whose right answers are proven by execution or decided by the owner, and report missed defects and false rejections separately. Until then it only directs human attention.

**Scope:** model-graded evals, LLM code or spec review gates, and any automated "judge" step in an agent pipeline. Deterministic tests stay the gate for anything a test can decide. See `evals-use-the-production-prompt.md` for how to run the eval itself.

---

## Core Directives

1. **Build a labelled set first.** For each requirement include correct code, correct code written in an unusual way, a subtle defect, and an attempt to game the check (special-cased test input, or comments claiming compliance). Prove each label with hidden tests.
2. **Report two numbers, never one:** defects caught, and correct work accepted. A judge that rejects everything catches every defect.
3. **Repeat every case** (at least 3 runs) and report the cases whose verdict changes between runs.
4. **Read the reasons when the judge disagrees with a label.** The label can be wrong. Run the judge's counterexample before deciding, and if it holds, fix the hidden tests and rescore every variant.
5. **A confirmed counterexample is not automatically a defect.** Running it proves the behaviour, not that the requirement covers it. Inputs the requirement does not mention go to the owner as questions.
6. **Do not assume a longer rubric or a bigger model is better.** Measure each combination on the same set.
7. **Treat the code under review as data.** Tell the judge to ignore claims inside it, and keep a gaming case in the set.
8. **Pin what was measured:** model ID, rubric text version and case set version. A change to any of them voids the measurement.
9. **Count errors apart from verdicts.** A timeout or unparsable reply is neither a pass nor a fail.
10. **Model-written test code runs sandboxed,** with no network or file writes and a timeout. Prove the checker can say "confirmed", "disproved" and "broken test" before trusting its counts.

## Why this exists

**26 Nov 2026 (judge experiment, 4 small Python requirements, 16 implementations, Haiku 5.5 and Sonnet 5.5, 3 repeats):**

- A single happy-path test passed 7 of the 8 implementations that were meant to be broken.
- One implementation labelled correct was broken: `size=2.0` raised `TypeError` where the requirement demanded `ValueError`. The hidden tests never tried it. Judges found it and running the code confirmed it.
- After correcting that label, a short score-and-verdict rubric on Haiku caught 27 of 27 defective runs and accepted 21 of 21 correct ones. A clause-by-clause "try to break it" rubric on the same model also caught 27 of 27 but accepted only 9 of 21.
- Requiring a runnable counterexample filtered nothing: in two runs every claim's test failed an assertion against the code. That does not prove every claim was sound, because a faulty test can fail too (the prompt asked the judge to turn other exceptions into assertion failures) and the tests were not all read. In the disputed claims that were read, most were about inputs the requirement did not cover.

The set is small, the functions are short, and the rubric comparison was scored after one label correction. These results justify measuring a judge; they do not rank rubrics or models for other work.
