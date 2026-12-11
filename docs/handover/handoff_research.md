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
- **So far:** 38 such tests. Every set up to `eval35/` has been read. The
  next new set is `eval36/`.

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

## 3. New on 2026-12-03: two other models, and one step that failed

Each model did every step with nothing changed for it. Planted conflicts
found, doubtful findings set aside:

| | Qwen | second model (`next-70b`) | third model (`gpt-oss-120b`) |
|---|---|---|---|
| four older sets, 162 planted | 147 | 29 | 90 |
| the same, doubtful ones counted too | 153 | 53 | 130 |
| the new set `eval34/`, 72 planted | 64 | 23 | 38 |
| clean versions that get a conflict, older sets | 1 of 72 | 0 of 72 | 2 of 72 |

1. **The numbers are those of the tool with Qwen, not of the method with
   any model.** What decides is the first step, where the model lists the
   rules and the names.
2. **The second model copies the wrong line.** Under "A run SHALL sound
   the horn rarely" the scenario says "at most 12 times". It copies the
   sentence, and the 12 is gone. Its translations also use names that it
   did not list, and such a rule is thrown out.
3. **The third model follows the first step, and loses 40 of 162 to one
   thing.** "WHEN an air show is taking place THEN ... does not clear any
   pilot for launch" against "WHEN a pilot asks for a launch AND the winch
   is free THEN the system clears the pilot for launch". Qwen lists "an
   air show is taking place" as a state. The third model lists it as an
   event, something that happens at one moment. The conflict then needs
   two events in one moment, and the tool sets it aside as doubtful.
4. **A repair of the first step was tried and taken out** (step 60). It
   took the words of a rule from the document, and read a rule again whose
   translations used names that were not listed. With it the second model
   finds 34 of 72 on `eval34/`, where 23. The rule written before asked
   for 15 more, so the step is not in the tool (its code is in commit
   `3b76024`). For Qwen and for the third model it changed nothing.

## 4. Open research questions

1. **A state that is said with WHEN is listed as an event.** It is what
   both other models lose most to. On `eval34/` it holds back 27 of the 72
   planted conflicts for the third model and 4 for Qwen; for the second
   model 8, and 13 once the step that was tried had repaired its rules. A
   step for it would be about the list of symbols, or about the mark "two
   events in one moment". It needs a new set first. Not agreed.
2. **A fourth model, measured on 2026-12-09** (E47): `Qwen/Qwen4-35B-A3B`,
   which the user asked for, with nothing changed for it: 118 of 162,
   where Qwen3.8 has 147. 25 of the 44 that are missing were found and set
   aside, by the cause of item 1. `google/gemma-4-31B-it` was the
   candidate before it. It is not downloaded (about 62 GB from Hugging
   Face), and a download needs the user's yes.
3. **A second real project of an agent system**, as a test nobody has
   seen. The paper needs it. Ask the user before cloning one.
4. **What the code allows** (E48, E49; `research_issues.md`, entries 49 to
   52). A model writes down what the comments of the code say, and the
   tool holds a change against it. Open: it cannot count steps against a
   budget (3 of 15), it sees only what the catalog shows, and the problem
   of the real project that it was planned for turned out to be announced
   by the change itself.
5. **Known limits that no step is planned for:** the logic has no time;
   two runs on the same specs give two reports; the fourth reason of the
   real project is not found in the specs (tried in several forms, all
   closed), only against the code. The full list is section 9 of
   `experiments.md`.

## 5. Waiting for the user

- Does step 60 stay out? It missed its rule, but its gains were larger
  than its losses (11 more conflicts and 7 more gaps with the second
  model; one false alarm in 24 clean runs).
- The download of Gemma 4 31B: yes or no.
- Which of the questions of section 4 comes next.

(Until 2026-12-04 this list also named edits in `speccheck/formalize.py`
that were in no commit. The user committed them, and the one slip among
them, a stray space in the translation prompt, was taken out.)

## 6. What to read, in this order

| File | For |
|---|---|
| `experiments.md` | everything that was tried, one row for each idea, and why it stayed or went. Rows 1.14 to 1.16 and 2.14 are today's. Section 9 is the list of limits. **Look an idea up here before proposing it** |
| `research.md` | the test sets, one row for each experiment, and what limits the numbers (section 3) |
| `research_issues.md` | the problems in plain words, one real example each. Entries 44 to 46 are the other models |
| `research_log.md` | the archive. Today's entries: E44, E45, T73, E46 |
| `plan.md`, section 2 | what is next, and how a step is made |

## 7. State of the repository

- GitHub (`unibuc-cs/speccheck`, `main`) has everything up to 2026-12-06.
  The commits of 2026-12-09 (knowledge of the code) are local, and are
  pushed when the user asks.
- Without `--catalog` the code under `speccheck/` does what it did before
  2026-12-03: the step that failed is out. 174 tests pass, and the 12 saved examples give the
  same findings offline.
- New on 2026-12-04: the newest check of the real project is in the
  repository, `experiments/TestingAgents/`. Its README gives the latest
  result, where the rules come from and how the documents hang together.
