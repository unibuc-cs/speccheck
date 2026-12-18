# speccheck: research hand-off

Up to date on 2026-12-17. Quick, and only about the research: what is
measured and what is open. What to read and the working rules are in
`handoff_prompt.md`, the state and where the data is in `handover.md`,
both next to this note. Every other file is named from the root of the
repository.

## 1. How a result is made

We write specs with one planted defect each, so the right answer is known.
A new test set is written and committed before the design of the tool
that it tests, together with the rule that decides whether that design
stays (for example: in the 60 runs with a planted defect, it gains at
least 3 more than it loses). A set is a test once, a few twice;
afterwards it is development data. Every set up to `eval42/` has been
used; research.md, section 3, point 4, counts the tests.

## 2. Where the results stand (with Qwen)

One table of five lines: README.md, "Where the project stands". Each line
says what is found of what was planted or known, and what is reported
falsely. Not in that table: of the unclear rules, one model finds about half
(experiments.md 9.3). Each experiment has a row in research.md; its
section 3 says what limits the numbers.

## 3. What is open

What is next, and what waits for the user's yes, is told in section 2 of
plan.md. No step is agreed for these limits:

1. **What the code allows** (GUIDE.md 5.3). The model writes down what
   the comments of the code say, and the tool holds a change against it.
   A mark of the code reaches the check only if the project's script
   writes it into the catalog as a connection (experiments.md 9.27). And a
   number of the code that is a price is counted against as if it counted
   calls: three tolls of 12 are reported as 36 against the toll of 12
   (experiments.md 9.39).
2. **The logic has no time** (experiments.md 9.23), and two runs on the
   same specs give two reports (experiments.md 9.20).
3. **The clause under a scenario is not read**, only its WHEN and THEN
   lines. So the hand-over between two specialists of the real project is
   found against the code only (experiments.md 8.2).

The full list is section 9 of experiments.md.
