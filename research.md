# The test sets and the experiments

This page is for anyone writing about the results: the test sets, one row
for each experiment, and what limits the validity of the numbers.

What each idea was, and what came of it, is in
[experiments.md](experiments.md), in the row that section 2's column Row
names. [research_log.md](research_log.md) tells every experiment and trial
in full, with its tables and prompts, under its code (E5, T22).

---

## 1. The setting

- **Models.** `Qwen/Qwen3.8-27B-FP8` on vLLM, on 2 GPUs, and in four
  experiments `Qwen/Qwen4-35B-A3B` (8-bit weights). Section 3, point 1
  says which.
- **Development specs** (`specs/`). We developed the prompts on three small
  specs: `order` (Kiro EARS, with the blog's 2 conflicts), `auth_openspec`
  (a login spec in OpenSpec format, with 2 conflicts we planted) and
  `delete_property` (Kiro EARS, the blog's "remove the record" against
  "retain the record").
- **Evaluation sets** (`experiments/sets/`). Each of the first sets has 6
  specs in new domains. Each spec comes in a clean version and in versions
  with one planted defect (a few with two or three), so we know the right
  answer. From `eval20/` on, a set has 2 to 4 projects with changes. We
  wrote each set before a design change and used it once as a held-out
  test (a few twice; the table says which). Once we'd read its results it
  became development data, and by now they all are.
  `experiments/sets/README.md` says what the versions of each set plant;
  from `eval35/` on, the set's own `README.md` does.

  | Set | Versions | Planted | Held-out in |
  |---|---|---|---|
  | `eval/` | 21 | 16 conflicts, 3 ambiguities | E4, E5 |
  | `eval2/` | 30 | 12 conflicts, 12 ambiguities | E7 |
  | `eval3/` to `eval7/` | 24 each | 6 or 7 conflicts and 12 ambiguities each | E8 to E12 |
  | `eval8/` | 30 | 7 conflicts, 12 ambiguities, 6 gaps | E13 |
  | `eval9/` | 30 | 6 conflicts, 12 ambiguities, 6 gaps | E15 |
  | `eval10/` | 30 | 6 conflicts, 12 ambiguities, 6 gaps | E16 |
  | `eval11/` | 30 changes on 6 OpenSpec projects | 12 conflicts, 12 gaps | E17 |
  | `eval12/` | 36 | 12 conflicts said in other words, 12 ambiguities, 6 gaps | E18 |
  | `eval13/` | 36 changes on 6 OpenSpec projects, with removals | 6 conflicts, 12 gaps; 1 old conflict in each project | E19 |
  | `eval14/` | 36 changes on 6 OpenSpec projects | 18 conflicts, 12 gaps | development data (T69) |
  | `eval16/` | 24: 6 specs written like real tool specs, 14 scenarios each, most with two or three outcomes | 12 conflicts, 6 gaps | E24 |
  | `eval17/` | 24: 6 specs of that kind with states and codes in quotes that are not words | 12 conflicts, 6 gaps | E25 |
  | `real1/`, `real2/` | 2 x 16 archived changes of a real OpenSpec project, each against the spec files it touches | nothing: no known answer | E23, E24 |
  | `eval18/` | 30: 6 specs written like tool specs, 7 scenarios each | 6 conflicts, 6 gaps, 12 ambiguities | E26 |
  | `real3/` | the last 16 archived changes of that project that fit, laid out like `real1/` | nothing: no known answer | E26 |
  | `real4/` | 13 more changes of that project, each creating a new spec, with one scenario of ours added | 1 conflict in the planted version | E27 |
  | `eval19/` | 30: 6 specs with two scenarios whose conditions exclude each other by their meaning | 18 conflicts, 6 gaps | E28 |
  | `real5/` | the last 8 unused changes of that project that create a new spec, with one scenario of ours added | 1 conflict in the planted version | E28 |
  | `eval20/` | 16 changes on 4 OpenSpec projects about an assistant that calls tools | 8 conflicts; 8 changes that should give nothing | E29 |
  | `eval21/` | 12 changes on 4 more projects of that kind; every change adds examples | 8 conflicts; 4 changes that should give nothing | E30 |
  | `eval22/` | 12 changes on 4 more, each with a rule that a call needs an earlier approved call | 8 conflicts, 4 of them a chain of three rules; 4 changes where the demand only looks like the condition | E31 |
  | `eval23/` | 12 changes on 4 more, each also with a rule whose condition names two calls | 8 conflicts; 4 changes where the rule about two calls must not be taken for a rule about one | E32 |
  | `eval24/` | 12 changes on 4 more, with a rule whose condition names two calls and one whose condition names three | 8 conflicts; 4 changes that should give no conflict | E33 |
  | `eval25/` | 12 changes on 4 more, each of one rule about a fourth happening | 4 conflicts between two demands said in other words; 8 changes that only a guess about the system sets against a rule | E34 |
  | `eval26/` | 16 changes on 4 more, with the changes of `eval22/` and `eval23/` together | 8 conflicts; 8 changes that should give no conflict | E35 |
  | `eval27/` | 16 changes on 4 more, in the form of `eval26/` | 8 conflicts; 8 changes that should give no conflict | E36 |
  | `eval28/` | 20 changes on 4 more, each with a rule whose demand holds its restriction ("it never succeeds for an item that is held back") | 8 conflicts; 12 changes of one example that should give no conflict | E37 |
  | `eval29/` | 15 changes on 3 larger projects: four spec files, and a change that adds a workflow in a spec file of its own | 12 conflicts; 3 changes that should give no conflict | E38, E39 |
  | `eval30/` | 16 changes on 4 more, with rules about who makes a call and which token it carries | 8 conflicts; 8 changes that should give no conflict | E40 |
  | `eval31/` | 20 changes on 4 more, in the form of `eval28/` | 8 conflicts; 12 changes of one example that should give no conflict | development data (T69) |
  | `eval32/` | 24 changes on 4 more, in the form of `eval28/` | 12 conflicts; 12 changes of one example that should give no conflict | E42 |
  | `eval33/` | 24 changes on 4 projects with numbers: a budget of steps, and a cap on one tool | 12 conflicts; 12 changes that should give no conflict | E43 |
  | `eval35/` | 32 changes on 2 projects, each with a catalog of its code: ContentOps (the application of TestingTheAgents) and a herbarium, a small project of our own | 12 scenarios that demand what the code doesn't allow; 11 changes that the code allows, 6 that say what they alter in the code, 3 with a conflict of two scenarios | E48, E49 |
  | `eval36/` | 29 changes on ContentOps and on a second small project of our own, the office of a canal lock | 9 changes that bring a new tool, agent or setting; 6 that demand a thing which somebody may not use; 7 with a scenario over a budget, and each of the 7 again with numbers that fit | E50 |
  | `eval37/` | 21 changes on the 3 projects of `eval35/` and `eval36/`: the words in which a change says, or doesn't say, what it changes in the code | 13 changes with a planted scenario; 8 that say the code changes, with nothing to report | E51 |
  | `eval38/` | 27 changes on the same 3 projects, a kind for each of four repairs | 16 changes with a planted scenario against the code, 11 that should have no finding | E52 |
  | `eval40/` | 28 changes on the same 3 projects, a kind for each of four repairs | 19 changes with a planted scenario against the code, 9 that should have no finding | E54 |
  | `eval41/` | 24 changes on the same 3 projects: scenarios over a limit that their words don't name | 12 changes with such a scenario; 12 that should have no finding | E55 |
  | `eval42/` | 24 changes on the same 3 projects: scenarios over the limit of the one who makes the calls, which name another limit | 12 such scenarios; 12 that should have no finding | E56 |
  | `eval43/` | 24 changes on 4 projects about an assistant that calls tools, each with rules about the order of two calls in a run | 12 conflicts on the order alone; 12 changes that should give no conflict | E58 |
  | `order_dev/` | 18 changes on 3 more, in the form of `eval43/`; the third holds the case that brought the problem up, in its own words | 9 conflicts; 9 changes that should give no conflict | development data (E58) |
  | `eval44/` | 24 changes on 4 projects about an assistant that calls tools, each with rules about the order of two calls in a run, said in other words than in `eval43/` | 12 conflicts on the order alone; 12 changes that should give no conflict | E59 |
  | `eval45/` | 16 changes on 8 small OpenSpec projects: examples of values, each with an outcome of its own ("a file like `setup.exe` is rejected"), or "such as X" that means the whole kind | 4 conflicts on an example and 4 on a kind; 8 changes that should give no conflict | development data (E61) |
  | `mixed/` | 1 change on one larger project, 39 scenarios in four spec files; the change adds, rewrites, removes and renames at once | 3 conflicts, 3 gaps | E22 (it tests no design change) |
  | `size/` | 4 versions of one spec of 30 requirements | 2 conflicts, 1 gap | E13 |
  | `size2/` | 4 versions of one spec of 100 requirements | 2 conflicts, 1 gap | E14 (it measures size; no rule was set) |
  | mas-pipeline (a clone of the project, which isn't in this repository; commands.md, section 10) | 45 archived changes of a real agent system, each next to all the spec files of the commit before it; 41 of them again with one scenario of ours added | 25 contradictions that we listed by reading, in 13 changes; 1 conflict in each planted version | E62, E63 (the tool was frozen; they test no design change) |

- **A run** is the pipeline once on one spec version. The LLM answers
  differently each time, so we run every version several times (section 2
  says how many), and every number counts runs.

---

## 2. The experiments

Every experiment has a table (`.md`) and its raw runs (`.json`, with the
formalizations and the prompts) in `experiments/results/`, so you can
score it again without a GPU. A clone doesn't fetch the raw runs (2 GB):
see commands.md, section 8.

A row gives what we tested and the counts that decided. Size counts runs:
"2 x 48" is two rounds of 48 that the row compares. A round usually runs
each version 3 times. It's twice in `eval16/`, `eval17/` and `real3/` to
`real5/`, once in `real1/`, `real2/`, E57 and the older sets of E58, 5
times from E42 on, and 8 times for E5's development specs.

| | What | Size | Main result | Row |
|---|---|---|---|---|
| E1 | The same spec many times, 4 settings | 120 runs | Sampling finds ambiguity, not conflicts | 2.1 |
| E2 | Add-only facts (two rounds) | 240 runs | No finding lost, none wrong | 3.2 |
| E3 | The solver next to an LLM review | 120 runs | Each misses what the other finds | 8.3 |
| E4 | `eval/`, held-out, before links | 63 runs | 35 of 48 conflicts, no false alarm on clean specs | |
| E5 | `eval/`, held-out, and the development specs, with links | 87 runs | 44 of 48; `delete_property` 8 of 8 | 3.4 |
| E6 | `eval/` with the questions about a reading and a link | 63 runs | Ambiguities 2 → 5 of 9 | 6.2 |
| E7 | `eval2/`, held-out | 90 runs | 31 of 36 conflicts, 0 false alarms on clean specs | 2.4 |
| E8 | `eval3/`, held-out | 72 runs | 15 of 21 conflicts; the two-event mark | 2.4, 6.1, 6.2 |
| E9 | `eval4/`, held-out, with counted events | 72 runs | 21 of 21 conflicts, 0 false alarms | 1.5, 2.4, 6.1 |
| E10 | `eval5/`, held-out, with each rule's event, and facts tested against the rule's words | 72 runs | 11 of 18 conflicts (14 counting doubtful ones); counted failures are events in 72 of 72 runs | 1.5, 6.1 |
| E11 | `eval6/`, held-out, the design of E10 again | 72 runs | 15 of 18 conflicts; the 3 misses are "remove" against "keep" | |
| E12 | `eval7/`, held-out | 72 runs | 13 of 18 conflicts | |
| E13 | `eval8/`, held-out, with gaps asked for each event; and `size/` | 90 + 12 runs | 18 of 21 conflicts; planted gaps 0 → 18 of 18; the long spec 6 of 6 conflicts, solver stage 30 s → under 1 s | 5.2, 5.3 |
| E14 | `size2/`: the read answer up to 24576 tokens | 12 runs | read answer 16,799 tokens; 6 of 6 conflicts, the gap 3 of 3; solver stage 35 s | 1.6 |
| E15 | `eval9/`, held-out, with the parentheses repair of the facts vote (T19) | 90 runs | 18 of 18 conflicts, planted gaps 18 of 18. The repair added 17 facts, all bounds, and changed no finding. On the saved runs, one run of about 1,800 now finds its 3 planted conflicts | 3.8 |
| E16 | `eval10/`, held-out, with the doubtful mark on gaps (T20) | 90 runs | 18 of 18 conflicts and no other conflict at all; planted gaps 18 of 18; the mark set aside none of the 5 false gaps | 3.9 |
| E17 | `eval11/`, held-out: changes checked against the specs that exist (T21) | 90 runs | 36 of 36 planted conflicts, 36 of 36 planted gaps, nothing else reported about a change; the rules' labels came back in 90 of 90 runs | 7.1 |
| E18 | `eval12/`, held-out: conflicts said in other words, with the questions about pairs of outcomes (T22) | 108 runs | 34 of 36 conflicts (27 without the questions); 3 of 18 clean runs with a conflict that wasn't planted (0 without) | 4.1 |
| E19 | `eval13/`, held-out: changes with removals, and an old conflict (T23) | 108 runs | gaps opened by a removal 18 of 18; the old conflict never shown as the change's; 18 of 18 conflicts, 17 of 18 gaps of a dropped scenario | 7.2 |
| E22 | `mixed/`: one change that adds, rewrites, removes and renames at once | 3 runs | 9 of 9 planted conflicts and 9 of 9 planted gaps, nothing else about the change | |
| E23 | `real1/`: 16 archived changes of the OpenSpec tool's own repository | 16 runs | 5 runs stopped; 40% of the rules without an agreed translation; 29 conflicts about a change, 3 of them from the rules alone | |
| E24 | `eval16/` and `real2/`, held-out: a rule that demands nothing is rejected (T28) | 2 x 48 and 3 x 16 runs | real rules of no use 57% and 47% in two runs before, 44% after; in the runs that finished, planted conflicts 19 of 22 before, 19 of 20 after | 2.8 |
| E25 | `eval17/`, held-out: a symbol list with a name that isn't a word is repaired (T29) | 2 x 48 runs | runs that finish 7 of 48 before, 48 of 48 after; planted conflicts 22 of 24, gaps 10 of 12 | 1.8 |
| E26 | `eval18/` and `real3/`, held-out: the translations of a rule vote when they differ only in their symbols (T30) | 2 x 90 and 2 x 32 runs | real rules of no use to the checks 54% and 62% before, 28% and 36% after; `eval18/` finds the same both ways | 2.9 |
| E27 | `real4/`, held-out: a second read for the rules that got no symbol (T31) | 2 x 52 runs | rules of no use 17% and 16% before, 16% and 14% after; planted conflicts found 24 of 26 before, 22 of 26 after | 2.10 |
| E28 | `eval19/` and `real5/`, held-out: can the conditions of two rules that clash hold together? (T33) | 90 and 32 runs | conflicts that nobody planted 97 without, 19 with (`eval19/`), 63 and 56 (`real5/`); planted conflicts 48 of 54 and 6 of 16 both ways | 4.5 |
| E29 | `eval20/`, held-out: specs about the runs of an agent (T36, T37) | 2 x 48 and 108 runs | conflicts between rules about two calls of one run 0 of 12 before, 12 of 12 after; changes that should give nothing, with a conflict, 17 of 24 before and 0 of 24 after | 3.10, 4.3, 6.3, 6.8 |
| E30 | `eval21/`, held-out: every example of a conflict must describe its situation (T38) | 36 runs | changes that only add cases, with a conflict about them: 3 of 12 with one example being enough, 0 of 12 with every example | 6.4 |
| E31 | `eval22/`, held-out: does what one rule demands make another rule apply? (T39) | 36 runs | conflicts that are a chain of three rules 2 of 12 without, 12 of 12 with; examples that break a rule 0 of 12 and 12 of 12 | 4.7 |
| E32 | `eval23/`, held-out: in that question the other rule's condition is a statement to judge, not a given (T43) | 36 runs, 25 finished | a rule about two calls taken for a rule about one, with a conflict: 6 of 12 changes before and 0 of 12 after; chains 9 and 10 of 10 | 4.10 |
| E33 | `eval24/`, held-out: a rule that the read step returns once for each of its events is one rule (T45) | 2 x 36 runs | runs that finish 25 of 36 before, 36 of 36 after; conflicts with a rule about two calls 8 and 12 of 12 | 1.11 |
| E34 | `eval25/`, held-out: the question about two outcomes says what doesn't count (T46, T47) | 2 x 36 runs | conflicts said in other words 12 of 12 both times; changes that should give no conflict, with one, 5 of 24 before and 3 after | 4.3 |
| E35 | `eval26/`, held-out: the question whether a rule applies says which situations count (T47, T48) | 48 runs, 2 x 3 askings | planted conflicts found in 58 of 72 askings with the old words, 60 with the new form; questions with the same vote in three askings 22 and 39 of 46 | 4.10 |
| E36 | `eval27/`, held-out: with `--whole-run` the read step is told that a situation is a run (T49, T50) | 2 x 48 runs | symbols described as a moment 85 of 752 before, 0 of 723 after; chains of three rules 3 and 12 of 12 | 1.9 |
| E37 | `eval28/`, held-out: an example describes the situation of a conflict only if its own case can't happen with the other rules obeyed (T52, T53) | 60 runs | changes that should give no conflict, with one, 8 of 36 before and 1 of 36 after; examples that say their item is held back 9 and 8 of 12, so the first half of the rule set before the build isn't met | 6.5 |
| E38 | `eval29/`, held-out: up to 200 questions about two rules for a document, up from 40 (T55) | 45 runs of 38 or 39 rules | planted conflicts found in 33 of 36 runs either way, so the rule set before the build isn't met; 2 more conflicts that nobody planted with the higher limit | 4.11 |
| E39 | `eval29/`, held-out: a rule whose translation can never be obeyed is read again (T52, T56) | 2 x 45 runs | 7 of 9 such rules take a new translation; planted conflicts found in 35 of 36 runs, up from 33 | 2.11 |
| E40 | `eval30/`, held-out: do two rules that clash, each with a condition of its own, speak of the same thing? (T60) | 48 runs | changes that should give no conflict, with one, 13 of 24 without and 0 of 24 with; planted conflicts found 14 of 24 either way | 4.12 |
| E42 | `eval32/`, held-out: do two rules of a conflict clash as they are written? (T69) | 120 runs | planted conflicts found 57 of 60 either way; conflicts that nobody planted 1 without, 0 with. The rule is met; the gain on this set is one case | 4.14 |
| E43 | `eval33/`, held-out: the search tries the ends of a range, and the model is asked whether one count is a part of another (T70) | 2 x 120 runs | a range of calls that goes past a cap 0 of 20 before and 18 of 20 after; two counts that don't fit a budget together 0 and 14 of 20 | 4.17, 5.6 |
| E48 | `eval35/`, held-out: the model (Qwen4) writes the facts of a catalog from the comments of the code | 6 drafts | The rule is met | 8.6 |
| E49 | `eval35/`, held-out: one rule of a change against the code (`--catalog`), with Qwen4 | 160 runs | the planted scenario is reported as against the code in 36 of 60 runs; a change that the code allows has such a finding in 3 of 55 runs | 8.7 |
| E50 | `eval36/`, held-out: what a change brings with it isn't held against it, and our code compares what a rule counts with the limit (steps 63 and 64), with Qwen4 | 2 x 145 runs | a change that brings a new tool, agent or setting has a finding in 26 of 45 runs before and in 0 after; a scenario whose steps go over a budget is reported in 7 of 35 before and 24 after | 8.9, 8.10 |
| E51 | `eval37/`, held-out: a name that the change is said to alter is asked about again, alone (step 67), with Qwen3.8 and with Qwen4 | 4 x 105 runs | the planted scenario is reported in 8 of 65 runs before and 52 after with Qwen3.8, and in 24 before and 36 after with Qwen4 | 8.14 |
| E52 | `eval38/`, held-out: four repairs of the check against the code (steps 68 to 71) | 2 x 135 runs | a change that says nothing of the code: 9 of 30 runs before and 25 after; a limit raised not far enough 1 and 12 of 15; changes that should have no finding 1 and 3 of 55 runs with one. We amended one expected answer before reading the set's results | 8.17 to 8.20 |
| E54 | `eval40/`, held-out: three more repairs of the check against the code (steps 73, 75 and 76) | 3 x 140 runs | a hand-over that the code forbids, in a change that says nothing of the code, reported in 50 of 50 runs, up from 36; over the 140 runs, 15 gains and 1 loss | 8.22, 8.24, 8.25 |
| E55 | `eval41/`, held-out: the question about what a rule counts shows every limit of the catalog (step 77) | 2 x 120 runs | a scenario that goes over a limit which its words don't name is reported in 52 of 60 runs, up from 10; the 60 runs that should have no finding have none | 8.26 |
| E56 | `eval42/`, held-out: a count that too few of the 8 answers make is asked about again (step 78) | 2 x 120 runs | a scenario over the limit of the one who makes the calls, resting on that limit: 49 of 60 runs before and 58 after; the 60 runs that should have no finding have one in 0 before and 4 after | 8.28 |
| E57 | every set once with 8 answers and once with 4 (`--samples`, step 79); not held out | 2 x 1,056 runs | with 4 answers the model writes 46% fewer tokens and the rounds take 36% less time. 489 of 544 planted things are found, down from 491, and 12 of the 314 runs that should have no finding have one, up from 8 | 10.7 |
| E58 | `eval43/`, held-out: the order of two things in a run as a fact of its own (step 80) | 2 x 120 runs, and the older sets about runs once | right runs 99 of 120, up from 84; the earlier call made once, after the other, found in 17 of 20, up from 6; no conflict on the 60 runs that should give none, before or after. On the older sets about runs, once each: 210 planted things found where E57 found 206, and 3 wrong reports where 4 | 1.19 |
| E59 | `eval44/`, held-out: step 80 in other words and other trades | 2 x 120 runs | right runs 89 of 120 with step 80, as without it; the earlier call made once, after the other: 10 of 20, up from 6, with all of the gain in one project. A second solution measured in the same round didn't stay (experiments.md 5.10) | 1.19 |
| E60 | the spec of change names, in `real1/` and twice in `real4/`: two spellings of a name stay two values (step 82); not held out | 3 x 15 runs, and every saved spec read once | a conflict between two of its rules about a change name in 0 of 15 runs, down from 9; these rules left out or put to the author 43 of 210, down from 75. The rule asked for at most one in every run: 6 of 15. The planted conflict 5 of 5 before and after; two spellings merged in no other spec | 1.20 |
| E62 | mas-pipeline, a second real agent system, which we hadn't read; the tool frozen, no design tested | 82 runs of 41 planted changes, 21 full checks with a report (841 parts), 11 runs against the code | the planted contradiction reported in 51 of 82 runs. Of the 20 real contradictions in those full checks, listed before any run: 4 are reported as a plain conflict, 1 is inside a larger conflict, 3 are reported but marked doubtful, 9 are put to the author as an unclear rule, and 3 are missed. None of the other 273 reported conflicts is real. A document of more than about 7,500 tokens needs a wider server window, and the 3 full checks with the longest parts have no report: the solver took one part after the other | 8.29, 9.43 |
| E63 | the 3 full checks of mas-pipeline that had no report in E62, once more with the solver taking the parts side by side (step 83); no design tested | 3 full checks (178 parts) | one has its report after 10 hours and one after 37.5, past the 36 hours we'd set. The third was stopped at 36 hours: one of its parts would take about 13 days in the solver. The 3 listed contradictions in the two reports are each put to the author as an unclear rule, and none of the 14 other reported conflicts is real | 8.29, 9.43 |

The trials (T4 to T89, with gaps) ran between and after these experiments,
on data we'd already seen. research_log.md has them in order, with the
bugs that changed results (L1 to L11). E20, E21, E41, E44 to E47, E53 and
E61 tested what didn't stay, or other models: lines 7.3, 1.12, 7.6, 1.14
to 1.16, 1.18, 2.15 and 2.16 of experiments.md, in that order. A set
used only by them is marked development data (T69: the trial that used it
later).

To score a saved run again, see commands.md, section 8. For E1 to E3: `python
-m experiments.stability --rescore experiments/results/E3_refine.json`.

---

## 3. What limits validity

1. **One main model.** Every number except those of E48 to E51 comes from
   `Qwen/Qwen3.8-27B-FP8`, and we wrote and tried every prompt with it. So
   the numbers are those of the tool with Qwen, not of the method with any
   model. E48 to E50 come from `Qwen/Qwen4-35B-A3B`, and E51 from both.
   Qwen3.8 now does every step, including the facts of a catalog (T86).
   Over the five newest sets, with the code as it is now, it reports a
   planted scenario in 348 of 360 runs (E56).
2. **We wrote the specs that have a known answer, and planted the
   defects.** In all: eleven sets with 66 base specs (297 versions),
   eighteen specs written like tool specs (78 versions), two longer specs,
   six more specs with conditions that exclude each other (30 versions),
   nineteen OpenSpec projects with 103 changes, fifty-five projects about
   an assistant that calls tools, with 227 changes, and three projects with
   their code and 185 changes.
3. **Three real projects, and none is a clean test.** For the 69 changes of
   the OpenSpec tool's own repository, no answer is known, so we read 20 of
   the reported conflicts by hand. TestingTheAgents, an agent system, has an
   answer: the four reasons its authors give. But we developed the tool on
   it (steps 44 to 59), so it's no held-out test. mas-pipeline, a second
   agent system, is held out: the tool was frozen before it ran there (E62).
   But its answer is ours, not its authors': the contradictions that we
   listed by reading, and the ones we planted. And 1 of its 24 chosen full
   checks, with 2 of the 25 listed contradictions, has no report: one of
   its parts would take about 13 days in the solver (E63).
4. **A set is a test once or twice** (section 1). We wrote and committed
   each one before the change it tests, with the rule that decides. That
   makes 41 held-out tests, from 16 runs to a few hundred.
5. **The runs of one spec mostly agree**, so a number rests on fewer cases
   than it seems to. Of the 79 planted conflicts of ten held-out tests (E5,
   E7 to E13, E15, E16), 64 were found in all 3 of their runs, 7 in none,
   and 8 in some.
6. **Two known flaws in the sets.** An example in the read prompt came from
   the domain of a spec of `eval3/` (decision D4 of research_log.md). One
   clean spec, `shelter_clean` in `eval9/`, has a conflict that we didn't
   plan (E15).
7. **Not scored.** We didn't score the scenarios that a report shows, or
   whether the wording of a finding says what was proven. We checked both
   by hand on a few reports (L4, L5, L9).
8. **A saved run is scored with today's checks.** Scoring an old file again
   gives what today's code finds in its translations, not what the code of
   its time found. Temperature 0 doesn't make the read step repeatable on
   the server (L10).
