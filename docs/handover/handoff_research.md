# speccheck: research hand-off

Up to date on 2026-12-17. This note covers only the research: what's
measured and what's open. `handoff_prompt.md` says what to read and gives
the working rules, and `handover.md` gives the state and where the data
is. Both sit next to this note. Every other path starts at the root of the
repository.

## 1. How a result is made

We write specs with one planted defect each, so we know the right answer.
We write and commit a new test set before the design it tests, together
with the rule that decides whether that design stays. For example, the
design stays if it gains at least 3 more than it loses in the 60 runs with
a planted defect. A set is a test once (a few twice), and after that it's
development data. Every set up to `eval42/` has been used, and research.md,
section 3, point 4, counts the tests.

## 2. Where the results stand (with Qwen)

They're in one table of five lines: README.md, "Where the project stands".
Each line says how much of what was planted or known the tool finds, and
what it reports falsely. Not in that table: one model finds about half of
the unclear rules (experiments.md 9.3). Each experiment has a row in
research.md, and its section 3 says what limits the numbers.

## 3. What is open

What's next, and what waits for the user's yes, is in section 2 of
plan.md. No step has been agreed for these limits:

1. **What the code allows** (GUIDE.md 5.3). The model writes down what
   the code's comments say, and the tool holds a change against that. A
   mark in the code reaches the check only if the project's script writes
   it into the catalog as a connection (experiments.md 9.27). And when a
   number in the code is a price, the tool counts against it as if it
   counted calls: three tolls of 12 are reported as 36 against the toll of
   12 (experiments.md 9.39).
2. **The logic has no time** (experiments.md 9.23), and two runs on the
   same specs give two reports (experiments.md 9.20).
3. **The clause under a scenario is not read**, only its WHEN and THEN
   lines. So the tool finds the hand-over between two specialists of the
   real project only against the code (experiments.md 8.2).

The full list is in section 9 of experiments.md.
