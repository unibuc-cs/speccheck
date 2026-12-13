# The test sets and the experiments

For someone who writes about the results: which test sets there are, one
row for each experiment, and what limits the validity of the numbers.

What each idea was and what came of it is in
[experiments.md](experiments.md), one row for each. Every experiment and
trial in full, with its tables and prompts, is in
[research_log.md](research_log.md) under the code of its row here (E5,
T22). Until 2026-12-02 this file also told the findings at length; that
text is in the history, `git show 9d67ec4:research.md`.

---

## 1. The setting

- **Models.** One local model does all the work: `Qwen/Qwen3.8-27B-FP8` on
  vLLM, on 2 GPUs. Only the optional second reader (`--second-base-url`) uses a second
  local model, `thelamapi/next-70b` (Llama architecture, 70B, run in 8 bits).
  In one experiment, E44, that model does all the work in Qwen's place;
  in another, E45, a third local model does, `openai/gpt-oss-120b` (run
  with the 4-bit weights of its makers); in E47 a fourth,
  `Qwen/Qwen4-35B-A3B` (8-bit weights), which also makes the runs of E48
  to E50; E51 was run with it and with Qwen3.8, E52 with Qwen3.8 only.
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
  data, and all of them are development data now.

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
  | `eval14/` | 36 changes on 6 OpenSpec projects, run both ways | 18 conflicts, 12 gaps | E20 |
  | `eval15/` | 36 changes on 6 OpenSpec projects, run both ways; new rules about a property of what an existing event is about | 24 conflicts, 6 gaps | E21 |
  | `eval16/` | 6 specs written like real tool specs, 14 scenarios with two or three outcomes each | 2 conflicts, 1 gap | E24 |
  | `eval17/` | 6 specs of that kind with states and codes in quotes that are not words | 2 conflicts, 1 gap | E25 |
  | `real1/`, `real2/` | 2 x 16 archived changes of a real OpenSpec project, each against the spec files it touches | nothing: no known answer | E23, E24 |
  | `eval18/` | 6 specs written like tool specs, 7 scenarios each | 1 conflict, 1 gap, 2 ambiguities | E26 |
  | `real3/` | the last 16 archived changes of that project that fit, laid out like `real1/` | nothing: no known answer | E26 |
  | `real4/` | 13 more changes of that project, each creating a new spec; each also with one scenario of ours added | 1 conflict in the planted version | E27 |
  | `eval19/` | 6 specs of 8 scenarios whose clean versions hold two scenarios with conditions that exclude each other by their meaning | 3 conflicts (1 direct, 2 between rules with different conditions), 1 gap | E28 |
  | `real5/` | the last 8 unused changes of that project that create a new spec; each also with one scenario of ours added, under a condition of its own | 1 conflict in the planted version | E28 |
  | `eval20/` | 16 changes on 4 OpenSpec projects about an assistant that calls tools: rules about whole runs, settings, and scenarios that are examples | 8 conflicts: 4 between rules that react to two calls of one run, 4 direct; 8 changes that should give nothing | E29 |
  | `eval21/` | 12 changes on 4 more projects of that kind; every change adds examples | 8 conflicts: 4 between two examples of one case, 4 between an example and a rule; 4 changes that should give nothing | E30 |
  | `eval22/` | 12 changes on 4 more projects of that kind, each with a rule that a call needs an earlier approved call | 8 conflicts: 4 that are a chain of three rules, 4 between an example and a rule; 4 changes where the demand only looks like the condition | E31 |
  | `eval23/` | 12 changes on 4 more projects of that kind, each also with a rule whose condition names two calls | 8 conflicts: 4 that are a chain of three rules, 4 between an example and a rule; 4 changes where the rule about two calls must not be taken for a rule about one | E32 |
  | `eval24/` | 12 changes on 4 more projects of that kind, each with a rule whose condition names two calls and one whose condition names three | 8 conflicts: 4 with the rule about two calls, 4 between an example and a rule; 4 changes that should give no conflict | E33 |
  | `eval25/` | 12 changes on 4 more projects of that kind, each of one rule about a fourth happening | 4 conflicts between two demands said in other words; 8 changes that only a guess about the system, or a mix-up of two things, sets against a rule | E34 |
  | `eval26/` | 16 changes on 4 more projects of that kind, with the changes of `eval22/` and `eval23/` together | 8 conflicts: 4 that are a chain of three rules, 4 between an example and a rule; 8 changes that should give no conflict | E35 |
  | `eval27/` | 16 changes on 4 more projects in the form of `eval26/` | 8 conflicts: 4 that are a chain of three rules, 4 between an example and a rule; 8 changes that should give no conflict | E36 |
  | `eval28/` | 20 changes on 4 more projects of that kind, each with a rule whose demand holds its restriction ("it never succeeds for an item that is held back") and a rule whose condition is that state | 8 conflicts: 4 that are a chain of three rules, 4 between a rule and an example that says its item is held back; 12 changes of one example that should give no conflict | E37 |
  | `eval29/` | 15 changes on 3 larger projects of that kind: four spec files of eight scenarios, and a change that adds a workflow of six or seven in a spec file of its own | 12 conflicts: 6 said in other words, against a rule of the first spec file and of the last; 3 that are a chain of three rules; 3 between an example and a rule; 3 changes that should give no conflict | E38, E39 |
  | `eval30/` | 16 changes on 4 more projects of that kind, of three spec files; each spec file has a rule about who makes the calls of its tool and one about the token a call carries | 8 conflicts: a call made by another agent, or with another token, in one kind of run; 8 changes with such a rule about the workflow's own call, which should give no conflict | E40 |
  | `eval31/` | 20 changes on 4 more projects of the form of `eval28/`; each change is run with three symbol sets | 8 conflicts: 4 that are a chain of three rules, 4 between a rule and an example that says its item is held back; 12 changes of one example that should give no conflict | E41 |
  | `eval32/` | 24 changes on 4 more projects of the form of `eval28/`, among them an example with one more circumstance, "while the ramp is closed" | 12 conflicts: 4 that are a chain of three rules, 4 between a rule and an example that says its item is held back, 4 with a rule that says the opposite for one kind of run; 12 changes of one example that should give no conflict | E42 |
  | `eval33/` | 24 changes on 4 projects of that kind with numbers: a budget of steps, and a cap on one tool | 12 conflicts: 4 that are a chain of three rules, 4 where a range of calls goes past the cap, 4 where two counts fit the budget alone and not together; 12 changes that should give no conflict: a smaller range, a range of things that an answer lists, one more setting | E43 |
  | `eval34/` | 24 changes on 4 OpenSpec projects in the form of `eval15/`, where every requirement has a sentence above its scenarios; and 4 single specs in 6 versions each, in the form of `eval12/` | 24 conflicts, 8 gaps, 8 unclear rules | E46 |
  | `eval35/` | 32 changes on 2 projects, each with a catalog of its code: 22 on ContentOps, the application of a real project of an agent system, and 10 on a small project of our own with its code | 12 scenarios that demand what the code does not allow, each resting on comments of the code (14 comments); 11 changes that the code allows, 6 that say what they alter in the code, 3 with a conflict of two scenarios | E48, E49 |
  | `eval36/` | 29 changes on 2 projects, each with a catalog of its code: 18 on ContentOps and 11 on a second small project of our own with its code, the office of a canal lock | 9 changes that bring a new tool, agent or setting (nothing is to be reported), 6 that demand a thing which the code has and somebody may not use, 7 with a scenario whose steps go over a budget, and for each of the 7 the same scenario with numbers that fit | E50 |
  | `eval37/` | 21 changes on the 3 projects of `eval35/` and `eval36/`, whose code and catalogs are as they were; what is new is the words in which a change says, or does not say, what it changes in the code | 13 changes with a planted scenario that needs a tool or a right which somebody does not have: 5 say that the code stays as it is, 4 say nothing of the code, 4 give somebody another thing. And 8 that say that the code changes for their scenarios (nothing is to be reported) | E51 |
  | `eval38/` | 27 changes on the 3 projects of `eval35/` to `eval37/`, whose code and catalogs are as they were; each kind tests one of four repairs: a change that says nothing of the code, a limit raised far enough or not, a right given without the name of its tool, a rule that does not say who acts | 16 changes with a planted scenario against the code, 11 that should have no finding | E52 |
  | `eval39/` | 30 changes on the 3 projects of `eval35/` to `eval38/`, checked on their specs alone, without the code | 22 changes with a scenario that contradicts, as written, one that the project has; 8 on the same subjects that contradict nothing | E53 |
  | `eval40/` | 28 changes on the same 3 projects; each kind tests one of four repairs: a hand-over that the code forbids, in a change that says nothing of the code, also in words that could be taken for a part of the code; a limit raised next to another that is gone over; a rule that names somebody in its condition only | 19 changes with a planted scenario against the code, 9 that should have no finding | E54 |
  | `eval41/` | 24 changes on the same 3 projects, whose scenarios go over a limit that their words do not name, or stay within every limit | 12 changes with a scenario over the moves or steps of somebody, 6 of them next to a raised limit; 12 that should have no finding: within every limit, a number that counts nothing of a limit, a limit raised far enough | E55 |
  | `eval42/` | 24 changes on the same 3 projects, whose scenarios go over the limit of the one who makes the calls while they name another limit | 12 such scenarios, which count only where the finding rests on that limit; 12 that should have no finding: the calls at that limit or under it, or a number that counts no calls, such as a toll, the days of a loan, a load time | E56 |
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
can be scored again without a GPU. The raw runs are 1.4 GB, too large for
the history of the repository. They are on GitHub on a ref of their own,
which a clone does not fetch: `bash experiments/large_files.sh load` brings
them into `experiments/results/`.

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
| E9 | `eval4/`, held-out, with counted events and the second reader | 72 runs | 21 of 21 conflicts, 0 false alarms; ambiguities 14 → 30 of 36 with the second reader |
| E10 | `eval5/`, held-out, with triggers and check 3 | 72 runs | 11 of 18 conflicts (14 counting doubtful ones); counted failures are events in 72 of 72 runs |
| E11 | `eval6/`, held-out, the design of E10 again | 72 runs | 15 of 18 conflicts; the 3 misses are "remove" against "keep" |
| E12 | `eval7/`, held-out, with the comparison of T13 | 72 runs | 13 of 18 conflicts; ambiguities 17 → 32 of 36 with the second reader |
| E13 | `eval8/`, held-out, with gaps asked for each event; and one spec of 30 requirements | 90 + 12 runs | 18 of 21 conflicts; planted gaps 0 → 18 of 18; the long spec 6 of 6 conflicts, solver stage 30 s → under 1 s |
| E14 | one spec of 100 requirements, read answer up to 24576 tokens | 12 runs | read answer 16,799 tokens; 6 of 6 conflicts, the gap 3 of 3; solver stage 35 s |
| E15 | `eval9/`, held-out, with the parentheses repair of the facts vote (T19) | 90 runs | 18 of 18 conflicts, planted gaps 18 of 18; the repair added 17 facts, all bounds, and changed no finding (on the saved runs: 3 planted conflicts gained in one run) |
| E16 | `eval10/`, held-out, with the doubtful mark on gaps (T20) | 90 runs | 18 of 18 conflicts and no other conflict at all; planted gaps 18 of 18; the mark set aside none of the 5 false gaps |
| E17 | `eval11/`, held-out: 30 changes on 6 OpenSpec projects, checked against the specs that exist (T21) | 90 runs | 36 of 36 planted conflicts, 36 of 36 planted gaps, nothing else reported about a change; labels kept in 90 of 90 runs |
| E18 | `eval12/`, held-out: conflicts said in other words, with the questions about pairs of outcomes (T22) | 108 runs | 34 of 36 conflicts (27 without the questions); 3 of 18 clean runs with a conflict that was not planted (0 without) |
| E19 | `eval13/`, held-out: 36 changes on 6 OpenSpec projects, with removals and an old conflict (T23) | 108 runs | gaps opened by a removal 18 of 18; the old conflict never shown as the change's; 18 of 18 conflicts, 17 of 18 gaps of a dropped scenario |
| E20 | `eval14/`, held-out: 36 changes on 6 OpenSpec projects, each checked the full way and on a saved model of the specs (T24) | 108 + 108 runs | conflicts 54 of 54 against 50 of 54, gaps 36 of 36 both; a change costs 68 requests against 9 |
| E21 | `eval15/`, held-out: 36 changes on 6 OpenSpec projects, checked the full way, and on a saved model with the read prompt before and after T25 | 3 x 108 runs | conflicts 72 of 72 (full), 71 and 72 of 72 (saved model, before and after); gaps 18 of 18 in all three; a change costs 68 requests against 11 |
| E22 | `mixed/`: one project of 39 scenarios, one change that adds, rewrites, removes and renames at once; the full way and on a saved model | 3 + 3 runs | 9 of 9 planted conflicts and 9 of 9 planted gaps both ways, nothing else about the change |
| E23 | a real OpenSpec project (the OpenSpec tool's own repository): 16 of its archived changes, each against the spec files it touches | 16 runs | 5 runs stopped; 40% of the rules without an agreed translation; 29 conflicts about a change, 3 of them from the rules alone |
| E24 | `eval16/` and the second real batch, held-out: a rule that demands nothing is rejected, and a long document is read in pieces (T28); each set before and after | 2 x 48 and 3 x 16 runs | planted conflicts 19 of 22 before, 19 of 20 after, gaps 10 of 10 both; real rules of no use 57% and 47% before, 44% after; runs stopped 1 and 2 of 16 before, 3 after. The first change kept, the second taken out |
| E25 | `eval17/`, held-out: a symbol list with a name that is not a word is repaired (T29); before and after | 2 x 48 runs | runs that finish 7 of 48 before, 48 of 48 after; planted conflicts 22 of 24, gaps 10 of 12 |
| E26 | `eval18/` and a third real batch, held-out: the translations of a rule vote when they differ only in their symbols (T30); before and after | 2 x 90 and 2 x 32 runs | real rules of no use to the checks 54% and 62% before, 28% and 36% after; on `eval18/` 18 of 18 planted conflicts, 18 of 18 gaps and 11 of 36 ambiguities both ways |
| E27 | `real4/`, held-out: 13 real changes that create a new spec, each also with a planted conflict; a second read for the rules that got no symbol (T31); before and after | 2 x 52 runs | rules of no use 17% and 16% before, 16% and 14% after; planted conflicts found 24 of 26 before, 22 of 26 after |
| E28 | `eval19/` and `real5/`, held-out: the model is asked whether the conditions of two rules that clash can hold together (T33); each run scored with and without | 90 and 32 runs | conflicts that nobody planted 97 without, 19 with (`eval19/`), 63 and 56 (`real5/`); planted conflicts 48 of 54 and 6 of 16 both ways |
| E29 | `eval20/`, held-out: specs about the runs of an agent: a whole run as the situation, the mark for examples, a second question about links that only rename (T36, T37); before and after, and `eval12/` again | 2 x 48 and 108 runs | with doubtful conflicts set aside: conflicts between rules about two calls of one run 0 of 12 before, 12 of 12 after; changes that should give nothing, with a conflict about them, 17 of 24 before and 0 of 24 after; a change costs 87 requests against 55 |
| E30 | `eval21/`, held-out: every example of a conflict must describe its situation (T38); each run scored both ways | 36 runs | changes that only add cases, with a conflict about them: 3 of 12 with one example being enough, 0 of 12 with every example; the planted conflicts 5 and 4 of 12 either way |
| E31 | `eval22/`, held-out: the model is asked whether what one rule demands makes another rule apply (T39); each run scored with and without | 36 runs | with doubtful conflicts set aside: contradictions that are a chain of three rules 2 of 12 without, 12 of 12 with; examples that break a rule 0 of 12 and 12 of 12; changes where the demand only looks like the condition, with a conflict about them, 1 of 12 either way |
| E32 | `eval23/`, held-out: in that question the fact is a statement to judge, not a given (T42, T43); the same runs asked in both forms | 36 runs, 25 finished | with doubtful conflicts set aside: changes where a rule about two calls must not be taken for a rule about one, with a conflict about them, 6 of 12 before and 0 of 12 after; chains 9 and 10 of 10; examples that break a rule 3 of 3; 11 runs stopped at the read step in both |
| E33 | `eval24/`, held-out: a rule that the read step returns once for each of its events is one rule (T45); the code before and after | 2 x 36 runs | runs that finish 25 of 36 before, 36 of 36 after; conflicts with a rule about two calls 8 and 12 of 12; examples that break a rule 6 and 11 of 12; changes that should give no conflict, with one, 0 either way |
| E34 | `eval25/`, held-out: the question about two outcomes says what does not count (T46, T47); the same runs asked with both prompts, and a full run | 2 x 36 runs | with doubtful conflicts set aside: contradictions said in other words 12 of 12 both times; changes that should give no conflict, with one, 5 of 24 before and 3 after |
| E35 | `eval26/`, held-out: the question whether a rule applies says which situations count, and a yes says what makes the statement true (T47, T48); asked three times in each form on the same runs | 48 runs, 2 x 3 askings | planted conflicts found in 58 of 72 askings with the old words, 60 with the new form; changes that should give no conflict, with one, 0 of 72 either way; steps with the same vote in three askings 22 and 39 of 46 |
| E36 | `eval27/`, held-out: with `--whole-run` the read step is told that a situation is a run (T49, T50); the code before and after | 2 x 48 runs | symbols described as a moment 85 of 752 before, 0 of 723 after; chains of three rules 3 and 12 of 12; examples that break a rule 12 of 12 both times; changes that should give no conflict, with one, 0 of 24 either way |
| E37 | `eval28/`, held-out: an example describes the situation of a conflict only if its own case cannot be with the other rules obeyed (T52, T53); the same runs scored both ways | 60 runs | with doubtful conflicts set aside: changes that should give no conflict, with one, 8 of 36 before and 1 of 36 after; chains 12 of 12 both times; examples that say their item is held back 9 and 8 of 12, so the rule set before the build is not met in its first half |
| E38 | `eval29/`, held-out: checks 5 and 6 ask up to 200 questions for a document, where 40 (T55); the same runs asked with both limits | 45 runs of 38 or 39 rules | with doubtful conflicts set aside: planted conflicts found in 33 of 36 runs either way, so the rule set before the build is not met; every change has a conflict between two rules about who makes a call, in every run; 2 more conflicts that nobody planted with the higher limit |
| E39 | `eval29/`, held-out: a rule whose translation can never be obeyed is read again (T52, T56); the code of step 54 and of step 55 | 2 x 45 runs | 7 of 9 such rules take a new translation; 2 in the checks where 5; planted conflicts found in 35 of 36 runs where 33; the change that should give no conflict with one in 9 of 9 runs either way |
| E40 | `eval30/`, held-out: for two rules that clash and have each a condition of its own, the model is asked whether they speak of the same thing (T58 to T60); the same runs scored without and with the mark | 48 runs | with doubtful conflicts set aside: changes that should give no conflict, with one, 13 of 24 without and 0 of 24 with; conflicts that nobody planted 37 and 0; planted conflicts found 14 of 24 either way, 12 of 12 with another agent and 2 of 12 with another token |
| E41 | `eval31/`, held-out: a finding is counted by the symbol sets that have it as it is shown, also in a project in parts (T64 to T66); each change twice with three symbol sets | 40 runs | with doubtful conflicts set aside: planted conflicts found 14 of 16 with the first symbol set, 12 of 16 with most of three, 16 of 16 with any; conflicts that nobody planted 0, 0 and 4. The rule is not met; the step was taken out |
| E42 | `eval32/`, held-out: for a conflict of two rules that is found, the model is asked whether the two clash as they are written (T69); the same runs scored without and with the mark | 120 runs | with doubtful conflicts set aside: planted conflicts found 57 of 60 either way; conflicts that nobody planted 1 without, 0 with. The rule is met; the gain on this set is one case |
| E43 | `eval33/`, held-out: the search tries the ends of a range, and the model is asked whether one count is a part of another (T70); the code before and the frozen code | 2 x 120 runs | with doubtful conflicts set aside: a range of calls that goes past a cap 0 of 20 before and 18 of 20 after; two counts that do not fit a budget together 0 and 14 of 20; chains 20 of 20 both times; changes that should give no conflict, with one, 0 of 60 both times. 40 doubtful conflicts more, and 58 requests for a change where 46 |
| E44 | `specs/`, `eval12/`, `eval15/` and `eval33/`, all development data: a second main model, `thelamapi/next-70b`, does every step with nothing changed for it; Qwen with the same code next to it | 2 x 300 runs | with doubtful conflicts set aside: planted conflicts found 147 of 162 with Qwen and 29 of 162 with the second model (48 and 6 of the 54 in all 3 runs); versions that should give no conflict, with one, 1 and 0 of 72; planted gaps 36 and 22 of 36; planted unclear rules 20 of 36 each. Its first step copies the sentence of a requirement where Qwen copies the scenario, and its translations use names that are not in its list |
| E45 | the four sets of E44: a third main model, `openai/gpt-oss-120b`, does every step with nothing changed for it; next to the runs of E44 | 300 runs | with doubtful conflicts set aside: planted conflicts found 90 of 162 (23 of the 54 in all 3 runs), where 147 and 29; with the doubtful ones counted 130, where 153 and 53; versions that should give no conflict, with one, 2 of 72; planted gaps 36 of 36; planted unclear rules 17 of 36. Its first step follows the prompt as Qwen's does. It lists a state said with WHEN as an event, so 40 planted conflicts are found and set aside; and 10 of 72 runs of `eval33/` stop, because a scenario with two demands comes back as two rules |
| E46 | `eval34/`, held-out: the words of a labelled rule are taken from the document, and a rule whose translations use names that are not listed is read again (T73); the code before and the frozen code, with Qwen, with the second model and with the third | 6 x 144 runs | with doubtful conflicts set aside: with the second model planted conflicts found 23 of 72 before and 34 of 72 after, where the rule asked for 15 more; planted gaps 14 and 21 of 24; runs of a clean version with a conflict 0 and 1 of 24. With Qwen 64 and 67 of 72, and no rule is read again either way; with the third model 38 of 72 both times. The rule is not met, and the step is taken out |
| E47 | the four sets of E44: a fourth main model, `Qwen/Qwen4-35B-A3B`, does every step with nothing changed for it; next to the runs of E44 and E45 | 300 runs | with doubtful conflicts set aside: planted conflicts found 118 of 162 (33 of the 54 in all 3 runs), where 147, 29 and 90; with the doubtful ones counted 143, where 153; versions that should give no conflict, with one, 0 of 72; planted gaps 36 of 36; planted unclear rules 21 of 36. 25 of the 44 that are missing are set aside by the cause of E45, a state listed as an event; of the conflicts that need a sum it finds 5 of 12, where 10 |
| E48 | `eval35/`, held-out: the model (Qwen4) writes the facts of a catalog from the comments of the code; three drafts for each of the two projects | 6 drafts | of the 10 comments of ContentOps that the planted scenarios rest on, 10, 10 and 9 are found, and 4 of the herbarium's 4 in each draft, where the rule asked for 7 and 3; of 112 facts read against the code (60 of 593 drawn at random, and all 52 of the herbarium) none says what the code does not do |
| E49 | `eval35/`, held-out: one rule of a change against the code, with the catalog that the model wrote (`--catalog`); the frozen code, with Qwen4 | 160 runs | the planted scenario is reported as against the code in 36 of 60 runs (7 of the herbarium's 20), where the rule asked for 20 (and 5); a change that the code allows has such a finding in 3 of 55 runs, the limit of the rule; a change that says what it alters in 5 of 30 (limit 6), all of one change; the planted pairs of two scenarios found in 15 of 15. By the reason: 17 of 20 where somebody has not the tool or may not delegate, 16 of 20 where a tool refuses, 3 of 15 where steps add up to more than a budget, 0 of 5 where the code holds a mark that the catalog does not show |
| E50 | `eval36/`, held-out: what a change brings with it is not held against it, and our code compares what a rule counts with the limit (steps 63 and 64); the code before and the frozen code, with Qwen4 | 2 x 145 runs | a change that brings a new tool, agent or setting has a finding against the code in 26 of 45 runs before and in 0 after, where the rule allowed 5; a scenario whose steps go over a budget is reported in 7 of 35 before and 24 after, where the rule asked for 18; a demand of a thing that the code has in 23 of 30 before and 25 after (the rule: at least 15, and at most 3 fewer); a scenario whose numbers fit has a finding in 4 of 35 before and 1 after (the limit: 4). No run failed to finish. By what is counted: the moves of a role and the cap of a tool 10 of 10, the steps of one agent in a turn 7 of 10, a sum over two agents against the budget of a request 1 of 5 |
| E51 | `eval37/`, held-out: a name that the change is said to alter is asked about again, alone (step 67); the code before and the frozen code on the same translations, with Qwen3.8 and with Qwen4 | 4 x 105 runs | the planted scenario is reported in 8 of 65 runs before and 52 after with Qwen3.8 (the rule: at least 39, and 8 more), and in 24 before and 36 after with Qwen4 (the rule: at most 3 fewer). A change that says that the code changes has a finding in 11 of 40 runs before and 6 after, and in 9 and 4 (the rule: at most 4, or no more than before). No run failed to finish. By what the change says, after, Qwen3.8 and Qwen4: that the code stays 25 and 19 of 25; one thing given and another demanded 20 and 16 of 20; nothing of the code 7 and 1 of 20 |
| E52 | `eval38/`, held-out: four repairs of the check against the code (steps 68 to 71): a name stays altered only if the change says what it does to its code; a raised limit is counted with its new number; a name altered without what it gets is asked about each tool that a rule needs; a lack is not held against somebody whom the rule does not name; the code before and the frozen code on the same translations, with Qwen3.8 | 2 x 135 runs | a change that says nothing of the code: the planted scenario in 9 of 30 runs before and 25 after (the rule: at least 18, and 8 more); a limit raised not far enough 1 and 12 of 15, raised far enough 0 and 0 with a finding; a tool that the change does not give 8 and 18 of 20; changes that should have no finding 1 and 3 of 55 runs with one. One expected answer was amended before the set was read; counted as first written, two rules would be missed. The fourth repair is decided on the real project's change, as its rule says: a wrong finding in 0 of 16 runs where 3 (development data). On the real project the hand-over of the change that cannot be built is reported in 8 of 8 runs, and the three that can be built have no finding in 32 |
| E53 | `eval39/`, held-out: a rule left out because its eight translations split is translated eight times more (step 72); checked on the specs alone, before and after the draw on the same formal models, with Qwen3.8 | 150 runs | the rules left out for a split go from 84 to 61 (the rule: a quarter fewer, met); the planted pair is found in 66 of 110 runs where 63, and the rules that came back bring 10 new contradictions, all wrong: 3 gains and 10 losses, so the rule is not met and the step is taken out |
| E54 | `eval40/`, held-out: four more repairs of the check against the code (steps 73 to 76): a part of the code that a change edits must look like code; the new number of a limit is read as the change writes it; what a rule demands is its text after THEN; the question shows also who passes no work on; the code before and the frozen code on the same translations, with Qwen3.8 | 4 x 140 runs | a hand-over that the code forbids, in a change that says nothing of the code, reported in 50 of 50 runs where 36 (steps 73 and 76; 14 gains, no loss); the number of a raised limit: 2 gains and 2 losses, not met, taken out; the set does not show the fault of step 75, which is decided on development data (a wrong finding in 0 of 15 checks where 2). Over the 140 runs, with the three that stay, 15 gains and 1 loss. Step 73 checked alone: without it 15 gains and 4 losses. A scenario over a limit next to a raised one: 9 of 30 runs before and after |
| E55 | `eval41/`, held-out: the question about what a rule counts shows every limit of the catalog, not only those among the rule's names (step 77); the code before and the frozen code on the same translations, with Qwen3.8 | 2 x 120 runs | a scenario that goes over a limit which its words do not name is reported in 52 of 60 runs where 10 (43 gains, 1 loss; the rule: 3 more gains than losses); the 60 runs that should have no finding have none, before and after. 48 of the 52 rest on the right limit; 4 on "3 boats in one locking" where the scenario says two lockings. On the real project the batch of up to 60 pages against the 40 steps of a run in 6 of 8 runs where 4, and no finding on the three changes that can be built in 32 |
| E56 | `eval42/`, held-out: a count that too few of the 8 answers make, and with which the rule could not be obeyed, is asked about again, every limit shown and that one named (step 78); the code before and the frozen code on the same translations, with Qwen3.8 | 2 x 120 runs | a scenario that goes over the limit of the one who makes the calls, while it names another limit, is reported resting on that limit in 49 of 60 runs before and 58 after (10 gains, 1 loss; the rule: 3 more gains than losses); the 60 runs that should have no finding have one in 0 before and 4 after, 3 of them a toll that the question named. A first form, which showed that limit alone, was replaced on development data before the set was read. On the real project the batch of up to 60 pages in 8 of 8 runs where 6, and no finding on the three changes that can be built in 32 |

The trials (T1 to T87; there is no T34) were run between these experiments,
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

1. **One main model.** Every number but those of E44 to E51 is from
   `Qwen/Qwen3.8-27B-FP8`, and every prompt was written and tried with it.
   Two other models did every step with nothing changed for them:
   `thelamapi/next-70b` (with 8-bit weights) finds 29 of 162 planted
   conflicts and `openai/gpt-oss-120b` (with 4-bit weights) 90, where Qwen
   finds 147 (E44, E45). So the numbers are those of the tool with Qwen,
   not of the method with any model. What differs is the first step: which
   line is copied as a rule, and whether a state that is said with WHEN is
   listed as a state. A step that takes the words of a rule from the
   document gave the second model 34 of 72 where 23, less than was set for
   it, and is not in the tool (E46). A fourth model, `Qwen/Qwen4-35B-A3B`,
   finds 118 of 162 (E47). The check of a change against the code (E48
   to E50) was measured with that fourth model, on two sets. On the first
   of the two, Qwen3.8 has close sums on different changes (T81: 33 of 60
   planted demands where 36, and 9 of 32 changes differ by two runs of
   five or more). On the second it reports 33 of 65 where Qwen4 has 49
   (T84): it counts steps against a budget as well, and it takes a
   sentence about what somebody does from now on as the change altering
   that somebody, so most demands of a thing that somebody has not are
   set aside. A step for that was then tested with both models on a
   third set (E51): there Qwen3.8 reports 52 of 65 planted scenarios and
   Qwen4 36, where the code before has 8 and 24. On the second set with
   that step Qwen3.8 reports 54 of 65 and Qwen4 44 (T85). So this check
   is now measured with both models on two sets, and on both the main
   model reports more, also with catalogs whose facts it wrote itself
   (T86): the main model does every step now, and the fourth is a faster
   second choice. Counted on the saved runs, the two models together
   would report 112 of 130 planted scenarios where the main model alone
   reports 106. Four repairs after that (E52) were measured with the main
   model only: on a fourth set it reports 63 of 80 planted scenarios, and
   on the third, with the same translations, 63 of 65 where 52. So were
   the repairs after those (E54 to E56): on a sixth set the main model
   reports 52 of 60 scenarios that go over a limit, where 10 without
   step 77, and on a seventh 58 of 60 on the limit that they go over,
   where 49 without the last step.
2. **We wrote the specs that have a known answer, and planted the
   defects.** Twelve sets with 70 base specs (321 versions), eighteen specs
   written like tool specs (78 versions), two longer specs, six more specs
   with conditions that exclude each other (30 versions), twenty-nine
   OpenSpec projects with 163 changes, fifty-five projects about an
   assistant that calls tools with 227 changes, and three projects with
   their code, with 185 changes that are held against it and 30 that
   are checked on their specs alone.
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
