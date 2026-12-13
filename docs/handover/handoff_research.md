# speccheck: research hand-off

Written on 2026-12-03. Quick, and only about the research: what is
measured, what is open, what to read. How to run things, the working rules
in full and where the data is are in `handover.md`, next to this note.
Every other file is named from the root of the repository.

## 1. The tool and the method, in short

- **The tool.** A local model (Qwen3.8-27B-FP8) writes each requirement of
  a spec as logic, the Z3 solver proves conflicts and gaps, and the model
  words the findings. It also checks an OpenSpec change against the specs
  that exist.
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
| a change that demands what the code of its project does not allow (an option, with a catalog of the code that a model wrote; measured with Qwen4) | a planted demand is reported in 36 of 60 runs; a false finding in 3 of 55 runs of changes that are fine |
| unclear rules | one model finds about half of them |

## 3. Open research questions

1. **A second real project of an agent system**, as a test nobody has
   seen. The paper needs it. Ask the user before cloning one.
2. **What the code allows** (E48, E49; `research_issues.md`, entries 49 to
   52). A model writes down what the comments of the code say, and the
   tool holds a change against it. Open: it cannot count steps against a
   budget (3 of 15), it sees only what the catalog shows, and the problem
   of the real project that it was planned for turned out to be announced
   by the change itself.
3. **Known limits that no step is planned for:** the logic has no time;
   two runs on the same specs give two reports; the fourth reason of the
   real project is not found in the specs, only against the code. The full list is section 9 of
   `experiments.md`.

## 4. Waiting for the user

- Which of the questions of section 3 comes next.

(Until 2026-12-04 this list also named edits in `speccheck/formalize.py`
that were in no commit. The user committed them, and the one slip among
them, a stray space in the translation prompt, was taken out.)

## 5. What to read, in this order

| File | For |
|---|---|
| `experiments.md` | everything that was tried: a row for each idea that stayed, one line for each that did not. Section 9 is the list of limits. **Look an idea up here before proposing it** |
| `research.md` | the test sets, one row for each experiment, and what limits the numbers (section 3) |
| `research_issues.md` | the problems in plain words, one real example each |
| `research_log.md` | the archive |
| `plan.md`, section 2 | what is next, and how a step is made |

## 6. State of the repository

- GitHub (`unibuc-cs/speccheck`, `main`) has everything up to 2026-12-06.
  The commits of 2026-12-09 (knowledge of the code) are local, and are
  pushed when the user asks.
- 177 tests pass, and the saved examples give the same findings offline.
- New on 2026-12-04: the newest check of the real project is in the
  repository, `experiments/TestingAgents/`. Its README gives the latest
  result, where the rules come from and how the documents hang together.
