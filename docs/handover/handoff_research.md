# speccheck: research hand-off

Up to date on 2026-12-14. Quick, and only about the research: what is
measured, what is open, what to read. How to run things, the working rules
in full and where the data is are in `handover.md`, next to this note.
Every other file is named from the root of the repository.

## 1. The tool and the method, in short

- **The tool.** A local model (Qwen3.8-27B-FP8) writes each requirement of
  a spec as logic, the Z3 solver proves conflicts and gaps, and the model
  words the findings. It also checks an OpenSpec change against the specs
  that exist, and, with a catalog of the code of its project, against that
  code.
- **How a result is made.** We write specs with one planted defect each,
  so the right answer is known. A new test set is written and committed
  before the change it tests, together with the rule that decides whether
  the change stays. A set is a test once; afterwards it is development
  data.
- **So far:** 39 such tests. Every set up to `eval42/` has been read. The
  next new set is `eval43/`.

## 2. Where the results stand (with Qwen)

| What | Result |
|---|---|
| the two examples of the Kiro blog | both found |
| planted conflicts, the two newest sets of projects about an assistant that calls tools | 57 of 60 and 52 of 60; no change that should give nothing has a conflict |
| real OpenSpec changes with a conflict planted in them | found in 46 of 52 runs |
| conflicts that nobody planted, on real OpenSpec changes | 20 read by hand, none is a real contradiction |
| a real project of an agent system, whose authors give four reasons why one change cannot be built | all four found by one command for each change: three as contradictions of the specs, the fourth, which stands in a clause that the tool does not read, against the code (`--catalog`); three wrong findings on that change, none on the three others (T87) |
| a change that demands what the code of its project does not allow (`--catalog`, with a catalog whose facts the model wrote) | on the five newest sets, with the code as it is now: a planted demand is reported in 348 of 360 runs; a wrong finding in 9 of 260 runs of changes that should have none (E56) |
| unclear rules | one model finds about half of them |

## 3. Open research questions

1. **A second real project of an agent system**, as a test nobody has
   seen. The paper needs it. Ask the user before cloning one.
2. **What the code allows** (GUIDE.md 5.3). The model writes down what
   the comments of the code say, and the tool holds a change against it.
   Open: it sees only what the catalog shows (experiments.md 9.27), and a
   number that counts no calls, such as a toll, draws a count when the
   question names it (9.39).
3. **Known limits that no step is planned for:** the logic has no time;
   two runs on the same specs give two reports; the fourth reason of the
   real project is not found in the specs, only against the code. The full list is section 9 of
   `experiments.md`.

## 4. Waiting for the user

- Which of the questions of section 3 comes next.
- Whether 4 answers to every question become the default (`--samples 4`).
  In one run of every set they found about as much as 8, and the model
  wrote about half as many tokens; more clear rules got a question
  (experiments.md 10.7). 8 is the default, and every number was measured
  with it.

## 5. What to read, in this order

| File | For |
|---|---|
| `experiments.md` | everything that was tried: a row for each idea that stayed, one line for each that did not. Section 9 is the list of limits. **Look an idea up here before proposing it** |
| `research.md` | the test sets, one row for each experiment, and what limits the numbers (section 3) |
| `research_issues.md` | the problems in plain words, one real example each |
| `research_log.md` | the archive |
| `plan.md`, section 2 | what is next, and how a step is made |

## 6. State of the repository

- The repository is `unibuc-cs/speccheck` on GitHub, branch `main`.
- 184 tests pass, and the saved examples give the same findings offline.
- The newest check of the real project is in
  `experiments/TestingAgents/`. Its README gives the latest result, where
  the rules come from and how the documents hang together.
