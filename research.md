# The test sets and the experiments

For someone who writes about the results: which test sets there are, one
row for each experiment, and what limits the validity of the numbers.

What each idea was and what came of it is in
[experiments.md](experiments.md), one row for each. Every experiment and
trial in full, with its tables and prompts, is in
[research_log.md](research_log.md) under the code of its row here (E5,
T22).

---

## 1. The setting

- **Models.** One local model does all the work: `Qwen/Qwen3.8-27B-FP8` on
  vLLM, on 2 GPUs. Three experiments of the check against the code were
  run with another, `Qwen/Qwen4-35B-A3B` (8-bit weights): E48 to E50; E51
  was run with both. Every other experiment is Qwen3.8's alone.
- **Development specs** (`specs/`). The prompts were developed on three small
  specs: `order` (Kiro EARS, the blog's 2 conflicts), `auth_openspec` (a login
  spec in OpenSpec format, 2 conflicts planted by us) and `delete_property`
  (Kiro EARS, the blog's "remove the record" against "retain the record").
- **Evaluation sets** (`experiments/sets/`). Each of the first sets has 6
  specs in new domains, each in a clean version and in versions with one
  planted defect, so the right answer is known. From `eval20/` on, a set
  has 3 or 4 projects with changes. A set was written before a design
  change and used as a held-out test, nearly always once (the table says
  where twice). After its results were read it became development
  data, and all of them are development data now. What the versions of
  each set plant is told in `experiments/sets/README.md`, and from
  `eval35/` on in the `README.md` of the set's folder.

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
  | `eval16/` | 6 specs written like real tool specs, 14 scenarios with two or three outcomes each | 2 conflicts, 1 gap | E24 |
  | `eval17/` | 6 specs of that kind with states and codes in quotes that are not words | 2 conflicts, 1 gap | E25 |
  | `real1/`, `real2/` | 2 x 16 archived changes of a real OpenSpec project, each against the spec files it touches | nothing: no known answer | E23, E24 |
  | `eval18/` | 6 specs written like tool specs, 7 scenarios each | 1 conflict, 1 gap, 2 ambiguities | E26 |
  | `real3/` | the last 16 archived changes of that project that fit, laid out like `real1/` | nothing: no known answer | E26 |
  | `real4/` | 13 more changes of that project, each creating a new spec; each also with one scenario of ours added | 1 conflict in the planted version | E27 |
  | `eval19/` | 6 specs with two scenarios whose conditions exclude each other by their meaning | 3 conflicts, 1 gap | E28 |
  | `real5/` | the last 8 unused changes of that project that create a new spec, each with one scenario of ours added | 1 conflict in the planted version | E28 |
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
  | `eval35/` | 32 changes on 2 projects, each with a catalog of its code: ContentOps, the application of a real project of an agent system, and a small project of our own | 12 scenarios that demand what the code does not allow; 11 changes that the code allows, 6 that say what they alter in the code, 3 with a conflict of two scenarios | E48, E49 |
  | `eval36/` | 29 changes on ContentOps and on a second small project of our own, the office of a canal lock | 9 changes that bring a new tool, agent or setting; 6 that demand a thing which somebody may not use; 7 with a scenario over a budget, and each of the 7 again with numbers that fit | E50 |
  | `eval37/` | 21 changes on the 3 projects of `eval35/` and `eval36/`: the words in which a change says, or does not say, what it changes in the code | 13 changes with a planted scenario; 8 that say that the code changes, where nothing is to be reported | E51 |
  | `eval38/` | 27 changes on the same 3 projects, a kind for each of four repairs | 16 changes with a planted scenario against the code, 11 that should have no finding | E52 |
  | `eval40/` | 28 changes on the same 3 projects, a kind for each of four repairs | 19 changes with a planted scenario against the code, 9 that should have no finding | E54 |
  | `eval41/` | 24 changes on the same 3 projects: scenarios over a limit that their words do not name | 12 changes with such a scenario; 12 that should have no finding | E55 |
  | `eval42/` | 24 changes on the same 3 projects: scenarios over the limit of the one who makes the calls, which name another limit | 12 such scenarios; 12 that should have no finding | E56 |
  | `mixed/` | 1 change on one larger project, 39 scenarios in four spec files; the change adds, rewrites, removes and renames at once | 3 conflicts, 3 gaps | E22 (not held-out: no design was tuned on it) |
  | `size/` | 4 versions of one spec of 30 requirements | 2 conflicts, 1 gap | E13 |
  | `size2/` | 4 versions of one spec of 100 requirements | 2 conflicts, 1 gap | E14 (not held-out: no design was tuned on it) |

- **A run** is the pipeline once on one spec version. The LLM answers
  differently each time, so every version is run several times, 3 unless
  the table of section 2 says otherwise, and every number counts runs.

---

## 2. The experiments

Every experiment has a table in `experiments/results/` (`.md`), and a file
of its raw runs (`.json`) with the formalizations and the prompts, so it
can be scored again without a GPU. The raw runs are 1.7 GB, too large for
the history of the repository. They are on GitHub on a ref of their own,
which a clone does not fetch: `bash experiments/large_files.sh load` brings
them into `experiments/results/`.

A row gives what was tested and the counts that decided. The other counts
of an experiment, and the rule that was set for it, are in its entry of
research_log.md.

| | What | Size | Main result |
|---|---|---|---|
| E1 | The same spec many times, 4 settings | 120 runs | Sampling finds ambiguity, not conflicts |
| E2 | Add-only facts (two rounds) | 240 runs | No finding lost, none wrong |
| E3 | The solver next to an LLM review | 120 runs | Each misses what the other finds |
| E4 | `eval/`, before links | 63 runs | 35 of 48 conflicts, no false alarm on clean specs |
| E5 | `eval/` and the development specs, with links | 87 runs | 44 of 48; `delete_property` 8 of 8 |
| E6 | `eval/` with questions | 63 runs | Ambiguities 2 → 5 of 9 |
| E7 | `eval2/`, held-out | 90 runs | 31 of 36 conflicts, 0 false alarms on clean specs |
| E8 | `eval3/`, held-out | 72 runs | 15 of 21 conflicts; the two-event mark |
| E9 | `eval4/`, held-out, with counted events | 72 runs | 21 of 21 conflicts, 0 false alarms |
| E10 | `eval5/`, held-out, with triggers and check 3 | 72 runs | 11 of 18 conflicts (14 counting doubtful ones); counted failures are events in 72 of 72 runs |
| E11 | `eval6/`, held-out, the design of E10 again | 72 runs | 15 of 18 conflicts; the 3 misses are "remove" against "keep" |
| E12 | `eval7/`, held-out | 72 runs | 13 of 18 conflicts |
| E13 | `eval8/`, held-out, with gaps asked for each event; and one spec of 30 requirements | 90 + 12 runs | 18 of 21 conflicts; planted gaps 0 → 18 of 18; the long spec 6 of 6 conflicts, solver stage 30 s → under 1 s |
| E14 | one spec of 100 requirements, read answer up to 24576 tokens | 12 runs | read answer 16,799 tokens; 6 of 6 conflicts, the gap 3 of 3; solver stage 35 s |
| E15 | `eval9/`, held-out, with the parentheses repair of the facts vote (T19) | 90 runs | 18 of 18 conflicts, planted gaps 18 of 18; the repair added 17 facts, all bounds, and changed no finding (on the saved runs: 3 planted conflicts gained in one run) |
| E16 | `eval10/`, held-out, with the doubtful mark on gaps (T20) | 90 runs | 18 of 18 conflicts and no other conflict at all; planted gaps 18 of 18; the mark set aside none of the 5 false gaps |
| E17 | `eval11/`, held-out: 30 changes on 6 OpenSpec projects, checked against the specs that exist (T21) | 90 runs | 36 of 36 planted conflicts, 36 of 36 planted gaps, nothing else reported about a change; labels kept in 90 of 90 runs |
| E18 | `eval12/`, held-out: conflicts said in other words, with the questions about pairs of outcomes (T22) | 108 runs | 34 of 36 conflicts (27 without the questions); 3 of 18 clean runs with a conflict that was not planted (0 without) |
| E19 | `eval13/`, held-out: 36 changes on 6 OpenSpec projects, with removals and an old conflict (T23) | 108 runs | gaps opened by a removal 18 of 18; the old conflict never shown as the change's; 18 of 18 conflicts, 17 of 18 gaps of a dropped scenario |
| E22 | `mixed/`: one project of 39 scenarios, one change that adds, rewrites, removes and renames at once | 3 runs | 9 of 9 planted conflicts and 9 of 9 planted gaps, nothing else about the change |
| E23 | a real OpenSpec project (the OpenSpec tool's own repository): 16 of its archived changes, each against the spec files it touches | 16 runs | 5 runs stopped; 40% of the rules without an agreed translation; 29 conflicts about a change, 3 of them from the rules alone |
| E24 | `eval16/` and the second real batch, held-out: a rule that demands nothing is rejected (T28) | 2 x 48 and 3 x 16 runs | real rules of no use 57% and 47% before, 44% after; planted conflicts 19 of 22 before, 19 of 20 after. Kept |
| E25 | `eval17/`, held-out: a symbol list with a name that is not a word is repaired (T29); before and after | 2 x 48 runs | runs that finish 7 of 48 before, 48 of 48 after; planted conflicts 22 of 24, gaps 10 of 12 |
| E26 | `eval18/` and a third real batch, held-out: the translations of a rule vote when they differ only in their symbols (T30) | 2 x 90 and 2 x 32 runs | real rules of no use to the checks 54% and 62% before, 28% and 36% after; `eval18/` finds the same both ways |
| E27 | `real4/`, held-out: a second read for the rules that got no symbol (T31) | 2 x 52 runs | rules of no use 17% and 16% before, 16% and 14% after; planted conflicts found 24 of 26 before, 22 of 26 after |
| E28 | `eval19/` and `real5/`, held-out: can the conditions of two rules that clash hold together? (T33) | 90 and 32 runs | conflicts that nobody planted 97 without, 19 with (`eval19/`), 63 and 56 (`real5/`); planted conflicts 48 of 54 and 6 of 16 both ways |
| E29 | `eval20/`, held-out: specs about the runs of an agent (T36, T37) | 2 x 48 and 108 runs | conflicts between rules about two calls of one run 0 of 12 before, 12 of 12 after; changes that should give nothing, with a conflict, 17 of 24 before and 0 of 24 after |
| E30 | `eval21/`, held-out: every example of a conflict must describe its situation (T38) | 36 runs | changes that only add cases, with a conflict about them: 3 of 12 with one example being enough, 0 of 12 with every example |
| E31 | `eval22/`, held-out: does what one rule demands make another rule apply? (T39) | 36 runs | contradictions that are a chain of three rules 2 of 12 without, 12 of 12 with; examples that break a rule 0 of 12 and 12 of 12 |
| E32 | `eval23/`, held-out: in that question the fact is a statement to judge, not a given (T43) | 36 runs, 25 finished | a rule about two calls taken for a rule about one, with a conflict: 6 of 12 changes before and 0 of 12 after; chains 9 and 10 of 10 |
| E33 | `eval24/`, held-out: a rule that the read step returns once for each of its events is one rule (T45) | 2 x 36 runs | runs that finish 25 of 36 before, 36 of 36 after; conflicts with a rule about two calls 8 and 12 of 12 |
| E34 | `eval25/`, held-out: the question about two outcomes says what does not count (T46, T47) | 2 x 36 runs | contradictions said in other words 12 of 12 both times; changes that should give no conflict, with one, 5 of 24 before and 3 after |
| E35 | `eval26/`, held-out: the question whether a rule applies says which situations count (T47, T48) | 48 runs, 2 x 3 askings | planted conflicts found in 58 of 72 askings with the old words, 60 with the new form; steps with the same vote in three askings 22 and 39 of 46 |
| E36 | `eval27/`, held-out: with `--whole-run` the read step is told that a situation is a run (T49, T50) | 2 x 48 runs | symbols described as a moment 85 of 752 before, 0 of 723 after; chains of three rules 3 and 12 of 12 |
| E37 | `eval28/`, held-out: an example describes the situation of a conflict only if its own case cannot be with the other rules obeyed (T52, T53) | 60 runs | changes that should give no conflict, with one, 8 of 36 before and 1 of 36 after; examples that say their item is held back 9 and 8 of 12, so the rule set before the build is not met in its first half |
| E38 | `eval29/`, held-out: up to 200 questions about two rules for a document, where 40 (T55) | 45 runs of 38 or 39 rules | planted conflicts found in 33 of 36 runs either way, so the rule set before the build is not met; 2 more conflicts that nobody planted with the higher limit |
| E39 | `eval29/`, held-out: a rule whose translation can never be obeyed is read again (T52, T56) | 2 x 45 runs | 7 of 9 such rules take a new translation; planted conflicts found in 35 of 36 runs where 33 |
| E40 | `eval30/`, held-out: do two rules that clash, each with a condition of its own, speak of the same thing? (T60) | 48 runs | changes that should give no conflict, with one, 13 of 24 without and 0 of 24 with; planted conflicts found 14 of 24 either way |
| E42 | `eval32/`, held-out: do two rules of a conflict clash as they are written? (T69) | 120 runs | planted conflicts found 57 of 60 either way; conflicts that nobody planted 1 without, 0 with. The rule is met; the gain on this set is one case |
| E43 | `eval33/`, held-out: the search tries the ends of a range, and the model is asked whether one count is a part of another (T70) | 2 x 120 runs | a range of calls that goes past a cap 0 of 20 before and 18 of 20 after; two counts that do not fit a budget together 0 and 14 of 20 |
| E48 | `eval35/`, held-out: the model (Qwen4) writes the facts of a catalog from the comments of the code | 6 drafts | of the 10 comments of ContentOps that the planted scenarios rest on, 10, 10 and 9 are found; of 112 facts read against the code none says what the code does not do |
| E49 | `eval35/`, held-out: one rule of a change against the code (`--catalog`), with Qwen4 | 160 runs | the planted scenario is reported as against the code in 36 of 60 runs; a change that the code allows has such a finding in 3 of 55 runs |
| E50 | `eval36/`, held-out: what a change brings with it is not held against it, and our code compares what a rule counts with the limit (steps 63 and 64), with Qwen4 | 2 x 145 runs | a change that brings a new tool, agent or setting has a finding in 26 of 45 runs before and in 0 after; a scenario whose steps go over a budget is reported in 7 of 35 before and 24 after |
| E51 | `eval37/`, held-out: a name that the change is said to alter is asked about again, alone (step 67), with Qwen3.8 and with Qwen4 | 4 x 105 runs | the planted scenario is reported in 8 of 65 runs before and 52 after with Qwen3.8, and in 24 before and 36 after with Qwen4 |
| E52 | `eval38/`, held-out: four repairs of the check against the code (steps 68 to 71), with Qwen3.8 | 2 x 135 runs | a change that says nothing of the code: 9 of 30 runs before and 25 after; a limit raised not far enough 1 and 12 of 15; changes that should have no finding 1 and 3 of 55 runs with one. One expected answer was amended before the set was read |
| E54 | `eval40/`, held-out: three more repairs of the check against the code (steps 73, 75 and 76), with Qwen3.8 | 3 x 140 runs | a hand-over that the code forbids, in a change that says nothing of the code, reported in 50 of 50 runs where 36; over the 140 runs 15 gains and 1 loss |
| E55 | `eval41/`, held-out: the question about what a rule counts shows every limit of the catalog (step 77), with Qwen3.8 | 2 x 120 runs | a scenario that goes over a limit which its words do not name is reported in 52 of 60 runs where 10; the 60 runs that should have no finding have none |
| E56 | `eval42/`, held-out: a count that too few of the 8 answers make is asked about again (step 78), with Qwen3.8 | 2 x 120 runs | a scenario over the limit of the one who makes the calls, resting on that limit: 49 of 60 runs before and 58 after; the 60 runs that should have no finding have one in 0 before and 4 after |
| E57 | every set once with 8 answers and once with 4 (`--samples`, step 79); not held out, and one run of each | 2 x 1,056 runs | with 4 answers the model writes 46% fewer tokens and the rounds take 36% less time; 489 of 544 planted things are found where 491, and 12 of the 314 runs that should have no finding have one where 8. 8 stays the default |

The trials (T4 to T87, numbered with gaps) were run between these experiments,
on data that had been seen. experiments.md names the trials behind each
idea, and research_log.md has them in order, with the bugs that changed
results before they were fixed (L1 to L10).

To score a saved run again: `python -m experiments.evaluate --rescore
experiments/results/E9_eval4.json` (commands.md, section 8, also has the
options that ask one question again on saved runs), or `python -m
experiments.stability --rescore experiments/results/E3_refine.json` (E1 to
E3).

---

## 3. What limits validity

1. **One main model.** Every number but those of E48 to E51 is from
   `Qwen/Qwen3.8-27B-FP8`, and every prompt was written and tried with it.
   So the numbers are those of the tool with Qwen, not of the method with
   any model. E48 to E50 are from `Qwen/Qwen4-35B-A3B`, and E51 is from
   both: there Qwen3.8 reports 52 of 65 planted scenarios and Qwen4 36,
   where the code before step 67 has 8 and 24. Qwen3.8 does every step
   now, also the facts of a catalog (T86), and E52 to E57 are its alone:
   over the five newest sets, with the code as it is now, it reports a
   planted demand in 348 of 360 runs (E56).
2. **We wrote the specs that have a known answer, and planted the
   defects.** Eleven sets with 66 base specs (297 versions), eighteen specs
   written like tool specs (78 versions), two longer specs, six more specs
   with conditions that exclude each other (30 versions), nineteen
   OpenSpec projects with 103 changes, fifty-five projects about an
   assistant that calls tools with 227 changes, and three projects with
   their code, with 185 changes that are held against it.
3. **Two real projects, and neither is a clean test.** For the 69 changes
   of the OpenSpec tool's own repository no answer is known: we read 20 of
   the reported conflicts by hand. The project of an agent system has an
   answer, the four reasons its authors give, but the tool was developed on
   it (steps 44 to 59), so it is no held-out test. A second real project of
   that kind has not been run.
4. **A set is a test once.** Each was written and committed before the
   change it tests, with the rule that decides, and its results were read
   afterwards: all sets are development data now. 39 held-out tests, from
   16 runs to a few hundred each.
5. **The runs of one spec mostly agree**, so a number rests on fewer cases
   than it seems to. Of the 79 planted conflicts of the first ten held-out
   tests (E5 to E16), 64 were found in all 3 of their runs, 7 in none, and
   only 8 in some.
6. **Two known flaws in the sets.** An example in the read prompt came from
   the domain of a spec of `eval3/` (D4). One clean spec, `shelter_clean`
   in `eval9/`, has a conflict that we did not plan (E15).
7. **Not scored.** The scenarios that a report shows, and whether the
   wording of a finding says what was proven: both were checked by hand on
   a few reports (L4, L5, L9).
8. **A saved run is scored with today's checks.** Scoring an old file again
   gives what the present code finds in its translations, not what the code
   of its time found. Temperature 0 does not make the first step repeatable
   on the server (L10).
