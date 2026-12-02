# What we found

The findings of the project, each with its numbers. The full record (every
experiment and trial, all tables, the exact prompts) is in
[research_log.md](research_log.md); the codes in brackets, like (E5), point to
its entries. How each mechanism works is in [plan.md](plan.md), section 5.

---

## 1. The setting

- **Models.** One local model does all the work: `Qwen/Qwen3.8-27B-FP8` on
  vLLM, on 2 GPUs. Only the optional second reader (3.8) uses a second local
  model, `thelamapi/next-70b` (Llama architecture, 70B, run in 8 bits).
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
  | `eval11/` | 30 changes on 6 OpenSpec projects (2.4) | 12 conflicts, 12 gaps | E17 |
  | `eval12/` | 36 | 12 conflicts said in other words, 12 ambiguities, 6 gaps | E18 |
  | `eval13/` | 36 changes on 6 OpenSpec projects, with removals (2.4) | 6 conflicts, 12 gaps; 1 old conflict in each project | E19 |
  | `eval14/` | 36 changes on 6 OpenSpec projects, run both ways (2.4) | 18 conflicts, 12 gaps | E20 |
  | `eval15/` | 36 changes on 6 OpenSpec projects, run both ways; new rules about a property of what an existing event is about (2.4) | 24 conflicts, 6 gaps | E21 |
  | `eval16/` | 6 specs written like real tool specs, 14 scenarios with two or three outcomes each (2.4) | 2 conflicts, 1 gap | E24 |
  | `eval17/` | 6 specs of that kind with states and codes in quotes that are not words (2.4) | 2 conflicts, 1 gap | E25 |
  | `real1/`, `real2/` | 2 x 16 archived changes of a real OpenSpec project, each against the spec files it touches (2.4) | nothing: no known answer | E23, E24 |
  | `eval18/` | 6 specs written like tool specs, 7 scenarios each | 1 conflict, 1 gap, 2 ambiguities | E26 |
  | `real3/` | the last 16 archived changes of that project that fit, laid out like `real1/` | nothing: no known answer | E26 |
  | `real4/` | 13 more changes of that project, each creating a new spec; each also with one scenario of ours added | 1 conflict in the planted version | E27 |
  | `eval19/` | 6 specs of 8 scenarios whose clean versions hold two scenarios with conditions that exclude each other by their meaning | 3 conflicts (1 direct, 2 between rules with different conditions), 1 gap | E28 |
  | `real5/` | the last 8 unused changes of that project that create a new spec; each also with one scenario of ours added, under a condition of its own | 1 conflict in the planted version | E28 |
  | `eval20/` | 16 changes on 4 OpenSpec projects about an assistant that calls tools: rules about whole runs, settings, and scenarios that are examples (3.18) | 8 conflicts: 4 between rules that react to two calls of one run, 4 direct; 8 changes that should give nothing | E29 |
  | `eval21/` | 12 changes on 4 more projects of that kind; every change adds examples (3.18) | 8 conflicts: 4 between two examples of one case, 4 between an example and a rule; 4 changes that should give nothing | E30 |
  | `eval22/` | 12 changes on 4 more projects of that kind, each with a rule that a call needs an earlier approved call (3.19) | 8 conflicts: 4 that are a chain of three rules, 4 between an example and a rule; 4 changes where the demand only looks like the condition | E31 |
  | `eval23/` | 12 changes on 4 more projects of that kind, each also with a rule whose condition names two calls (3.19) | 8 conflicts: 4 that are a chain of three rules, 4 between an example and a rule; 4 changes where the rule about two calls must not be taken for a rule about one | E32 |
  | `eval24/` | 12 changes on 4 more projects of that kind, each with a rule whose condition names two calls and one whose condition names three (3.20) | 8 conflicts: 4 with the rule about two calls, 4 between an example and a rule; 4 changes that should give no conflict | E33 |
  | `eval25/` | 12 changes on 4 more projects of that kind, each of one rule about a fourth happening (3.21) | 4 conflicts between two demands said in other words; 8 changes that only a guess about the system, or a mix-up of two things, sets against a rule | E34 |
  | `eval26/` | 16 changes on 4 more projects of that kind, with the changes of `eval22/` and `eval23/` together (3.19) | 8 conflicts: 4 that are a chain of three rules, 4 between an example and a rule; 8 changes that should give no conflict | E35 |
  | `eval27/` | 16 changes on 4 more projects in the form of `eval26/` (3.18) | 8 conflicts: 4 that are a chain of three rules, 4 between an example and a rule; 8 changes that should give no conflict | E36 |
  | `eval28/` | 20 changes on 4 more projects of that kind, each with a rule whose demand holds its restriction ("it never succeeds for an item that is held back") and a rule whose condition is that state (3.18) | 8 conflicts: 4 that are a chain of three rules, 4 between a rule and an example that says its item is held back; 12 changes of one example that should give no conflict | E37 |
  | `eval29/` | 15 changes on 3 larger projects of that kind: four spec files of eight scenarios, and a change that adds a workflow of six or seven in a spec file of its own (3.19) | 12 conflicts: 6 said in other words, against a rule of the first spec file and of the last; 3 that are a chain of three rules; 3 between an example and a rule; 3 changes that should give no conflict | E38, E39 |
  | `eval30/` | 16 changes on 4 more projects of that kind, of three spec files; each spec file has a rule about who makes the calls of its tool and one about the token a call carries (4.9) | 8 conflicts: a call made by another agent, or with another token, in one kind of run; 8 changes with such a rule about the workflow's own call, which should give no conflict | E40 |
  | `eval31/` | 20 changes on 4 more projects of the form of `eval28/`; each change is run with three symbol sets (4.11) | 8 conflicts: 4 that are a chain of three rules, 4 between a rule and an example that says its item is held back; 12 changes of one example that should give no conflict | E41 |
  | `eval32/` | 24 changes on 4 more projects of the form of `eval28/`, among them an example with one more circumstance, "while the ramp is closed" (3.22) | 12 conflicts: 4 that are a chain of three rules, 4 between a rule and an example that says its item is held back, 4 with a rule that says the opposite for one kind of run; 12 changes of one example that should give no conflict | E42 |
  | `eval33/` | 24 changes on 4 projects of that kind with numbers: a budget of steps, and a cap on one tool (3.23) | 12 conflicts: 4 that are a chain of three rules, 4 where a range of calls goes past the cap, 4 where two counts fit the budget alone and not together; 12 changes that should give no conflict: a smaller range, a range of things that an answer lists, one more setting | E43 |
  | `mixed/` | 1 change on one larger project, 39 scenarios in four spec files; the change adds, rewrites, removes and renames at once (2.4) | 3 conflicts, 3 gaps | E22 (not held-out: no design was tuned on it) |
  | `size/` | 4 versions of one spec of 30 requirements | 2 conflicts, 1 gap | E13 |
  | `size2/` | 4 versions of one spec of 100 requirements | 2 conflicts, 1 gap | E14 (not held-out: no design was tuned on it) |

- **A run** is the pipeline once on one spec version. The LLM answers
  differently each time, so every version is run several times, 3 unless
  section 6 says otherwise, and every number below counts runs.

---

## 2. What works

### 2.1 It reproduces Kiro's solver findings on Kiro's own example

The order spec gives the blog's two conflicts and its gap in every run we made
(190 of 190, E1 to E3, E5, T8, T10 to T12).

### 2.2 It finds planted conflicts on specs it was not built on

| Held-out test | Planted conflicts found | Clean runs with a false alarm |
|---|---|---|
| E5, `eval/` | 44 of 48 (92%) | 0 of 18 |
| E7, `eval2/` | 31 of 36 (86%) | 0 of 18 |
| E8, `eval3/` | 15 of 21 (71%) | 1 of 18 |
| E9, `eval4/` | 21 of 21 (100%) | 0 of 18 |
| E10, `eval5/` | 11 of 18 (61%) | 0 of 18 |
| E11, `eval6/` | 15 of 18 (83%) | 0 of 18 |
| E12, `eval7/` | 13 of 18 (72%) | 0 of 18 |
| E13, `eval8/` | 18 of 21 (86%) | 0 of 18 |
| E15, `eval9/` | 18 of 18 (100%) | 2 of 18, a real conflict we wrote by mistake |
| E16, `eval10/` | 18 of 18 (100%) | 0 of 18 |
| E18, `eval12/`, all conflicts said in other words; with the questions about outcomes (3.13) | 34 of 36 (94%) | 3 of 18 |

From E8 on, conflicts marked doubtful (3.7) are set aside. Counted, they give
false alarms in 9, 6, 11, 8, 0, 4, 5 and 0 of 18 clean runs (E8 to E13, E15, E16). In
E10 the mark also hit a planted conflict (4.2); counted, E10 finds 14 of 18.
The 2 runs of E15 found a conflict in `shelter_clean` that is real: an animal
adopted after 90 days in the shelter must be removed from the website and
featured on its home page.

Since E18 the pipeline also asks about pairs of outcomes (3.13). Added to the
saved runs of E8 to E16, that check raises their sum from 129 to 142 of 153
planted conflicts, and the clean runs with a false alarm from 3 to 13 of 144
(T22, 4.6).

### 2.3 Both examples of the Kiro blog are found by the solver

Kiro finds `delete_property` with an LLM stage, not with its solver (C1). Ours
found it in 1 of 40 runs, then in 8 of 8 after the links step (3.3, E5), in 3
of 7 after a change to the read prompt (4.3), and in 3 of 3 in the last runs
(T11).

### 2.4 It checks a change against the specs that already exist (T21, T23 to T25, T27 to T33, E17, E19 to E28)

In an OpenSpec project the specs say what the system does today, and a
*change* holds only what is added, modified or removed. With `--change`, our
code applies the change to the specs and labels every scenario in the merged
document; the pipeline formalizes that document as it is, with no change to
the prompts; and our code keeps the findings that involve an added or
modified rule (plan.md 5.10). What the change removes stays in that document
under labels of its own, is taken out before the checks, and serves one more
question to Z3: is the situation this removed rule was written for still
covered?

On the held-out `eval11/`, six projects with five changes each (E17):

| | Found |
|---|---|
| planted conflicts, an added requirement against an existing scenario | 18 of 18 |
| planted conflicts, a rewritten requirement against a scenario in another spec file | 18 of 18 (15 with doubtful ones set aside) |
| planted gaps, an added requirement that covers one of two cases | 18 of 18 |
| planted gaps, a requirement rewritten without one of its two scenarios | 18 of 18 |
| clean changes with a conflict or a false gap reported about them | 0 of 18 |

- **The labels came back as rule ids in every run**, 159 of 159 (T21, E17).
  The check depends on that, and it needed no new prompt: the read prompt
  already said to use a document's own labels.
- **Everything shown was planted.** Of 246 findings in the 90 runs, 72 were
  about the change, and they are the 72 planted ones. The 174 others (171
  gaps and 3 ambiguities among the existing requirements) were left out.
- **It is not a harder test of finding conflicts.** The planted conflicts
  negate an existing outcome in its own words, on purpose: the set tests the
  merge and the selection. What 4.2 says about the choice of symbols holds
  for changes too. One planted conflict was marked doubtful in 3 of 3 runs,
  because "WHEN the projector of a hall is out of order" was read as an
  event (4.2).
- **On old specs turned into changes** (development data, T21): 12 of 12
  planted conflicts, 18 of 18 gaps, 13 of 36 ambiguities.

On the held-out `eval13/`, six projects with six changes each, and one
conflict that every project has before any change (E19):

| | Result |
|---|---|
| planted gaps, the requirement for one of two cases is removed | 18 of 18, each reported as opened by the change |
| planted gaps, one of two scenarios is dropped from a rewritten requirement | 17 of 18 |
| a change that removes the only requirement for an event: gaps reported | 0 of 18 |
| planted conflicts, a rewritten requirement against a scenario in the other spec file | 18 of 18 (15 with doubtful ones set aside) |
| the old conflict, shown as the change's | 0 of 108 |
| the old conflict, found and left out | 108 of 108 |
| changes about which nothing may be reported: with a gap, with a conflict | 0 of 54, 2 of 54 |

- **A gap that a removal opens is now the change's.** Before, it was found
  and left among the other findings.
- **An old conflict is not blamed on a change that rewrites a neighbouring
  scenario.** Inside a rewritten requirement, a scenario with the same words
  counts as existing (T21 had shown such a conflict in 2 runs).
- **The 2 conflicts on quiet changes** come from a question about two
  outcomes (3.13) on a scenario whose words did change; the one missed gap
  is a translation that lost a condition (E19).

**A change can be checked without formalizing all the specs again** (T24,
E20, T25, E21). With `--incremental` the specs that exist are formalized once
and the model is saved; for a change only its new scenarios are formalized,
and the read step is shown the saved symbols and told to use them. It was
compared with the full run on two held-out sets, 36 changes each:

| | `eval14/`: the full run | `eval14/`: on a saved model | `eval15/`: the full run | `eval15/`: on a saved model |
|---|---|---|---|---|
| planted conflicts found | 54 of 54 | 50 of 54 | 72 of 72 | 72 of 72 |
| planted gaps found | 36 of 36 | 36 of 36 | 18 of 18 | 18 of 18 |
| clean changes with a finding about them | 0 of 18 | 0 of 18 | 0 of 18 | 0 of 18 |
| requests to the LLM for a change, on average | 68 | 9 | 68 | 11 |
| tokens read / written for a change | 32,431 / 28,806 | 4,934 / 3,816 | 31,516 / 27,972 | 5,791 / 4,604 |

- **It costs a sixth to a seventh for a change**, after one full run for the
  specs of the project (about 60 requests). A change that only removes asks
  the LLM nothing.
- **On `eval14/` it found less**, 50 of 54. No miss came from a new symbol
  where an old one was meant. Three misses were one rule: shown the saved
  symbols, the read step tied "WHEN a person is younger than 17 THEN ..." to
  the saved event "a person registers", as its trigger and in the description
  of its new symbol ("the age of the person attempting to register"). The
  translations then disagreed on whether the event belongs to the condition,
  and the rule was rejected.
- **One change to the read prompt** followed (T25): a rule is read by its own
  words, a listed event is its trigger only when the rule names it, and a new
  symbol is described by the fact alone. On the development sets the
  saved-model way then found 54 of 54 (`eval14/`) and 36 of 36 (`eval11/`,
  35 before).
- **On `eval15/`**, written for this case and run after the change, it found
  what the full run found. With the old sentence it found 71 of 72 there, so
  the change gained one conflict and lost nothing, and it stays. It did not
  remove the cause: the read step tied a new rule to a saved event as often
  with it as without (4.5).
- It is still an option. On one held-out set it found less than the full
  run, on the other the same.

**A larger project, and a change that does everything at once** (E22). All of
the above is on projects of 7 to 9 scenarios with a change that does one
thing. `mixed/` is one project of 39 scenarios in four spec files, with one
change that adds four requirements, rewrites three, removes two and renames
one. Planted about it are 3 conflicts and 3 gaps; five of its parts must
give nothing, and the specs have one conflict from before. In 3 runs each
way, the full run and the saved-model way both found all 9 conflicts and all
9 gaps, reported no other conflict or gap about the change, and never blamed
the old conflict on it. A run costs 346 requests to the LLM, and 83 on a
saved model. The tool's own run showed one more conflict, from a wrong link
that the report quotes. It is one project.

**On a real project it does much worse** (E23, a first batch). The OpenSpec
tool's own repository has 44 spec files and 108 archived changes. Each change
was checked against the spec files it touches, as they were before it; 16
changes, one run each, read by hand:

| | |
|---|---|
| runs that stopped | 5 of 16 (3 for a parser bug, now fixed; 2 for a symbol name that is not a word) |
| rules without an agreed translation | 147 of 366, 40% (our sets: about 3%); 45 more are accepted and demand nothing (4.8) |
| conflicts about the change | 29, in 3 of 11 changes |
| proven from the rules alone | 3, and they look real: nothing says which of two shell-detection rules wins |
| resting on a question about two outcomes | 26; the 4 that were read set a general rule against its own special case |
| gaps about the change | 10, not judged |

The limits behind this are in 4.8.

**Two remedies were tried on it** (T28, E24), with a second batch of 16 real
changes and `eval16/`, six specs written like real ones, both held out.

- *A rule whose chosen translation demands nothing is rejected*, and the
  report lists it as not checked. It stays: no empty rule is accepted any
  more (45 of 366 in the first batch, 13 and 3 in two runs of the second).
- *A long document is read in pieces*, each piece with the symbols so far.
  It was taken out. It does give the real rules their symbols: the rules
  without a symbol for their outcome fell from 68 and 43 to 19. But 44% of
  the rules were of no use to the checks with it, against 57% and 47% in two
  runs without it, so the gain is no larger than the difference between two
  runs. More runs stopped (3 of 16 against 1 and 2; 8 of 48 against 6 on
  `eval16/`), three times as many conflicts were reported about the real
  changes, and our own long documents got conflicts that nobody planted.

On `eval16/` what was planted is found either way: 19 of 22 and 19 of 20
conflicts, 10 of 10 gaps.

**A run no longer stops for a name that is not a word** (T29, E25). The model
keeps the spelling of what a document gives in quotes (`timed out`, 201,
`.claude`); our code refused such a symbol list, and after three tries the
run ended: 24 of 179 runs on specs of this kind. The list is now repaired
before it is checked (`timed_out`, `answer_status_201`), with no change to
any prompt and none to a list that already works. On held-out `eval17/`, six
specs full of such values, 7 of 48 runs finished before and 48 of 48 after,
with 22 of the 24 planted conflicts and 10 of the 12 planted gaps found. On
the second real batch 16 of 16 runs finish (14 and 15 before).

**The translations of a rule vote when they differ only in their symbols**
(T30, E26; 3.14). On a third batch of 16 real changes, run twice each way,
28% and 36% of the rules are of no use to the checks, against 54% and 62%
without the vote.

**A rule without a symbol for what it demands is read a second time** (T31,
E27; 3.15), and **a conflict planted in a real spec is found**: in 13 real
changes that create a new spec, each with one scenario of ours that clashes
with one of its own, 46 of the 52 planted conflicts were found (24 of 26
before the second read, 22 of 26 with it; 29 of 52 without the assumed facts
and links).

**Before a conflict is reported as it is, the model is asked whether the
conditions of the two rules can hold together** (T33, E28; 3.16). On 8 more
real changes the conflicts that nobody planted go from 63 to 56, and on six
specs of ours that hold such pairs from 97 to 19; no planted conflict is
lost. A conflict planted in a real spec under a condition of its own is
found in 10 of 16 runs, 4 of them marked doubtful.

### 2.5 It checks the specs of an agent system, and a real project of one (E29 to E43, T36 to T70)

The rules of such specs are about whole runs, and examples stand next to
them. How that is handled is told in 3.18 to 3.23, and what is left in 4.9.
In short:

- **On fourteen sets of our own** (`eval20/` to `eval33/`, 55 projects, 227
  changes), each written before the step it tests. In the two newest, with
  doubtful conflicts set aside: on `eval32/` (E42) 57 of 60 planted
  conflicts are found (a chain of three rules 20 of 20, a rule that says
  the opposite for one kind of run 20 of 20, an example that breaks a rule
  17 of 20); on `eval33/` (E43) 52 of 60 (chains 20 of 20, numbers that do
  not fit 32 of 40). Of 60 runs on changes that should give no conflict
  none has one, in either.
- **On a real project** (33 spec files, 465 scenarios, four open changes,
  one of which its authors say cannot be built, for four reasons): two of
  the four reasons are found in every formalization, and since step 59 a
  third, the arithmetic one. The newest reports have 7 conflicts that are
  not doubtful: 5 on the change that cannot be built, which are the three
  reasons and nothing else, and 1, 1 and 0 on the three that can be built
  (T70). The reason that is not found is a hand-over between two
  specialists: it is in the clause of a scenario, not in the lines that
  the tool reads (4.9, T71).
- **One step failed its test and was taken out**: several symbol sets for a
  project in parts (4.11).

---

## 3. What makes it work

The solver sees symbols, not words. Each mechanism below repairs one way in
which the LLM's translation into logic can go wrong, and each was measured.
Two more that are kept are told with the problem they answer, in 4.9: a
rule whose translation can never be obeyed is read again (step 55), and the
question whether two rules that clash speak of the same thing (step 56).

### 3.1 Sampling each rule 8 times finds ambiguity, not conflicts (E1, T17)

Conflicts are found as often with 1 translation per rule as with 8, because
all samples of a rule use the same symbols. What the 8 samples show is
disagreement: "the number of failed attempts reaches 5" split into "exactly 5"
and "5 or more", which nobody had planted.

The samples are drawn at temperature 0.7. On `eval8/` at 0.3, 0.5 and 0.7,
conflicts (18 of 21), gaps (18 of 18) and false alarms (none, doubtful ones
set aside) did not change at all (T17). Planted ambiguities were 13, 14 and 14
of 36, but two runs at 0.7 gave 14 and 20, so most of that is noise. The one
clear effect: ambiguities of "only", which show up when the 8 translations
split, fell from 8 of 9 at 0.7 to 3 of 9 at 0.3. The temperature stays 0.7.

### 3.2 Assumed facts help, but only if they can never remove a finding (T1, E2)

- Used as truths, a wrong fact hid a real conflict: 7 of 8 samples agreed that
  "an order cannot be both fulfilled and canceled", which is a business rule,
  and one of the order spec's conflicts disappeared (T1).
- Used only to add findings, in 240 runs no finding was lost and no wrong one
  added (E2).
- The vote is needed: keeping every stated fact gives wrong conflicts in 9 of
  90 runs (E2).

### 3.3 Links: a rule in the other rules' terms (T5, E5)

Asked to say "remove the Property record" with only the symbols of the other
rules, the model answers "not kept in the database" in 7 to 8 of 8 samples
(T5). When the same model chose the symbols, it had described "removed" as
"removed from the active data set", which agrees with keeping the record, in
40 of 40 runs (E3). The question decides the reading. `delete_property` went
from 1 of 40 runs to 8 of 8 (E5).

### 3.4 Facts and links carry a large part of the result (E5, E7 to E9, E12, E13)

The same runs, scored without and with them: 27 → 44 of 48 (`eval/`),
18 → 31 of 36 (`eval2/`), 10 → 15 of 21 (`eval3/`), 18 → 21 of 21 (`eval4/`),
3 → 13 of 18 (`eval7/`), 9 → 18 of 21 (`eval8/`).

### 3.5 Several symbol sets tell how sure a finding is (E4, E5)

With 3 symbol sets on `eval/`, what most sets found was never wrong (43 of 48,
no unexpected conflict), and what any set found missed nothing (48 of 48),
with a few false alarms.

### 3.6 Questions about one concrete situation (T6, T7, E7 to E9)

- Checking links rejected 15 of 60 links on `eval2/`: unexpected conflicts
  6 → 3, at the cost of one planted conflict (32 → 31) (E7).
- Checking readings is a dial, not a fix: it halves the flags on clear rules
  and finds fewer ambiguities (4.1).

### 3.7 Doubtful conflicts are marked, not removed (E6, E8, E9, E10)

- **Two events at the same moment.** The mark went on 48 conflicts on `eval3/`
  and 28 on `eval4/`, all false alarms, and on no planted conflict (E8, E9).
- **It needs to know the event each rule reacts to.** Since the read step names
  each rule's trigger, counted failures ("a PIN check fails for the third
  time") get their event in 72 of 72 runs, and all their false conflicts are
  marked (E10).
- **A situation the assumed facts call impossible** gave 12 more marks on
  `eval3/`, all on false alarms (E8). On `eval/` it also hit 2 planted
  conflicts (E6), which is why doubtful conflicts are marked and not dropped.
- **Three more reasons for the mark came later**, five in all: a situation
  that says more than an example does (3.18), two rules that speak of two
  different things (4.9), and two rules that do not clash as they are
  written (3.22). The last two are the model's answer to a question about
  the two rules, where the first three are worked out by Z3.

### 3.8 A second reader finds most ambiguities (T9, E9, T13, E12)

A model of another family translates every rule 8 times too, and the
translation stands only if more than half of its answers mean the same.

- **Held-out:** 14 → 30 of 36 planted ambiguities on `eval4/` (E9), 17 → 32 of
  36 on `eval7/` (E12).
- **Why it works:** on ambiguous words its own 8 answers split. They had no
  majority on 15 of 33 planted ambiguous rules, and on 34 of 321 other rules
  (T9).
- **Its price:** flags on clean specs went from 7 to 15 (E9) and from 5 to 9
  (E12), in 18 runs.
- **Fewer flags, same finds (T13).** Comparing the two readings only where the
  events of the rule's condition happen cut the clean-spec flags on the saved
  E9 runs from 21 to 15, and lost nothing.

### 3.9 A finding says when it depends on an ambiguous rule (T15)

Each ambiguous rule is tried once more with its other reading, by the solver
alone, and a conflict or gap that is gone with it says so. On the saved runs of
`eval2/` to `eval7/`, of 186 flags with two readings, the other reading changes
a conflict in 15, only a gap in 48, and nothing in 123. No finding is added or
removed.

### 3.10 Gaps are asked once for each event (D8, E13)

A search over all situations returns variations of "nothing happens". Asked
once for each event instead, on the same runs of `eval8/`:

- **Planted gaps:** 0 of 18 found before, 18 of 18 after. The gap planted in
  the 30-requirement spec: 0 of 3 and 3 of 3.
- **False gaps:** 4 of 18 clean runs, when "the slot is free" and "the slot is
  taken" became two symbols (4.2). Since T20 a gap that the assumed facts rule
  out is marked doubtful, as conflicts are, but that rarely happens (4.2).
- **Other gaps on clean specs:** 21 in 18 runs, all cases that the specs do
  leave open. 6 of them were cases we had left out without noticing.

### 3.11 Rules that share no symbol are not tried together (D8, E13)

Such rules cannot contradict each other, so the conflict search skips them.
The 1054 conflicts of the saved models do not change. The 30-requirement spec
falls into 16 to 18 families of rules, and its solver stage went from 26 to 34
s down to 0.4 to 0.9 s. It also gave 6 of 6 planted conflicts, no conflict on
the clean version (doubtful ones set aside), and the right number of
requirements in every run. One spec is thin evidence: in a document whose rules
all meet in a few symbols, nothing is saved.

### 3.12 A document of 100 requirements works, with a longer read answer (E14)

The read step writes every requirement and every symbol into one answer. For
100 requirements that answer is 16,799 tokens, about 170 per requirement, and
with the old limit of 8192 it was cut off, so every run would have failed.
With a limit of 24576 (room for about 140 requirements in the server's window
of 32,768 tokens), all 12 runs read the right number of requirements, with
about 206 symbols:

- planted conflicts 6 of 6, the planted gap 3 of 3, no false gap on the 20
  covered events;
- one false alarm in 3 clean runs, not marked doubtful: "reserve a seat"
  against "release a seat unpaid for 30 minutes", one seat symbol for all
  seats in one snapshot;
- one rule rejected in every run, a sentence we wrote unclearly ("has not
  checked in 30 minutes before departure");
- the solver stage took 35 s per model (about 5 s since T63, see 4.10), a
  full run with the wording about 10 minutes.

### 3.13 A question about two outcomes finds conflicts said in other words (T22, E18)

Of the 153 planted conflicts of E8 to E16, 21 were missed. In 13 of them the
two rules demand opposite things with two different symbols ("take the price"
as `payment_taken`, "refuse all payments" as `payment_refused`), and no
assumed fact connects the two. The open question of step 4, "which facts
connect these symbols?", often does not mention the pair that matters.

Check 4 of step 6 asks about exactly those pairs. For two rules that can
apply together, do not react to two different events, and demand things that
share no symbol, the model is asked 8 times whether both outcomes can hold in
one snapshot. It sees the two outcomes only, not the requirements. If more
than half of the answers say "impossible", that is one more assumed fact, and
Z3 proves the conflict with it.

| | Without the check | With it |
|---|---|---|
| the saved runs of E8 to E16, doubtful conflicts set aside (T22) | 129 of 153 | 142 of 153 |
| held-out `eval12/`, all 12 conflicts said in other words (E18) | 27 of 36 | 34 of 36 |

- **What it recovers:** 13 of the 21 old misses and 7 of the 9 on `eval12/`,
  among them retention periods ("delete the token record" against "keep
  every token record for two years").
- **What it asks:** 2 to 4 pairs for a spec of six rules; 9% (T22) and 14%
  (E18) of the pairs were called impossible.
- **Its price** is more conflicts that nobody planted (4.6).

### 3.14 Translations that differ only in their symbols vote (T30, E26)

On real specs the read step lists a general and a specific symbol for one
outcome, and the eight translations of a rule use different ones. By the
count of 3.1 these are several meanings, and the rule was ambiguous or
rejected. Now step 3 keeps what the translations share:

```
"WHEN move succeeds THEN display success message with archived name and list of updated specs"
3 x  move_succeeds => success_message_displayed
2 x  move_succeeds => (and success_message_displayed spec_summary_displayed)
1 x  move_succeeds => (and success_message_displayed specs_updated)
1 x  move_succeeds => (and success_message_displayed updated_specs_tracked spec_summary_displayed)
```

- **The vote.** Z3 is asked which translations entail which. The strongest
  one that more than half of the usable translations entail becomes the
  translation of the rule (the first line, 7 of 7).
- **Its condition.** No two translations that use the same symbols may
  differ in meaning. "= 5" against ">= 5" is two readings of the words and
  stays a question. Without the condition the vote would accept 30 of the
  72 planted ambiguities that step 3 flags in the saved runs of `eval7/` to
  `eval12/`; with it, 5.
- **On real changes it was not built on** (`real3/`, two runs each way): the
  rules of no use to the checks go from 54% and 62% to 28% and 36%, and the
  questions to the author about a rule of the change from 83 to 45.
- **On `eval18/`**, written to measure the cost: 18 of 18 planted conflicts
  and 18 of 18 planted gaps both ways, and 11 of 36 planted ambiguities both
  ways. The vote took 5 planted rules; one was still reported by the
  question of 3.6.
- **Its price**: a voted rule can say less than its words (the list of
  updated specs above is not in the formula); a split that the vote settles
  is asked about only if the model proposes another reading itself; and
  more rules in the checks give more conflicts on real specs (4.8).

### 3.15 A rule without a symbol for what it demands is read a second time (T31, E27, T68)

The read step lists the symbols for a whole document in one answer, and for
a long one it leaves some out. A rule then has nothing to say its outcome
with, and the model writes that it demands nothing:

```
"WHEN file write fails THEN let the error bubble up naturally with file path"
first round    file_write_failed => true
second read    adds  error_bubbles_up_with_path
second round   file_write_failed => error_bubbles_up_with_path        8 of 8
```

- **Which rules**: those that are not accepted after step 3 and have a
  translation that demands nothing. In our own sets that is 0 to 2 rules in
  a whole set; in the real batches one rule in ten to one in five.
- **The second read** is the read step again, for those rules alone, with
  the symbols so far in front of it and one paragraph that says a symbol is
  missing. The rules are translated again with the longer list.
- **Nothing gets worse**: a rule takes its new translation only if it is
  accepted now, and an added symbol stays only if such a translation uses
  it. Told that a symbol is missing, the model also adds one where none was
  (`vehicle_not_checked_in` next to `vehicle_checked_in`).
- **On the documents it was developed on** (the second and third real
  batch, 30 to 60 scenarios each) the rules of no use to the checks fall,
  within one run, from 30% to 18%, from 38% to 21% and from 29% to 24%.
- **On held-out `real4/`** (13 new specs of 14 to 31 scenarios, twice each
  way) it is one point: 16% and 14% of no use against 17% and 16%, which is
  what two runs differ by. The rules without a symbol for their outcome
  fall from 58 to 17, but there were few of them. No loss could be traced to
  it. So the test shows no harm and a small gain, and the larger gain only
  on development data; it was kept on that ground.
- **On the project of an agent system**, counted later (T68): 236 of the
  2,384 rules in its 95 parts against the application's spec files have a
  translation that demands nothing, and the second read
  gives 202 of them one that is accepted. No conflict that is not doubtful
  has one of these rules, so no finding has come of it there yet.
- **Its limits**: the symbols it adds are about one rule
  (`openspec_dir_created` next to `openspec_dir_exists`), so such a rule
  can clash with another only through the facts and questions of 3.2 to
  3.13; and a rule with no usable translation at all is not read again.

### 3.16 A question about the conditions of two rules that clash (T32, T33, E28)

Most conflicts that nobody planted in real specs are in a situation that
cannot happen (T32): to the solver a file can be read and not exist. The
doubtful mark of 3.7 is made for that, but it needs an assumed fact that
says so, and the facts of step 4 rarely do.

```
R5   "WHEN agent reads tasks.md AND incomplete tasks are found THEN display warning ..."
R7   "WHEN tasks.md does not exist THEN proceed without task-related warning"
asked     A: TRUE tasks_md_read, FALSE all_tasks_complete     B: FALSE tasks_md_exists
answers   6 of 8 "impossible": "A file cannot be read if it does not exist."
```

- **Which pairs**: two rules that would be reported as a conflict that is
  not doubtful, with two different conditions. A rule and a special case of
  it are not asked about.
- **What an answer does**: more than half "impossible" is an assumed fact
  about the two conditions. A conflict proven from the rules alone stays,
  marked doubtful; one that needed an assumed fact is not found.
- **Its own prompt.** Asked with the prompt of 3.13, the model also called
  impossible what a well-behaved system would prevent ("A server in
  maintenance mode does not allow clients to submit messages"), and 5 of 50
  planted conflicts of our sets were marked. The prompt now says that
  "impossible" means excluded by the meaning of the words alone; with it,
  none of the 50 is.
- **Held-out** (each run scored with and without the new facts):
  `eval19/`, six specs whose clean versions hold such a pair: clean runs
  with a conflict 0 of 18 against 11, conflicts that nobody planted 19
  against 97, planted conflicts 48 of 54 both ways. `real5/`, 8 real
  changes: conflicts that nobody planted 56 against 63, planted conflicts
  unchanged.
- **Its limits**: it still marks R1 against R5 in the order example of the
  Kiro blog ("An order that has been canceled and refunded cannot currently
  be an active submitted order ..."), in 3 of 3 runs; and of its 10 marks on
  `real5/`, 3 call two flags of one command impossible ("--default" and
  "--no-default"), where what the tool does with both is a fair question.

### 3.17 A conflict between a rule and a special case of it says so (T35)

Real specs state a rule and, next to it, its exception, and the two clash
wherever the exception applies. The solver cannot know what was meant, but
it can prove the form: the condition of one rule entails the condition of
the other, and not the other way round. Such a conflict gets a remark in
its title ("R2 is a special case of R1") and one sentence: "If R2 is meant
as an exception, R1 does not say so." It stays a conflict and is counted as
before. On real specs one conflict in three to six that nobody planted has
the form (22 of 56 in `real5/`, 26 of 148 in `real4/`); none of the
conflicts in our own sets has it. A rule that always applies is left out,
so "never backorder" against "backorder when stock is missing" keeps its
title.

### 3.18 The specs of an agent system: a whole run, examples, twin names, a project in parts (T36 to T38, T49 to T53, E29, E30, E36, E37)

The specs that the tool is meant for say what a run of an agent that calls
tools may contain. A trial on such a project, TestingTheAgents (33 spec
files, 465 scenarios, four open changes, one of which its authors say cannot
be built; T36), showed what stood in the way, and steps 44 and 45 are the
answers:

- **A situation can be a whole run** (`--whole-run`). "WHEN a call of
  `ship_parcel` succeeds in a run with a plan THEN an earlier call of
  `request_signoff` was approved" and "WHEN an express request is handled in
  a run THEN `request_signoff` is not called" react to two happenings of one
  run. Read as moments their conflict is doubtful: on held-out `eval20/` all
  12 planted ones were found and all 12 marked. With the option, 12 of 12
  are reported as they are (E29).
- **With that option the read step is told so too** (step 52; T49, T50,
  E36). Its prompt says that the symbols describe "one snapshot of the
  system: what is the case or is happening", and in specs about runs it
  often described a symbol as a moment, "a call to ask_grower is being
  made": 82 of 771 symbols in the runs of `eval26/`, in 35 of 48 runs. The
  questions of step 6 are answered by the descriptions; asked whether an
  earlier approved call means that, the model said no. One more paragraph
  says that every symbol is a fact about the run as a whole. On held-out
  `eval27/`: 0 of 723 symbols described as a moment, where 85 of 752;
  chains of three rules found in 12 of 12 runs, where 3 (all 9 misses had
  that one cause); the other conflicts and the changes that should give
  none are as before. 11 of the 12 chains are then proven from the rules
  alone: "an earlier call was approved" is translated with the symbol of
  the call in it.
- **An example is one case** (`--examples`). Scenarios that describe one
  request under different fixtures clash when read as rules. A conflict
  with examples counts as it is only when every example in it makes the
  other rules apply by its own case, which Z3 decides. Changes that only
  add examples had a conflict in 6 of 12 runs before and in none after
  (`eval20/`); read as rules 11 of 12 such changes of `eval21/` have one,
  with the mark none (E30).
- **And its own case must be impossible with the other rules obeyed** (step
  53). An example in which a call is refused makes "the call never
  succeeds for an item that is held back" apply, and the two can be obeyed
  together; they were set against each other in a run in which a call
  succeeded, the condition of a third rule (T52). On held-out `eval28/`
  changes that should give no conflict have one in 1 of 36 runs, where 8.
  One planted conflict of 24 is lost: the outcome of its example has a
  symbol of its own, and nothing links it to the rule's (E37).
- **A link that only renames is asked about with both symbols.** The link
  step restated "`shipping.max_batch_parcels` is 50" as a demand on
  `shipping.max_parcels`, and the test of a link, which does not show the
  rule's own symbol, confirmed it. A second question shows both. Changes
  that add such a setting had a conflict in 11 of 12 runs before and in
  none after, and the question confirmed 17 of the 18 links on the changes
  whose conflict needs one.
- **A project too large for one document is checked in parts**: one
  document for each spec file that the change does not touch, with the
  files it touches, and one report. A finding among the rules of the change
  says in how many parts it was found.

On the project itself, against the 24 spec files of its application (T38):
the contradiction between two rules that the authors name is found in 16 of
24 parts, and no conflict among the rules of the three changes that can be
built is found in more than one part. What it costs and what it misses is in
4.9.

### 3.19 A question whether what one rule demands makes another rule apply (T39 to T48, E31, E32, E35)

A contradiction can be a chain of three rules of which no two clash. "WHEN a
call of `check_in_guest` succeeds in a run with a plan THEN an earlier call
of `ask_manager` in the run was approved", and "WHEN a call of `ask_manager`
is made THEN the run is not a late-arrival run": in a late-arrival run with
a plan in which a guest is checked in, the first demands an approval and the
second forbids the call. But the second applies only where the call is
made, and nothing says that an approved call is a call that was made. The
links and the question about two outcomes connect what two rules demand, the
question of 3.16 their two conditions. Nothing connected what one rule
demands with the condition of another.

- **The check** (step 6, check 6). Z3 picks the pairs: where rule a
  applies, alone or with one more rule, rule b cannot apply as well without
  a clash between the two. For each part of the condition of b that a does
  not settle, the model gets the words of a and that one fact, and is asked
  eight times whether the fact is the case wherever a applies and is
  obeyed. More than half "yes" is an assumed fact. At most 200 questions
  for a document (40 until step 54); for a change, only pairs with one of
  its rules. The questions of 3.16 and 3.22 and the one about two different
  things (4.9) have the same limit, and have not reached it.
- **The form of the question decides** (T39, four rounds on the saved runs
  of `eval20/`, `eval21/` and of the real project). With the question about
  two outcomes, the model takes what a system needs for what the words say
  ("to give the return label it must have found the parcel"), and a change
  that should give nothing got a conflict. With a stricter prompt and the
  symbols of the demand nothing is gained, because a symbol can say less
  than the rule ("succeeds once" as a count). With the words of the rule
  and a whole situation the model also judges the other facts: 17, 21 and
  29 steps said yes to on three changes of the project. The frozen form is
  the words of the rule, a prompt of its own, and the one fact alone: 2, 6
  and 15.
- **Held-out** (`eval22/`, E31), the same runs with and without the facts
  of the check, doubtful conflicts set aside: the chains are found in 12 of
  12 runs, and in 2 without; an example that breaks a rule by what it
  demands itself in 12 of 12, and in 0 without, because the answer also
  tells that the example describes the situation of its conflict (3.18). A
  change where the demand only looks like the condition ("the card was
  verified at check-in", and a rule about calls of `verify_card`) has a
  conflict in 1 of 12 runs either way; none of the 59 questions asked there
  was answered yes. On the saved runs of `eval21/` the examples that break
  a rule go from 4 to 10 of 12, and on those of `eval20/` nothing is lost
  and no change that should give nothing gets a conflict.
- **On the project** (T40, T41): the missing approval, the second of the
  authors' four reasons, is in the report of the change that cannot be
  built, "if the assumed facts hold", in two runs of two: once asked on the
  saved parts of the first run, once in a run from scratch.
- **The fact is a statement to judge, not a given** (step 48; T41 to T43,
  E32). The run from scratch showed a wrong step that our sets did not
  have: a rule that applies in several cases ("WHEN a call of this tool or
  of that tool is made"), and the fact that the second is called. 5 of the
  35 steps said yes to were wrong, and 6 of the 7 conflicts that the
  question added were artefacts. One sentence about such rules changed
  nothing (7 of 8 "yes" before and after, T42). The model's reasons showed
  the defect: shown B as a fact marked TRUE, it took B as given and found
  that the rule then applies. The prompt now says that B is not given, and
  asks whether B must be true. Held-out (`eval23/`, the same runs asked in
  both forms): a change where the rule about two calls must not be taken
  for a rule about one has a conflict in 6 of 12 runs before and in 0
  after; the wrong step has 2 to 7 of 8 "yes" before and 0 of 8 after in
  all 12; the chains are found in 9 and in 10 of 10 runs, the examples
  that break a rule in 3 of 3. On the project the question now adds 2
  conflicts over the four changes: the missing approval, and one that
  holds under one reading of an ambiguous rule (T44).

- **Which situations count, and what makes the statement true** (step 51;
  T47, T48, E35). Asked a second time on the same runs with the same
  words, the step from "an earlier call was approved" to "the call was
  made" had 3 and 4 of 8 answers in two of 12 runs where it had 8 and 7.
  Some answers read "a situation in which the requirement applies" as any
  run of a system that has the rule, also one in which its condition is
  not met. The prompt now says that the condition is the case in the
  situations that count. With that the model also says yes, rightly, where
  the condition alone gives the statement ("WHEN a call returns a refusal",
  and "a call is made"); such a yes is written as `A_a => p`, because with
  the demand of the rule in the fact a situation that the other rule
  forbids by itself was reported as a conflict (2 more on the project,
  gone again). On three earlier sets, three askings each: planted
  conflicts found in 177 of 183 askings before and 182 after; 55 and 92 of
  110 steps with the same vote three times. Held-out (`eval26/`, E35): 58
  and 60 of 72; 22 and 39 of 46; no change that should give no conflict
  has one, either way.

### 3.20 A rule that comes back once for each of its events is one rule (T45, E33)

11 of the 36 runs of `eval23/` stopped before the checks (E32): the read
step had returned a scenario under its label twice. What came back (T45,
156 reads of the documents of `eval20/` to `eval23/`): the same scenario
with the same words, once for each of its two calls, and only the trigger
differs. "WHEN a call of `ask_chef` or `hire_waiters` is made THEN ..." came
back with the trigger `ask_chef_called` and again with
`hire_waiters_called`, in 13 of the 36 reads of that set and in none of the
120 of the three sets before. A rule has one trigger, and this rule reacts
to either of two events. In 3,191 saved runs an id came back twice only in
those 11.

- **The repair** (step 49): rules that come back with one label and the
  same words are one rule. Its trigger is the one they share, or none. No
  prompt changed, and the translations never saw the trigger: the rule is
  written as `(or order_lenses_called order_frame_called) => ...`.
- **Held-out** (`eval24/`, E33), each change run three times with the code
  before and after: 25 of 36 runs finish before, 36 of 36 after. A rule
  that says the opposite of the rule about two calls, for one of them, is
  found in 8 and in 12 of 12 runs, all proven from the rules alone; an
  example that breaks a rule in 6 and in 11 of 12. No change that should
  give no conflict gets one, either way.
- The set's "quiet" changes each get a gap about them, with either code:
  their second rule is the only one about its call and covers one kind of
  run. The set was written so; it is not an effect of the repair.

### 3.21 The question about two outcomes says what does not count (T46, T47, E34)

The question of 3.13 is asked of many more pairs when a situation is a run
(3.18), and on the real project it was the largest source of conflicts that
are not real: 9 of the 18 conflicts that are not doubtful in the four
reports rested on one of its answers, all with a rule of another spec file
(T46). Check 4 called 185 of 5,052 pairs impossible there.

- **The wrong answers have two shapes**, by the sentences the model gave.
  How a system works: "a request that is refused generates an audit event,
  so the audit log cannot be empty"; "a tool cannot be called if the module
  containing it was not imported". And two things taken for one: "a run
  cannot have zero tool calls if the maximum is 40".
- **The prompt names both as no reason** (step 50): do not assume how the
  system works, or that anything succeeds or is written down; and the two
  statements can be about two different things.
- **On the project** (T47, the same parts asked again): the 9 conflicts are
  gone; the reports have 5, 2, 2 and 1 conflicts that are not doubtful,
  where 9, 3, 3 and 3. Check 4 calls 98 pairs impossible. The two reasons
  of the authors that were found stay.
- **Held-out** (`eval25/`, E34), the same runs asked with both prompts:
  a contradiction said in other words is found in 12 of 12 runs both
  times; a change that should give no conflict has one in 5 of 24 runs
  before and in 3 after.
- **What it costs** (T47, saved runs of `eval12/`, asked again with both
  prompts): 32 of 36 planted conflicts found, where 33; and 12 conflicts
  that nobody planted, where 18. The one that is lost is "delete the
  payslips" against "keep every payslip for ten years", written as a
  number (4.2): possible by the two statements as written. The rule we had
  set, that nothing planted is lost on saved runs, was not met; the prompt
  was kept because it gains more than it loses.

---

### 3.22 A question whether two rules that clash do so as they are written (T69, E42)

Every check above sets formulas against formulas. A formula can say more
than the words of its rule, and the conflicts that nobody planted and that
were left after 3.18 to 3.21 and the two steps of 4.9 came from that: "it never succeeds for a load
that is marked for rewash" written as "it never succeeds", or an example
"... while another page links to it" written with the condition of the
example before it. So for each conflict of two rules that is found and not
doubted, the model gets the words of the two rules and the situation of
the conflict, writes down what has to happen for each to be obeyed, and
says whether the two clash as they are written. More than half "apart"
marks the conflict as doubtful.

- **The form of the question decides** (T69, on 480 saved conflicts with a
  known answer). Asked about one rule at a time, "does the formula say
  more than the words here?", the model doubted 31 of 271 planted
  conflicts: a formula that says less, "succeeds once for v9" as
  "succeeds", was taken for one that says more. Asked about the two rules
  together it doubted 1, and none when it first writes down what has to
  happen for each rule.
- **A way of writing a situation mattered again.** The trial showed a fact
  as "engineer_on_duty is FALSE (At least one engineer is currently on
  duty.)", and the model read the description: 6 planted conflicts of an
  older set were called apart. Written as the tool writes it, "FALSE:
  engineer_on_duty (...)", none is.
- **On the saved runs of 16 result files**, with the check as built: none
  of 362 planted conflicts that are found is marked, and 93 of 372 that
  nobody planted: 11 of 13 on the sets about an agent, 45 of 186 on real
  OpenSpec changes, 37 of 173 on four older sets.
- **On held-out `eval32/`** (E42): 57 of 60 planted conflicts are found
  without the mark and with it, and the one conflict that nobody planted
  is doubted. The rule set for the step is met. One conflict is little:
  the set shows that the check costs nothing, less than one question for a
  run.
- **On the project of an agent system**: the authors' two reasons stay,
  and the conflicts on the three changes that can be built go from 4 to 2
  in one formalization, whose reports now have 5 conflicts that are not
  doubtful (3, 1, 1 and 0), and from 6 to 3 in another.
- **Its limits**: a conflict of three rules is not asked about; and where
  a conflict rests on a guess about how a system works, the model makes
  the same guess reading the words.

### 3.23 Numbers that do not fit: the ends of a range, and a total and its parts (T70, E43)

A contradiction can sit in numbers, with no rule that says the opposite of
another: "for every b from 1 up to 30, `strike_blank` succeeds b times and
the work is handed over to the assayer b times" against "the tool calls
and hand-overs of a run do not exceed 40". One reason why a change of the
real project cannot be built is of this kind. Two things were missing.

- **The ends of a range.** A conflict is a group of rules that cannot be
  obeyed where their conditions hold. "For every b from 1 up to 30" leaves
  b open, and with 5 the rules can be obeyed. So a group whose rules can be
  obeyed is tried again with each whole number of its conditions at its
  largest and at its smallest value. Only the ends: limits and sums grow
  with the number.
- **A total and its parts** (step 6, check 9). To Z3 the total, the calls
  and the hand-overs are three numbers. For every two whole numbers that
  the rules use, the model gets the two descriptions and says whether
  everything one counts is also counted by the other, or nothing is counted
  by both. A total with two parts that are apart gives an assumed fact,
  `(>= total (+ part part))`. A setting, or a size that a request names,
  counts nothing.
- **On saved runs** (T70). The search alone gains and loses no conflict on
  10,067 saved models. The question, asked 2,626 times, gives 48 facts, of
  which 1 is doubtful, and no conflict on a change that can be built or on
  our own sets.
- **On held-out `eval33/`** (E43), with doubtful conflicts set aside: a
  range of calls that goes past a cap is found in 18 of 20 runs, and two
  counts that fit a budget alone and not together in 14 of 20; neither in
  any run with the code before. The first needs the search only; of the
  14, 11 need a fact of the question. No change that should give no
  conflict has one, in 60 runs: a smaller range that fits, a range of
  things that an answer lists, one more setting above the budget. The
  chains are found in 20 of 20 runs as before.
- **On the project of an agent system**, asked on its saved parts: the
  arithmetic reason is found in 9 of 24 parts, where in none, and the three
  changes that can be built have the conflicts they had (T70).
- **Its limits**: a range that the translation leaves out of the condition
  (6 of the 8 misses on `eval33/`), an end that is a setting of another
  rule, and a rule that is rejected; a wrong link about numbers now gives a
  conflict at an end, which the question of 3.22 doubts (11 in 120 runs);
  an example is set against the rule for a range at its largest value, and
  is marked for the example (29); every two numbers are asked about, 57
  questions for a part of the real change that cannot be built.

## 4. What does not work yet

### 4.1 Ambiguity: finding them costs flags on clear rules (E4 to E9, T7, T9, T13)

Planted ambiguities on the held-out `eval4/` (E9), 9 per kind:

| | Sampling only | Questions (default) | Questions, 7 of 8 | Second reader (with T13) |
|---|---|---|---|---|
| a boundary ("after", "three times") | 2 | 3 | 3 | 6 |
| what an "and" / "or" covers | 4 | 4 | 6 | 6 |
| what an "only" covers | 9 | 5 | 5 | 9 |
| what an "if" covers | 4 | 2 | 2 | 9 |
| **all, of 36** | **19** | **14** | **16** | **30** |
| flags on rules of clean specs (18 runs) | 12 | 7 | 18 | 15 |
| flags on other rules where nothing was planted | 44 | 22 | 62 | 59 |

- **One model is confident** where a reader is not, whatever it is asked (T7).
- **A second model** finds most planted ambiguities, at about one flag per clean
  spec. Some of those flags may be real ambiguities that nobody planted; there
  is no ground truth for them.
- **A setting tuned on development data did not hold:** "7 of 8" gave 27 of 36
  there (T8), and 16 of 36 here.
- **It depends on the set.** One model found 14 to 20 of 36 on `eval4/` to
  `eval9/`, but 7 of 36 on `eval10/` (E16), where the 8 translations agreed on
  all 9 planted "if" rules.

### 4.2 The choice of symbols is still the fragile step (E1 to E3, E10 to E13, E16, E18, T10, T12, T14, T20, T22)

- With symbols drawn again on every run, the login spec's conflicts are found
  in 3 to 9 of 10 runs instead of 10 of 10 (E1 to E3).
- **A state can be read as an event.** "WHEN a member is suspended" got the
  event `member_suspended`, so its planted conflict looked like two events at
  once and was marked doubtful in 3 of 3 runs (E10). A prompt sentence did not
  change that (T12). It was the exception: on `eval6/`, four other states
  after WHEN were read as states in 12 of 12 runs (E11).
- **A prompt change can break an old result.** Two changes to the read prompt
  broke `delete_property` (4.3, T10), so the development specs are now run
  after every prompt change.
- **Two symbols for one thing.** "Take the price" (`payment_taken`) against
  "refuse all payments" (`payment_refused`) was missed in 3 of 3 runs (E12).
  The questions about outcomes now find it, in 3 of 3 of the same runs (3.13).
- **Two symbols for two complementary conditions give false gaps** ("the
  slot is free" / "taken", "the car passes" / "fails"): in 3 to 5 of 18 clean
  runs per set (E13, E15, E16). To Z3 the slot can be neither. A gap that the
  facts rule out is marked doubtful, but the model rarely votes the fact that
  one of the two always holds: 2 of the 13 false gaps in T20 and E16 were
  marked. For some pairs it is right not to (a payment can also be pending).
  Left as a known limit.
- **"Remove" against "keep" is found in 10 of 21 runs** (E10 to E13): 3 of 3 in
  `backup`, `lab` and `skipass`, 1 of 3 in `photos`, 0 of 3 in `messages`,
  `auctions` and `clinic`. When it is missed, the link read "remove" in
  another way that the words allow ("removes the message" as "not
  delivered", E10); or "keep for seven years" became a number,
  `listing_retention_years = 7`, that nothing clashes with (E11, E12); or the
  translations of the "keep" rule scattered and it was rejected (E13). A
  prompt sentence calling "remove" and "keep" opposites made it worse and was
  dropped (T14). With the questions about outcomes it is 13 of 21 on the same
  runs (T22), and 4 of 6 runs for the two retention conflicts of `eval12/`
  (E18). A retention period that became only a number is still hit or miss:
  "the payslips are deleted" together with `payslip_retention_years = 10` was
  called impossible by 8 of 8 answers in one run and by 4 of 8 in another.

### 4.3 Wrong facts and links exist (T6, T8, T10, E9)

- A majority can agree on something wrong: a wrong link passed 7 to 1 in a
  development run (T6).
- **A wrong fact can hide a conflict, although facts are add-only.** In
  `delete_property`, "a deleted property has its record removed" made D4
  impossible to obey, and a conflict needs two rules, not one rule against the
  facts. The conflict was found in 3 of 7 runs (T8). Facts that make a
  requirement impossible to obey are now checked against its words; on the
  three saved failing runs this recovered the conflict once (T10).
- A wrong fact can also make a conflict (`printing_overlap`, E9).

### 4.4 Not measured

- **Scenarios** have no ground truth. **Gaps** have one only since `eval8/`.
- **A conflict that needs rules of three spec files** of a project in parts:
  none is planted, and the tool cannot find one (4.9). A chain of three
  rules in one document is measured since `eval22/` (3.19).
- **The plain-language wording** was checked by hand only (L9). On a long
  spec it buries a gap: each lists every other event as FALSE, about 70 lines
  at 100 requirements (E14).
- **The second reader on a long spec** was run once (T26). It could not run
  in E14, because every request kept 4,096 tokens for an answer that needs
  about 200; with 1,024 it fits its server's window. On one run of each
  version of the spec of 100 requirements it raised 9 ambiguity flags on the
  clean version, where the main model alone raises 2, and none of the 100
  rules has a planted ambiguity.

### 4.5 The limits of the change check (T21, E17, T23, E19, E20, E21)

- **By default every change is a full run.** The merged spec is formalized
  again each time, so that old and new rules share their symbols. The saved
  model of `--incremental` avoids that. It found 4 of 54 conflicts less than
  the full run on `eval14/`, and the same 72 of 72 on `eval15/` (2.4).
- **A new rule read next to the saved symbols is tied to a saved event more
  often than its words justify.** The sentences added to the read prompt
  (T25) cured the case they were written on and no other. On `eval15/`, with
  them as without (E21):
  - a saved event became the trigger of a rule about a state in 6 of 36
    cases ("WHEN an observing session is held in the lecture room THEN ..."
    got "a guide starts an observing session");
  - a new symbol was described through a saved event in 3 of 3 runs of one
    case ("the number of items in the order being collected"; the full run
    wrote "the number of items in the order"). The translations of that rule
    then split, and it was ambiguous in 3 of 3 runs, against 1 of 3 in the
    full run.

  No conflict was lost to this on `eval15/`. On `eval14/` it cost 3 (E20).
- **With `--incremental` the specs of a project must fit one read answer**,
  about 140 scenarios (3.12). Without it a larger project is checked in
  parts (3.18).
- **The saved model lasts until the specs change.** Archiving a change
  changes them, and the next check then pays one full run again. So
  `--incremental` saves work for several changes against the same specs, or
  for one change checked many times, not for a single check after every
  archive. Carrying the model of the archived change over is not built.
- **A scenario with new words is the change's, whatever the words are.** If
  its old words gave the same finding, the finding is still shown as the
  change's (2 runs of E19).
- **Removed rules are asked about, not compared.** For a removed rule Z3 is
  asked whether its own situation is still covered. A removed rule that was
  rejected (its translations scattered) cannot be asked about, and removing
  a rule that reacted to no event (a state) is never reported.
- **The 25 projects here are small and written by us** (`eval11/` to
  `eval15/`, `mixed/`). Real projects came later: 69 archived changes of the
  OpenSpec tool's own repository (4.8), and the four open changes of a
  project of an agent system (4.9).

### 4.6 The questions about outcomes also report conflicts that nobody planted (T22, E18)

With check 4 (3.13), the clean runs with a conflict that was not planted went
from 3 to 13 of 144 on the saved runs of E8 to E16, and from 0 to 3 of 18 on
`eval12/` (doubtful conflicts set aside). Over all versions such conflicts
went from 32 to 88, and from 1 to 28. They are of three kinds:

- **Two rules that really can apply together, with nothing saying which one
  wins.** "Start the selected program" against "stop all brushes" when the
  emergency button is pressed. 7 of the 10 new clean runs of T22 are of this
  kind; the tool is right, and the spec is not as clean as we thought.
- **The planted rule also clashes with a third rule.** "Refuse all payments"
  clashes with "take the price", as planted, and with "add the top-up to the
  balance" too (20 of the 56 added conflicts of T22).
- **Artefacts of the one snapshot.** "Release the coat when the guest shows
  the token" against "add a coat to the list of unclaimed coats after 30
  days": a coat collected late falls under both, and 8 of 8 answers say that
  a coat cannot be released and on that list at once. Over time there is no
  clash. This one pair gives 24 of the 27 added conflicts of `eval12/`, and
  all 3 of its clean runs with a conflict.

Each of these conflicts says "if the assumed facts hold" and quotes the fact,
so a reader can judge it. Two more limits: an outcome that is not one definite
state ("a payslip younger than ten years is retained") is not asked about;
and at most 40 pairs are asked about, while the specs of 30 and 100
requirements have several hundred.

### 4.7 The evaluation is small

Eleven sets with 66 base specs (297 versions), eighteen specs written like
tool specs (78 versions), two longer specs, six more specs with conditions
that exclude each other (30 versions), twenty-five OpenSpec projects with
139 changes, and fifty-five projects about an assistant that calls tools
with 227 changes, all written by us. Two real projects: 69 changes of the
OpenSpec tool's own repository (E23, E24, E26, E27 and E28), and the four
open changes of a project of an agent system, which is no held-out test
(4.9). 35 held-out tests, from 16 runs to a few hundred each; one main
model. A paper still needs a second model and a second real project of an
agent system. One leak is known: an
example in the read prompt came from the domain of an `eval3/` spec (D4). And
one clean spec, `shelter_clean` in `eval9/`, has a conflict we did not plan
(E15).

The runs of one spec mostly agree, so the numbers rest on fewer cases than
they seem to: of the 79 planted conflicts of the first ten held-out tests
(E5 to E16), 64 were
found in all 3 of their runs, 7 in none, and only 8 in some (T15, E13, E15,
E16).

---

### 4.8 What a real project shows (E23, T27, T28, E24, T29, T30, E26, T31, E27, T32, T33, T35, E28)

Three batches of 16 changes of one real project, and 21 changes that create
a new spec, so a first sign.

- **The question about two conditions removes one conflict in six to one in
  nine** of those that nobody planted (129 of 156 left in T33, 56 of 63 in
  E28), and what it marks is right in 7 of 10 marks that were read. What is
  left is the rest of T32: a general rule against its exception, wrong
  facts, and the situations that the model did not call impossible.
- **A conflict planted under a condition of its own is found in 10 of 16
  runs** (E28), against 46 of 52 for one with a copied condition (E27). 4 of
  the 10 are marked doubtful, because the planted mode was read as an
  event; 4 of the 6 misses are a rule without an agreed translation.
- **What a reader of a real report still has to sort**: of the 63 conflicts
  that `real5/` reported as they were, 7 are doubtful since the question
  about two conditions, 22 carry the remark of 3.17, and 34 are left
  without any mark (T35).

- **The conflicts that nobody planted are not contradictions** (T32). Of 40
  conflicts that 13 real specs got in one run, not doubtful, 20 were read:
  none is a contradiction that the author would not have meant. 12 are
  artefacts, 8 of them in a situation that cannot happen (a file is read
  and does not exist), because the solver lets two conditions hold together
  that exclude each other by what they mean. 7 set a general rule against
  its own exception, which is how these specs are written. 1 is a fair
  question: two failures at once, and nothing says which error is thrown.
  The reading was done by the assistant, not by a person.
- **What is planted in a real spec is found** (E27): 46 of 52.
- **How many rules are of no use depends on the length of the document**:
  with the vote and the second read, one in six in new specs of 14 to 31
  scenarios (E27) and about one in five in the batches of 30 to 60 (T31).
  Without the second read it is one in three in the batches (E26).

- **One real rule in three was of no use to the checks before the second
  read** (E26), after the vote of 3.14 had brought back about half of those
  that were lost. Of the
  341 such rules in two runs of the third batch, 179 have no symbol for what
  they demand, and for 127 the translations use different symbols and the
  vote did not settle it. The first kind is the read step's doing, and a
  vote cannot help there.
- **More rules in the checks give more conflicts**: 30 that are not marked
  doubtful in two runs of the third batch, 23 without the vote, and 24 of
  the 30 involve a voted rule. Those we read set a rule for the normal case
  against a rule for a failure that can happen at the same time. There is
  no known answer for real specs, so we cannot say how many are findings.

What the first two batches showed, before the vote:

- **The symbols of the read step do not fit real rules** (T27). Two rules in
  five did not get an agreed translation (79 ambiguous, 68 rejected, of
  366). A real rule demands 2.2 things on average ("THEN parse the markdown
  change file AND extract change structure and deltas AND output valid JSON
  to stdout"), ours 1, and the read step lists hardly more symbols for it
  (2.6 against 2.1 for each rule). The eight translations, which may use
  listed symbols only, then differ:
  - in 73 of the 147 rules they use different symbols for what is demanded,
    because the list has several that overlap (`error_thrown` next to
    `unsupported_shell_error_displayed`);
  - in 50 there is no symbol for what is demanded, and some translations
    demand nothing (`... => true`), though the model's own reading of the
    rule is right;
  - in 16 only the condition differs, and in 7 the same symbols are combined
    differently.

  It is not the number of outcomes by itself (34% of the real rules with one
  outcome have no agreed translation), nor the quoted commands, nor the
  length of the symbol list.
- **A rule that demands nothing is accepted.** 75 of the 366 rules have a
  chosen translation whose "then" part is always true, and 45 of them count
  as accepted, because the eight agree. In two specs the read step listed
  0.4 and 0.6 symbols for each outcome, and 43 of 51 and 20 of 33 rules are
  empty. With the 147, about half of the real rules give the checks nothing.
- **More answers are not formulas**: 4.9% of the translations, against 0.1
  to 0.9% on our sets, mostly `and a b` without the outer parentheses.
- **Real specs put a general rule next to its special cases**, and the
  questions about two outcomes (3.13) turn each such pair into a conflict:
  26 of the 29 conflicts about a change. This is the weakness of 4.6, and
  here it is most of the output.
- **Names that are not words stop a run.** A symbol or a value such as
  ".claude" or "add-auth" is refused, and the read step made one three times
  in a row for 2 of 16 changes.
- **Real spec files are not always what our parser expects.** A code block
  that shows the format was read as a scenario (fixed). Five of 98 changes
  name a requirement that the spec does not have, or already has, and are
  refused. For 7 of 24 changes archived alone, our merge and the project's
  own result differ.
- **A whole project does not fit.** 44 spec files are far beyond one read
  answer; a change was checked against the files it touches only, so a
  conflict with a rule in another file could not be seen in these runs. A
  project is checked in parts since step 44 (3.18).
- **A name that is not a word stopped the run** (E24), in 6 to 19% of the
  runs on the real batches and on `eval16/`. It is repaired since T29 (2.4).
  The real specs that used to stop are hard ones: with them in, 60% of the
  rules of the second batch are of no use to the checks.
- **Giving the rules their symbols is not enough** (T28, E24). Read in
  pieces, a real spec gets 0.8 to 2.3 symbols for each outcome (0.2 to 1.25
  in one answer), and the rules that demand nothing nearly go. As many rules
  as before stay without an agreed translation: with more symbols there are
  more that overlap, and the eight translations choose among them.
- **Specs written by us do not show this, even when written like real
  ones.** The rules of `eval16/` have two or three outcomes, commands and
  exit codes in quotes, and 96% of them get an agreed translation. Its clean
  versions also turned out not to be clean: the rules we wrote across the
  others ("more than 100 requests in a minute: status 429") clash with the
  ordinary cases, and 8 of 10 clean runs report a conflict.
- **A gap is hard to read at this size**: it lists every other event as
  FALSE, 20 to 40 lines.

### 4.9 What the specs of an agent system show (T36 to T72, E29 to E43)

One project of that kind, and fourteen sets of our own.

- **Three of the four reasons why a change cannot be built are found**:
  the contradiction between two of its rules; since step 46 the chain of
  three rules across two spec files (3.19); and since step 59 the
  arithmetic one (3.23): a batch may hold 60 items, each costs the run two
  steps, and a run may take 40. It is found in 9 of 24 saved parts: as the
  budget of a run in 8, and as the budget of one agent, 12, in 1 (T70). In
  the 15 others the rule about the batch is rejected (9), its first reading
  has no range (3), the range is one yes/no symbol (1), the rule has no
  numbers (1), or another conflict of that rule is found first (1).
- **The reason that is left is not in the lines that the tool reads**
  (T71): a hand-over from one specialist to another, where only the
  orchestrator may delegate. The authors name three spec files for it. Set
  next to the two others in one document, 50 scenarios, the change gives
  the three reasons above in 3 of 3 runs from scratch, and this one in
  none. The only scenario that says who may delegate is about a run
  without a plan (there, at most one delegation, and by the orchestrator
  only), and a run of the new workflow has a plan. The clause under
  that scenario asks it of every run. So a change next to two spec files
  at once, which was to be the next step, is not built; and that document
  is over the window of the read step by a little.
- **The clause of a scenario could not be used** (T72). Four forms on saved
  data: asked whether the lines and the clause say the same, the model says
  "differs" for 58 of 197 scenarios (67 when it must name a case), nearly
  all of them details; the clause as a second reading, compared by Z3, is
  not confirmed for 16 in 100 rules, mostly for other symbols, and the rule
  above keeps its "without a plan"; told to follow the clause, the read
  step changes no rule text. Nothing is built.
- **What one rule demands can make the condition of another false** (T71):
  the rule that a run without a plan has at most one delegation, against
  the rule for a batch, which demands 60 delegations and that the plan is
  written once.
  A run that obeys the second is no run without a plan; "the run has a
  plan" and "the plan was written once" are two symbols. A conflict in 3
  of 3 runs, and the question of 3.22 says "clash".
- **Half of a report is not in the next one** (T51, T54, T57). Three
  formalizations of the project, brought to the same questions, have 13, 9
  and 12 conflicts that are not doubtful over the four changes (14, 9 and
  14 before step 53), and a fourth, with steps 54 and 55, has 10. That one
  has 7 with step 56 and 5 with step 58: 3 on the change that cannot be
  built, and 1, 1 and 0 on the others (T62, T69); with step 59, asked on
  its saved parts, 5 on the change that cannot be built (T70). The first two reasons above
  are in all four (the first in 16, 16, 14 and 17 of 24 parts). Nothing else among the rules of a change is
  found in more than 2 parts, in any of them.
- **Six conflicts of one change, each in 1 of 23 parts, have three causes**
  (T52). In 3 the rule is "WHEN any call of the takedown tool is made THEN
  it never succeeds for a protected page", and 5 of its 8 translations
  drop "for a protected page"; the rule is reported as ambiguous. In 2 the
  demand of a rule is written as `false`, because no symbol stands for it.
  In 1 the condition of an example lost its "while" part. Step 53 sets 2
  of the first 3 aside (3.18). 4 of the 6 hold under one reading of an
  ambiguous rule, which the report says and the table now counts (T54).
- **A translation that can never be obeyed is a fault of real specs** (T52):
  27 to 42 of about 3,250 rules in each formalization of the project (all
  its 131 parts), 11
  of 7,049 on the real OpenSpec changes, 1 of 36,276 on our own sets (2 of
  36,708 with the runs of `eval28/`). Half
  are written as `false`; the others contradict themselves, with one symbol
  for two objects. Such a rule clashes with every rule that makes its
  condition true, and hides every conflict where its condition holds.
  Leaving these rules out gives no fewer false conflicts on the project (2
  go, 2 that were hidden appear), so that is not built.
- **Read again, 2 in 5 to 3 in 4 of them get a translation that can be
  obeyed** (step 55; T56, T57, E39). Such a rule lacks a symbol, as a rule
  whose translation demands nothing does, and is read again with those. It
  is not rejected, because some are right as they are ("it is never made
  in an emergency run"). 45 of 108 in a trial on saved parts, 42 of 66 in
  a run of the project from scratch, 7 of 9 on held-out `eval29/`. For the
  others the model offers no symbol, or the new translations do not agree.
- **The question of 3.19 was cut off in a project in parts**: with a limit
  of 40 for a document, one question in three was left out on the four
  changes, by the place of a rule in the document. With 200 (step 54) all
  are asked there. The questions past 40 gave 27 more steps and one more
  conflict, a false one (T55), and on held-out `eval29/` no planted
  conflict more (E38): the pairs with a rule of the change are asked first,
  and what was planted was among the first 40. In the runs made since step
  55 the limit does gain: 34 of 36 planted conflicts, where a limit of 40
  finds 32, because a change that adds a workflow has more than 40 pairs
  with its own rules (T68). A chain is still found only across the spec
  files of one part.
- **The question about two outcomes stays cut off at 40 pairs** (T55, T61,
  T62). A part of the project has 200 pairs. Asked of up to 300, it gives
  4.5 times the facts. Before step 56 that brought 5 more conflicts that
  are not doubtful, 4 of them on a change that can be built. With step 56
  it costs nothing on `eval29/` (2 planted conflicts more, none that nobody
  planted); on the project it still brings 5, 3 of them on a change that
  can be built, and no reason that was not found.
- **On real specs the question of 3.19 still takes wrong steps** (T43,
  T44): 3 of the 30 it says yes to on the four changes. Two take one
  refusal for another ("the job is refused", and the statement that the
  approver refused). One is about a statement marked FALSE: the model says
  that the fact is true, and then answers "yes"; such statements are 61 of
  2,768 questions. None of the three adds a conflict there. Before step 48
  it was 5 of 35, and 6 artefact conflicts (T41).
- **The question of 3.19 still says yes to a rule about two calls, now and
  then** (T48, E35): 6 of 540 askings on `eval26/`, once on the project.
  Each time most answers call it given by the condition, so the fact is
  about the condition, and no conflict comes of it. The fact is wrong.
- **The link step guesses how a system works** as the question about two
  outcomes did (E34): "every batch is listed as turned at the end of the
  run" became "if the cellar is closed, `turn_batch` must have been
  called". 1 of 24 runs on `eval25/`.
- **A rule that reacts to either of two events has no trigger** (3.20).
  Where a situation is one moment, a conflict between it and a rule about
  another event is not marked as two events at once. Not measured: the
  sets that have such rules are about whole runs, where that mark is not
  given. A label that comes back twice with two different texts still
  stops the run; that was not seen.
- **A right step can still give an artefact** (T40): "a call that is
  refused was made" is right, and the conflict it gave has a call that
  succeeds in its situation, which the example excludes in words and the
  formulas do not.
- **The conflicts with a rule of another spec file change from run to run**
  (T38, T41): 3, 3, 2 and 1 in the first run, 6, 1, 2 and 3 in the second,
  without the question of 3.19. What both runs have: the two contracts on
  one function in 16 of 24 parts, and nothing else in more than 3.
- **Two examples of one case with opposite outcomes are found in 5 of 12
  runs** (E30): "called once" and "never called" became a count and "the
  call did not succeed", which can hold together.
- **The questions about two outcomes cost more and err more when a
  situation is a run.** They are asked of pairs of two happenings as well:
  1,530 pairs against 74 on `eval20/`, and a change costs 87 requests where
  it cost 55. In a document of the project, of about 30 rules, the limit of
  40 pairs is reached in 93 of 98 runs. On the project, every conflict with
  a rule of another spec file that we read is an artefact, most of them one
  wrong fact of this kind between two unrelated happenings.
- **An attribute of one call becomes an attribute of the run**: "the token
  it was made with", "the agent that made it", "the file it is defined in".
  Two rules about two different calls then clash. On `eval29/`, which has
  a rule "the agent making it is the X agent" in every spec file, that is
  every change in every run: 90 conflicts in 45 runs (E38).
- **Told to name the call, the read step names everything** (T58, T59). A
  paragraph for specs about runs, in two wordings, made the rules about
  who makes a call name their call in 81 and 135 of 225 cases, where 12.
  It also gave the facts of an example symbols of their own
  (`assign_gate_succeeded_once`), and the planted conflicts were found in
  33 and 30 of 36 runs, where 35. Not built.
- **Asked about the two rules, the model tells two calls from one** (step
  56; T60, E40). For two rules that clash and have each a condition of its
  own, the model says which thing each demand is about and whether it is
  the same. All 79 pairs about who makes a call on saved runs are called
  different, and 3 of 90 planted pairs. A form of the question without
  "which thing is each demand about" called 7 of the 90 different: the
  model compared the two conditions. Such a conflict is marked as doubtful.
  On held-out `eval30/` 37 conflicts that nobody planted become none, and
  the planted ones are found as before, 14 of 24. On the real project 10
  conflicts become 7, and the 3 on the change that cannot be built are the
  authors' two reasons (T62).
- **Can a call carry two tokens?** (E40) "It carries the token of the
  cashier" and "... of the night warden", planted for one call, are found
  as a conflict in 2 of 12 runs. Half of the answers of check 4 say that a
  call can carry several tokens. The words do not say "only".
- **The doubtful conflicts are many**: 11 to 34 for a change of the project
  in the newest reports, most of them marked for an example. They are in
  the report, after the others.
- 4 of 131 parts could not be formalized, all specs of the project's test
  harness: the read step returned the rules of the change alone.

### 4.10 Which of two explanations is named is the solver's choice (T63)

The search for conflicts was made 8 times faster for documents of about 40
rules, with no change to what is checked: two solvers that are made once
answer for every group of rules whether it can have a conflict
(`checks._Screen`). The findings were meant to stay the same, and in 14 of
8,954 saved formal models something that is counted differs.

The reason is in the solver. In a real spec, "show with no arguments: the
prompt is shown" (R3) cannot be obeyed with "spec show with no id, not
interactive: no prompt" (R14) where both apply, and there it cannot be
obeyed with "show with no arguments, not interactive: no prompt" (R4)
either. Z3 names one of the two pairs, and which one depends on what its
context was asked before. So does the fact it names where two facts
explain a conflict, and the situation it shows for a gap.

| Compared with the code before, on every saved run | Formal models |
|---|---|
| the same findings, to the letter | 8,749 |
| another example situation, or another assumed fact as the reason | 191 |
| something counted: a mark on a gap, a remark about an ambiguous rule, and in 3 a conflict more or less | 14 |

The reports of the real project have the same counts. The choice is still
Z3's; to make it ours is a change of design that was not made.

### 4.11 Several symbol sets for a project in parts: tried, and taken out (T64 to T67, E41)

Two formalizations of the same specs give two reports (4.9). Counted on
saved runs, a mistake that is made once does not come back and one that is
made every time does:

| | Planted conflicts | Conflicts that nobody planted |
|---|---|---|
| our sets about an agent, 138 changes run three times (T64) | 66 of 75 in at least two runs | 1 of 5 |
| real OpenSpec changes, 58 run twice (T65) | 13 of 21 in both runs | 70 of 142 |

Step 57 let a project in parts be formalized with several symbol sets,
and counted the symbol sets that have a finding as it is shown. Held out
(`eval31/`, each change twice with three symbol sets, E41), with doubtful
conflicts set aside:

| | Planted conflicts found | Conflicts that nobody planted |
|---|---|---|
| the first symbol set alone | 14 of 16 | 0 |
| the second, the third alone | 11 and 11 of 16 | 3 and 1 |
| found with any of the three | 16 of 16 | 4 |
| found with most of the three | 12 of 16 | 0 |

**The rule set for the step is not met**: "most of three" finds fewer
planted conflicts than the first symbol set alone. A chain of three rules
is found with all three sets every time. An example that breaks a rule is
found by a reading half of the time, so two readings rarely agree on it.
And the symbol sets that are read at a higher temperature, to get other
symbols, are worse than the first.

On the real project it does what was hoped (T67): two symbol sets have 7
and 9 conflicts that are not doubtful, and 3 in common, which are the
authors' two reasons and 1 conflict on the three changes that can be
built, where each set alone has 4 and 6.

Every conflict that all three symbol sets had on `eval31/` was planted,
and every one that nobody planted had one of three; but a quarter of the
planted ones had one of three too. The step failed its rule and was taken
out of the tool: code that does not pass its test still has to be read
and maintained. Its code is in commit f52e12d.

## 5. What we tried and dropped

| Tried | What happened | Entry |
|---|---|---|
| Facts as hard truths | a wrong fact with 7 of 8 votes hid a real conflict | T1 |
| The model's "thinking" mode for choosing symbols | one call spent 109 s and all its tokens on reasoning and never answered | T2 |
| Telling the model to read each requirement literally | the symbol descriptions did not change | T3 |
| Keeping facts that only a few samples state | wrong conflicts in up to 10 of 30 runs | E3 |
| Asking "could a developer take the words the other way?" | the model said yes to nearly every reading: flags on every clean run | T7 |
| Read-prompt sentences about events and states | each moved something else: a planted conflict lost (T8), the blog's conflict marked doubtful (T10), or no change (T12) | T8, T10, T12 |
| A read-prompt sentence: "remove" and "keep" are opposites | the "keep" rules' translations scattered and were rejected in 6 of 6 runs; nothing found | T14 |
| Other thresholds for the second reader | they only trade flags for finds | T9, T13 |
| Setting aside wrong facts in other ways | at most 1 of 7 runs recovered, with 9 to 12 more unexpected conflicts on `eval3/` | T10 |
| Reading a long document in pieces, each with the symbols so far | the real rules got their symbols, but no more of them got an agreed translation than between two runs without it; more runs stopped, and our own long documents got conflicts that nobody planted | T28, E24 |
| Three other forms of the question whether a rule applies | the question about two outcomes: a conflict on a change that should give nothing; a stricter prompt on the symbols of the demand: nothing gained; the words of the rule with a whole situation: 17 to 29 steps said yes to on three real changes, 2 to 15 with the final form | T39 |
| One more sentence in that question: "no" when the requirement applies in several cases and the fact is the case in only some | the wrong steps stayed: 7 of 8 "yes" before and after. The model took the fact as given, which the sentence does not touch | T42 |
| A project in parts formalized with several symbol sets, and a finding counted by the symbol sets that have it as it is shown (step 57) | on held-out `eval31/`, "found with most of three" finds 12 of 16 planted conflicts where the first symbol set alone finds 14, against the rule set for it. On the real project two symbol sets had the two real reasons and 1 other conflict in common, where each alone has 7 and 9. Taken out: code that failed its test still has to be read and maintained | T64 to T67, E41 |
| Leaving out the rules whose translation can never be obeyed | no fewer false conflicts on the real project: 2 go, and 2 that were hidden appear. Such a rule is read again instead (4.9) | T52 |
| A limit of 300 pairs for the question about two outcomes, where 40 | 4.5 times the questions; on the real project 5 more conflicts, 3 of them on a change that can be built, and no reason that was not found (4.9) | T55, T61, T62 |
| In a spec about runs, telling the read step to name the call in a symbol | two wordings: the planted conflicts found fell from 35 of 36 to 33 and to 30, because the facts of an example got symbols of their own (4.9) | T58, T59 |
| The question about two different things without "which thing is each demand about" | the model compared the two conditions: 7 of 90 planted pairs called different, where 3 (4.9) | T60 |
| The question of 3.22 asked about one rule at a time: "does the formula say more than the words here?" | 31 of 271 planted conflicts doubted, where none with the two rules together | T69 |
| The clause under a scenario of the real project: a question whether it says what the lines say, in two wordings | "differs" for 58 and 67 of 197 scenarios; nearly all are details (which calls a clause is run on, an integer against a range), and the one real case is among them | T72 |
| The clause as a second reading of its rule, compared by Z3 as the second reader is | not confirmed for 16 in 100 rules, mostly because the block is translated with other symbols; the symbols come from the lines, and the real case cannot be written with them | T72 |
| Telling the read step to write a rule as its clause has it | no rule text changed, in 3 of 3 runs | T72 |
| An LLM review of the text (Kiro's "refinement") | finds `delete_property` in 40 of 40 runs, misses two conflicts the solver finds. Built, then switched off by decision: the project is about the formal check | T4, E3, D1 |

---

## 6. The experiments

Every experiment file in `experiments/results/` holds the formalizations and
the prompts, so it can be scored again without a GPU.

| | What | Size | Main result |
|---|---|---|---|
| E1 | The same spec many times, 4 settings | 120 runs | Sampling finds ambiguity, not conflicts (3.1) |
| E2 | Add-only facts (two rounds) | 240 runs | No finding lost, none wrong (3.2) |
| E3 | The solver next to an LLM review | 120 runs | Each misses what the other finds (5) |
| E4 | `eval/`, before links | 63 runs | 35 of 48 conflicts, no false alarm on clean specs |
| E5 | `eval/` and the development specs, with links | 87 runs | 44 of 48; `delete_property` 8 of 8 (2.2, 3.3) |
| E6 | `eval/` with questions | 63 runs | Ambiguities 2 → 5 of 9 |
| E7 | `eval2/`, held-out | 90 runs | 31 of 36 conflicts, 0 false alarms on clean specs (2.2) |
| E8 | `eval3/`, held-out | 72 runs | 15 of 21 conflicts; the two-event mark (3.7) |
| E9 | `eval4/`, held-out, with counted events and the second reader | 72 runs | 21 of 21 conflicts, 0 false alarms; ambiguities 14 → 30 of 36 with the second reader (3.8) |
| E10 | `eval5/`, held-out, with triggers and check 3 | 72 runs | 11 of 18 conflicts (14 counting doubtful ones); counted failures are events in 72 of 72 runs (3.7, 4.2) |
| E11 | `eval6/`, held-out, the design of E10 again | 72 runs | 15 of 18 conflicts; the 3 misses are "remove" against "keep" (4.2) |
| E12 | `eval7/`, held-out, with the comparison of T13 | 72 runs | 13 of 18 conflicts; ambiguities 17 → 32 of 36 with the second reader (3.8) |
| E13 | `eval8/`, held-out, with gaps asked for each event; and one spec of 30 requirements | 90 + 12 runs | 18 of 21 conflicts; planted gaps 0 → 18 of 18; the long spec 6 of 6 conflicts, solver stage 30 s → under 1 s (3.10, 3.11) |
| E14 | one spec of 100 requirements, read answer up to 24576 tokens | 12 runs | read answer 16,799 tokens; 6 of 6 conflicts, the gap 3 of 3; solver stage 35 s (3.12) |
| E15 | `eval9/`, held-out, with the parentheses repair of the facts vote (T19) | 90 runs | 18 of 18 conflicts, planted gaps 18 of 18; the repair added 17 facts, all bounds, and changed no finding (on the saved runs: 3 planted conflicts gained in one run) (2.2) |
| E16 | `eval10/`, held-out, with the doubtful mark on gaps (T20) | 90 runs | 18 of 18 conflicts and no other conflict at all; planted gaps 18 of 18; the mark set aside none of the 5 false gaps (4.2) |
| E17 | `eval11/`, held-out: 30 changes on 6 OpenSpec projects, checked against the specs that exist (T21) | 90 runs | 36 of 36 planted conflicts, 36 of 36 planted gaps, nothing else reported about a change; labels kept in 90 of 90 runs (2.4) |
| E18 | `eval12/`, held-out: conflicts said in other words, with the questions about pairs of outcomes (T22) | 108 runs | 34 of 36 conflicts (27 without the questions); 3 of 18 clean runs with a conflict that was not planted (0 without) (3.13, 4.6) |
| E19 | `eval13/`, held-out: 36 changes on 6 OpenSpec projects, with removals and an old conflict (T23) | 108 runs | gaps opened by a removal 18 of 18; the old conflict never shown as the change's; 18 of 18 conflicts, 17 of 18 gaps of a dropped scenario (2.4) |
| E20 | `eval14/`, held-out: 36 changes on 6 OpenSpec projects, each checked the full way and on a saved model of the specs (T24) | 108 + 108 runs | conflicts 54 of 54 against 50 of 54, gaps 36 of 36 both; a change costs 68 requests against 9 (2.4) |
| E21 | `eval15/`, held-out: 36 changes on 6 OpenSpec projects, checked the full way, and on a saved model with the read prompt before and after T25 | 3 x 108 runs | conflicts 72 of 72 (full), 71 and 72 of 72 (saved model, before and after); gaps 18 of 18 in all three; a change costs 68 requests against 11 (2.4) |
| E22 | `mixed/`: one project of 39 scenarios, one change that adds, rewrites, removes and renames at once; the full way and on a saved model | 3 + 3 runs | 9 of 9 planted conflicts and 9 of 9 planted gaps both ways, nothing else about the change (2.4) |
| E23 | a real OpenSpec project (the OpenSpec tool's own repository): 16 of its archived changes, each against the spec files it touches | 16 runs | 5 runs stopped; 40% of the rules without an agreed translation; 29 conflicts about a change, 3 of them from the rules alone (2.4, 4.8) |
| E24 | `eval16/` and the second real batch, held-out: a rule that demands nothing is rejected, and a long document is read in pieces (T28); each set before and after | 2 x 48 and 3 x 16 runs | planted conflicts 19 of 22 before, 19 of 20 after, gaps 10 of 10 both; real rules of no use 57% and 47% before, 44% after; runs stopped 1 and 2 of 16 before, 3 after. The first change kept, the second taken out (2.4) |
| E25 | `eval17/`, held-out: a symbol list with a name that is not a word is repaired (T29); before and after | 2 x 48 runs | runs that finish 7 of 48 before, 48 of 48 after; planted conflicts 22 of 24, gaps 10 of 12 (2.4) |
| E26 | `eval18/` and a third real batch, held-out: the translations of a rule vote when they differ only in their symbols (T30); before and after | 2 x 90 and 2 x 32 runs | real rules of no use to the checks 54% and 62% before, 28% and 36% after; on `eval18/` 18 of 18 planted conflicts, 18 of 18 gaps and 11 of 36 ambiguities both ways (3.14) |
| E27 | `real4/`, held-out: 13 real changes that create a new spec, each also with a planted conflict; a second read for the rules that got no symbol (T31); before and after | 2 x 52 runs | rules of no use 17% and 16% before, 16% and 14% after; planted conflicts found 24 of 26 before, 22 of 26 after (3.15) |
| E28 | `eval19/` and `real5/`, held-out: the model is asked whether the conditions of two rules that clash can hold together (T33); each run scored with and without | 90 and 32 runs | conflicts that nobody planted 97 without, 19 with (`eval19/`), 63 and 56 (`real5/`); planted conflicts 48 of 54 and 6 of 16 both ways (3.16) |
| E29 | `eval20/`, held-out: specs about the runs of an agent: a whole run as the situation, the mark for examples, a second question about links that only rename (T36, T37); before and after, and `eval12/` again | 2 x 48 and 108 runs | with doubtful conflicts set aside: conflicts between rules about two calls of one run 0 of 12 before, 12 of 12 after; changes that should give nothing, with a conflict about them, 17 of 24 before and 0 of 24 after; a change costs 87 requests against 55 (3.18) |
| E30 | `eval21/`, held-out: every example of a conflict must describe its situation (T38); each run scored both ways | 36 runs | changes that only add cases, with a conflict about them: 3 of 12 with one example being enough, 0 of 12 with every example; the planted conflicts 5 and 4 of 12 either way (3.18, 4.9) |
| E31 | `eval22/`, held-out: the model is asked whether what one rule demands makes another rule apply (T39); each run scored with and without | 36 runs | with doubtful conflicts set aside: contradictions that are a chain of three rules 2 of 12 without, 12 of 12 with; examples that break a rule 0 of 12 and 12 of 12; changes where the demand only looks like the condition, with a conflict about them, 1 of 12 either way (3.19) |
| E32 | `eval23/`, held-out: in that question the fact is a statement to judge, not a given (T42, T43); the same runs asked in both forms | 36 runs, 25 finished | with doubtful conflicts set aside: changes where a rule about two calls must not be taken for a rule about one, with a conflict about them, 6 of 12 before and 0 of 12 after; chains 9 and 10 of 10; examples that break a rule 3 of 3; 11 runs stopped at the read step in both (3.19, 4.9) |
| E33 | `eval24/`, held-out: a rule that the read step returns once for each of its events is one rule (T45); the code before and after | 2 x 36 runs | runs that finish 25 of 36 before, 36 of 36 after; conflicts with a rule about two calls 8 and 12 of 12; examples that break a rule 6 and 11 of 12; changes that should give no conflict, with one, 0 either way (3.20) |
| E34 | `eval25/`, held-out: the question about two outcomes says what does not count (T46, T47); the same runs asked with both prompts, and a full run | 2 x 36 runs | with doubtful conflicts set aside: contradictions said in other words 12 of 12 both times; changes that should give no conflict, with one, 5 of 24 before and 3 after (3.21) |
| E35 | `eval26/`, held-out: the question whether a rule applies says which situations count, and a yes says what makes the statement true (T47, T48); asked three times in each form on the same runs | 48 runs, 2 x 3 askings | planted conflicts found in 58 of 72 askings with the old words, 60 with the new form; changes that should give no conflict, with one, 0 of 72 either way; steps with the same vote in three askings 22 and 39 of 46 (3.19) |
| E36 | `eval27/`, held-out: with `--whole-run` the read step is told that a situation is a run (T49, T50); the code before and after | 2 x 48 runs | symbols described as a moment 85 of 752 before, 0 of 723 after; chains of three rules 3 and 12 of 12; examples that break a rule 12 of 12 both times; changes that should give no conflict, with one, 0 of 24 either way (3.18) |
| E37 | `eval28/`, held-out: an example describes the situation of a conflict only if its own case cannot be with the other rules obeyed (T52, T53); the same runs scored both ways | 60 runs | with doubtful conflicts set aside: changes that should give no conflict, with one, 8 of 36 before and 1 of 36 after; chains 12 of 12 both times; examples that say their item is held back 9 and 8 of 12, so the rule set before the build is not met in its first half (3.18) |
| E38 | `eval29/`, held-out: checks 5 and 6 ask up to 200 questions for a document, where 40 (T55); the same runs asked with both limits | 45 runs of 38 or 39 rules | with doubtful conflicts set aside: planted conflicts found in 33 of 36 runs either way, so the rule set before the build is not met; every change has a conflict between two rules about who makes a call, in every run; 2 more conflicts that nobody planted with the higher limit (4.9) |
| E39 | `eval29/`, held-out: a rule whose translation can never be obeyed is read again (T52, T56); the code of step 54 and of step 55 | 2 x 45 runs | 7 of 9 such rules take a new translation; 2 in the checks where 5; planted conflicts found in 35 of 36 runs where 33; the change that should give no conflict with one in 9 of 9 runs either way (4.9) |
| E40 | `eval30/`, held-out: for two rules that clash and have each a condition of its own, the model is asked whether they speak of the same thing (T58 to T60); the same runs scored without and with the mark | 48 runs | with doubtful conflicts set aside: changes that should give no conflict, with one, 13 of 24 without and 0 of 24 with; conflicts that nobody planted 37 and 0; planted conflicts found 14 of 24 either way, 12 of 12 with another agent and 2 of 12 with another token (4.9) |
| E41 | `eval31/`, held-out: a finding is counted by the symbol sets that have it as it is shown, also in a project in parts (T64 to T66); each change twice with three symbol sets | 40 runs | with doubtful conflicts set aside: planted conflicts found 14 of 16 with the first symbol set, 12 of 16 with most of three, 16 of 16 with any; conflicts that nobody planted 0, 0 and 4. The rule is not met; the step was taken out (4.11) |
| E42 | `eval32/`, held-out: for a conflict of two rules that is found, the model is asked whether the two clash as they are written (T69); the same runs scored without and with the mark | 120 runs | with doubtful conflicts set aside: planted conflicts found 57 of 60 either way; conflicts that nobody planted 1 without, 0 with. The rule is met; the gain on this set is one case (3.22) |
| E43 | `eval33/`, held-out: the search tries the ends of a range, and the model is asked whether one count is a part of another (T70); the code before and the frozen code | 2 x 120 runs | with doubtful conflicts set aside: a range of calls that goes past a cap 0 of 20 before and 18 of 20 after; two counts that do not fit a budget together 0 and 14 of 20; chains 20 of 20 both times; changes that should give no conflict, with one, 0 of 60 both times. 40 doubtful conflicts more, and 58 requests for a change where 46 (3.23) |

The trials (T1 to T72; there is no T34) were run on development data
between these experiments. Among the last: T17 compared temperatures 0.3, 0.5 and 0.7 (3.1);
T18 found that the first read answer, at temperature 0, was usable for all
204 specs, so the read step's retry is never needed on them; T19 found that
5.4% of the sampled facts are dropped before the vote, nearly all for a slip
in the formula (mostly missing outer parentheses) and almost never for an
invented symbol. The vote now repairs the parentheses (E15). T20 added the
typical case "one of two things is always the case" to the facts prompt and a
doubtful mark on gaps that the facts rule out (4.2, E16). T21 built the check
of an OpenSpec change on old specs turned into projects (2.4). T22 sorted the
21 conflicts missed in E8 to E16 by cause, and added the questions about
pairs of outcomes to the saved runs (3.13). T23 kept what a change removes in
the merged document, to see which gap the removal opens (2.4). T24 formalized
only the new scenarios of a change, on a saved model of the specs (2.4). T25
found why that way lost a conflict in E20, and changed the read prompt
addition (2.4, 4.5). T26 ran the second model on the spec of 100 requirements
(4.4). T27 looked at the saved translations of the real project, to see why
they disagree (4.8). T28 tried the two remedies of 2.4 on the first real
batch and on our own long documents. T29 counted what stops a run on such
specs, and repaired the symbol list (2.4). T36 and T37 were two trials on
the specs of an agent system, before and with step 44, and T38 the tool's
own runs on that project, each change in 32 or 33 parts (3.18, 4.9). T39
tried four forms of the question whether what one rule demands makes
another rule apply, on saved runs, and T40 asked the frozen one on the
saved parts of that project (3.19). T41 ran the four changes from scratch
with the code of step 46 (4.9). T42 and T43 asked two other forms of that
question on saved runs, and T44 worded the reports of the four changes
with the one that was kept (3.19). T45 looked at what the read step returns
for a scenario about two calls (3.20). T46 read the wrong answers about two
outcomes in the reports of that project, and T47 asked the question again
on saved runs with its new prompt (3.21). T48 asked the question of 3.19
three times in each of three forms on saved runs (3.19). T49 counted the
symbols that are described as a moment in specs about runs, and T50 ran
one set again with the read step told that a situation is a run (3.18).
T51 ran the four changes of the real project from scratch with it, next to
two earlier formalizations brought to the same questions (4.9). T30 to T35
are told in 3.14 to 3.17. T52 to T57 read what the reports of that project
still got wrong, and tried the remedies of steps 53 to 55 on saved runs
(3.18, 4.9). T58 and T59 told the read step to name the call, T60 chose the
form of the question about two different things, and T61 and T62 asked it
on `eval29/` and on the project (4.9). T63 made the search for conflicts
faster (4.10). T64 to T67 counted what repeated runs and several symbol
sets have in common (4.11), T68 counted two earlier steps again (3.15,
4.9), T69 chose the form of the question of 3.22, T70 tried the two
halves of 3.23 on saved runs, T71 set the change of the real project
next to two spec files at once, and T72 tried four ways to use the clause
of a scenario (4.9).
research_log.md
has them in order, together with the bugs that
changed results before they were fixed (L1 to L10) and the open threats to
validity. To score a saved run again: `python -m experiments.evaluate --rescore
experiments/results/E9_eval4.json` (commands.md, section 8, also has the
options that ask one question again on saved runs), or `python -m
experiments.stability --rescore experiments/results/E3_refine.json` (E1 to E3).
