# speccheck: how it works, and where we are

speccheck reads a requirements document written in natural language and
reports what is wrong with it. It follows the formal part of
[Kiro's requirements analysis](https://kiro.dev/blog/deep-spec-analysis/): an
LLM turns the text into logic, the Z3 solver checks the logic, and the results
come back in plain language, each with "A) keep as-is / B) change". It can
also check a *change* against the specs that already exist, as OpenSpec
projects have them (5.10).

| File | Read it for |
|---|---|
| [GUIDE.md](GUIDE.md) | a first reading: a guided tour, every idea from an example, in small steps |
| [README.md](README.md) | the idea, a worked example with real output, how to run it |
| `plan.md` (this file) | where we are, what is next, and how each part works |
| [research.md](research.md) | what we found, with the numbers |
| [research_issues.md](research_issues.md) | every problem we ran into, in plain words, each with a real example; kept up to date with every step |
| [research_log.md](research_log.md) | the archive: every experiment and trial in detail. Not needed to understand the project |

---

## 1. Where we are

| Goal | Status |
|---|---|
| **G1** A minimal working prototype of Kiro's formal analysis: spec, formal check, answer in plain language | **Done.** Conflicts, gaps, ambiguities and scenarios, as in Kiro's formal part. Gaps are asked once for each event, and all 18 planted gaps of `eval8/` were found. Both Kiro blog examples found by the solver (`delete_property`: 3 of 3 in the last runs; a wrong voted fact can still hide it). Ambiguities: about half with one model; with the optional second reader 30 and 32 of 36 (held-out `eval4/`, `eval7/`), at up to one extra question per spec |
| **G2** Data-driven: any spec, any format | **Done for the prototype.** 63 base specs in two formats (Kiro EARS, OpenSpec), no change to code or prompts; specs of 30 and of 100 requirements went as well as the small ones (E13, E14), and the read step has room for about 140. An OpenSpec *change* is checked against the specs that exist (`--change`, 5.10): on held-out `eval11/`, 36 of 36 planted conflicts and 36 of 36 planted gaps, and nothing else reported about a change (E17). A gap that a removal opens is reported as the change's, 18 of 18 on held-out `eval13/`, and a conflict the specs had before is never blamed on the change (E19). With `--incremental` a change is checked on a saved model of the specs, for a sixth to a seventh of the cost. It found 50 against 54 planted conflicts on held-out `eval14/` (E20) and, after one change to its read prompt, 72 against 72 on held-out `eval15/` (E21). The specs of an agent system, whose rules are about whole runs and stand next to examples, have two options (`--whole-run`, `--examples`), and a project too large for one document is checked in parts (steps 44 and 45; 5.2, 5.10): on held-out `eval20/` the conflicts between rules about two calls of one run went from 0 to 12 of 12, and the changes that should give nothing from 17 of 24 with a conflict to none (E29). On a real project of that kind, 33 spec files and 465 scenarios, three of the four reasons why one of its changes cannot be built are found (G4; T70) |
| **G3** Code and documents a person can read | **Done** for the current state. GUIDE.md and README.md were revised after a point-by-point review (2026-11-22): each mechanism is a short list of steps on one real example |
| **G4** Research for a paper, on the local model | **Well under way.** 35 held-out tests (E5, E7 to E13, E15 to E21, E24 to E43). On the 10 before the questions about outcomes: 61 to 100% of planted conflicts found; with doubtful conflicts set aside, at most 1 false alarm in 18 clean runs, apart from a real conflict we wrote into an `eval9/` clean spec by mistake (2 runs, E15). With those questions (E18, conflicts said in other words): 34 of 36, and 3 of 18 clean runs with a conflict that was not planted. Planted gaps 18 of 18 in each of the three sets E13, E15, E16. On real specs (E23 to E28): what is planted is found in 46 of 52 runs with a copied condition and 10 of 16 with a condition of its own, but of 20 conflicts that nobody planted none is a contradiction (T32). On the specs of an agent system (E29, E30, T38): what the two options are for is found or set aside as planned. A contradiction that is a chain of three rules, and an example that breaks a rule, are found since step 46: 12 of 12 runs each on held-out `eval22/`, 2 and 0 without the new check (E31). The question behind both took a wrong step on real specs, where a rule applies in several cases; put as a statement to judge it does not: 6 of 12 runs with a wrong conflict before, none after, on held-out `eval23/` (E32). Of the four reasons why a change of the real project cannot be built, two are found, in each of three formalizations; the other conflicts of its reports, 13, 9, 12 and 10 in four formalizations, are mostly other ones in each (T51, T54, T57); with step 56 the last one has 7, and the 3 on the change that cannot be built are the two reasons (T62); with step 58 it has 5, the same 3 and 1, 1 and 0 on the three changes that can be built (T69). Numbers that do not fit, where no rule says the opposite of another, are found since step 59: 32 of 40 runs on held-out `eval33/`, where none (E43). Asked on the saved parts of the project, the change that cannot be built then has 5 conflicts, which are three of the four reasons, the arithmetic one in 9 of 24 parts, and the others 1, 1 and 0 as before (T70). The reason that is not found is a hand-over between two specialists. By the scenario lines it is no contradiction: the rule that only the orchestrator delegates is written for "a run without a plan", and its clause says it for every run (T71). Still small: one main model, one real OpenSpec project, one real project of an agent system |
| **G5** Only the formal part | **Done.** An LLM review of the text was built, measured, and switched off |

In short: the pipeline works end to end, finds what Kiro's blog finds, and
holds up on specs it was not built on. Conflicts that are likely artefacts
are marked *doubtful*, for one of five reasons (5.2), and with those set
aside almost no false alarms are left on the specs we wrote. On real specs
fewer are left, not none (research.md 4.8, 4.9).

Conflicts said in other words ("take the price" against "refuse all
payments") were the main misses. Since step 32 the model is asked about such
pairs of outcomes, which finds most of them and also reports more conflicts
that nobody planted (5.7, research.md 3.13 and 4.6). What is still missed is
mostly a retention period that became only a number.
A second local model, used as an independent reader,
finds most of the ambiguities, at the cost of more questions to the author.
A finding that holds with only one reading of an ambiguous rule now says so,
and each ambiguity says what its other reading would change (5.9).
A change to specs that already exist, as OpenSpec projects have them, can be
checked too: the report shows what the change breaks (5.10). That also
works for the specs of an agent system, whose rules are about whole runs,
and for a project too large to read as one document (5.2, 5.10).

Numbers that do not fit are found since step 59 (5.2, 5.7). So of the
four reasons why one change of the real project cannot be built, three are
found. The one that is left, a hand-over between two specialists, is in
the clause of a scenario and not in its WHEN and THEN lines, which is what
the tool reads (T71, section 2).

---

## 2. What is next

Three things were agreed on 2026-12-01. The first, arithmetic, is done
(step 59, 2.16). The second, a change next to two spec files at once, was
tried on the real project before anything was built, and is not built
(T71, below). What is left of the list:

1. **For the paper: a second real project of an agent system, and a second
   main model** (G4). Every number is from one model, and the four changes
   of the one real project of that kind have been read. Results are to be
   counted for each planted conflict: the runs of one spec mostly agree,
   so more specs help more than more runs.

**The clause of a scenario: tried in four forms, not built** (T72). In the
real project every scenario carries a clause that a checker runs, and the
one reason that is still not found is in a clause, not in the WHEN and
THEN lines that the tool formalizes. The user chose this direction on
2026-12-02. On saved data of the project: asked whether the lines and the
clause say the same, the model says "differs" for 58 of 197 scenarios, and
for 67 when it has to name a case; nearly all are details. With the clause
translated as a second reading and compared by Z3, 16 in 100 rules are not
confirmed, most for other symbols. Told to follow the clause, the read step
changes no rule text. So nothing is built, and the reason stays not found.

**A change next to two spec files at once: tried, not built** (T71). The
change of the real project that cannot be built was set next to the two
spec files that its authors name for the reason that is not found, as one
document of 50 scenarios, three runs from scratch. The three reasons that
the tool finds are in 3 of 3 runs, the arithmetic one too. The fourth is
in none: by the lines of its scenarios it is no contradiction. And two
spec files with a change do not always fit one read: these are over the
window by a little. A project in parts still cannot find a conflict that
needs rules of three spec files (5.10); no case that needs one is known.

Not next, because tried: formalizing a project twice and keeping what both
times find (step 57, 2.14), and asking more pairs of rules about their
outcomes (T55).

All thirty-three sets, the three real batches, `real4/` and `real5/` have
been read (E43). A new design needs `eval34/`, written first, and a test on
real changes needs another project: the 8 changes of `real5/` were the last
of the OpenSpec tool's repository that fit.

**What is open.** Known limits, none of them next. Each is told in
research.md, section 4.

On the specs of an agent system (research.md 4.9):
- the question whether what one rule demands makes another apply (check 6)
  still takes a wrong step now and then: one refusal for another, and a
  statement marked FALSE (T44);
- an outcome of an example with a symbol of its own: "the call succeeds
  once for h8" becomes `succeeded_once_for_h8`, and the rule about
  `succeeded` does not meet it. 2 of 12 planted conflicts of that kind are
  found on `eval28/` (E37);
- a rule for whose demand the model offers no symbol is written as one
  that can never be obeyed ("only live pages are taken down" as "a
  takedown never succeeds"). The second read of step 55 repairs two in
  three; the others stay;
- the link step guesses how a system works ("if the cellar is closed, the
  turning tool must have been called"): 1 of 24 runs on `eval25/` (E34).
  The model makes such a guess when it reads the words of two rules too,
  so check 8 does not doubt it (T69);
- a call with two tokens (E40): "it carries the token of the cashier" and
  "... of the night warden" for one call are found as a conflict in 2 of
  12 runs. The words do not say "only";
- check 4 asks about 40 pairs of rules for a document, and a part of a
  project has about 200. Raising the limit to 300 was tried and left (T55,
  T62): 4.5 times the questions, and on the real project 5 more conflicts,
  3 of them on a change that can be built, and no reason that was not
  found;
- check 8 is not asked about a conflict of three rules;
- what one rule demands can make the condition of another false: a rule
  that a run without a plan has at most one delegation, against a rule
  that demands 60 delegations and that the plan is written once. A run that obeys the
  second is no run without a plan, but "the run has a plan" and "the plan
  was written once" are two symbols. In 3 of 3 runs of T71, and check 8
  says "clash";
- a range that the translation leaves out of the condition is not tried
  at its ends: "for any n from 1 to 25" is missing in the first reading of
  the rule in 6 of 40 runs on `eval33/` (E43), and in 3 of 24 parts of the
  real project (T70). The same for a range whose end is a setting that
  another rule gives a value, and for a rule that is rejected, as the rule
  about the batch is in 9 of those 24 parts;
- the search at the ends shows what a wrong link or fact about numbers
  does: "`weigh_container` succeeds k times" restated as "`sound_horn`
  succeeds k times" goes past the cap on the horn. 11 such conflicts in
  120 runs on `eval33/`, all doubted by check 8, which is not asked about
  a conflict of three rules. And an example ("is called once") is set
  against the rule for a range at its largest value: 29, all marked for
  the example;
- check 9 asks about every two numbers: 57 questions for a part of the
  change of the real project that cannot be built (T70);
- two formalizations of the same specs give two reports (T51, T57, T67):
  on the real project only the authors' two reasons came back every time.
  Counting a finding by the formalizations that have it lost planted
  conflicts (step 57);
- which of two explanations of a conflict is named is Z3's choice, and
  depends on what its context was asked before (T63). Not tried: to name
  the rules whose conditions were forced, where they are an explanation.

On real OpenSpec specs (research.md 4.8):
- with the second read, one rule in five or six is still of no use to the
  checks: the symbols of the read step do not fit rules that demand two or
  three things;
- the conflicts that nobody planted are not contradictions: of 20 that
  were read, none (T32). Checks 5 and 8 and the remark about a special
  case set part of them apart: check 8 marks 45 of 186 on saved runs (T69);
- a conflict under a condition of its own is found in 10 of 16 runs when
  planted in a real spec, and 4 of the 10 are doubtful because a mode was
  read as an event (E28);
- not tried: to repair the parentheses of a translation as those of a
  fact, and to read again a rule with no usable translation at all.

On the change check (research.md 4.5):
- `--incremental` is the cheaper way, not the default: 50 of 54 planted
  conflicts on `eval14/`, and 72 of 72 on `eval15/` after one change to
  its read prompt. That prompt still ties a new rule to a saved event more
  often than the words justify. Not tried: showing the model the scenarios
  that exist, next to their symbols;
- with `--incremental` the specs must still fit one read answer (room for
  about 140 scenarios, tested with 100). A larger project is checked in
  parts, without it (5.10).

On the choice of symbols (research.md 4.1, 4.2, 4.6):
- a retention period that became only a number ("keep for ten years" as
  `payslip_retention_years = 10`) is found in some runs and not in others;
- two symbols for complementary conditions ("the slot is free", "the slot
  is taken") give doubtful conflicts, and the false alarms of the gap
  search: 3 to 5 of 18 clean runs for a set. The mark for such gaps catches
  2 of 13 (step 30). A known limit.

**What the steps since 44 changed.** One line for each; the plan and the
result of each are in the sections below.

| Step | What it is | On the set it was tested on | Where |
|---|---|---|---|
| 44 | a situation can be a whole run; some scenarios are examples; a large project is checked in parts | a conflict between rules about two calls of one run: 12 of 12 runs, where all 12 were doubtful. Changes that should give nothing, with a conflict: 0 of 24, where 17 (E29) | 2.1 |
| 45 | every example of a conflict must describe its situation | a variant of an example, with a conflict: 0 of 12 runs, where 3 (E30) | 2.2 |
| 46 | check 6: does what one rule demands make another rule apply? | a chain of three rules: 12 of 12 runs, where 2. An example that breaks a rule: 12 of 12, where 0 (E31) | 2.3 |
| 47 | a rule that applies in several cases, by a change to the fact | tried on saved runs, not kept | 2.4 |
| 48 | in check 6 the fact is a statement to judge | a wrong conflict: 0 of 12 runs, where 6 (E32) | 2.5 |
| 49 | a rule that the model lists once for each of two happenings is one rule | runs that finish: 36 of 36, where 25 (E33) | 2.6 |
| 50 | check 4 says what does not count | changes that should give no conflict, with one: 3 of 24 runs, where 5 (E34) | 2.7 |
| 51 | check 6 says which situations count | the same vote in three askings: 39 of 46 right steps, where 22 (E35) | 2.8 |
| 52 | in a spec about runs the read step is told that a symbol is a fact about the run | a chain of three rules: 12 of 12 runs, where 3 (E36) | 2.9 |
| 53 | an example contradicts a rule only in its own case | changes that should give no conflict, with one: 1 of 36 runs, where 8; one planted conflict of 24 lost (E37) | 2.10 |
| 54 | checks 5 and 6 ask up to 200 questions for a document, where 40 | nothing on its own test (E38); counted again with the steps after it, 34 of 36 planted conflicts, where a limit of 40 finds 32 (T68) | 2.11 |
| 55 | a rule whose translation can never be obeyed is read again | planted conflicts found: 35 of 36, where 33 (E39) | 2.12 |
| 56 | check 7: do two rules that clash speak of the same thing? | changes that should give no conflict, with one: 0 of 24 runs, where 13 (E40) | 2.13 |
| 57 | several symbol sets for a project in parts | **failed**: "most of three" finds 12 of 16 planted conflicts, where the first set alone finds 14 (E41). Taken out | 2.14 |
| 58 | check 8: do two rules that clash say so as they are written? | none of 57 planted conflicts doubted, and the one that nobody planted doubted (E42) | 2.15 |
| 59 | numbers that do not fit: the search tries the ends of a range, and check 9 asks whether one count is a part of another | planted arithmetic conflicts: 32 of 40 runs, where 0. Changes that should give no conflict, with one: 0 of 60 both times (E43) | 2.16 |

### 2.1 Step 44: specs about the runs of an agent system (built; held-out result in E29)

The specs that the tool is meant for are those of an agent system: an
orchestrator and specialist agents that call tools, with rules about what a
run may contain ("WHEN a call of `ship_parcel` succeeds in a run with a
plan THEN an earlier `request_signoff` in the run was approved"). A first
trial on such a project, TestingTheAgents (33 spec files, 465 scenarios, four
open changes, one of which its authors know to be impossible to implement),
showed five things
that stand in the way. None is about that project's words; `eval20/` has
specs of the same kind in other domains.

1. **A situation is a whole run, not a moment** (option `--whole-run`, 5.2).
   Two rules that react to two different calls can both apply in one run,
   and there they can clash. Read as moments, such a conflict is marked
   doubtful ("needs two events at the same moment"), and the questions about
   two outcomes and two conditions skip the pair. With the option the mark
   is not given, the pairs are asked about, and the two question prompts say
   "run" where they say "snapshot". The formal model records it
   (`situation: run`).
2. **An example is one case, not a rule** (option `--examples PATTERN`,
   5.2). A scenario that the pattern matches is a concrete case ("WHEN the
   same request runs while the address has no postcode ..."). A conflict
   with an example is doubtful unless the example's own case, its condition
   and what it demands, makes the other rules of the conflict apply.
3. **A link that only renames is asked about with both symbols in view**
   (5.7, check 2). The link step restated "`shipping.max_parcels` is 20" as
   "`shipping.max_batch_parcels` is 20", and the check confirmed it, because
   it does not show the rule's own symbol. When a restatement is the rule's
   own demand with one symbol swapped for another, the model is asked
   whether the two can differ, with both descriptions shown; the link stays
   only if most answers say that they cannot.
4. **On a change, the pairs with a rule of the change are asked about
   first** (5.7, check 4). At most 40 pairs are asked about, in document
   order, so in a long document the rules of the change, which come last,
   were never reached.
5. **A project too large for one document is checked in parts** (5.10).
   `--change` then runs once for each spec file that the change does not
   touch (or those that `--against PATTERN` names), each time with the files
   the change touches. A finding among the rules of the change says in how
   many parts it was found; a gap about the change is kept only if every
   part has it.

**One refinement before the freeze** (point 2). The plan said: a conflict
between examples only is doubtful, and an example against a rule stays a
conflict. A second trial on the project, with the code as planned, gave 73
conflicts about the change that cannot be implemented, in 40 runs. 34 of
them set an example against a rule, almost all an example of an existing
spec against a rule of the change, in a
situation that mixes the two: the concrete case of the example, taken to be
also a run of the new workflow. The example says nothing of the kind. So the
mark became what point 2 says now, and Z3 decides it. On the same 40 runs
that leaves 39 conflicts, 32 of them the one conflict between two rules
that the authors of the project name; on 58 runs of the three changes that
can be implemented, 10.

**How it is tested.** `eval20/` (make_eval.py): four projects about the runs
of an assistant in other domains, each with settings, rules about calls and
examples, and four changes: one that adds examples and must give nothing,
one that clashes with a rule that reacts to another call of the same run, one
that contradicts itself, and one that adds a setting named like an existing
one. Then the project itself.

**The rule, set before the build.** Points 1 to 3 stay if on `eval20/`, with
doubtful conflicts set aside and the two options given, the conflicts of the
"cross" changes are found more often than without, the "clean" and "twins"
changes get fewer conflicts, and the "direct" conflicts are found no less
often; and if, with the options not given, `eval12/` gives what it gave.
Points 4 and 5 change no answer on a project that fits one read and has
fewer than 40 pairs; they are checked by tests.

**The result** (E29, research_log.md). The rule is met on every point. With
doubtful conflicts set aside, on 12 runs of each kind of change: the "cross"
conflicts are found in 12, and in 0 before; the "direct" ones in 12, as
before; a "clean" change has a conflict about it in 0 runs, 6 before; a
"twins" change in 0, 11 before. `eval12/`, with no option, gives 34 of 36 as
it did. The price: a change costs 87 requests to the LLM where it cost 55.
Step 44 stays.

### 2.2 Step 45: every example of a conflict must describe its situation (built; held-out result in E30)

The tool itself was then run on the four changes of the project, each in
32 or 33 parts. The contradiction between two rules that its authors name is
in the report, "found in 18 of 32 parts". But a change that can be built
has a conflict with as much support, 21 of 32 parts. It is between an
existing example and an example that the change adds: the same test case,
and in the second "while" one more thing is true. Read as rules, the second
is a special case of the first, and the two clash. The mark of step 44 is
not given, because one of the two, the second, describes the whole
situation.

1. **Every example, not one.** A conflict with examples counts as it is only
   when every example among its rules describes the whole situation: its
   condition and what it demands, with the assumed facts, entail the
   conditions of the other rules. An existing example does not say that the
   condition of its new variant holds, so the two do not contradict each
   other. Two examples with the same condition still do.
2. **In a project that is checked in parts, a count means what is shown.**
   Before, a conflict that is plain in one part and doubtful in twenty
   said "found in 21 parts". It says in how many parts it was found as it
   is shown, and the findings that are not doubtful come first. This
   changes no finding.

**How it is tested.** `eval21/` (make_eval.py): four more projects about an
assistant that calls tools, each with a rule about a call and one example
that has no condition of its own. Three changes each, all of which add
examples: two more cases of the request of the existing example, each under
a condition of its own (nothing may be reported); an example with the words
of the existing one in its WHEN part and the opposite outcome (that conflict
must be found); and an example that breaks the rule about the call by what
it demands itself (that conflict must be found).

**The rule, set now.** Point 1 stays if on `eval21/`, with doubtful
conflicts set aside and the same runs scored both ways, the "variant"
changes have a conflict about them less often than when one example is
enough, and the conflicts of the "same" and the "breaks" changes are found
no less often; and if the saved runs of `eval20/` (E29), scored again, give
what they gave. Point 2 is checked by tests.

**The result** (E30, research_log.md). The rule is met. With doubtful
conflicts set aside, on 12 runs of each kind: a "variant" change has a
conflict about it in 0 runs, and in 3 when one example is enough; the "same"
conflicts are found in 5 either way, the "breaks" ones in 4 either way; the
runs of `eval20/` give what they gave. Step 45 stays.

The set also measured what the rule did not ask. An example that breaks a
rule by its own words is found in 10 of 12 runs, and 6 of the 10 are marked
doubtful: "succeeds once" became a count, and nothing in the formulas says
that this makes "a call succeeds" true. Two examples of one case with
opposite outcomes are found in 5 of 12 runs, mark or no mark: "called once"
and "never called" became two symbols that can hold together.

### 2.3 Step 46: does what one rule demands make another rule apply? (built; held-out result in E31)

One of the four reasons why a change of TestingTheAgents cannot be built is
a chain of three rules (research.md 4.9). A run of the new workflow takes a
page down in a plan. An existing rule then demands that an earlier request
for approval was approved. And the change says that a request for approval
is never made in such a run. No two of the three clash by themselves. What
is missing is one step: an approved request is a request that was made. The
link step (5.3) and the question about two outcomes (5.7, check 4) connect
what two rules demand. Nothing connects what one rule demands with the
condition of another.

**Check 6 of step 6: would this rule apply too?**

1. Our code and Z3 pick the pairs. A pair (*a*, *b*) is asked about when,
   where *a* applies, *b* cannot apply as well without a clash between the
   two:

   ```
   a applies, alone or with one more rule c    A_a and A_c and the rules and the facts         satisfiable
   the conditions can hold together            A_a and A_c and A_b and the facts               satisfiable
   but then a and b clash                      A_a and A_c and A_b and a and b and the facts   unsatisfiable
   ```

   and when the condition of *b* is one definite state, and a part of it is
   neither given nor excluded by *a*.
2. For each such part *p* of the condition of *b*, a yes/no fact, the model
   is asked eight times, with the words of *a* and that one fact: "Take a
   situation in which the requirement applies, and a system that does
   everything it demands. Is B then the case?" (`APPLIES_SYSTEM`).
3. More than half "yes" is an assumed fact, `(A_a and C_a) => p`, with
   `between: [a, b]` and `about: applies`. It is used like the others. The
   second search of 5.3 then finds the conflict of the chain, "if the
   assumed facts hold". And an example whose demand makes a rule apply
   through such a fact describes the whole situation (5.2), so its conflict
   is not doubtful.

It is asked only where the answer can add a finding or lift a doubt, at most
40 times for a document (200 since step 54, 2.11). When a change is checked,
only the pairs with one of its rules are asked about.

**What the trial changed before the freeze** (T39, on the saved runs of
`eval20/` and `eval21/` and the saved parts of the four changes of the
project). The plan said "the question of check 4": what *a* demands as
statement A, the opposite of *p* as statement B, can both hold? Four forms
were tried:

| Form of the question | `eval20/`: runs on changes that should give nothing, with a conflict | `eval21/`: examples that break a rule, found and not doubtful | The project: the step from "approved" to "requested" | The project: steps said yes to with a rule of the change, for its four changes |
|---|---|---|---|---|
| the question of check 4, on the symbols of what *a* demands | 1 of 24 | 4 of 12 | 6 of 8 answers | 3, 19, 24, 3 |
| a prompt of its own that rules out what a system would merely need, on those symbols | 0 of 24 | 4 of 12 | 4 of 8: not taken | 0, 2, 5, 0 |
| the question of check 2: the words of *a*, and a situation with the condition of *a* | 0 of 24 | 10 of 12 | 8 of 8 | 17, 21, 29, 1 |
| the words of *a*, the prompt of its own, and fact B alone (frozen) | 0 of 24 | 10 of 12 | 8 of 8 | 2, 6, 15, 3 |

- The symbols of a demand can say less than the requirement: "an approval
  was granted" for a rule that an earlier request for approval in the run
  was approved, a count of calls for "succeeds once". So the model is shown
  the words.
- With the prompt of check 4 or of check 2 the model also says that A needs
  B when a system would merely need it ("to give the return label it must
  have found the parcel"). So the prompt says that this is a "no".
- Shown a situation with other facts, the model judges those too. So B is
  shown alone.

With the frozen form, the four changes of the project have 7, 5, 4 and 1
conflicts that are not doubtful, against 6, 5, 3 and 1 without the check;
the one more of the change that cannot be built is the missing approval.

**How it is tested.** `eval22/` (make_eval.py): four more projects about an
assistant that calls tools. Each has a rule that a call needs an earlier
approved call in the same run, and a rule that another call needs a state
from before the run. Three changes each: a chain as above, where the rule
of the change is said from the side of the approving call (it must be
found); an example that breaks the first rule by what it demands itself (it
must be found, and not be doubtful); and the form of the chain for the
second rule, where "the card was verified at check-in" does not say that
`verify_card` is called in this run (nothing may be reported).

**The rule, set before the build.** Check 6 stays if on `eval22/`, with
doubtful conflicts set aside and the same runs scored with and without its
facts, the "chain" conflicts are found more often, the "breaks" conflicts no
less often, and the "near" changes have a conflict about them no more often;
and if, asked on the saved runs of `eval20/` and `eval21/`, it loses no
planted conflict there and gives no conflict to a change that should have
none. (The last part is met in the trial: the table above.)

**The result** (E31, research_log.md). The rule is met on every point. With
doubtful conflicts set aside, on 12 runs of each kind: the "chain" conflicts
are found in 12, and in 2 without the facts of the check; the "breaks"
conflicts in 12, and in 0 without; a "near" change has a conflict about it
in 1 run either way, and none of the 59 questions asked there was answered
yes. Step 46 stays.

### 2.4 Step 47: a rule that applies in several cases (tried on saved runs, not kept)

A run of the tool on the real project from scratch (T41) showed where the
question of step 46 goes wrong. Of the 35 steps it said yes to, 5 are wrong,
and three of the five have one shape: the rule applies in several cases, and
the fact is about one of them. A rule "WHEN a call of this tool or of that
tool is made THEN the agent making it is ...", and the fact "a call of the
second tool is made": 7 of 8 answers "yes". The rule applies when the first
tool is called, too, so the answer is "no". One such step set an existing
rule against a rule of the change, and another gave three conflicts.

**The change.** One more sentence in the prompt of check 6
(`APPLIES_SYSTEM`), in its "no": this is also the answer when the
requirement applies in several cases and B is the case in only some of
them. Nothing else changes. One try.

**How it is tested.** `eval23/` (make_eval.py): four more projects about an
assistant that calls tools. Each has the rule of `eval22/` that a call needs
an earlier approved call, and a rule whose condition names two calls ("WHEN
a call of `ask_vet` or `order_medicine` is made THEN the agent making it is
the reception agent"). Three changes each: the chain of `eval22/` (it must
be found, and the rule about two calls must not be set against the new
rule); an example that breaks the first rule (it must be found); and a rule
that the other of the two calls is never made in a kind of run (nothing may
be reported).

**The rule, set before the build.** The sentence stays if on `eval23/`, with
doubtful conflicts set aside and the same runs asked with the prompt of step
46 and with the new one, the "several" changes have a conflict about them
less often, and the "chain" and "breaks" conflicts are found no less often;
and if, asked on the saved runs of `eval20/`, `eval21/` and `eval22/`, it
loses no planted conflict there and gives no conflict to a change that
should have none. If the prompt of step 46 gives no conflict to a "several"
change either, the set does not test the sentence, and that is said.

**What happened** (T42). Asked again with the sentence on saved runs, the
wrong steps of the real project stay: the rule about two calls and the fact
about the second got 7 of 8 "yes" before and after. The model's reasons
show another defect: it takes B as given (B says that the second tool is
called, so the caller is the agent that the requirement names), finds that
the requirement then applies, and says yes. The sentence is not kept,
and `eval23/` was not run.

### 2.5 Step 48: the fact is a statement to judge, not a given (built; held-out result in E32)

**The change.** The prompt of check 6 showed B as a fact "marked TRUE" and
asked "Is B then the case?". It now says that B is a statement that is not
given, asks whether B must be true wherever the requirement applies and is
obeyed, and defines "no" by the counterexample: there can be such a
situation in which B is false. The user message says "Statement B" where it
said "Fact B". The pairs, the votes and the fact that a "yes" gives stay as
they are. One try.

**The trial before the freeze** (T43, on saved runs). On `eval20/` to
`eval22/` nothing changes. On the parts of the four real changes the three
wrong steps of that shape go from 7, 8 and 5 of 8 answers to 0 of 8, and
the step from "approved" to "requested" stays at 8 of 8. The question now
adds 2 conflicts over the four changes, where it added 7: the missing
approval and one artefact. Two wrong steps of another kind stay (one
refusal taken for another), and one new one came: a part marked FALSE,
where the model says that the fact is true and then answers "yes". Such
parts are 61 of 2,768 questions. It is a limit of this form.

**The result** (E32, research_log.md). The rule is met, on the 25 of 36
runs that finished. With the form of step 46 a "several" change has a
conflict about it in 6 of 12 runs, with the new form in none; the "chain"
conflicts are found in 9 and in 10 of 10, the "breaks" conflicts in 3 of 3
both times. The other 11 runs, 9 of them "breaks" runs, stopped at the read
step whatever the form: it returned the rule about two calls as two rules
with one label. Step 48 stays. On the real project the question now adds 2
conflicts over the four changes, the missing approval and one artefact
(T44).

**How it is tested, and the rule.** As for step 47: `eval23/`, the same
runs asked with the prompt of step 46 and with the new one, doubtful
conflicts set aside. It stays if the "several" changes have a conflict
about them less often and the "chain" and "breaks" conflicts are found no
less often; and if, asked on the saved runs of `eval20/`, `eval21/` and
`eval22/`, it loses no planted conflict and gives no conflict to a change
that should have none. If the prompt of step 46 gives no conflict to a
"several" change either, the set does not test the change, and that is
said.

### 2.6 Step 49: a scenario that reacts to either of two happenings (built; held-out result in E33)

11 of the 36 runs of `eval23/` stopped before the checks (E32): the read
step had returned the scenario "WHEN a call of `ask_vet` or `order_medicine`
is made THEN ..." twice under its label. A look at what comes back (T45)
showed that both copies have the same words, and differ only in the trigger:
one names the first call, the other the second. A rule has one trigger, and
this one reacts to either of two events.

**The change**, in the read step (`formalize._read`), with no change to a
prompt:

1. Rules that come back with the same label and the same words are one
   rule. The first copy is kept.
2. Its trigger is the one that the copies share. If they name different
   events it is empty: the rule reacts to no single event.
3. Nothing else changes. The translations are not shown the trigger. The
   gap search and the questions of step 6 take the events of a rule from
   its condition as well, and the condition of this rule names both.

A label that comes back twice with two different texts still stops the run;
that was not seen. What the empty trigger costs: where a situation is one
moment, a conflict between such a rule and a rule about another event is not
doubted as two events at once. With `--whole-run` nothing depends on it.

**How it is tested.** `eval24/` (make_eval.py): four more projects about an
assistant that calls tools. Each has the rule that a call needs an earlier
approved call, a rule whose condition names two calls ("WHEN a call of
`order_lenses` or `order_frame` is made THEN the run writes an audit entry")
and a rule whose condition names three. Three changes each: a rule that says
the opposite of the rule about two calls, for its second call in a kind of
run (it must be found, so the rule must be in the checks for both calls); an
example that breaks the first rule (it must be found; 9 of the 12 such runs
of `eval23/` stopped); and a rule about one of the three calls (nothing may
be reported). Each change is run three times with the code before and three
times with the new code.

**The rule, set before the build.** Step 49 stays if on `eval24/` fewer runs
stop than with the code before, the planted conflicts are found in more of
the 24 runs that have one (a run that stops counts as not found), and the
"quiet" changes have a conflict about them in no larger share of the runs
that finish. If no run stops with the code before, the set does not test the
change, and that is said.

**The result** (E33, research_log.md). The rule is met on every point. With
the code before, 25 of 36 runs finish, with step 49 all 36. The conflict
with the rule about two calls is found in 8 and in 12 of 12 runs, the
example that breaks a rule in 6 and in 11 of 12, and no "quiet" change has a
conflict about it, either way. Step 49 stays. The "quiet" changes each get
a gap about them, with either code: their second rule is the only one about
its call, and covers one kind of run. That is how the set was written, and
"nothing may be reported" held for conflicts only.

### 2.7 Step 50: what does not count in the question about two outcomes (built; held-out result in E34)

In the reports of the real project, 9 of the 18 conflicts that are not
doubtful rest on an answer to the question about two outcomes (check 4), all
with a rule of another spec file, and those we read are artefacts (T46). The
wrong answers have two shapes. The model says how a system works ("a request
that is refused generates an audit event", "a tool cannot be called if its
module was not imported"). Or it takes two statements about two different
things for statements about one (a limit of 40 calls, and "no tool was
called"). The prompts of checks 5 and 6 say that how a system works is no
reason; the prompt of check 4 does not.

**The change.** In the prompt of check 4 (`OUTCOMES_SYSTEM`), "possible" is
also the answer:

1. when one statement would usually cause, need or leave a trace of the
   other, or of its opposite, in a system that works as one expects;
2. when the two statements can be about two different things: two objects,
   a setting and what happens in a run, a rule for all and a rule for some.

And a statement is not impossible by itself because a system would not do
it. The examples in the prompt are from no evaluation set. The pairs, the
votes and the fact that an "impossible" gives stay as they are. The second
question about a link that only renames (step 44) uses the same prompt, and
changes with it. One try.

**To compare on the same runs**, `experiments.evaluate --rescore FILE
--outcomes-again-base-url URL` drops the facts of checks 4, 5 and 6 from
saved runs and asks the three again, in that order: check 5 and check 6
choose their pairs with the facts of check 4.

**How it is tested.** `eval25/` (make_eval.py): four more projects about an
assistant that calls tools, each with three rules about three happenings,
and three changes that add one rule each. "words": its demand excludes that
of the first rule by the meaning of the words, said in other words ("the
customer was sent a confirmation" against "no message is sent to any
customer"); it must be found. "works": a working system would not meet its
demand together with that of the second rule, but the words allow both
("the code that builds the price list does not import the mail module" and
"`send_mail` is called once"). "other": its demand is about another thing
than that of the third rule ("every bed of the east house is watered" and
"no bed of the west house is watered"). For the last two no conflict may be
reported.

**The rule, set before the build.** The new prompt stays if on `eval25/`,
with doubtful conflicts set aside and the same runs asked with the old
prompt and with the new one, the "works" and "other" changes have a conflict
about them less often, and the "words" conflicts are found no less often;
and if, asked on the saved runs of `eval12/` and of `eval20/` to `eval24/`,
it finds no fewer planted conflicts in any of these sets and gives a
conflict to no more of their changes and clean specs that should have none.
If the old prompt gives no conflict to a "works" or "other" change either,
the set does not test the change, and that is said; what the new prompt does
on the parts of the real project is then the evidence there is.

**The trial before the freeze** (T47, on saved runs). On the parts of the
four real changes the conflicts that are not doubtful go from 9, 3, 3 and 3
to 5, 2, 2 and 1: the 9 that rested on an answer of check 4 are all gone,
and the two reasons of the authors that were found stay. On `eval20/` to
`eval24/` no planted conflict that rests on check 4 is lost. On `eval12/`
one is: 32 of 36 found, against 33 with the old prompt asked again. It is
"delete the payslips" against "keep every payslip for ten years", written as
a number: a limit we know, found before on a vote of 5 to 3. So the second
half of the rule is not met as written. The prompt is frozen all the same:
the gain is larger than the loss.

The trial also showed that the question of step 48 does not give the same
majority twice: asked again on the same runs, a right step had 3 of 8
answers where it had 8. Two planted conflicts of `eval22/` and one of
`eval23/` were not found for that, and one of `eval24/` was. It was
repaired in step 51 (2.8).

**The result** (E34, research_log.md). On `eval25/`, the same runs asked
with both prompts, doubtful conflicts set aside: the "words" conflicts are
found in 12 of 12 runs both times, and the "works" and "other" changes have
a conflict about them in 5 of 24 runs with the old prompt and in 3 with the
new one. That half of the rule is met. Step 50 stays. What is left on those
changes: a link that makes the same guess ("if the cellar is closed, the
turning tool must have been called"), and one pair that most answers still
call impossible (5 and 6 of 8, where 8).

### 2.8 Step 51: which situations count in the question of step 46 (built; held-out result in E35)

The question whether what one rule demands makes another rule apply (check
6) was asked a second time on the same runs, with the same words (T47). A
right step, from "an earlier call was approved" to "the call was made", had
8 of 8 answers the first time and 3 of 8 the second, and a contradiction
that needs it was not found in 2 of 12 runs. The answers show why. The
prompt says "take any situation in which the requirement applies". Some
answers read that as any run of a system that has the rule, also one in
which its condition is not met: "if the call does not succeed, the
requirement imposes no constraints, so the other call might not have been
made". One says: "This phrasing is ambiguous."

**The change.** The prompt of check 6 (`APPLIES_SYSTEM`) says which
situations count: those in which the condition of the requirement is the
case (what comes after WHEN, WHILE or IF; without such a part, every
situation) and in which the system has done everything the requirement
demands. A situation in which the condition is not the case does not count,
although the requirement is not broken in it.

**What the trial added before the freeze** (T48). With those words the model
also says yes, rightly, where the condition of a rule alone gives the
statement: "WHEN a call returns a refusal THEN ...", and "a call is made".
Check 6 wrote every yes as "where a applies and is obeyed, B". For such a
step that form is wrong: the solver then needs the demand of a to get B,
and a situation that b forbids by itself looks like a conflict of a and b
(2 more conflicts on the real project). So a yes now also says what makes B
true, "condition" or "demand", and if more of the yes answers say
"condition" the fact is `A_a => B`, without the demand.

On the saved runs of `eval22/` to `eval24/`, three askings each: planted
conflicts found in 177 of 183 askings with the old words and in 182 with
the frozen form; no change that should give no conflict has one, either
way; 55 of 110 steps get the same vote in all three askings before, 92
after. On the real project the four changes have 5, 2, 1 and 1 conflicts
that are not doubtful, where 5, 2, 2 and 1.

**How it is tested.** `eval26/` (make_eval.py): four more projects about an
assistant that calls tools, each with the four changes of `eval22/` and
`eval23/` together. Two need the step (a chain of three rules; an example
that breaks a rule) and two must not get one (a rule about the other of two
calls; a state from before the run). Each change is run three times with
the code before. Then check 6 is asked again on those runs three times with
the old words and three times with the new ones, so that each wording is
judged over 3 askings of 48 runs.

**The rule, set before the build.** The new words stay if on `eval26/`,
with doubtful conflicts set aside, over the three askings: the planted
conflicts are found in more of the 72 askings of a run that has one than
with the old words, and the changes that should give no conflict have one
in no more of their 72. What the two wordings do on the saved runs of
`eval22/` to `eval24/`, asked three times each, is reported with it.

**The result** (E35, research_log.md). The rule is met. Over three askings
on `eval26/`: the planted conflicts are found in 60 of 72 askings, where 58
with the old words; no change that should give no conflict has one, either
way; 39 of 46 steps get the same vote three times, where 22. Step 51 stays.
4 of the 12 "chain" runs find nothing with either form: in three the read
step had described a symbol as a moment ("a call is being made") in a spec
about runs, and in one a wrong voted fact excludes the situation.

### 2.9 Step 52: in a spec about runs, a symbol is a fact about the run (built; held-out result in E36)

With `--whole-run` a situation is a whole run, and the questions of step 6
are told so (step 44). The read step is not: its prompt says that the
symbols "describe one snapshot of the system: what is the case or is
happening". So it often describes a symbol as a moment, "a call to
ask_astronomer is being made": 82 of 771 symbols in the runs of `eval26/`,
in 35 of 48 runs (T49). Check 6 then answers by that description: an
earlier call that was approved "does not imply that a call is currently in
progress". A right step got 0, 3 and 0 of 8 answers with that description,
and 8 of 8 in every run where the description says "has been made in the
current run".

**The change.** With `--whole-run`, the read prompt gets one more paragraph
(`READ_RUN`): the document is about whole runs, one situation is one run
from a request to its end, and every symbol is described as a fact about
the run as a whole, which stays true once it has happened ("a letter was
sent in the run", not "a letter is being sent"). The same paragraph goes
with the second read (5.1). Nothing changes for a spec that is not about
runs. One try.

**How it is tested.** `eval27/` (make_eval.py): four more projects in the
form of `eval26/`, with its four changes. The read step is the first step,
so the two versions cannot be asked on the same runs: each change is run
three times with the code before and three times with the new code. The
same is done once more on `eval26/`, which is development data now, and the
four changes of the real project are run from scratch with the new code.

**The rule, set before the build.** Step 52 stays if on `eval27/`, with
doubtful conflicts set aside: a smaller share of the symbols is described
as a moment (counted by the words of T49); the planted conflicts are found
in no fewer of the 24 runs that have one; and the changes that should give
no conflict have one in no more runs. We hope for more planted conflicts
found; if the code before finds them all, the set shows only that nothing
is lost, and that is said.

**The trial before the freeze** (T50). `eval26/` run again from scratch with
the new code, next to its run with the code before: 0 of 735 symbols are
described as a moment, where 82 of 771; the "chain" conflicts are found in
12 of 12 runs, where 8; the "breaks" conflicts in 12 of 12 both times; no
change that should give no conflict has one, either way.

**The result** (E36, research_log.md). The rule is met on every point. On
`eval27/`: 0 of 723 symbols are described as a moment, where 85 of 752; the
"chain" conflicts are found in 12 of 12 runs, where 3; the "breaks"
conflicts in 12 of 12 both times; no change that should give no conflict
has one. With the code before, 9 chains were missed for the one reason of
T49. With step 52, 11 of the 12 are proven from the rules alone: the
translation of "an earlier call was approved" now uses the symbol of the
call itself. Step 52 stays.

### 2.10 Step 53: an example contradicts a rule only in its own case (built; held-out result in E37)

A scenario that is an example describes one concrete case. Since step 45 a
conflict with an example counts as it is only if the example's own case
makes the other rules of the conflict apply (5.2). That is not enough. On
the page retirement change of the real project (T52):

```
rule     "WHEN any call of the takedown tool is made THEN it never succeeds
          for a protected page"
example  "WHEN [an editor asks to take down a page that another page links
          to] THEN the takedown is refused and the page stays up"
check 6  where the example is obeyed, the takedown tool was called   (right)
found    the rule and the example cannot both be obeyed in a run in which
         a takedown succeeded
```

The example's case makes the rule apply, so the conflict was not marked.
But the two can be obeyed together in the example's own case: the call is
refused. The situation of the conflict, "a takedown succeeded", is the
condition of a third rule, and the example says nothing of it.

**The change.** In `checks._mark_examples`, an example describes the
situation of a conflict only if both hold: its own case makes the other
rules of the conflict apply (as before), and its own case cannot be when
those rules are obeyed. Otherwise the conflict needs more than the example
says, and it is marked as doubtful with that example, as before. No prompt
changes, and no model call. One try.

**What is not in it.** Two other causes of the same 6 conflicts stay
(T52): a translation that drops a restriction of the demand ("for a page
that is protected"), which the report already names as one reading of an
ambiguous rule, and a demand written as `false`.

**How it is tested.** `eval28/` (make_eval.py): four more projects about an
assistant that calls tools, each with a rule of that form, a rule
that demands a state from the start of the run, and a rule whose condition
is that state. Five changes: the chain of `eval26/` and an example that
says its item is held back and in which the call succeeds (both must be
found); an example in which the call succeeds and nothing is said of held
back, an example in which the call is refused for an item that is held
back, and an example about two items with opposite outcomes (no conflict
may be reported). The change is in the logic part, so the two versions are
scored on the same runs: each change run three times, 60 runs.

**The rule, set before the build.** Step 53 stays if on `eval28/`, with
doubtful conflicts set aside: the planted conflicts are found in no fewer
of the 24 runs that have one, and the changes that should give no conflict
have one in no more of their 36 runs. We hope for fewer of the second; if
the test as it was gives none there, the set shows only that nothing is
lost, and that is said.

**The trial before the freeze** (T53). No model call: the saved runs are
scored with the second test off and on (`own_case` in `checks.analyze`).
In the 409 runs of changes of `eval20/` to `eval27/` no run differs. On the
three formalizations of the real project the conflicts that are not
doubtful go from 14, 9 and 14 to 13, 9 and 12; the 3 set aside are between
an example and a rule in a situation that the example does not describe,
and the two reasons of the authors that the tool finds stay as they are.

**The result** (E37, research_log.md). The rule is met in its second half
and not in its first. On `eval28/`, changes that should give no conflict
have one in 1 of 36 runs, where 8: all 6 runs with a conflict between an
example in which the call succeeds and the rule about items that are held
back are set aside, and 1 of 2 about two items. The planted conflicts are
found in 20 of 24 runs, where 21: the chains in 12 of 12 both times, the
examples that say their item is held back in 8 of 12, where 9. In the run
that is lost the example's outcome has a symbol of its own, "succeeded once
for h8", and the conflict had been found by the condition of a third rule;
it is reported as doubtful now. Step 53 stays all the same, by the rule for
such a case: the gains are larger than the loss. The loss is a limit
(section 2, what is open).

### 2.11 Step 54: checks 5 and 6 are no longer cut off at 40 (built; held-out result in E38)

Checks 4, 5 and 6 each ask at most 40 questions for a document
(`probe.MAX_PAIRS`). The number was set when a spec had six rules and 2 to 5
pairs. In the last run of the real project (124 parts, 26 rules in the
middle one):

| | Questions there are | Asked |
|---|---|---|
| check 4, two outcomes: all pairs of rules | 31,281 | 4,932 |
| check 4: the pairs with a rule of the change, which are asked first | 19,663 | 4,871 |
| check 5, two conditions | 965 | 951 |
| check 6, does a rule apply: asked only of pairs with a rule of the change | 4,270 | 2,685 |

What is cut off goes by the place of a rule in the document: the pairs
with the rules of the first spec file are asked about, the others are not.
So whether a contradiction in other words, or a chain of three rules, is
found depends on where its rule stands.

**The change.** The limit is raised, with no other change. The number is
set on the real project, before the freeze: the smallest of 100, 200, 300
and 400 with which at least 95 of 100 questions with a rule of the change
are asked there, for check 4 and for check 6. One try.

**The trial before the freeze** (T55). On the saved parts of that run every
question is asked once, with a limit of 400, and the reports are made with
the answers past 40 left out and with them. If the added questions of
check 4 bring conflicts that are not doubtful to the three changes that can
be built, and none of the authors' reasons, the limit of check 4 stays at
40 and that of checks 5 and 6 alone is raised. That is decided on the
trial, before `eval29/` is run.

**What the trial gave** (T55). On the 95 parts of that run that hold a
spec file of the application, all
17,783 pairs of check 4 but 86, all 1,005 of check 5 and all 3,464 questions
of check 6 were asked.

- Check 6 with a limit of 200 asks every question there; with 40, 65 in
  100. The 1,225 questions past 40 give 27 more steps and one more
  conflict that is not doubtful, on the change that cannot be built. It is
  a false one of a kind we know: a step that the condition of a rule gives,
  written as given by its demand (5.7).
- Check 4 with a limit of 300 asks 96 in 100 pairs, 4.5 times as many as
  with 40. The questions past 40 give 266 more facts and 5 more conflicts
  that are not doubtful: 4 on a change that can be built, and one on the
  change that cannot, which is the authors' second reason once more, by an
  answer about how the system works.

So, by the rule above: **the limit of checks 5 and 6 is 200
(`probe.MAX_QUESTIONS`), and that of check 4 stays at 40
(`probe.MAX_PAIRS`)**. The report now says how many questions a limit left
out; until now only `formal.json` did.

**How it is tested.** `eval29/` (make_eval.py): three larger projects, four
spec files of eight scenarios each, and five changes that each add a
workflow of six or seven scenarios in a spec file of its own, so that a
change has more than 200 pairs with one of its rules. The same
contradiction in other words is planted against a rule of the first spec
file and against a rule of the last one; a chain is planted against the
second, and an example that breaks a rule against the last. Each change is
run three times with the limit of 40, 45 runs, and the three checks are
asked again on the same runs with the new limits. They are asked a third
time with a limit of 300 for check 4 as well, to see on held-out data what
that limit would find and what it would add.

**The rule, set before the build.** Step 54 stays if on `eval29/`, with
doubtful conflicts set aside, the planted conflicts are found in more of
the 36 runs that have one, and the change that should give no conflict has
one in no more of its 9 runs. We also say what it costs: the requests for
a change, before and after.

**The result** (E38, research_log.md). The rule is not met in its first
half. The planted conflicts are found in 33 of 36 runs with either limit:
nothing planted hung on a question that the limit of 40 had left out,
because the pairs with a rule of the change are asked first. The change
that should give no conflict has one in 9 of 9 runs either way; all of
those are between two rules about who makes a call, which the set has in
every spec file (step 56 is for them, 2.13). The 800 more questions of
check 6 give 2 conflicts that are not of that kind, one of them on a
change that should give none,
and cost 19 requests for a change of 270. By the rule and by gains against
losses the step would not stay. It stays because the limit was raised at
the user's request, and because what it is for, a step that is asked or
not by the place of its rule, is what the set does not measure: on the
real project one question in three was left out. It is one number,
`probe.MAX_QUESTIONS`.

**Counted again** (T68), on the runs made since, with steps 55 and 56: with
200 the planted conflicts of `eval29/` are found in 34 of 36 runs, and in 32
with the answers past the 40th left out. The two that a limit of 40 loses
are one case, whose step is question number 63 and 104. So the step gains
with today's code, and it stays for that too.

### 2.12 Step 55: a rule whose translation can never be obeyed is read again (built; held-out result in E39)

Where no symbol stands for what a rule demands, the model writes the
demand as `false`, or with one symbol for two objects (T52):

```
"WHEN a takedown succeeds THEN the page was live at the start of the run"
    takedown_succeeded => false                  7 of 7 translations
"... THEN x12 is lent AND x30 is not lent"
    ... => (and exhibit_lent (not exhibit_lent))
```

Such a rule says only that its condition never happens. It clashes with
every rule that makes its condition true, and it hides every conflict
where its condition holds. 27 to 42 of about 3,250 rules in a
formalization of the real project. Leaving these rules out gives no fewer
false conflicts (T52), and some of them are right as they are: "it is
never made in an emergency run" is `made_in_emergency_run => false`.

**The change.** In `formalize.py`, between steps 3 and 4, such a rule is
read again with the rules that demand nothing (5.1): alone, with the
symbols so far, and the model is told that a symbol is missing. It is
translated again with the longer list, and takes the new translation only
if that one is accepted and can be obeyed. Otherwise the rule stays as it
was. So a rule that is right as it is loses nothing, and a second read
that helps no rule leaves the run as it was. One try.

**The trial before the freeze** (T56). The rules of that kind in the saved
parts of the real project are read and translated again by the model: how
many get a translation that is accepted and can be obeyed, and what it
says.

**What the trial gave** (T56). Of 108 such rules in three formalizations
of the real project, 45 take a new translation that is accepted and can be
obeyed. For 46 the model offers no symbol, among them the rules that are
right as they are; 13 new translations are not accepted, and 4 can still
not be obeyed. All of those stay as they were.

**How it is tested.** `eval29/` has the two shapes in every project: a rule
that demands a state from the start of the run in each spec file, and an
example about two items with opposite outcomes in each workflow. The first
steps change, so each change is run three times with the code of step 54
and three times with step 55. The four changes of the real project are run
from scratch with both steps.

**The rule, set before the build.** Step 55 stays if on `eval29/`, with
doubtful conflicts set aside: fewer of the rules that the checks use have a
translation that can never be obeyed; the planted conflicts are found in no
fewer of the 36 runs; and the change that should give no conflict has one
in no more of its 9 runs. If the code before has no such rule there, the
set shows only that nothing is lost, and that is said.

Both designs are frozen before `eval29/` is run, so the one set is held
out for both.

**The result** (E39, research_log.md). The rule is met on its three points.
On `eval29/`, 9 rules had a translation that can never be obeyed and were
read again, and 7 took a new one: an example with "is called once" that
was "called and not called", "the agent making it is the pass agent" that
was `=> false`. 2 such rules are in the checks, where 5; the planted
conflicts are found in 35 of 36 runs, where 33; the change that should give
no conflict has one in 9 of 9 runs either way. Two of the three points say
little there: the 5 of the runs before are right as they are ("it never
succeeds for an item that is held back"), and the third count is at its
top for the reason given in 2.11. The real project says more: 42 of 66
such rules take a new translation, and its reports have 10 conflicts that
are not doubtful, where 12 (T57). Step 55 stays.

### 2.13 Step 56: two rules that clash, each about a call of its own (built; held-out result in E40)

With `--whole-run` a situation is a whole run, and many calls are made in
it. A rule about who makes a call was written with a symbol about "the
call", in the 45 runs of `eval29/` with the limit of 40:

```
"WHEN a call of `ask_ramp_chief` or `call_tug` is made THEN the agent making it is the ramp agent"
    (or ask_ramp_chief_made call_tug_made) => agent_is_ramp_agent        37 runs: a yes/no symbol for each agent
    (or ask_ramp_chief_made call_tug_made) => (= calling_agent ...)      8 runs: one symbol, "the agent making the call in the run"
```

Two such rules about two tools then clash in a run that has both calls.
With the second form Z3 proves it from the rules. With the first, check 4
is asked whether "the agent is the ramp agent" and "the agent is the night
agent" can both be, and says no, as the descriptions have it. 90 conflicts
that nobody planted in those 45 runs, every change in every run (E38), and
182 when check 4 asks about 300 pairs. On the real project: the token of an
export against the token of an emergency takedown, and the agent who plans
against the agent who cancels translation jobs (T57).

**The change as first planned, and why it is not built** (T58, T59). With
`--whole-run` the read prompt was to get one more paragraph: several things
of one kind happen in a run, so a fact about one of them, who did it, with
what, how it ended, names the one it is about. It was tried in two
wordings on `eval29/`, from scratch. The rules about who makes a call name
their call in 81 and in 135 of 225 cases, where 12, and the conflicts that
nobody planted go from 79 to 39 and to 27. But the read step then gives
other facts symbols of their own as well: an example that says "`assign_gate`
succeeds once AND `ask_duty_manager` is never called" got
`assign_gate_succeeded_once` and `ask_duty_manager_never_called`, and the
rule it breaks speaks of `assign_gate_succeeded`. The planted conflicts are
found in 33 and in 30 of 36 runs, where 35. Two tries, said plainly; the
paragraph is dropped.

**The change** (T60). The read step stays as it is, and step 6 gets a
seventh check (`probe.things`). In a spec about runs, for two rules that
clash where both apply and have each a condition of its own, the model
gets the words of both and is asked which thing each demand is about, and
whether it is the same thing:

```
A  "WHEN a call of `ask_ramp_chief` or `call_tug` is made THEN the agent making it is the ramp agent"
B  "WHEN a call of `open_night_shift` is made THEN the agent making it is the night agent"
   8 of 8 answers: different. "A: the identity of the agent making the call ask_ramp_chief or call_tug.
   B: the identity of the agent making the call open_night_shift"
```

If more than half of the answers say "different", the conflict of exactly
these two rules is kept and marked as doubtful ("the two requirements speak
of two different things", `checks._mark_different_things`). A rule and a
special case of it are not asked about: "... in a night run" is the same
call. No fact comes of the answers, and nothing changes for a spec that is
not about runs.

**The trial before the freeze** (T60). On the saved runs of eight sets,
`eval20/` to `eval29/` without `eval23/` and `eval25/`, 737 questions. The
first form of the question asked for a reason and an answer; the model then
compared the two conditions, and called 7 of 90 planted pairs "different".
The form that is built asks first what each demand is about, and says that
the conditions do not matter: 3 of 90. All 79 pairs of two rules about who
makes a call are "different", 8 of 8 or 7 of 8. Scored with the mark, over
the 357 runs: conflicts that nobody planted 81 → 2, changes that should give
no conflict with one in 11 → 1 runs, planted conflicts found 179 → 176 of
204.

**How it is tested.** `eval30/` (make_eval.py): four projects of three spec
files; each spec file has a rule about who makes the calls of its tool and
a rule about the token that a call carries. Four changes that each add a
workflow: in one kind of run a call of an existing tool is made by another
agent, or carries another token (both must be found); and a rule about who
makes the workflow's own call, or about its token (no conflict may be
reported). The new check is the last step, so the two versions are scored
on the same runs: each change is run three times with the code before, 48
runs, and check 7 is asked on them. It is asked on the saved parts of the
real project too.

**The rule, set before the build.** Step 56 stays if on `eval30/`, with
doubtful conflicts set aside: the changes that should give no conflict have
one in fewer of their 24 runs; the planted conflicts are found in no fewer
of the 24 runs that have one; and the conflicts that nobody planted are
fewer over all 48 runs.

After the step the limit of check 4 is measured once more with 300, with
the new check: on `eval29/` a higher limit found 3 planted conflicts more
and doubled the conflicts of the kind that this step is about (E38).

**The result** (E40, research_log.md). The rule is met on its three points.
On `eval30/`, with doubtful conflicts set aside: the changes that should
give no conflict have one in 0 of 24 runs, where 13; the conflicts that
nobody planted are 0, where 37; the planted conflicts are found in 14 of 24
runs either way. All 12 with another agent are found. Of the 12 with
another token 2 are, with and without the check: check 4 is split on
whether one call can carry two tokens. On the real project the reports of
the last formalization have 7 conflicts that are not doubtful, where 10,
and the 3 on the change that cannot be built are the authors' two reasons
(T62). Step 56 stays.

**The limit of check 4, once more** (T61, T62). With check 7 a limit of 300
finds 2 planted conflicts more on `eval29/` and adds none that nobody
planted. On the real project it adds 5 conflicts to the 7 of a limit of 40:
one from check 6, the missing approval once more, and 3 on a change that
can be built. It stays at 40.

### 2.14 Step 57: with how many symbol sets a finding was found, in a project in parts too (tried and taken out; held-out result in E41: the rule is not met)

**The problem.** Two formalizations of the same specs give two different
reports (T51, T57). On the real project the authors' two reasons were in
all of them, and the other conflicts mostly in one. On saved runs (T64,
T65): of 75 planted conflicts on our sets, 66 are in at least two of the
three runs of their change, and 1 of the 5 that nobody planted. On real
OpenSpec changes, run twice, 70 of 142 conflicts that nobody planted are in
both runs. So a mistake that is made every time comes back, and one that
is made once does not.

**What exists.** `--symbol-sets K` formalizes a document K times, each time
with symbols of its own, and a finding says "found with k of K symbol sets"
(5.6). It cannot be used for a project that is checked in parts, which the
real project is. And the count is of the symbol sets that have the finding
at all, doubtful or not.

**The change that was built**, and is taken out again (the end of this
section).

1. `checks.combine` counts the symbol sets that have a finding as it is
   shown: for a conflict that is not doubtful, the sets in which it is not
   doubtful (`combine_parts` counts the parts that way). Within a kind,
   what is not doubtful comes first, then what more sets have.
2. A project in parts takes `--symbol-sets K`. Each part is formalized K
   times and saved (`parts/formal_03.json`, `parts/formal_03_2.json`). For
   each symbol set the parts are put together as today, and the K lists
   are merged by `combine`. A finding then says both: "found with 2 of 2
   symbol sets, in 17 of 24 parts".
3. With `--formal`, the saved parts of several runs can be given; each run
   is one symbol set. So a second formalization of a project can be set
   next to a saved one.
4. `experiments/evaluate.py` scores a change with the first symbol set and
   with "most of three" (a conflict counts if it is not doubtful with at
   least two). `experiments/agents/tally.py` gets a column for the
   conflicts found with every symbol set.

One symbol set stays the default, and nothing changes for it: K symbol sets
cost K runs.

**How it is tested.**

- Before the freeze (T66): `eval28/` once with three symbol sets. The
  second and the third are read at temperature 0.7, the first at 0, and
  are as good: 6 of 8 and 6 of 7 planted conflicts, where 7 of 8. "Most of
  three" finds 7 of 8 and 1 conflict that nobody planted, as the first
  alone; one such conflict that only the third has is gone, and one that
  two of the three have stays. So the design is built as planned.
- Held out: `eval31/` (make_eval.py), four projects of the form of
  `eval28/`; each change is run twice with three symbol sets.
- The real project, which is no held-out test: its 95 parts are formalized
  a second time and set next to the saved formalization (T62).

**The rule, set before the build.** Step 57 stays if on `eval31/`, with
doubtful conflicts set aside, "most of three symbol sets" finds no fewer
planted conflicts than the first symbol set alone, and reports no more
conflicts that nobody planted. On our own sets few such conflicts are left,
so this set can show a loss and hardly a gain. What a second symbol set
takes away is counted on the real project, and said as it comes out.

**The result** (E41, T67, research_log.md). **The rule is not met.** On
`eval31/`, with doubtful conflicts set aside, "most of three symbol sets"
finds 12 of 16 planted conflicts, where the first symbol set alone finds
14; neither reports a conflict that nobody planted. The chains of three
rules are found with all three sets in 8 of 8 runs. The examples that
break a rule are found with two of three in 4 runs and with one in 4: a
reading finds such an example half of the time, and two rarely agree. The
4 conflicts that nobody planted have one symbol set each, and they are all
from the second or the third, which are read at 0.7 and are worse here (11
of 16 each).

On the real project two symbol sets have 7 and 9 conflicts that are not
doubtful, and 3 in common: the authors' two reasons on the change that
cannot be built, and 1 on the three changes that can be built, where the
two sets have 4 and 6.

**Taken out.** The step was first kept as an option that is off, for what
it does on the real project. The user decided against it: a step that
fails its rule is not kept, not as an option either, because its code
still has to be read and maintained. The tool is as before the step
(`--symbol-sets` for one document, not for a project in parts); the code
of the step is in commit f52e12d. `eval31/` is development data now.

### 2.15 Step 58: do two rules that clash say so in their own words? (built; held-out result in E42)

**The problem.** Every check so far sets formulas against formulas. A
formula can say more than the words of its rule, and the conflicts that
nobody planted and that are left come from that (T52, T66, E41, T67):

```
R2   "WHEN any call of `board_vehicle` is made THEN it never succeeds for a vehicle that is flagged by customs at the start of the run"
     in some runs written as    call_board_vehicle => (not board_vehicle_succeeded)       "for a vehicle that is flagged" is gone
R6   "WHEN lena asks to board vehicles v4 and v9 while v9 is flagged by customs ... THEN v4 is boarded AND v9 is not boarded ..."
     so R2 and R6 clash: v4 is boarded, and no boarding succeeds
```

The other shape is a circumstance of a condition: an example "... while
another page links to it" written with the condition of the example before
it, which has the opposite outcome. On the real project such a conflict is
in both of two formalizations (T67).

**The change.** Step 6 gets one more check, the eighth. For two rules that
cannot both be obeyed where both apply, the model gets the words of the two
rules and is asked whether they clash as they are written: is there a case
that fits both conditions, with every circumstance, in which what the two
demand, with every restriction, cannot both be done? If more than half of
eight answers say that a circumstance or a restriction of the words keeps
the two apart, the conflict of exactly these two rules is kept and marked
as doubtful, as check 7 marks it. No fact comes of the answers.

Two forms of the question were tried on saved runs before the freeze (T69),
as the form of check 6 was chosen (T39). Asked about one rule at a time,
"does the formula say more than the words here?", the model doubted 31 of
271 planted conflicts. Asked about the two rules together, with the
situation of the conflict, it doubted 1, and none in a second round, in
which it first writes down what has to happen for each rule to be obeyed.
That form is built (`probe.words`, `checks._mark_apart`): it is asked of
every conflict of two rules that the checks find and do not doubt, in any
spec. On the saved runs of 16 result files it marks none of 362 planted
conflicts that are found, and 93 of 372 that nobody planted (11 of 13 on
the sets about an agent, 45 of 186 on real OpenSpec changes). On the real
project the authors' two reasons stay, and the conflicts on the three
changes that can be built go from 4 to 2 in one formalization and from 6
to 3 in the other.

**How it is tested.**

- Before the freeze: the conflicts that are not doubtful in the saved runs
  of the sets about an agent, of the real OpenSpec changes with a planted
  conflict (`real4/`, `real5/`) and of the two formalizations of the real
  project, each with a known answer: planted, or not.
- Held out: `eval32/` (make_eval.py), four projects of the form of
  `eval28/` with six changes: three that must be found (a chain, an example
  that breaks a rule, a rule that says the opposite of an existing one for
  one kind of run) and three that must give no conflict (two examples next
  to a rule with a restriction, and an example with one more circumstance,
  "while the ramp is closed", in which the call is never made). Each
  change is run five times with the code before, 120 runs; the question is
  asked on these runs, and they are scored without and with the mark.
- The real project, which is no held-out test: asked on the saved parts of
  its two formalizations.

**The rule, set before the build.** Step 58 stays if on `eval32/`, with
doubtful conflicts set aside: of the planted conflicts that are found
without the mark, the mark doubts at most one in twenty; and of the
conflicts that nobody planted, it doubts more than half. If the runs have
no such conflict, the step has shown no gain. A step that does not meet
its rule is taken out (the user, 2026-11-29).

**The result** (E42, research_log.md). The rule is met. On `eval32/`, with
doubtful conflicts set aside, 57 of 60 planted conflicts are found without
the mark and with it: none is doubted. The runs have one conflict that
nobody planted, and the mark doubts it. One conflict is little: the 60 runs
of the changes that should give no conflict had none with the code before,
so this set shows that the check costs nothing (96 questions in 120 runs),
and the gain is the one of the saved runs and of the real project (T69).
Step 58 stays. `eval32/` is development data now.

### 2.16 Step 59: numbers that do not fit (built; held-out result in E43)

**The problem.** One of the four reasons why a change of the real project
cannot be built is arithmetic. The same in a greenhouse of ours
(`experiments/sets/eval33/greenhouse_sum`):

```
R2   "WHEN a call of `water_tray` succeeds in a run
      THEN the steps of the run, tool calls and hand-overs together, are at most `greenhouse.max_steps`"
R3   "WHEN the configuration is checked THEN `greenhouse.max_steps` is the integer 40"
R7   "WHEN ina sends a checked request for the first n trays of a bench, for any n from 1 to 30
      THEN `water_tray` succeeds n times AND the work is handed over to the soil checker n times AND the plan is written once"
```

For 20 trays or more R7 asks for 40 calls and hand-overs and a plan, and R2
with R3 allows 40 steps. No rule says the opposite of another: the numbers
do not fit.

On the saved parts of the real project the rule about the budget is
translated with numbers in 24 of 24 parts, `(<= run_steps_count
max_run_tool_calls)`, and the rule about the batch in 8 of 24 and as one of
two readings in 7 more: `(and request (>= n 1) (<= n 60)) => (and (=
audit_count n) (= delegation_count n) ...)`. Two things are missing:

1. Nothing says that the steps of a run are at least the calls and
   hand-overs that the other rule counts. The facts step proposes that in 3
   of 24 parts.
2. A conflict is a group of rules whose conditions can hold together and
   that cannot all be obeyed where they do (5.2). "For any n from 1 to 30"
   is a condition that leaves n open, and with n = 5 the rules can be
   obeyed. So the search finds nothing.

**The plan.** Two changes, one for each.

1. **The ends of a range** (`checks._search`, Z3 only). Take a group whose
   conditions can hold and whose rules can be obeyed. If a condition of the
   group has a number that the conditions and the facts hold between two
   values, the group is tried twice more: with that number at its largest
   value, and at its smallest. If the rules cannot be obeyed there, that is
   a conflict in that situation ("n = 30"), and the finding says which end
   it was found at. A number with no end on a side is not tried on that
   side. A group that has a conflict already is as before.
2. **Is one count a part of another?** A ninth check of step 6
   (`probe.parts`), asked before checks 4 to 8, whose findings it can
   change. For two numbers that the rules use, the model gets the two
   descriptions and says how they are related: everything that the first
   counts is also counted by the second, or the other way round, or nothing
   is counted by both, or none of these (a limit, a setting, a size that a
   request names, an age). Eight answers, and more than half decide. A
   total T with two parts P1 and P2, of which nothing is counted by both,
   gives an assumed fact `(>= T (+ P1 P2))`; one part gives `(>= T P1)`. It
   is used like every assumed fact: the conflict says "if the assumed facts
   hold" and quotes it.

The form of the question is chosen on saved runs before the freeze, as the
forms of checks 6, 7 and 8 were.

**What the trials gave** (T70). The search alone gains and loses no
conflict on 10,067 saved models; in 6 a conflict no longer "depends on the
reading" of an ambiguous rule, because it is there with the other reading
too, at an end. The question was asked 2,626 times on saved parts
and runs, in its first form: 48 facts, of which 1 is doubtful, and no
conflict on a change that can be built or on our own sets. On the change
of the real project that cannot be built the arithmetic reason is found in
9 of 24 parts, where in none: as the budget of a run in 8, and as the
budget of one agent in 1. With the fact written by hand it is 9 as well.
That form is built (`checks._Screen.end_that_clashes`, `probe.parts`).

**What is not planned.** A range whose end is a setting that another rule
gives a value ("n up to `max_batch`", and a rule that `max_batch` is 60)
would need one more rule in the group. And a rule that is rejected, as the
rule about the batch is in 9 of 24 parts of the real project, stays out of
the checks.

**How it is tested.**

- Before the freeze, with no model: the ends of a range on every saved
  run. No older set has a range against a limit, so nothing should change
  there, and what changes is read.
- Before the freeze, with the model: the question on the saved parts of
  the change of the real project that cannot be built, and on the saved
  runs of the sets whose rules have numbers. Every fact it gives is read.
- Held out: `eval33/` (make_eval.py), four projects with a budget of steps
  and a cap on one tool, and six changes. Three must be found: `chain`, as
  before; `direct`, a range of calls of the capped tool that goes past the
  cap; `sum`, a range in which each count fits the budget and the two
  together do not. Three must give no conflict: `fits`, the change `sum`
  with a smaller range; `other`, a range of things that an answer lists,
  which are no steps; `setting`, one more setting, above the budget. Each
  change is run 5 times with the code before and 5 times with the frozen
  code, 120 runs each.
- The real project, which is no held-out test: its reports are made again
  from the saved parts, with the question asked on them.

**The rule, set before the build.** Step 59 stays if on `eval33/`, with
doubtful conflicts set aside:

- the planted conflicts of `direct` and `sum` are found in more runs than
  with the code before, and in at least 10 of their 40 runs;
- the changes that should give no conflict have one in at most 3 runs of 60
  more than with the code before;
- the chains are found in at most 2 runs of 20 fewer.

A step that does not meet its rule is taken out (the user, 2026-11-29).

**The result** (E43, research_log.md). The rule is met on its three points.
On `eval33/`, with doubtful conflicts set aside: the planted conflicts of
`direct` and `sum` are found in 18 and 14 of 20 runs, where in none with
the code before; no change that should give no conflict has one, in 60
runs, either time; the chains are found in 20 of 20 runs both times.
`direct` needs the search only; of the 14 of `sum`, 11 need a fact of check
9. The 8 that are missed: in 6 the first reading of the rule has no range,
in 2 the model does not call one of the two counts a part of the total.
The step adds 40 doubtful conflicts to the 120 runs, all marked: 29 set an
example against the rule for a range at its largest value, and 11 rest on
a wrong link, which check 8 doubts. A change costs 58 requests, where 46.
Step 59 stays. `eval33/` is development data now.

### Small things, and the decisions so far

Small things that are open:

- **Long documents** (E14). A spec of 100 requirements works: its read answer
  is 16,799 tokens, which the new limit of 24576 holds (about 140
  requirements; the server's window of 32,768 tokens is the real bound). Two
  things do not scale yet. A gap in the report lists every other event as
  FALSE, about 70 lines at this size. And the solver stage took 35 s per
  model instead of under 1 s; it takes about 5 s since T63. The second
  reader runs on such a spec since
  T26 (the answer limit of a translation is 1,024 tokens now, not 4,096); on
  one run it raised 9 ambiguity flags on 100 clear rules, where the main
  model alone raises 2.

Decided on 2026-11-22: **the samples stay at temperature 0.7** (T17). On
`eval8/`, 0.3 and 0.5 changed nothing for conflicts, gaps or false alarms;
two runs at 0.7 differed more in ambiguities (14 and 20 of 36) than the
temperatures did; and at 0.3 the ambiguities of "only" fell from 8 of 9 to 3.
The read step's retry temperatures (now 0 → 0.3 → 0.9) are never reached at
temperature 0: the first answer was usable for all 204 specs (T18).

Decided on 2026-11-23: **the facts vote adds missing outer parentheses**
(`>= x 0` becomes `(>= x 0)`, the most common slip, T19). On the saved runs
it recovered one planted conflict (3 runs) and lost nothing; on held-out
`eval9/` it added 17 facts, all bounds, and changed no finding (E15).

Decided on 2026-11-24: **a gap that the assumed facts rule out is marked
doubtful, and the facts prompt names the case "one of two things is always
the case"** (T20). It broke nothing: on held-out `eval10/`, 18 of 18 planted
conflicts, no other conflict at all, 18 of 18 planted gaps (E16). It also
helps little, because the model rarely votes such a fact: none of the 5
false gaps of `eval10/` was marked. The false gaps from two complementary
symbols stay, as a known limit, and are not tried again.

Decided on 2026-11-24: **the questions about pairs of outcomes stay on by
default** (step 32, 5.7). On the saved runs of `eval3/` to `eval10/` they
raise the planted conflicts found from 132 to 145 of 153, and the clean runs
with a conflict that was not planted from 3 to 13 of 144 (T22). On held-out
`eval12/`: 27 to 34 of 36, and 0 to 3 of 18 (E18). The gain is larger than the
loss, and each added conflict quotes the fact it rests on. The rule for such
decisions from now on: when the gains are larger than the losses, the new
version becomes the default, and the loss is written down as a limit.

Decided on 2026-11-26: **a conflict between a rule and a special case of it
says so** (step 43, 5.2). Z3 proves that the condition of one rule entails
the condition of the other and not the other way round; the finding gets
`special_case` and a remark in its title. It is not a doubt, and no count
changes. A rule that always applies is left out. On saved runs the remark is
on 22 of 56 conflicts that nobody planted in `real5/`, on 26 of 148 in
`real4/`, and on none of the conflicts of our own sets (T35). No new set was
written for it: it has no setting, and the runs were made before it existed.

The decisions since step 41, newest first:

Decided on 2026-12-01: **numbers that do not fit are looked for: the
search tries the ends of a range, and the model is asked whether one count
is a part of another** (step 59, 2.16). "For any n from 1 to 30, the tool
succeeds n times and the work is handed over n times" against "a run has
at most 40 steps" is no conflict by the test of 5.2, which asks whether the
rules can be obeyed where their conditions hold: with n = 5 they can. So a
group is tried again with a number of its conditions at its largest and at
its smallest value. And nothing says that calls and hand-overs are steps,
so check 9 asks, for two numbers, whether everything one counts is counted
by the other. Both were tried on saved runs first (T70). On held-out
`eval33/` the planted arithmetic conflicts are found in 32 of 40 runs,
where in none; no change that should give no conflict has one, in 60 runs;
the chains are found in 20 of 20 (E43). The rule set before the build is
met. It adds doubtful conflicts, 40 in 120 runs, all marked, and 12
requests for a change.

Decided on 2026-12-01: **two rules that clash are asked about: do they
clash as they are written?** (step 58, 2.15). The conflicts that nobody
planted come from a formula that says more than the words of its rule ("it
never succeeds for a load that is marked" written as "it never succeeds").
For a conflict of two rules that is found, the model gets the words of the
two rules and the situation, and if most answers say "apart" the conflict
is doubtful. The form was chosen on saved runs (T69): none of 362 planted
conflicts marked, 93 of 372 that nobody planted. On held-out `eval32/` the
planted conflicts are found in 57 of 60 runs with and without the mark,
and the one conflict that nobody planted is doubted (E42). One is little;
the rule is met.

Decided on 2026-11-29: **several symbol sets for a project in parts are
taken out** (step 57, 2.14). The rule set before the build was not met: on
held-out `eval31/` "most of three symbol sets" finds 12 of 16 planted
conflicts, where the first set alone finds 14 (E41). A step that fails its
rule is not kept, not as an option either (the user): its code still has
to be read and maintained. Since then the two earlier steps that had missed
their rule were counted again on saved runs (T68), and both gain with
today's code: steps 41 and 54, below.

Decided on 2026-11-29: **the search for conflicts asks two solvers that
are made once** (T63, 5.2). The solver stage is about 8 times faster. The
reports are not the same in every case: where a conflict has two
explanations Z3 names one, and which one depends on what it was asked
before. Of 8,954 saved analyses, 8,749 are the same, 191 name another
example or fact, and 14 change something that is counted.

Decided on 2026-11-29: **two rules that clash are asked about: do they
speak of the same thing?** (step 56, 2.13). In a spec about runs, "WHEN a
call of X is made THEN the agent making it is the Y agent" is written with
a symbol about "the call", and two such rules about two tools clash in
every run that has both calls. Telling the read step to name the call was
tried in two wordings and cost planted conflicts, because it then gives
the facts of an example symbols of their own (T58, T59). So the conflict is
looked at where it is found: for two rules that clash and have each a
condition of its own, the model says which thing each demand is about and
whether it is the same; if most answers say "different", the conflict is
doubtful. On held-out `eval30/` the changes that should give no conflict
have one in 0 of 24 runs, where 13, and the planted conflicts are found in
14 of 24 either way (E40).

Decided on 2026-11-29: **a rule whose translation can never be obeyed is
read again** (step 55, 2.12). Where no symbol stands for what a rule
demands, the model writes the demand as `false`, or with one symbol for two
objects, and the rule then clashes with every rule that makes its condition
true (T52). Such a rule is not rejected, because "it is never made in an
emergency run" is rightly `... => false`. It is read again with the rules
that demand nothing, and takes the new translation only if that one is
accepted and can be obeyed. Of 108 such rules of the real project 45 took
one in the trial (T56), 42 of 66 in a run from scratch (T57), and 7 of 9 on
held-out `eval29/`, where the rule set before the build is met (E39).

Decided on 2026-11-28: **checks 5 and 6 ask up to 200 questions for a
document, and check 4 stays at 40** (step 54, 2.11). With 40, one question
in three of check 6 was left out on the real project, by the place of a
rule in the document; with 200, none. For check 4 a limit of 300 was tried
there and left: 4.5 times the questions, and 5 more conflicts, 4 of them on
a change that can be built (T55). On held-out `eval29/` the higher limit of
checks 5 and 6 finds no planted conflict more and adds two that nobody
planted, so the rule set before the build is not met; it is kept at the
user's request (E38). The report says how many questions a limit left out.
Counted again on the runs made since (T68): with 200, 34 of 36 planted
conflicts on `eval29/`, where a limit of 40 finds 32. So it stays.

Decided on 2026-11-28: **an example contradicts a rule only in its own
case** (step 53, 2.10). A conflict with an example counted as it is when
the example's case makes the other rules apply. On the real project that
set an example in which a call is refused against "the call never
succeeds", in a run in which a call succeeded: the condition of a third
rule (T52). Now the example's own case must also be impossible with the
other rules obeyed. On held-out `eval28/`: changes that should give no
conflict, with one, 8 → 1 of 36 runs; planted conflicts found 21 → 20 of
24, so the rule set before the build is not met in its first half, and the
step is kept because the gains are larger (E37). The same day: leaving out
the rules whose translation can never be obeyed was tried on saved runs
and not built (T52).

Decided on 2026-11-27: **in a spec about runs the read step is told that a
situation is a run** (step 52, 2.9). Its prompt says that the symbols
describe "one snapshot of the system: what is the case or is happening",
and for a spec about runs it often described a symbol as a moment: "a call
is being made", 82 of 771 symbols in the runs of one set (T49). The later
questions are answered by the descriptions: a call that was approved
earlier "is not currently in progress". With `--whole-run` the prompt now
says that every symbol is a fact about the run as a whole. On held-out
`eval27/`: 0 of 723 symbols described as a moment, where 85 of 752; chains
of three rules found in 12 of 12 runs, where 3; nothing else changes (E36).

Decided on 2026-11-27: **the question of step 46 says which situations
count, and a yes says what makes the statement true** (step 51, 5.7). Asked
twice on the same runs, that question gave a right step 8 of 8 answers once
and 3 of 8 the second time (T47): some answers took "a situation in which
the requirement applies" for any run of a system that has the rule. The
prompt now says that the condition of the requirement is the case in the
situations that count. With that the model also says yes where the
condition alone gives the statement; such a yes is written as a fact about
the condition, without the demand, or a situation that the other rule
forbids by itself is reported as a conflict (T48). On held-out `eval26/`,
three askings with each form: planted conflicts found in 58 and in 60 of 72
askings, none on a change that should give none, and 22 against 39 of 46
steps with the same vote three times (E35).

Decided on 2026-11-27: **the question about two outcomes says what does not
count** (step 50, 5.7). In the reports of the real project 9 of 18 conflicts
rested on a wrong answer of check 4: the model said how a system works, or
took two statements about two things for statements about one (T46). The
prompt now names both as no reason. On held-out `eval25/`, the same runs
asked with both prompts: a contradiction said in other words is found in 12
of 12 runs both times, and a change that should give no conflict has one in
5 of 24 runs before and in 3 after (E34). On the real project the 9 are
gone, and the two reasons that were found stay (T47). The rule had a second
half, that nothing planted may be lost on the saved runs of earlier sets;
it is not met as written: on `eval12/` 32 of 36 are found where 33 were,
"delete" against "keep for ten years" written as a number. Kept all the
same, because the gain is larger.

Decided on 2026-11-27: **a rule that the read step returns once for each of
its events is one rule** (step 49, 5.2). A rule has one trigger. A scenario
that reacts to either of two calls came back twice, with one label and the
same words, and a run that does not keep its labels was stopped: 11 of 36
runs on `eval23/`. The copies are kept as one rule, with the trigger they
share or none; no prompt changed. On held-out `eval24/` 36 of 36 runs
finish, where 25 did; the planted conflicts are found in 23 of 24 runs,
where they were found in 14; and no change that should give no conflict
gets one (E33).

Decided on 2026-11-27: **in that question the fact is a statement to judge,
not a given** (step 48, 5.7). On the real project the question of step 46
said yes where a rule applies in several cases and the fact is about one of
them. One sentence about such rules changed nothing (step 47, T42); the
model's reasons showed that it took the fact as given and found that the
rule then applies. The prompt now says that B is not given and asks whether
B must be true. On held-out `eval23/`, the same runs asked in both forms: a
wrong conflict in 6 of 12 runs before and in none after, the chains in 9
and in 10 of 10, the examples in 3 of 3 (E32). On the real project the
question now adds 2 conflicts over four changes, where it added 7 (T44).
11 of the 36 runs of `eval23/` stopped at the read step, in both forms.

Decided on 2026-11-27: **the model is asked whether what one rule demands
makes another rule apply** (step 46, check 6 of step 6, 5.7). A
contradiction can be a chain of three rules that no pair shows: a rule
demands that an earlier call was approved, another says that this call is
never made in a kind of run, and nothing says that an approved call is a
call that was made. For a pair of rules where the second cannot apply as
well without a clash where the first applies, the model gets the words of
the first and one part of the condition of the second; more than half "yes"
is an assumed fact. The form of the question was chosen on saved runs, in
four rounds (T39): the words of the requirement and not the symbols of its
demand, a prompt of its own, and the one fact alone. On held-out `eval22/`
the chains are found in 12 of 12 runs with the check and in 2 without, the
examples that break a rule in 12 and in 0, and a change where the demand
only looks like the condition gets nothing more (E31). On the real project
the missing approval is now reported, in two runs of two (T40, T41). There
the question also takes wrong steps, 5 of 35, which our sets do not have:
6 more artefact conflicts over four changes (T41).

Decided on 2026-11-26: **the model is asked whether the conditions of two
rules that clash can both hold** (step 42, check 5 of step 6, 5.7). For two
rules that would be reported as a conflict that is not doubtful, with two
different conditions, eight answers; more than half "impossible" is an
assumed fact about the two conditions, and the conflict is doubtful, or not
found if it needed an assumed fact. The question got a prompt of its own
after the first development runs (T33). On held-out `eval19/` the clean runs
with a conflict go from 11 of 18 to 0 and the conflicts that nobody planted
from 97 to 19, with 48 of 54 planted conflicts found both ways; on held-out
`real5/` 63 to 56, with the planted ones unchanged (E28). The price: R1
against R5 of the order example is marked doubtful in 3 of 3 runs; two flags
of one command are called impossible (3 of its 10 marks on `real5/`); one
question for each pair of rules that clash.

Decided on 2026-11-26: **a rule without a symbol for what it demands is read
a second time** (step 41). The rules that are not accepted after step 3 and
have a translation that demands nothing are read again, alone, with the
symbols so far and one more paragraph in the read prompt; they are
translated again with the symbols this adds. A rule takes its new
translation only if it is accepted now, and an added symbol stays only if
such a translation uses it (`formalize._read_again`, 5.1). The rule set
before the test was not met: on held-out `real4/` 16% and 14% of the rules
are of no use against 17% and 16%, which two runs differ by, and 22 of 26
planted conflicts are found against 24 (E27). It stays by the rule for such
cases: within a run it gains 2 to 3 points there and 5 to 17 on the longer
documents of T31, no loss could be traced to it (the two conflicts were lost
to rules it did not touch), and it costs 5 requests in 116. Written down as
limits: the gain is shown on development data only, its symbols are about
one rule, and a rule with no usable translation at all is not read again.
Since step 55 a rule whose chosen translation can never be obeyed is read
again in the same way (2.12). Counted again (T68): on the real project one
rule in ten has a translation that demands nothing, 236 of 2,384, and the
second read gives 202 of them one that is accepted.

Decided on 2026-11-26: **the translations of a rule vote when they differ
only in the symbols they use** (step 40). On real specs the read step lists a
general and a specific symbol for one outcome, the eight translations pick
different ones, and the rule was ambiguous or rejected. Step 3 now accepts
such a rule with the strongest translation that more than half of the usable
ones entail (`formalize._vote`, 5.1). Two translations with the same symbols
and two meanings are never voted on: that is two readings of the words. No
prompt changes. On held-out `real3/`, run twice each way, the rules of no use
to the checks are 28% and 36%, against 54% and 62%; on held-out `eval18/` the
planted conflicts (18 of 18), gaps (18 of 18) and ambiguities (11 of 36) are
found as often either way (E26). The price: a voted rule can say less than
its words, a split that the vote settles is no longer asked about (5 of the
36 planted rules of `eval18/` were voted on, 1 was still reported), and the
real specs get more conflicts between a rule and its special case.

Decided on 2026-11-25: **a symbol list with a name that is not a word is
repaired, not refused** (step 39). The read step keeps the spelling of what
the document gives in quotes, and our code ended the run after three such
lists: 24 of 179 runs on specs written like real ones. Now a name or a value
that is not a word is made one, a value that is another name gets the name
of its symbol in front, and an enum with one value becomes a yes/no symbol
(`formalize._usable`). No prompt changes, and none of the 3,897 saved symbol
lists does. On held-out `eval17/` 48 of 48 runs finish, 7 of 48 before, with
22 of 24 planted conflicts and 10 of 12 planted gaps found (E25).

Decided on 2026-11-25: **a rule whose chosen translation demands nothing is
rejected; reading a long document in pieces is taken out again** (step 38).
On real specs the read step lists no symbol for many outcomes, and the
translation then says `... => true`; eight such answers agree, and the rule
was accepted (45 of 366 rules in E23). Step 3 now rejects it, marks it
`empty`, and the report lists it as not checked. Reading a document of more
than 2,500 characters in pieces, each with the symbols so far, was built
with it and tested on held-out `eval16/` and on a second real batch (E24).
It gave the real rules their symbols. But the rule set before the test asked
for no more runs that stop, and more did (3 of 16 against 1 and 2, 8 of 48
against 6), because every piece is one more read answer that can have an
unusable symbol list. The gain in usable rules (44% of no use against 57%
and 47%) is no larger than the difference between two runs of the old
design, and our own long documents got conflicts that nobody planted (T28).
The code is in commit bcc1ff5.

Decided on 2026-11-25: **the read step of `--incremental` is told to read a
new rule by its own words** (step 35). On `eval14/` that way had lost a
conflict because the read step, shown the saved symbols, tied a rule about a
state to a saved event: as its trigger, and in the description of its new
symbol. Three sentences in the prompt addition `READ_MORE` forbid both. On the
development sets the conflicts found went from 50 to 54 of 54 and from 35 to
36 of 36 (T25). On held-out `eval15/` the rule set before the test was met:
72 of 72 against 71 with the old sentence, the same gaps, nothing about clean
changes (E21). So they stay. They did not remove the cause, which is written
down as a limit (research.md 4.5). The same day **the wording prompt got a
paragraph for a finding that depends on a reading**: in 5 of 5 reports the
text is now about the gap or the conflict, names the other reading in one
sentence, and does not ask "Which did you mean?" (E21).

Decided on 2026-11-24: **checking a change on a saved model of the specs is
an option, `--incremental`; the full run stays the default** (step 34, 5.10).
The rule was set before the test: the new way becomes the default only if it
finds as much. On held-out `eval14/` it found 50 of the 54 planted conflicts
against 54, and the same 36 of 36 gaps, for 9 requests to the LLM for a change
against 68 (E20). It is the cheaper way, not the better one.

Decided on 2026-11-24: **what a change removes stays in the merged document,
apart** (step 33, 5.10). The removed scenarios are formalized with the rest
and taken out before the checks; for each, Z3 is asked whether its own
situation is still covered. On held-out `eval13/` the gap of a removed
requirement was reported as the change's in 18 of 18 runs, and the conflict
that the specs had before in 0 of 108 (E19). Nothing was lost on `eval11/`
(T23). Inside a rewritten requirement, a scenario with the same words now
counts as existing.

Decided on 2026-11-24: **an OpenSpec change is checked by merging it into the
specs and running the pipeline as it is** (5.10). The prompts did not change:
the scenario labels that our code writes into the merged document came back
as rule ids in 159 of 159 runs (T21, E17). Kept simple on purpose, at the
time: every scenario of a modified requirement counted as changed, nothing
was cached, and a gap opened by a removed requirement was not attributed to
the change. Steps 33 and 34, above, changed all three.

Time ("then", "after", "until") is not planned. The model is one snapshot,
or with `--whole-run` one run, with no order inside it.

---

## 3. Terms

Every term used later is defined here.

| Term | Meaning |
|---|---|
| **requirement**, **rule** | One statement of what the system shall do, and when. It has an id such as `R2`. The code says "rule". |
| **symbol** | A named variable for one observable fact, e.g. `inventory_available`. Its sort is Bool, Int, Real or Enum. |
| **situation** | One value for every symbol: a snapshot of the system, or with `--whole-run` a whole run (5.2). There is no order in time inside it. |
| **formula** | A logical expression over symbols, written in SMT-LIB: `(and order_submitted (not inventory_available))`. |
| **antecedent**, **consequent** | The two halves of a rule in logic: *when* it applies, and *what* must hold then. The rule means `antecedent => consequent`. |
| **translation** | One LLM answer that turns one rule into an antecedent and a consequent. |
| **sample** | One of N independent LLM answers to the same question. N is 8 by default. |
| **solver** | Z3. Given formulas, it answers "satisfiable" (and gives a situation) or "unsatisfiable" (no such situation exists). |
| **witness** | A concrete situation shown to the user as evidence. Stored as `when`, e.g. `{"order_submitted": true}`. |
| **assumed fact** | A statement that is true because of what the words mean: "access cannot be both granted and denied". The LLM proposes it; the spec does not state it. So it is an *assumption*: it may add a finding or make one doubtful, and it never removes one that the rules alone give. |
| **link** | An assumed fact of one kind: what one requirement demands, said with the outcomes of the other requirements ("removing the record means it is not retained"). |
| **formal model** | One `formal.json`: the symbols, the assumed facts and the rules in logic. |
| **symbol set** | The symbols of one formal model. The same document can be formalized several times, each time with its own symbol set. |
| **question** | Something small that the LLM is asked 8 times in step 6: what ONE requirement says about a concrete situation chosen by Z3, or whether two statements, or the words of two requirements, go together; or how two numbers are related. There are nine checks of this kind (5.7). |
| **second reader** | Optional: a second local model, of another family, that translates every rule again; where its reading differs from the translation, the rule is reported as ambiguous (step 7, 5.8). |
| **event** | A yes/no symbol for something that happens at one moment (a request, a click, an arrival). The read step marks each symbol as an event or not. |
| **trigger** | The event a rule reacts to, named by the read step: "WHEN a visitor signs up ..." reacts to `visitor_signed_up`. A rule that reacts to a state ("WHILE ...") has none, and neither has a rule that reacts to either of two events. |
| **doubtful** | A mark on a proven conflict or gap that is likely an artefact of the model (5.2, 5.4). Doubtful findings are reported, marked, never removed. |
| **finding** | One thing reported to the author. There are four types: |

| Finding type | It says | Who decides |
|---|---|---|
| **conflict** | some requirements cannot all be obeyed in a situation | the solver |
| **gap** | in a situation, no requirement applies | the solver |
| **ambiguity** | one requirement has two readings | LLM samples (and, optionally, a second model's), compared by the solver; or the LLM's answers to questions |
| **scenario** | a behaviour the requirements allow, or a situation they rule out, that the author may not have intended | the solver proves it; an LLM judge decides whether it is worth showing |

---

## 4. The pipeline

```
 requirements document      any format: Kiro EARS, OpenSpec, plain text
        │
        ▼
┌───────────────── formalize.py ─────────────────────────┐
│ 1 read     LLM x1          → rules, triggers, symbols  │──► llm.py ──► model server
│ 2 sample   LLM xN per rule → antecedent / consequent   │
│ 3 cluster  group the N samples by meaning              │──► logic.py (Z3)
│            (Z3: does any situation tell two apart?)    │
│            → accepted / ambiguous / rejected           │
│ 4 facts    LLM xN          → domain facts              │
│            keep the facts most of the N answers imply  │
│            (Z3: does an answer imply the fact?)        │
│ 5 links    LLM xN per rule with a private outcome      │
│            → that rule in the other rules' terms       │
│ 6 probe    nine simple questions, LLM x8 each          │──► probe.py
│            1 do the words decide between two readings? │
│            2 do the words demand what a link says?     │
│            3 does a requirement agree with the facts   │
│              that make it impossible to obey?          │
│            4 can two outcomes both be the case?        │
│            5 can two conditions both hold?             │
│            6 does what one rule demands make another   │
│              rule apply?                               │
│            7 do two rules that clash speak of the same │
│              thing? (only in a spec about runs)        │
│            8 do they clash as they are written?        │
│            9 is one count a part of another? (asked    │
│              before 4 to 8)                            │
│ 7 second   optional: a second model xN per rule        │──► second model server
│            Z3: same meaning as the translation?        │
└───────────────┬────────────────────────────────────────┘
                ▼
          formal.json        the ONLY input of the checks; readable, editable
                │            (with --symbol-sets K: K of them, one per symbol set)
                ▼
┌───────────────── checks.py (Z3 only, no LLM) ──────────┐
│ ambiguity : samples split, step 6 answers say the      │──► logic.py (Z3)
│             words do not decide, or the second model   │
│             reads it otherwise (settled)               │
│ conflict  : force 1, 2 or 3 rules to apply,            │
│             smallest clashing set; a group whose rules │
│             can be obeyed is tried again with a number │
│             of its conditions at each end of its range │
│             run 1: rules alone        (proven)         │
│             run 2: + assumed facts    (adds only)      │
│             marked doubtful, five reasons: two events  │
│             at once; the facts rule the situation out; │
│             it says more than an example; and by the   │
│             answers of step 6: two different things,   │
│             or no clash in the rules as written        │
│ gap       : for each event, a situation where no rule  │
│             applies; then one with no event            │
│ scenario  : behaviours the rules allow or rule out     │
│ readings  : each ambiguous rule once more, with its    │
│             other reading: which findings change?      │
│ combine   : K formal models → "found with k of K"      │
└───────────────┬────────────────────────────────────────┘
                ▼
          findings           rule ids + a witness situation
                │
                ▼
┌───────────────── explain.py ───────────────────────────┐
│ explain  LLM x1 per defect → explanation, A) and B)    │──► llm.py
│ judge    LLM x1 per scenario → keep the surprising     │
│ render   → findings.json, report.md                    │
└────────────────────────────────────────────────────────┘
```

The code, in the order to read it:

| File | Lines | Job | Uses |
|---|---|---|---|
| `speccheck/llm.py` | 80 | One function: prompt + JSON schema in, N parsed answers out | the model server |
| `speccheck/logic.py` | 260 | Symbols to Z3 variables; parses formulas; asks the solver, including the test "do these two rules mean the same?" | Z3 |
| `speccheck/formalize.py` | 1,180 | Stage 1: text to `formal.json` (steps 1 to 5, then 6 and 7); `formalize_sets` for K symbol sets; with `base`, adds new rules to a formal model that exists | `llm`, `logic`, `probe` |
| `speccheck/probe.py` | 1,600 | Stage 1, step 6: nine checks by simple questions, three about one requirement, five about two (their outcomes, their conditions, whether what one demands makes the other apply, and for two that clash: whether they speak of the same thing, and whether they clash as they are written) and one about two numbers (is one count a part of the other) | `llm`, `logic`, `checks` |
| `speccheck/checks.py` | 1,080 | Stage 2: `formal.json` to findings; which findings depend on a reading; scenarios; `combine` for K formal models | `logic` |
| `speccheck/explain.py` | 450 | Stage 3: findings to plain words; the scenario judge; builds `report.md` | `llm` |
| `speccheck/cli.py` | 370 | Runs the three stages, writes the files; with `--change`, on the specs of an OpenSpec project with a change applied | all |
| `speccheck/change.py` | 600 | For `--change`: applies an OpenSpec change to the specs that exist, labels the scenarios, and says which findings involve the change (5.10) | `logic` |

About half of each file is comments, docstrings and prompts.

Around the package:

| File | Job |
|---|---|
| `tests/` | 158 tests of everything that needs no LLM |
| `experiments/make_eval.py` | writes the evaluation sets `eval` to `eval33`, `size`, `size2` and `mixed` into `experiments/sets/` (clean specs and planted defects) |
| `experiments/results/` | every experiment: the raw data (`.json`) and its tables (`.md`) |
| `experiments/evaluate.py` | runs the pipeline on a set of specs and scores it against the planted defects; adds the second reader to saved runs; re-scores saved runs without a GPU |
| `experiments/slurm/serve.sbatch`, `experiments/slurm/serve_second.sbatch` | start the main model and the second model on the cluster (section 8) |
| `experiments/stability.py` | the earlier experiments E1 to E3: the same spec many times under several settings |
| `experiments/fact_threshold.py` | redoes the vote on facts with other thresholds, on saved runs |
| `speccheck/refine.py` | optional LLM review of the text, off by default (section 9) |

**Who decides what**
- the LLM: translates, proposes facts and links (stage 1); words the result,
  scores how surprising a scenario is (stage 3)
- Z3 alone: every conflict, gap and scenario (stage 2)
- the LLM again, for a conflict of two rules that Z3 found: whether the
  two speak of the same thing, and whether they clash as they are written
  (step 6, checks 7 and 8). Its answer can only mark the conflict as
  doubtful
- so a finding is a proof *about `formal.json`*. Whether `formal.json` says
  what the author meant: the ambiguity check, the support counts and the
  listed assumptions help to judge

---

## 5. How each decision is made

Each rule *i* is `A_i => C_i` (antecedent, consequent).

### 5.1 Is a requirement ambiguous? (`formalize.py`, steps 2 and 3)

- the rule is translated N times
- two translations *a* and *b* mean the same when no situation is allowed by
  one and forbidden by the other:

```
(A_a => C_a)  differs from  (A_b => C_b)      unsatisfiable?
```

- our code puts the N translations in groups: each one joins the first group
  whose first member Z3 proves it means the same as, or starts a new group
- the spread of the groups (entropy) decides the status. With 8 samples:

| Split | Status | Effect |
|---|---|---|
| 8, or 7/1 | accepted | the largest group is used |
| 6/2, 5/3 | ambiguous | used; the second group is the other reading, and the question of 5.7 decides |
| 4/2/2 and wider | rejected | left out of the checks; must be rewritten |

- a split is first tried as a vote (step 40), when it is about symbols and
  not about the words:

```
condition    no two translations that use the same symbols are in different groups
vote         for each group g:  votes(g) = the translations t with   t and (not g)   unsatisfiable
chosen       the group with votes(g) > N_usable / 2 that entails most of the other such groups
effect       the rule is accepted with it, and carries "voted": "7/8"
```

  With no such group, or when the condition fails ("= 5" against ">= 5"),
  the table above decides
- a rule that is still not accepted, and of which a translation demands
  nothing, lacks a symbol and is read again (step 41):

```
which rules   status != accepted, and some translation whose "then" part is always true
second read   the read step, shown the symbols so far and only these rules:
              "something that each of them demands has no symbol in the list"
again         8 new translations of each with the longer list, judged as above
taken         a new translation only if it is accepted; an added symbol only if such a translation uses it
```

- this finds where the model is unsure
- a split is not final: the question of 5.7 decides between the two groups
  (a split can be noise). Only a split no question could be built for is
  reported as it is (`found_by: samples`)
- it finds nothing where all 8 samples agree on one reading of ambiguous
  words. That is what the other two ways are for: the questions (5.7) and the
  second reader (5.8)

### 5.2 Do requirements conflict? (`checks.py`)

- "can all rules hold together?" is useless: every implication holds when
  nothing applies
- so the check forces rules to apply. For every single rule, every pair and
  every triple of rules `G`:

```
1. A_G                  satisfiable?    the situation can happen
2. A_G and all rules    unsatisfiable?  nothing the system does would obey them all
```

- when both hold, Z3 names the rules it needed for the contradiction (the
  "unsat core", shrunk until no rule can be dropped), and a situation of
  step 1 is the witness
- not a conflict: one rule alone forbids the situation (forcing "account
  locked" for an administrator, against "never lock administrators")
- asked quickly: a document of 39 rules has 9,900 groups of up to three,
  and nearly all have no conflict. Two solvers that are made once, one with
  the facts and one with the facts and all rules, answer for a group
  whether it can have a conflict and whether one rule alone forbids its
  situation (`checks._Screen`). Only a group that passes is explained
  (research_log.md T63)
- a condition can leave a number open: "for any n from 1 to 30". With
  n = 5 the rules of a group may be obeyed and with n = 30 not, so question
  2 above says "satisfiable" and nothing is found. Such a group is tried
  twice more (step 59, `checks._Screen.end_that_clashes`):

```
for each whole number s in the conditions of G:
    largest      the largest value of s with A_G and the facts      (none: not tried on this side)
    3. A_G and s = largest and all rules      unsatisfiable?        a conflict in the situation "s = largest"
    the same with the smallest value
```

- the finding then has `at_end: {symbol, value, end}`, its witness has the
  number at that value, and the *Proven* line says that the conditions
  leave the number open and which value this is
- only the two ends are tried: limits and sums grow with the number, so a
  clash is at an end if it is anywhere. A number with no end on a side is
  not tried there. Not followed: an end that is a setting which another
  rule gives a value ("n up to `max_batch`", and a rule that `max_batch`
  is 60), and a range that the translation left out of the condition
- the questions are asked in the Z3 context of the quick test, not in the
  one in which a conflict is explained (T63, T70)
- a conflict can then be there with both readings of an ambiguous rule
  ("the third report": exactly 3, or 3 or more), and no longer "depends on
  the reading": 6 of 10,067 saved models (T70)
- dropped: a conflict that contains a smaller reported conflict
- not tried together: rules that share no symbol, directly or through other
  rules and the facts. They cannot contradict each other, so forcing them to
  apply together could only find again what each shows alone. In a document
  about one subject this changes nothing; in a document made of unrelated
  parts it saves most of the work (research.md 3.11)

**Doubtful**: five marks. A marked conflict stays in the report. The first
three are worked out by Z3 and are described here. The other two are the
model's answer to a question about the two rules of a conflict (5.7): they
speak of two different things (`different_things`, check 7, only in a spec
about runs), or they do not clash as they are written (`apart_in_words`,
check 8).

- **Two events at the same moment**
  - one snapshot lets any events coincide: "a visitor signs up" and "a
    subscriber changes the address", with "send no email" against "send a
    confirmation email"
  - requirements are written for one event at a time, so a conflict between
    rules that react to two different events is marked
  - the read step names, for each rule, the event it reacts to (its *trigger*):
    ```
    N1  "WHEN a visitor signs up ..."                 trigger: visitor_signed_up
    N5  "WHEN a subscriber changes the address ..."   trigger: address_changed
    conflict {N1, N5}: two different triggers  → doubtful
    ```
  - the trigger counts even when the translation leaves the event out: "the
    doors fail to close for the third time" is often translated as the count
    alone, `(= door_close_failures 3)`, which looks like a state (E9)
  - a rule that reacts to a state ("WHILE ...") has no trigger
  - a rule that reacts to either of two events ("WHEN a call of
    `order_lenses` or `order_frame` is made THEN ...") comes back from the
    read step once for each event, with one label and the same words. Our
    code keeps the copies as one rule (`formalize._once`). Its trigger is
    the one they share, or none (step 49, T45). So a conflict between such
    a rule and a rule about another event is not marked; its condition
    names both events, which is what the gap search and step 6 look at
  - formal models made before triggers were named: the events in the
    antecedents are used instead
- **A situation the facts call impossible**
  - "at least 24 hours" and "less than 24 hours" as two yes/no symbols: both
    can be true for the solver
  - an assumed fact (5.3) says they exclude each other
- **A situation that says more than an example does** (step 44,
  `--examples PATTERN`, when a change is checked)
  - the spec of an agent system also holds scenarios that describe one
    concrete case, not a rule for all cases:
    ```
    "WHEN dana asks to return parcel k7 AND k7 was delivered THEN `book_return` is called once ..."
    "WHEN the same request runs while k7 is still in the warehouse THEN `book_return` is never called ..."
    "WHEN the same request runs and the customer cancels the return THEN `book_return` is called once ..."
    ```
  - read as rules, the second and the third clash where a parcel is in the
    warehouse and the customer cancels. Neither example says that: each is
    about its own case
  - a scenario is an example when the pattern is found in its text, which is
    its name and the lines below it (`change.merge`); its rule then has
    `example: true` (`change.with_examples`)
  - for each example *e* among the rules of a conflict, Z3 is asked whether
    the case of *e* is the whole situation (`checks._mark_examples`):
    ```
    the case of e                 A_e and C_e and the assumed facts      satisfiable
    it makes the others apply     for every other rule r of the conflict:
                                  A_e and C_e and the facts and (not A_r)   unsatisfiable
    it cannot be with them obeyed A_e and C_e and the facts and every
                                  other rule (A_r => C_r)                   unsatisfiable
    ```
  - the third line is step 53. An example in which a call is refused makes
    "WHEN any call is made THEN it never succeeds for an item on hold"
    apply, and can be obeyed with it; a conflict between the two in a run
    in which a call succeeded needs the condition of a third rule
  - if that fails for one of its examples, the conflict is marked
    (`beyond_example`, with those examples): "doubtful: the situation says
    more than the example does". In step 44 one example that passed was
    enough; since step 45 every one must
  - so an example and a variant of it ("WHEN the same request runs while the
    book is reserved ...") are two cases: the variant makes the first one
    apply, but the first does not say what the variant adds
  - it stays a plain conflict when the example itself makes the other rules
    apply ("WHEN dana sends an express request THEN `ship_parcel` succeeds
    three times", against a rule about every successful `ship_parcel`), and
    for two examples with the same condition

**A situation can be a whole run** (step 44, `--whole-run`)
- the rules of an agent system are about a whole run, in which several
  things happen one after the other:
  ```
  R2  "WHEN a call of `ship_parcel` succeeds in a run with a plan
       THEN an earlier call of `request_signoff` in the run was approved"
  R6  "WHEN an express request is handled in a run THEN `request_signoff` is not called in the run"
  ```
- the two react to two different happenings, and both can be in one run. Read
  as moments, their conflict would be marked for two events at once
- with the option the formal model says `situation: run`: that mark is not
  given, and checks 4 and 5 of step 6 ask about such pairs as about any
  other, with "run" in place of "snapshot" in their prompts (5.7)

Result on the held-out `eval3/`: every marked conflict was a false alarm;
setting them aside cut false alarms on clean runs from 9 to 1 of 18 (E8).

- a conflict between two rules *a* and *b* gets a remark when one is a
  special case of the other (step 43):

```
A_b entails A_a     A_b and (not A_a)    unsatisfiable
not the other way   A_a and (not A_b)    satisfiable
A_a is a condition  (not A_a)            satisfiable        (a rule that always applies is left out)
remark              "b is a special case of a"; the finding has special_case: {general: a, special: b}
```

  It is not a doubt: the conflict is reported and counted as before

### 5.3 Which facts are assumed, and how are they used?

- two requirements can demand opposite things in different words: with "grant
  access" and "deny access" as two symbols, the solver sees no clash
- an assumed fact connects them:

```
R1:  password_correct => access_granted   ─┐
R4:  account_locked   => access_denied    ─┼─► unsatisfiable when both apply
F2:  not (access_granted and              ─┘   → conflict {R1, R4}, depends on F2
          access_denied)
```

**Choosing the facts** (`formalize.py`, step 4)
- the LLM is asked N times for facts that hold "purely because of what the
  symbols mean"
- it sees the symbols only, not the requirements
- every fact in every answer is a candidate, and the N answers vote on it:
  answer k votes for a candidate when the candidate follows from answer k's
  own facts
- a formula that does not parse is dropped, except that missing outer
  parentheses are added back (`>= x 0`, 3.4% of all facts, T19, E15)

```
facts of answer k  and  not candidate      unsatisfiable?     answer k votes for it
```

- a candidate with the votes of more than half of the N answers is kept

- so "a and b exclude each other" and "a implies not b" count as the same vote

**Using the facts** (`checks.py`): facts are guesses, so they may only add:

```
run 1   conflict search with the rules alone   → proven findings
run 2   the same search with the facts added   → keep only conflicts that need a
                                                 fact and are not explained by run 1
```

- a fact never removes or changes a finding of run 1
- a conflict of run 2 names the facts it needed
- one rule against the facts is not reported, only two or more rules (with
  one snapshot, "WHEN the door is open, close it" contradicts "a closed door
  is not open" by design)
- a fact never removes a gap either; it can only mark one as doubtful (5.4)

**Links: a second source of facts** (`formalize.py`, step 5)
- a symbol that only one rule uses hides meaning: "the record is removed", as
  a symbol of its own, cannot clash with "the record is retained"
- such a rule is translated N more times, and this time the model may use only
  the rule's own condition and the *outcomes of the other rules*:

```
rule D2          confirmed => record_removed             (record_removed is private)
asked again      "remove the Property record", with the other rules' outcomes
8 of 8 answers   confirmed => (not record_retained)         (experiments/examples/delete_property_links)
link (a fact)    (confirmed and record_removed) => (not record_retained)
```

- when more than half of the answers agree on one meaning, it becomes an
  assumed fact with its support, used like the others: add-only, and named by
  every conflict that needs it
- "cannot be expressed" is a valid answer, and counts against a link
- why this works where the read step does not: choosing symbols, the model
  describes "removed" so that it fits the soft-deletion rule; asked to say D2
  with the other rules' outcomes, it takes the words literally
- a link can still be wrong ("a confirmation message" taken for "a
  confirmation prompt"), so each link is checked by a question (5.7) before it
  is used
- a link is kept even when the voted facts already imply it: a fact may be
  rejected later (check 3)

**Questions about pairs of outcomes: a third source of facts** (`probe.py`,
step 6, check 4)
- for two rules that can apply together and demand things with no symbol in
  common, the model is asked whether both outcomes can hold; "impossible"
  from more than half of the answers is an assumed fact (5.7)
- checks 5 and 6 add facts in the same way, about two conditions and about
  what makes a rule apply (`about: conditions`, `about: applies`; 5.7)
- check 9 adds facts about numbers: a total is at least the sum of its
  parts (`about: parts`; 5.7)

**Facts that contradict a requirement** (check 3, 5.7)
- voted facts can be wrong in a way that hides conflicts: with "a deleted
  property has its record removed" and "a removed record is not retained", D4
  (soft deletion: retain the records) is impossible to obey wherever it applies
- a conflict needs two rules that clash, not one rule against the facts, so
  every conflict of D4 disappears
- so such facts are put to the LLM with the requirement's words

### 5.4 Is a situation uncovered? (`checks.py`)

```
not A_1 and ... and not A_n      satisfiable?
```

Nearly every spec has a gap in which nothing happens at all. No rule applies
there because nothing happened, and a system normally just waits, so this gap
is rarely something to fix. The gaps worth reading are those in which
something happens. So when the rules
react to events, the question is asked once for each event, with no other
event at the same moment (requirements are written for one event at a time):

```
rules    "WHEN a courier scans a parcel AND a compartment is free THEN ..."
         (the rule for "no compartment is free" is missing)
event    parcel_scanned
ask      parcel_scanned and no other event, and no rule applies:   satisfiable?
gap      parcel_scanned TRUE, compartment_free FALSE
```

- at most one gap for each event some rule reacts to: the event named as a
  rule's trigger, or used in a rule's condition
- then one gap in which no event happens, marked "no event happens". For the
  order spec this is the gap of the Kiro blog: "no order submitted, none
  canceled"
- the situation found is trimmed to the symbols that matter; the event stays
- rules that always apply, like "SHALL NOT backorder", do not count as coverage
- without events to go by (a formal model made before they were marked, or
  rules that react to states only), the search is as it was: over all
  situations, with the gap found excluded and the question asked again, at
  most 3 gaps
- the assumed facts only mark a gap: when they rule out every uncovered
  situation for an event, the gap is still reported, marked doubtful, with
  the facts that rule it out (`doubted_by`). In the laundry spec,
  `slot_is_free` and `slot_is_taken` are two symbols, so "books a slot"
  with neither is uncovered; the fact `(or slot_is_free slot_is_taken)`
  rules that out. The model rarely votes such a fact (T20, E16)

### 5.5 What do the requirements allow or rule out? (`checks.py`, `explain.py`)

- a scenario is not a defect: it is a consequence of the rules that the
  author may not have intended
- gap or scenario? A gap is a situation no rule speaks about. A scenario is
  something the rules do decide (allowed, or impossible), maybe not as meant:
  in the order spec, "an order fulfilled that was never submitted" is allowed
- the solver proves two kinds:

```
allowed     all rules  and  not A_i  and  C_i            satisfiable?
            what rule i demands may also happen when rule i does not apply
            ("the order is fulfilled although it was never submitted")

ruled out   A_q and A_r  satisfiable,  but  A_q and A_r and C_r  unsatisfiable
            rule q would apply in a situation that rule r alone makes impossible
            ("a locked administrator account")
```

- one candidate per rule or pair; most are unremarkable
- an LLM judge reads each one next to the document's goal and keeps the
  surprising ones
- the scenario itself is proven; the judge only decides whether to show it

### 5.6 Does a finding depend on the choice of symbols? (`formalize.py`, `checks.py`)

- the read step chooses the symbols, and everything follows from that choice
- `--symbol-sets K`: the document is formalized K times, once as usual and
  K-1 times with the read step at a higher temperature, so that it picks
  other symbols
- all K formal models must list the same rules
- the count is not a filter: on `eval31/` a quarter of the planted
  conflicts had one symbol set of three, and "found with most" lost them
  (E41). Several symbol sets for a project in parts were tried there and
  taken out (2.14)

```
formal model 1 ─► findings ─┐
formal model 2 ─► findings ─┼─► combine ─► each finding with "found with k of K"
formal model K ─► findings ─┘
```

- findings are matched by what they are about: a conflict by its set of
  rules, an ambiguity by its rule, a scenario by its kind and rules
- gaps cannot be matched (a gap is a situation over one model's own symbols):
  the gaps of the first model are kept

### 5.7 Nine checks by questions (`probe.py`, step 6)

- all 8 samples can agree and still be wrong: one model tends to make the same
  choice every time
- so step 6 does not ask for more translations. The LLM gets something
  small: ONE requirement on its own, with ONE concrete situation that Z3
  picks or one statement (checks 1 to 3), or two statements, or the words
  of two requirements (checks 4 to 8), or the descriptions of two numbers
  (check 9). It says what the words decide
- each question is asked 8 times; the answers are counted

**Check 1: is the translation the only reading of the words?**

```
rule           "WHEN the number of failed attempts reaches 5 THEN lock the account"
translation    (= failed_attempts 5) => account_locked     step 3: 8 of 8 samples
other reading  (>= failed_attempts 5) => account_locked    proposed by the LLM
situation      failed_attempts = 6, account_locked FALSE   picked by Z3
               translation says: obeyed     other reading says: broken
question       Do the words decide which reading is meant?  A / B / either
```

- 8 answers, half of them with the two readings swapped
- the translation stands when it gets more than half of them; otherwise the
  rule is reported as ambiguous
- when the samples of step 3 split, their second group is the other reading
- the experiments also score the stricter "7 of 8" (research.md 4.1)

**Check 2: does the rule demand what its link says?**

```
link of D2     (confirmed and record_removed) => (not record_retained)      (5.3)
situation      confirmed TRUE, record_retained TRUE
               picked by Z3: D2 applies, and the link's claim is false
question       D2, fully obeyed: could this situation still be true?
               possible / impossible / unclear
verdict        more than half say "impossible" → the link is used; otherwise not
```

- the question does not show the symbol with which the rule itself says its
  demand. A link that only moves the demand to another symbol passes it: the
  model takes the symbol it sees for the one in the requirement
- so such a link gets a second question, with both symbols in view (step 44,
  `probe._renamed`):

```
rule           "... `shipping.max_parcels` is the integer 20"     (= shipping_max_parcels 20)
its link       the same demand on another symbol                (= shipping_max_batch_parcels 20)
question       Statement A: shipping_max_parcels = 20 (with its description)
               Statement B: shipping_max_batch_parcels = 21 (with its description)
               Can A and B both hold?  possible / impossible / unclear       (the prompt of check 4)
verdict        the link is used only if more than half say "impossible" here too:
               then the two symbols stand for one thing
```

- asked only when the link's demand is the rule's own demand with one symbol
  swapped for another of the same kind; a link that says the demand in other
  terms ("removed" as "not retained") has the first question alone

**Check 3: does a requirement agree with the facts that contradict it?**

```
requirement    D4 "retain Property records in the database for audit purposes"
voted facts    "a deleted property has its record removed"
               "a removed record is not retained"
               proven by Z3: together they make D4 impossible to obey
question       for each of these facts: does D4 agree with it?
               agrees / contradicts / unclear
verdict        more than half say "contradicts" → the fact is left out
```

- for each requirement, Z3 is asked whether the voted facts make it impossible
  to obey; if so, our code cuts the facts down to the smallest set that still
  does it
- "more than half" against a voted fact: it already has a majority behind it

**Check 4: can what two requirements demand both be the case?**

The first three checks are about one requirement. This one is about two, and
it adds assumed facts. From `experiments/sets/eval7/canteen_overlap`:

```
C1   "WHEN a student taps the card at the till AND the card balance covers the meal,
      THE Canteen System SHALL take the price from the balance."
     (and card_tapped (>= card_balance meal_price)) => payment_taken
C6   "WHILE the canteen is closed for holidays, THE Canteen System SHALL refuse all payments."
     canteen_closed_for_holidays => payment_refused

pair        C1 and C6 can apply together; payment_taken and payment_refused
            are two symbols, so to Z3 both can be true: no conflict
question    Statement A: TRUE: payment_taken (The system has deducted the meal price ...)
            Statement B: TRUE: payment_refused (The system has declined the payment request)
            Can A and B both hold in the same snapshot?  possible / impossible / unclear
answers     8 of 8 "impossible"
fact        (not (and payment_taken payment_refused))
            "A payment cannot be successfully taken and refused at the same time."
conflict    C1 and C6, "if the assumed facts hold"                    (5.3, run 2)
```

- our code and Z3 pick the pairs. A pair is asked about when both rules can
  apply in one situation that the facts allow; they do not react to two
  different events (that conflict would be doubtful anyway; in a spec about
  whole runs, 5.2, such pairs are asked about); what they demand
  shares no symbol, and no fact already excludes the two; and what each
  demands is one definite state of its symbols (not "x or y")
- the model sees the two outcomes only, as facts with their descriptions. It
  does not see the requirements: as in step 4, it is asked what the symbols
  mean, not what the system should do
- more than half of the 8 answers "impossible" → an assumed fact, used like
  the others: add-only, and quoted by every conflict that needs it
- in this spec 4 pairs were asked about. "Refuse all payments" was also
  called impossible together with "add the top-up to the balance" (C3), a
  conflict nobody planted, and possible together with the other two
- at most 40 pairs are asked about, the first ones in the document
  (`MAX_PAIRS`). A spec of six rules has 2 to 5; one of 100 requirements has
  several hundred. When a change is checked, the pairs with one of its rules
  come first (step 44): its rules are the last in the document. A limit of
  300 was tried on a real project and left (T55); the report says how many
  pairs the limit left out
- what it finds and what it costs: research.md 3.13 and 4.6

**Check 5: can the conditions of two rules that clash both hold?** (step 42)

- asked after check 4, for every pair of rules *a*, *b* that would be
  reported as a conflict that is not doubtful, and whose conditions differ:

```
they can apply together   A_a and A_b and the facts           satisfiable
they clash there          A_a and A_b and C_a and C_b and the facts   unsatisfiable
not two different events  (as in 5.2; not asked of a spec about whole runs)
two definite states       A_a and A_b each fix one value for each of their symbols,
                          and each says something that the other does not
```

- the model sees what only A_a says and what only A_b says, as facts with
  their descriptions, and no requirement; 8 answers: possible, impossible or
  unclear (`CONDITIONS_SYSTEM`)
- more than half "impossible" → an assumed fact, `(not (and A_a A_b))`, with
  `between` and `about: conditions`
- effect, by the two searches of 5.3: a conflict of the rules alone gets the
  fact in `doubted_by` and is doubtful; a conflict that needs an assumed
  fact is not found in a situation that the facts rule out
- the same condition, or a rule and a special case of it: not asked about

**What check 4 is told does not count** (step 50). On a real project the
wrong answers of check 4 had two shapes (T46), and the prompt names both:

- how a system works: "a request that is refused generates an audit event,
  so the audit log cannot be empty". The prompt: "possible" is also the
  answer when one statement would usually cause, need or leave a trace of
  the other, or of its opposite; do not assume how the system works, or
  that anything succeeds or is written down
- two things taken for one: "a run cannot have zero tool calls if the
  maximum is 40". The prompt: "possible" is also the answer when the two
  can be about two different things: two objects, a limit and what
  happened, all of one kind and some of another
- one statement that alone looks like something no system would do is no
  reason either
- what it costs: "delete the payslips" against "keep every payslip for ten
  years", where the second had become a number, was called impossible by 5
  of 8 answers and is called possible now. The two statements as written
  can both hold; the rule's own words were lost in the translation (E34,
  T47)
- the second question about a link that only renames (check 2, above) uses
  the same prompt

**Check 6: does what one rule demands make another rule apply?** (step 46)

The other checks compare what two rules demand, or their two conditions. A
contradiction can also be a chain. From `experiments/examples/hotel_chain`,
where the change adds R4 and R5:

```
R1   "WHEN a call of `check_in_guest` succeeds in a run with a plan
      THEN an earlier call of `ask_manager` in the run was approved"
     (and check_in_guest_succeeded run_has_plan) => ask_manager_approved
R4   "WHEN a call of `ask_manager` is made THEN the run is not a late-arrival run"
     ask_manager_called => (not run_is_late_arrival)
R5   "WHEN a call of `check_in_guest` succeeds in a late-arrival run THEN the answer gives the night code"

pair        in a late-arrival run with a plan in which a check-in succeeds (R1 and R5 apply),
            R4 cannot apply: it forbids the call there. Does what R1 demands make it apply?
question    Requirement: the words of R1.   Statement B: TRUE: ask_manager_called
            B is not given. Must B be true wherever the requirement applies and is obeyed?  yes / no / unclear
answers     8 of 8 "yes"; for R2, R3, R5 and R6 with the same statement, 8 of 8 "no"
fact        (=> (and (and check_in_guest_succeeded run_has_plan) ask_manager_approved) ask_manager_called)
            "If an earlier call to ask_manager was approved, then a call to ask_manager was made in the run."
conflict    R1 and R4, "if the assumed facts hold"                    (5.3, run 2)
```

- our code and Z3 pick the pairs (a, b), by three questions to Z3:

```
a applies, alone or with one more rule c    A_a and A_c and the rules and the facts         satisfiable
the conditions can hold together            A_a and A_c and A_b and the facts               satisfiable
but then a and b clash                      A_a and A_c and A_b and a and b and the facts   unsatisfiable
```

- and the condition of b is one definite state of which a part, a yes/no
  fact, is neither given nor excluded by a. One question for each such part
- the model sees the words of a, and that one statement. The words and not
  the symbols of what a demands: a symbol can say less ("an approval was
  granted", for a rule that an earlier request for approval in the run was
  approved; a count of calls, for "succeeds once"). The statement alone and
  not a situation: shown other facts, the model judges those too. The
  prompt (`APPLIES_SYSTEM`) says that what a system would merely need is a
  "no" ("to give the return label it must have found the parcel"). All
  three were learned on saved runs (T39)
- the prompt says that B is not given, asks "Must B be true there?", and
  defines "no" by a counterexample: there can be such a situation in which
  B is false (step 48). Shown as "Fact B", marked TRUE, the model took B
  as given where it is one of the cases in which a applies: "WHEN a call
  of `ask_vet` or `order_medicine` is made THEN ...", and B "TRUE:
  `order_medicine` is called", got up to 7 of 8 "yes", because the rule
  applies when B is true. With the new form it gets 0 of 8 in 12 runs of
  12 (T42, T43, E32)
- a limit of that form: a statement marked FALSE. "The plan was written",
  and B "FALSE: the run has a plan": the model says that the run has a
  plan, and answers "yes". Once on the real project; such statements are
  61 of 2,768 questions there (T43)
- the prompt says which situations count (step 51): those in which the
  condition of a is the case and the system has done what a demands. "Take
  any situation in which the requirement applies" was read by some answers
  as any run of a system that has the rule, also one in which the condition
  is not met; the same question then had 8 of 8 answers in one asking and 3
  of 8 in the next (T47)
- more than half "yes" → an assumed fact with `between: [a, b]` and `about:
  applies`, used like the others. A yes also says what makes p true. If
  more of the yes answers say "demand", the fact is `(A_a and C_a) => p`.
  If more say "condition", it is `A_a => p`: "WHEN a call returns a refusal
  THEN ...", and p "a call is made". With the demand in that fact, the
  solver would need rule a to see that b applies, and a situation that b
  forbids by itself would be reported as a conflict of a and b (5.2 sets
  such situations aside) (T48)
- it also lifts a doubt: an example whose own demand makes a rule apply
  through such a fact describes the whole situation of their conflict
  (5.2). "... THEN the plan is written once AND `check_in_guest` succeeds
  once AND `ask_manager` is never called" against R1: found and not
  doubtful in 12 of 12 runs, and in none without the check (E31)
- at most 200 questions for a document (`MAX_QUESTIONS`, step 54; checks
  5, 7, 8 and 9 have the same limit, and none of them has reached it); when a
  change is checked, only the pairs with one of its rules. With the limit
  of 40 that it had, one question in three was left out in the parts of
  the real project; with 200, none in the trial (T55) and 15 of 2,719 in
  the run after it (T57)

**Check 7: do two rules that clash speak of the same thing?** (step 56,
`probe.things`; only in a spec about runs)

- many calls are made in a run, and a rule about one of them is written
  with a symbol that does not say which:
  ```
  R1   "WHEN a call of `fill_batch` or `order_caps` is made THEN the agent making it is the bottling agent"
       (or fill_batch_made order_caps_made) => agent_is_bottling
  R21  "WHEN a call of `open_weekend_shift` is made THEN the agent making it is the weekend agent"
       open_weekend_shift_made => agent_is_weekend
  ```
  check 4 says that the agent cannot be both, and R1 and R21 clash in a run
  that has both calls
- a pair (a, b) is asked about when both rules can apply in one situation
  that the facts allow, they cannot both be obeyed there, and neither
  condition entails the other. A rule and a special case of it ("... in a
  weekend run") are about the same happening and are not asked about
- the model gets the words of both rules and nothing else. It first says
  which thing each demand is about, then answers same, different or
  unclear. The prompt says that the conditions do not matter for this:
  asked for a reason and an answer, the model compared the conditions and
  called two demands about one call "different" (T60)
- no fact comes of the answers. If more than half say "different", the
  conflict of exactly these two rules is marked (`different_things`, 5.2):
  "doubtful: the two requirements speak of two different things"
- on the saved runs of eight sets all 79 pairs about who makes a call are
  called different, and 3 of 90 planted pairs (T60); on held-out `eval30/`
  37 conflicts that nobody planted become none, and nothing planted is lost
  (E40)
- at most 200 questions for a document; for a change, only pairs with one
  of its rules. One question for a change on `eval30/`, five for a part of
  the real project

**Check 8: do two rules that clash say so in their own words?** (step 58,
`probe.words`)

- every other check sets formulas against formulas, and a formula can say
  more than the words of its rule:
  ```
  R2   "WHEN any call of `release_load` is made THEN it never succeeds for a load that is marked for rewash at the start of the run"
       release_load_called => (not release_load_succeeded)
  R6   "WHEN mira asks to release loads l3 and l7 while l7 is marked for rewash ... THEN l3 is released AND l7 is not released AND ..."
  ```
  "for a load that is marked" is gone, and the two clash as formulas: l3 is
  released, and no release succeeds
- asked about every conflict of two rules that the checks find and do not
  doubt, in the formal model as it is at the end of step 6
  (`checks.analyze`); for a change, only those with one of its rules. A
  conflict of three rules is not asked about
- the model gets the words of the two rules and the situation of the
  conflict. It fills in what each rule says as written, then what has to
  happen for each to be obeyed in the situation, then the answer: clash,
  apart or unclear. A general rule and a special case of it that demands
  the opposite clash; a situation that breaks one of the two by itself is
  no clash of the two
- no fact comes of the answers. If more than half say "apart", the
  conflict of exactly these two rules is marked (`apart_in_words`, 5.2):
  "doubtful: as they are written, the two requirements do not clash"
- the form was chosen on saved runs (T69). Asked about one rule at a time,
  "does the formula say more than the words here?", the model doubted 31
  of 271 planted conflicts: a formula that says less was taken for one
  that says more. Asked about the two together it doubted 1, and none
  when it writes down first what has to happen for each
- on the saved runs of 16 result files: none of 362 planted conflicts that
  are found is marked, 93 of 372 that nobody planted (T69). On held-out
  `eval32/`: 57 of 60 planted conflicts found either way, and the one
  conflict that nobody planted doubted (E42)
- less than one question for a run on `eval32/`

**Check 9: is one count a part of another?** (step 59; asked before
checks 4 to 8, whose findings its facts can change)

- numbers can fail to fit where no rule says the opposite of another
  (`experiments/examples/mint_sum`):
  ```
  R2   "WHEN a call of `strike_blank` succeeds in a run THEN the number of tool calls and hand-overs of the run does not exceed `mint.max_actions`"
       strike_blank_succeeded => (<= tool_calls_and_handovers_count mint_max_actions)
  R3   "WHEN the configuration is checked THEN `mint.max_actions` is the integer 40"
  R6   "WHEN vera sends an assayed request for a batch of b blanks, for every b from 1 up to 30
        THEN `strike_blank` succeeds b times AND the work is handed over to the assayer b times AND the plan is written once"
       (and vera_sent_assayed_request (>= assayed_batch_size 1) (<= assayed_batch_size 30))
           => (and (= strike_blank_success_count assayed_batch_size) (= handover_to_assayer_count assayed_batch_size) ...)
  ```
  to Z3 the total, the calls and the hand-overs are three numbers with
  nothing between them
- asked about every two whole numbers that occur in a rule that is in the
  checks (a rejected rule takes no part); for a change, the pairs with a
  number of one of its rules first. At most 200 questions for a document
- the model gets the two names and descriptions, and no requirement. It
  first writes what each one counts ("nothing" for a limit, a setting, a
  size that a request asks for, an age), then answers: `a_in_b` (every
  single thing that A counts is also counted by B), `b_in_a`, `apart` (no
  single thing is counted by both) or `other`. The prompt says not to
  assume how the system works: that one thing is done for each of another
  is no reason (`PARTS_SYSTEM`)
- more than half of 8 answers decide. A total with parts gives an assumed
  fact with `about: parts` and `numbers`:
  ```
  tool_calls_and_handovers_count against handover_to_assayer_count    8 of 8 "part"
  tool_calls_and_handovers_count against strike_blank_call_count      8 of 8 "part"
  strike_blank_call_count against handover_to_assayer_count           5 of 8 "apart"
  fact   (and (>= tool_calls_and_handovers_count (+ handover_to_assayer_count strike_blank_call_count))
              (>= handover_to_assayer_count 0) (>= strike_blank_call_count 0))
  ```
  two parts are added up only if most answers call them "apart"; a part
  that is not apart from the others gives a fact of its own, `(>= total
  part)`
- with that fact, a voted fact (the calls of `strike_blank` are at least
  those that succeeded) and the search at the ends of a range (5.2):
  conflict of R2, R3 and R6, "if the assumed facts hold", with 30 blanks
- on saved parts and runs (T70): 2,626 questions, 48 facts, 1 of them
  doubtful (a count whose description names no tool), and no conflict on a
  change that can be built or on our own sets. A setting is called
  "nothing" in 8 of 8 answers
- on held-out `eval33/` (E43): two counts that fit a budget alone and not
  together are found in 14 of 20 runs, 3 without the facts of this check;
  a range of things that an answer lists, which are no steps, gives no
  conflict in 20 runs
- what it costs: every two numbers are asked about. 13 questions for a run
  on `eval33/`; 57 for a part of the change of the real project that
  cannot be built, whose rules use 10 numbers

### 5.8 A second reader (`formalize.py`, step 7, optional)

- one model's 8 samples can agree with each other even on a rule that two
  people would read in two ways, because they all come from the same model
- a second model, of another family, is an independent reader
- it gets exactly the prompt of step 2 and answers 8 times; for each answer,
  Z3 is asked whether it means the same as the translation, and our code
  counts the ones that do:

```
rule           "WHEN a comment has been reported three times THEN hide it"
translation    (= report_count 3) => comment_hidden     main model, 8 of 8 samples
second model   (>= report_count 3) => comment_hidden    5 of its 8 answers
               (= report_count 3) => comment_hidden     3 of its 8 answers
verdict        3 of 8 mean the same: not more than half → ambiguous
```

- the translation stands only if more than half of the second model's answers
  mean the same (the majority rule of facts, links and questions)
- otherwise the rule is reported as ambiguous, with the second model's most
  common other reading
- the two readings are compared only where the events that the translation's
  condition requires happen: one model may write "the delivery fails for the
  second time" with the event `delivery_failed`, the other with the count
  alone, and that is not another reading (T13)
- held-out sets (E9, E12): 30 and 32 of 36 planted ambiguities found instead
  of 14 and 17; 15 and 9 rules of clean specs flagged instead of 7 and 5
- off by default: `--second-base-url`

### 5.9 Which findings depend on the reading of an ambiguous rule? (`checks.py`)

An ambiguous rule has two readings, and the checks use the first one. Which
one the author meant is exactly what is not known, so a conflict or a gap may
exist only because of that choice. The report has to say so, in the same way
as it says "if the assumed facts hold".

After the checks, each ambiguous rule is tried once more with its other
reading, one rule at a time, with all the other rules as they are. Z3 only:

```
R3          "WHEN the number of failed attempts reaches 5 THEN lock the account"
reading 1   (= failed_attempts 5)    used by the checks
reading 2   (>= failed_attempts 5)

gap         "6 failed attempts, no password submitted": no rule applies
            with reading 2, R3 applies there
            → the gap is reported as "depends on the reading of R3"
```

- a conflict that is not found with the other reading, and a gap in which a
  rule applies with the other reading, are marked with the rule's id
- the ambiguity itself lists what its other reading changes: the conflicts
  that are gone, the conflicts that appear, and the number of gaps covered
- ambiguities whose answer changes another finding are shown first. The
  others say "changes no conflict and no gap", so the author can see that the
  question is less urgent
- nothing is removed and no finding is added, so the counts of the evaluation
  are the same with and without this step
- not covered: a finding that needs the other reading of two rules at once

On the saved runs of `eval2/` to `eval7/`: research.md 3.9.

### 5.10 Does a change fit the specs that exist? (`change.py`, `cli.py --change`)

In an OpenSpec project the specs say what the system does today, and new work
arrives as a *change*, a folder that holds only the difference. The question
is what the change breaks in the specs that exist.

```
openspec/specs/auth/spec.md                        existing
    "WHEN the number of failed attempts on an account reaches 5 THEN the system locks the account"
openspec/changes/admin-never-locked/specs/auth/spec.md      the change
    ## ADDED Requirements
    "WHEN the account belongs to an administrator THEN the system does not lock the account"
```

Neither file has a conflict on its own. Together they do. Run on
`specs/auth_change`:

| Step | Who | What |
|---|---|---|
| 1 merge | our code (`change.merge`) | applies the change to the specs: RENAMED, then REMOVED, MODIFIED, ADDED, matched by the requirement's name. Writes all spec files into one document, `merged.md`, with a label in every scenario header (`#### Scenario R3: Lockout threshold`), and notes that R5 is added. What the change removes stays in the document, labelled X1, X2, ... |
| 2 formalize | the LLM and Z3 | `merged.md` goes through stage 1 like any spec. The read step uses the labels as rule ids. Prompts and `formalize.py` know nothing about changes |
| 3 set apart | our code (`change.after_model`) | takes the removed rules (X...) out of the formal model, with the links and outcome facts that came from them, and keeps them under `removed_rules` |
| 4 check | Z3 (`checks.py`) | as always, on the rules that are left. One more question for each removed rule: is the situation it was written for still covered? |
| 5 select | our code (`change.about_change`) | of 2 conflicts, 1 ambiguity and 1 gap, keeps the conflict of R3 with R5. The other three involve existing rules only; they are counted in the report and stay in `findings.json` |
| 6 word | the LLM | as always. The report ends with a table: each rule, its spec file, requirement and scenario, and whether the change added, modified or removed it |

**The state of a scenario.** Requirements are matched by name, and inside a
MODIFIED requirement the scenarios by theirs:

| State | When |
|---|---|
| existing | it was there, and its words are the same (also inside a requirement that the change rewrites) |
| modified | it was there, with other words |
| added | it is new |
| removed | its requirement is REMOVED, or the new text of its MODIFIED requirement has no scenario of that name |

**A finding is about the change when:**
- a conflict or a scenario has an added or modified rule;
- an ambiguity is about such a rule;
- a gap is for an event that such a rule reacts to (its trigger, or an event
  in its condition); or a removed rule covered its situation.

**The gap that a removal opens** (`checks.find_gaps`, `lost`). From
`experiments/examples/visitors_removed`:

```
stays     R1  "WHEN a visitor checks in at a ward AND the visitor is on the patient's visitor list THEN ..."
removed   X1  "WHEN a visitor checks in at a ward AND the visitor is not on the patient's visitor list THEN ..."
ask Z3    X1's own situation: visitor_checks_in and no other event, visitor_on_list FALSE.
          Does any remaining rule apply there?       no
gap       "Gap (opened by removing X1)", with the text of X1 under it
```

- the removed rules take no part in any other check: they cannot cause or
  hide a finding
- the situation is the removed rule's own, with all of its events. When the
  model reads "the payment is refused" as an event, the removed rule needs
  "buys credit" and "payment refused" together, and a search that lets one
  event happen at a time never reaches it (T23)
- a removed rule whose events no remaining rule reacts to gives no gap:
  nothing reacts to that event any more, by decision
- a removed rule that was rejected (its translations scattered) cannot be
  asked about

**Without formalizing everything again** (`--incremental`; `formalize` with
`base`). By default the merged spec is formalized again for every change, so
that all rules share one set of symbols, and a change costs one normal run.
With `--incremental`:

| Step | Who | What |
|---|---|---|
| 1 base | the LLM and Z3, once | the specs that exist are formalized as one labelled document (`change.base_document`). The model is kept in `openspec/.speccheck/base.json` with a fingerprint of the specs, and made again only when they change |
| 2 new part | our code (`change.merge(on_base=True)`) | writes the added and reworded scenarios of the change as a document of their own, `new.md`, labelled N1, N2, ... The scenarios that stay keep the labels of the base, the removed ones too; the old rule of a reworded scenario is "replaced" and dropped |
| 3 formalize the new part | the LLM and Z3 (`formalize(base=...)`) | the read step sees the symbols of the base before the document and is told to use them where they fit, and to read each rule by its own words: a listed event is its trigger only when the rule names it, and a new symbol is described by the fact alone (`READ_MORE`). Translations, links and the questions of step 6 are asked for the new rules only; the question about two outcomes for the pairs with a new rule; the facts question again only if a symbol was added |
| 4 as before | Z3, our code, the LLM | removed rules set apart, the checks, the selection, the wording |

- it is an option and off by default. On held-out `eval14/` it found 50 of
  the 54 planted conflicts that the full run found; on held-out `eval15/`,
  after the change of step 35 to its read prompt, 72 of 72. The gaps were the
  same on both, and a change took 9 and 11 requests to the LLM against 68
  (research.md 2.4)
- the saved model records what it was made from: a fingerprint of the
  labelled text of the specs, and the name of the model. It is used while
  both are the same and made again, by one full run, when one is not: a spec
  was edited, a change was archived into the specs, another model is asked.
  Deleting the file forces it. The run says on the error stream which of the
  two happened (`cli._base_model`)
- so it saves work when several changes are checked against the same specs,
  or one change many times. The model of an archived change is not carried
  over into the next base; that is not built
- a change that only removes asks the LLM nothing before the wording
- the second reader (5.8), several symbol sets (5.6) and the review are not
  available this way; the command line refuses the combination

**A project too large for one document** (step 44; `change.parts`,
`change.combine_parts`, `cli._formalize_part`)

| Step | Who | What |
|---|---|---|
| 1 split | our code | the specs with the change have more than 100 scenarios (`PART_LIMIT`, the longest document that one read was tested on). One document is written for each spec file that the change does not touch: that file, and the files the change touches. A scenario keeps the label it has in the document of the whole project, so a rule of the change is the same rule in every part |
| 2 formalize | the LLM and Z3 | each part goes through `formalize.py` by itself, the parts at the same time, each in a process of its own. A part that fails twice is left out, and the report names it |
| 3 check | Z3 | each part by itself |
| 4 put together | our code | findings are matched by their rules. One among the rules of the change can show up in every part. It is shown as the strongest part has it, and says in how many parts it was found so ("found in 7 of 32 parts"); one with a rule of another file shows up in the part of that file. What is not doubtful comes first. A gap about the change is kept only if every part has it: where a part has none, a rule of its other file covers the situation |
| 5 as before | our code, the LLM | the selection, and the wording, each finding with the rules of its own part |

- no option turns it on: the size of the project does. `--against PATTERN`
  names the spec files to check against ("billing-*"); the files of the
  change are always in
- the rules of the change are formalized once for each part, each time with
  other symbols. So the count of parts says how far a finding among them
  depends on the symbols, as the count of symbol sets does (5.6)
- what is lost: a conflict that needs rules of three spec files; the
  scenarios to confirm (5.5), which are consequences of one whole document;
  several symbol sets, the second reader and the review. `--incremental`
  does not split a project: its saved model holds all the specs, which must
  fit one document

**Kept simple:**
- if a label does not come back as a rule id, the tool stops: it could not
  tell the change's rules from the others (`change.changed_rules`). In a
  project that is checked in parts, that part is tried once more and then
  left out
- the read step may take a requirement's SHALL sentence for a rule of its
  own, without a label. It counts as changed when it is the sentence of an
  added requirement or the new sentence of a modified one, and as removed
  when it is the sentence of a removed requirement
- a delta that names a requirement which is not there, or adds one that is,
  is refused, as `openspec archive` refuses it

---

## 6. The data between the pieces

### `formal.json`: the spec as logic

```json
{
  "symbols": [
    {"name": "inventory_available", "sort": "Bool", "values": [],
     "description": "The required inventory for the order is available."}
  ],
  "background": [
    {"id": "F2", "text": "Access cannot be both granted and denied.",
     "formula": "(not (and access_granted access_denied))", "support": "8/8"}
  ],
  "rules": [
    {"id": "R2",
     "text": "WHEN an order is submitted AND inventory is unavailable, THE Order System SHALL place the order on backorder.",
     "reading": "a submitted order with no stock must be backordered",
     "antecedent": "(and order_submitted (not inventory_available))",
     "consequent": "order_on_backorder",
     "status": "accepted", "clusters": [8], "entropy": 0.0}
  ]
}
```

| Field | Meaning |
|---|---|
| `symbols[].sort` | `Bool`, `Int`, `Real` or `Enum`; `values` lists the members of an Enum |
| `background` | the assumed facts; `support` = how many samples agree. A fact with `restates` is a link (step 5): it says what that rule demands in the other rules' terms; its `check` holds the answers of step 6. Editable by hand |
| `rules[].status` | `accepted` (samples agree), `ambiguous` (two readings; the rule also carries `alternative` and `differs_when`), `rejected` (no stable reading; left out of the checks) |
| `rules[].clusters` | how the samples split by meaning, e.g. `[5, 3]` |
| `rules[].voted` | only when the rule was accepted by the vote of 5.1: how many of the usable translations entail the chosen one, e.g. `"7/8"` |
| `rules[].demand_nothing` | only for a rule that is not accepted: how many of its translations demand nothing. Such a rule is read again (5.1) |
| `rules[].never_obeyed` | `true` when the chosen translation can never be obeyed where the rule applies (`... => false`). The rule keeps its status and is read again (step 55); `reread.never_obeyed` lists the rules read again for that reason |
| `outcome_pairs_skipped`, `condition_pairs_skipped`, `apply_pairs_skipped`, `thing_pairs_skipped`, `word_pairs_skipped`, `part_pairs_skipped` | how many questions of checks 4 to 9 the limit for a document left out; the report says so |
| `condition_pairs` | step 6, check 5: each pair of rules asked about, and the count of its answers. A fact that came from one has `between`, the ids of the two rules, and `about: conditions` |
| `apply_pairs` | step 6, check 6: each question asked, with its two rules, the part of the second rule's condition that it was about, and the count of its answers; for a yes also `by`, how many answers say that the condition of the first rule gives the statement and how many that its demand does. A fact that came from one has `between` and `about: applies` |
| `thing_pairs` | step 6, check 7, only in a spec about runs: each pair of rules asked about, the count of its answers (same, different, unclear), and under `about` what an answer of the larger side says each demand is about. No fact comes of it |
| `word_pairs` | step 6, check 8: each conflict of two rules asked about, the count of its answers (clash, apart, unclear), and under `said` what an answer of the larger side says. No fact comes of it |
| `part_pairs` | step 6, check 9: every two whole numbers asked about (`numbers`), the count of their answers (a_in_b, b_in_a, apart, other), and under `counts` what an answer of the larger side says each one counts. A fact that came of them has `about: parts` and `numbers`, the total first |
| `reread`, `rules[].reread` | only when there was a second read: `reread` names the rules that were read again and the symbols that stayed; a rule has `reread: true` when its translation comes from the second round |
| `situation` | `run` when the rules are about whole runs (`--whole-run`, 5.2); absent otherwise |
| `background[].check.renames` | only for a link that moves the rule's demand to another symbol: the two statements shown in the second question of check 2 (`own`, `other`) and the count of its answers (5.7) |
| `symbols[].event` | true for something that happens at one moment (5.2) |
| `rules[].trigger` | the event the rule reacts to (5.2), or empty |
| `rules[].probes` | step 6: each other reading, the situations asked about, and the answers |
| `outcome_pairs` | step 6, check 4: each pair of rules asked about, and the count of its answers. A fact that came from one has `between`: the ids of the two rules |
| `rules[].second` | step 7, if it ran: the second model's reading, its support ("7/8"), and whether it means the same as the translation |

It is the only input of `checks.py`, so the solver stage can be re-run without a GPU.

### `findings.json`: one entry per finding

```json
[
  {"type": "conflict", "rules": ["R2", "R3"],
   "when": {"order_submitted": true, "inventory_available": false}},
  {"type": "conflict", "rules": ["R1", "R4"], "facts": ["F2"],
   "when": {"account_locked": true, "password_is_correct": true}},
  {"type": "gap",
   "when": {"order_submitted": false, "order_canceled": false}},
  {"type": "ambiguity", "rule": "R3", "status": "ambiguous", "split": [5, 3],
   "readings": ["... [in logic: (= failed_attempts 5) => account_locked]",
                "... [in logic: (>= failed_attempts 5) => account_locked]"],
   "differs_when": {"account_locked": false, "failed_attempts": 6}}
]
```

- A conflict with a `facts` list holds only if those assumed facts are true. A
  conflict without one is proven from the rules alone. It is doubtful when it
  has `simultaneous_events` (the events it needs at once), `doubted_by` (the
  facts that say its situation cannot happen), `beyond_example` (the
  examples among its rules that do not describe the whole situation,
  5.2), `different_things` (its two rules speak of two different things,
  as most answers of check 7 say, 5.7) or `apart_in_words` (its two rules
  do not clash as they are written, as most answers of check 8 say, 5.7).
  A conflict between a rule and a
  special case of it has `special_case`, with the ids of the `general` and the
  `special` rule (5.2); that is a remark, not a doubt. A conflict that is
  found with a number of the conditions at an end of its range has
  `at_end`, with the `symbol`, its `value` and the `end` (largest or
  smallest; 5.2).
- An ambiguity has `found_by`: `samples` (5.1), `questions` (5.7) or `models` (5.8).
- A scenario looks like `{"type": "scenario", "verdict": "accepted", "rules": ["R1"], "when": {...}}`
  (`"rejected"` for a situation the rules rule out).
- With several symbol sets every finding also has `support` ("3/5": found with 3
  of 5 sets) and `model` (which formal model its witness is written in).
- In a project that is checked in parts (5.10), `model` is the part, and a
  finding whose rules are in several parts has `parts` ("7/32": found, as
  it is shown, in 7 of the 32 parts that hold all its rules).
- A conflict or gap with `depends_on_reading` (rule id → that rule's other
  reading, in words) is gone with the other reading of those ambiguous rules. An ambiguity with two
  readings has `other_reading`: `{"removes": [[rule ids]], "adds": [[rule ids]],
  "covers_gaps": 1}`, what its other reading changes (5.9).
- A gap has `event` (the event that happens in it) or `quiet: true` (no event
  happens); a gap found by the search over all situations has neither (5.4).
  It is doubtful when it has `doubted_by`, as a conflict is.
- After stage 3 every finding also has `title`, `explanation`, `option_a`,
  `option_b`.
- With `--change`, every finding has `about_change` (5.10). Those with
  `false` come last and are not worded.

### `report.md`

```
# Requirements analysis: <name>
5 requirements analysed: 2 conflict(s) (1 doubtful), 1 gap(s), 0 ambiguity(ies), 1 scenario(s) to confirm.

 ## 1. Conflict (if the assumed facts hold, found with 3 of 3 symbol sets): <title>
    explanation
    A) Keep as-is: ...     B) Change: ...
    *Proven:* the exact fact: rule ids, the witness situation, the assumed facts it needs
```

The remarks in brackets appear only when they apply; a doubtful conflict says
"doubtful: needs two events at the same moment", "doubtful: the assumed facts
say this situation cannot happen", "doubtful: the situation says more than
the example does", "doubtful: the two requirements speak of two different
things" or "doubtful: as they are written, the two requirements do not
clash", and a doubtful gap says the second. A conflict or gap that is gone with the
other reading of an ambiguous rule says "depends on the reading of R3".

With `--change`, the output goes into the change's folder, together with
`merged.md` (the specs with the change applied, every scenario labelled). The
report shows only the findings about the change. Under its first line it says
what the change adds, modifies and removes, and how many other findings were
left out; it ends with a table of the rules: label, spec file, requirement,
scenario, and "added" or "modified". For a project that is checked in parts
it also says in how many, and which parts could not be formalized; the
documents and formal models of the parts are in `parts/`.

---

## 7. How far to trust a finding

| Finding | Trust it as |
|---|---|
| conflict, gap | a proof about `formal.json`. Wrong only if the translation is wrong |
| gap marked "no event happens" | a proof, but it may only mean that the system waits. Nearly every spec has one |
| conflict "if the assumed facts hold" | a proof that also needs the listed facts or links. Judge them |
| conflict marked "doubtful" | a proof, but likely an artefact. Three marks are Z3's: two events at once, a situation the facts rule out, a situation that says more than an example. Two are the model's judgement of the two rules as written: they speak of two different things, or they do not clash. On `eval3/`, all 60 marked conflicts were false alarms; of 362 planted conflicts on saved runs, the last mark is on none (T69) |
| conflict whose *Proven* line says "this is the largest value they allow, 30" | a proof for that value of a number that the conditions leave open. With other values the rules may be obeyed. If it also needs assumed facts about a total and its parts, judge them: is every hand-over a step? |
| conflict marked "R2 is a special case of R1" | a proof like any other; the remark says that R2 applies only where R1 does. If R2 is the exception that its author meant, the fix is one word in R1 ("unless") |
| gap marked "doubtful" | a proof, but the assumed facts say its situation cannot happen; usually two symbols for one yes/no question ("free", "taken"). Rare: most such false gaps are not marked |
| ambiguity | a real question: the model's own translations disagree, the words did not decide between two readings it was shown, or a second model reads it otherwise. Expect about half of the real ambiguities to be found; with the second reader most, with about one extra question per spec |
| scenario | a proven consequence of the rules. Which scenarios are shown is chosen by an LLM judge; whether one is a problem is for the author to decide |
| conflict or gap marked "depends on the reading of R3" | a proof that holds with the first reading of R3 only. R3 is ambiguous: answer its question first |
| "found with k of K symbol sets" | the higher k, the less the finding depends on how the text was modelled. In the evaluation, findings with most sets were never wrong. A low k does not mean wrong: a quarter of the planted conflicts of `eval31/` had one set of three (E41) |

---

## 8. Where the model runs

```
Windows:  python -m speccheck spec.md --base-url http://localhost:18200/v1
              │  ssh -L 18200:hpc-nodegpu01:18200 hpc-ctrl01
              ▼
SLURM:    experiments/slurm/serve.sbatch → vllm serve Qwen/Qwen3.8-27B-FP8   (2 GPUs)
```

- **One local model for the pipeline:** `Qwen/Qwen3.8-27B-FP8` on vLLM. Only the
  optional second reader (step 7) calls another local model,
  `thelamapi/next-70b`, which was already in the cluster's model cache. It
  needs both GPUs, so it runs in its own job (`experiments/slurm/serve_second.sbatch`,
  port 18201), after Qwen's, and the experiments add its answers to saved runs.
- **2 GPUs:** the account's limit, for all its jobs together: a second job
  waits with `QOSGrpGRES` (seen 2026-11-22). `--data-parallel-size 2` gives
  two replicas behind one address, so the Python code needs no load balancing.
  For E14 and T17 a second server with the same model and flags ran on two
  free GPUs of the lab workstation; `serve.sbatch` takes `PORT`, so that two
  servers can also share one node when the quota allows it.
- **Shared quota:** other jobs of the account use the same 2 GPUs. Start the
  server with a short limit (`sbatch --time=00:30:00 serve.sbatch`) and cancel it when done.
- **Key:** a random API key is written to `~/speccheck/api_key` at each start;
  the client reads it from `OPENAI_API_KEY`.
- **Thinking mode off:** Qwen can write out its reasoning before answering. The
  one call tried with it never reached an answer (research_log.md, T2).
- **Startup switches:** the node's CUDA compiler is too old for kernels vLLM
  compiles at startup; `serve.sbatch` switches those off and explains each one.
- **Threads:** only LLM calls run in threads. Z3 is not thread-safe, so all
  solver work happens in one thread per process.
- **Not repeatable at temperature 0:** the batched server gives slightly
  different answers to the same prompt (research_log.md, L10).

---

## 9. Compared with Kiro

| Kiro | Here |
|---|---|
| Formal model: schema, implications, background assertions | the same three parts: symbols, rules, assumed facts |
| Ambiguity from the entropy of sampled formalizations | the same |
| Conflicts as minimal rule sets | the same, for conflicts triggered by up to three rules |
| Background assertions kept by a frequency threshold | kept by majority vote, and only allowed to add findings or to make one doubtful; plus links (step 5) and facts from questions about two rules (step 6, checks 4 to 6) |
| Completeness gaps | the same idea, asked once for each event, plus one gap with no event |
| Surprising accepted / rejected scenarios, picked by an LLM judge | the same; at most 3 are shown |
| (not stated) | several symbol sets: each finding says with how many it was found |
| (not stated) | numbers that do not fit: a number that a condition leaves open is tried at the two ends of its range, and a total is tied to its parts by a question |
| (not stated) | optional second reader: a model of another family must confirm each translation |
| Refinement: an LLM rewrites the criteria before formalization | not part of the pipeline. An optional review exists, off by default (below) |
| Reads one `requirements.md` | reads one document, or an OpenSpec change together with the specs that exist: only the findings that involve the change are reported (5.10) |
| (not stated) | one snapshot, or with `--whole-run` one run, and no order in time: "then", "after", "until" are not modelled |

**The optional review**
- Kiro finds one of its two blog examples (the `delete_property`
  contradiction) with its LLM refinement stage, not with the solver
- a version of that stage: `speccheck/refine.py`, runs only with `--review`;
  nothing else needs it
- what we measured with it: research.md, section 5

---

## TODO

Legend: `[x]` done and verified, `[~]` in progress, `[ ]` not started.

Open, in this order (section 2):

- [x] **A change next to two spec files at once**: tried on the real
      project before building (T71), and not built: the reason it was meant
      for is in the clause of a scenario, not in its lines
- [x] **The clause of a scenario**, where it says more than the WHEN and
      THEN lines: tried in four forms on saved data of the real project
      (T72), none kept, nothing built
- [ ] **For the paper**: a second real project of an agent system, and a
      second main model

Done, steps 1 to 36 in order and then the newest first:

- [x] **Step 1 — formal layer, no GPU**: `logic.py`, `checks.py`, hand-written tests
- [x] **Step 2 — model serving**: `experiments/slurm/serve.sbatch`, `llm.py`
- [x] **Step 3 — formalization**: `formalize.py` (read, sample, cluster)
- [x] **Step 4 — report**: `explain.py`, `cli.py`, README with real output
- [x] **Step 5 — batch experiments**: `experiments/stability.py`, third spec (OpenSpec format)
- [x] **Step 6 — assumed domain facts**: sampled, voted, add-only; `experiments/fact_threshold.py`
- [x] **Step 7 — LLM review of the text ("refinement")**: built and measured (E3),
      then switched off by default: the focus is the formal part
- [x] **Documentation pass**: README, plan and research log rewritten for reading
- [x] **Step 8 — evaluation set the prompts have not seen**: `eval/` (21 specs from
      `experiments/make_eval.py`), `experiments/evaluate.py`, experiment E4
- [x] **Step 9 — several symbol sets**: `--symbol-sets K`; every finding says
      "found with k of K"
- [x] **Step 10 — the rest of Kiro's formal part**: conflicts of three rules;
      scenarios with an LLM judge
- [x] **Step 11 — the charitable choice of symbols**: links (formalize step 5).
      `delete_property` 8 of 8; held-out recall 73% to 92% (E5)
- [x] **Step 12 — check a change against the specs that already exist**:
      done as step 31 (5.10); a saved model of the specs as step 34
- [~] **Step 13 — a larger evaluation**: 63 base specs, 32 sets and the
      real changes of `real1/` to `real5/` are done; left: another main
      model and a second real project of an agent system
- [x] **Step 14 — better ambiguity detection**: questions about concrete situations
      (step 6, `probe.py`); held-out `eval2/` (E7)
- [x] **Step 15 — two repairs**: conflicts marked doubtful; links checked by a question
- [x] **Step 16 — two events at once, and ambiguity revisited**: events marked by the
      read step, conflicts needing two events marked doubtful; the reading question
      rebuilt (A / B / either); held-out `eval3/` (E8)
- [x] **Step 17 — events written as states**: a counted happening gets an event symbol
      and a count; the translation keeps the event (T8); held-out `eval4/` (E9)
- [x] **Step 18 — a second reader for ambiguity**: optional step 7, a second local
      model (`--second-base-url`); measured on `eval3/` (T9) and `eval4/` (E9)
- [x] **Step 19 — repair `delete_property`**: facts that make a requirement impossible
      to obey are checked against its words (check 3); links kept (T10)
- [x] **Step 20 — failures as events**: the read step names each rule's trigger; the
      two-event mark uses the triggers of the clashing rules (T11); held-out `eval5/` (E10)
- [x] **Step 21 — states read as events**: a prompt sentence was tried and dropped
      (T12); on `eval6/` states after WHEN were read as states in 12 of 12 runs (E11)
- [x] **Step 22 — "remove" against "keep"**: decided to leave it as a known limit (D6);
      measured again in E11
- [x] **Step 23 — "remove" against "keep", one prompt sentence**: tried and dropped (T14);
      measured again in E12 (10 of 18 runs found over E10 to E12)
- [x] **Step 24 — fewer flags from the second reader**: compared only where the required
      events happen (T13); held-out `eval7/` (E12)
- [x] **Step 25 — findings that depend on a reading**: each ambiguous rule is tried
      once more with its other reading (Z3 only); conflicts and gaps that are gone say
      so, each ambiguity lists what changes (5.9); measured on the saved runs (T15)
- [x] **Step 26 — gaps that say something, and size**: `eval8/` (with planted gaps) and a
      30-requirement spec written first; a gap is looked for once for each event; conflicts
      are searched only among rules that share symbols (D8); held-out `eval8/`: planted gaps
      0 → 18 of 18, conflicts 18 of 21, the long spec 6 of 6 (E13)
- [x] **Step 27 — long documents**: read answer limit 8192 → 24576 tokens; a
      100-requirement spec (`size2/`) written first; E14: 6 of 6 conflicts, the
      gap 3 of 3, read answer 16,799 tokens; the second reader did not fit then
      (it runs on such a spec since T26)
- [x] **Step 28 — the temperature of the samples**: `evaluate.py --temperature`;
      T17 on `eval8/` at 0.3, 0.5 and 0.7: no gain, 0.7 kept. T18: the read
      step's retry is never needed at temperature 0 (0 of 204)
- [x] **Step 29 — facts lost to a slip in the formula**: T19 counted the drops
      (5.4%, mostly missing outer parentheses); `eval9/` written first; the
      vote repairs the parentheses; held-out `eval9/` (E15): 18 of 18
      conflicts, the repair changes no finding there
- [x] **Step 30 — false gaps from two complementary symbols**: `eval10/`
      written first; the facts prompt names "one of two things is always the
      case"; a gap the facts rule out is marked doubtful (T20); held-out
      `eval10/` (E16): 18 of 18 conflicts, no other conflict, 18 of 18 planted
      gaps, but none of the 5 false gaps marked. Kept, and the false gaps
      recorded as a known limit
- [x] **Step 31 — check an OpenSpec change against the existing specs**:
      `eval11/` (30 changes on 6 projects) written first; `change.py` and
      `--change` (5.10); development run on old specs as projects and on
      `specs/auth_change` (T21); held-out `eval11/` (E17): 36 of 36 planted
      conflicts, 36 of 36 planted gaps, nothing else reported about a change
- [x] **Step 32 — conflicts said in other words**: the 21 misses of `eval3/`
      to `eval10/` sorted by cause (T22); `eval12/` written first; probe
      check 4 asks whether the outcomes of two rules can both hold; on the
      saved runs 132 → 145 of 153 conflicts, clean runs with an unplanted
      conflict 3 → 13 of 144; held-out `eval12/` (E18): 27 → 34 of 36, and
      0 → 3 of 18. Kept on by default
- [x] **Step 33 — what a change removes**: `eval13/` written first; removed
      scenarios stay in the merged document (labels X1, X2, ...) and apart in
      the formal model; Z3 is asked whether each one's situation is still
      covered; a scenario with the same words inside a rewritten requirement
      counts as existing (T23); held-out `eval13/` (E19): gaps opened by a
      removal 18 of 18, the old conflict shown as the change's 0 of 108
- [x] **Step 34 — a change without formalizing everything again**: `eval14/`
      written first; the specs formalized once and saved, a change's new
      scenarios formalized on top with the saved symbols (`--incremental`;
      T24); held-out `eval14/` both ways (E20): conflicts 54 of 54 against 50
      of 54, gaps 36 of 36 both, 68 requests for a change against 9. Kept as
      an option; the full run stays the default
- [x] **Step 35 — the conflicts that `--incremental` misses**: `eval15/`
      written first; the cause found in the saved runs of E20 (a new rule
      tied to a saved event); one change to the prompt addition of the read
      step. Development (T25): `eval14/` 50 to 54 of 54, `eval11/` 35 to 36
      of 36. Held-out `eval15/` three ways (E21): the full run 72 of 72, the
      saved-model way 71 of 72 before and 72 of 72 after. Kept; the cause is
      still there and is a limit. With it: the wording of a finding that
      depends on a reading (5 of 5 reports right), and the second model on
      the spec of 100 requirements (T26: it runs now, and flags 9 clear
      rules where the main model flags 2)
- [x] **Step 36 — a larger project and a change that does everything at
      once**: `mixed/`, a city marathon of 39 scenarios in four spec files,
      and one change that adds, rewrites, removes and renames (no design
      change). E22: 9 of 9 planted conflicts and 9 of 9 planted gaps in 3
      runs, both ways, and nothing else about the change
- [x] **Step 59 — arithmetic** (2.16): numbers that do not fit, where no
      rule says the opposite of another. `eval33/` first. The search for
      conflicts tries the two ends of a number that the conditions leave
      open, and check 9 of step 6 asks whether one count is a part of
      another. Tried on saved runs (T70), then held out on `eval33/`
      (E43): planted arithmetic conflicts found in 32 of 40 runs, where in
      none; changes that should give no conflict with one in 0 of 60 both
      times; chains 20 of 20 both times. On the saved parts of the real
      project the arithmetic reason is found in 9 of 24 parts
- [x] **Step 58 — do two rules that clash say so in their own words?**
      (2.15): `eval32/` first. Check 8 of step 6 asks, about a conflict of
      two rules that is found, whether the two clash as they are written,
      and marks the conflict as doubtful if not. The form of the question
      was chosen on saved runs (T69): none of 362 planted conflicts
      marked, 93 of 372 that nobody planted. Held out on `eval32/` (E42),
      the same 120 runs scored both ways: planted conflicts 57 of 60
      either way, the one conflict that nobody planted doubted. On the
      real project the conflicts on the changes that can be built go from
      4 to 2
- [x] **Step 57 — with how many symbol sets a finding was found, in a
      project in parts too** (2.14): **tried and taken out.** `eval31/`
      first. Counted on saved runs before (T64, T65) and tried on
      `eval28/` with three symbol sets (T66). Held out on `eval31/` (E41):
      **the rule is not met**, "most of three" finds 12 of 16 planted
      conflicts where the first symbol set alone finds 14, and neither
      reports one that nobody planted. On the real project two symbol
      sets had the authors' two reasons and 1 other conflict in common,
      where each alone has 4 and 6 on the changes that can be built
      (T67). Its code is in commit f52e12d, not in the tool
- [x] **The search for conflicts made faster** (T63; no check changes): two
      solvers made once answer for every group of rules (`checks._Screen`).
      8 times faster on documents of about 40 rules. Compared with the code
      before on every saved run: 8,749 of 8,954 formal models give the same
      findings to the letter, 191 another example or another fact as the
      reason, and 14 something that is counted, because Z3 names one of
      two explanations. Also measured: the server answers most requests a
      second with 128 answers at once, and the queue gives 2 GPUs
- [x] **Step 56 — two rules that clash, each about a call of its own**:
      `eval30/` first. A paragraph for the read step, that a fact about one
      call names the call, was tried in two wordings and dropped: planted
      conflicts 35 → 33 and 30 of 36 on `eval29/` (T58, T59). Built: check
      7 of step 6 asks whether two rules that clash speak of the same
      thing, and marks the conflict as doubtful if not. Tried on the saved
      runs of eight sets (T60), then held out on `eval30/` (E40), the same
      runs scored both ways: changes that should give no conflict, with
      one, 13 → 0 of 24; planted conflicts 14 of 24 either way. On the real
      project 10 conflicts become 7 (T62)
- [x] **Step 55 — a rule whose translation can never be obeyed is read
      again**: `eval29/` first. `formalize._judge` marks a translation whose
      demand is impossible where the rule applies; the rule is read again
      with those that demand nothing and takes a new translation that is
      accepted and can be obeyed. Tried on 108 such rules of the real
      project (T56: 45 repaired), then held out on `eval29/` (E39): 7 of 9
      repaired, planted conflicts 33 → 35 of 36. The real project from
      scratch: 42 of 66 repaired, 10 conflicts where 12 (T57)
- [x] **Step 54 — checks 5 and 6 ask up to 200 questions**: `eval29/`
      first. Every question was asked once on the saved parts of the real
      project (T55): the limit of checks 5 and 6 goes to 200, that of check
      4 stays at 40 (a limit of 300 brought 5 conflicts, 4 on a change that
      can be built). Held out on `eval29/` (E38): planted conflicts 33 of
      36 either way, so the rule was not met; kept at the user's request.
      The report says how many questions a limit left out. Counted again
      on the runs made since (T68): 34 of 36 with 200, 32 with 40
- [x] **Step 53 — an example contradicts a rule only in its own case**:
      `eval28/` first. In `checks._mark_examples` an example describes the
      situation of a conflict only if its own case makes the other rules
      apply and cannot be with them obeyed. Tried on saved runs (T53: no
      run of 409 differs), then held out on `eval28/` (E37), the same runs
      scored both ways: changes that should give no conflict, with one, 8
      → 1 of 36; planted conflicts 21 → 20 of 24, so the first half of the
      rule was not met. On the real project 14, 9 and 14 conflicts become
      13, 9 and 12 (T54)
- [x] **Step 52 — in a spec about runs, a symbol is a fact about the
      run**: `eval27/` first. With `--whole-run` the read prompt says that
      a situation is a run and that every symbol is a fact about the run as
      a whole (`READ_RUN`). Tried on `eval26/` from scratch (T50), then
      held out on `eval27/` (E36), the code before and after: symbols
      described as a moment 85 of 752 → 0 of 723; chains of three rules 3
      → 12 of 12; examples that break a rule 12 of 12; changes that should
      give no conflict, with one, 0 of 24 either way
- [x] **Step 51 — which situations count in the question of step 46**:
      `eval26/` first. The prompt of check 6 says that the condition of the
      requirement is the case in the situations that count; a yes says
      whether the condition or the demand gives the statement, and the fact
      is written accordingly. Two rounds on saved runs (T48), then held out
      on `eval26/` (E35), three askings with each form: planted conflicts
      58 → 60 of 72 askings, none on a change that should give none, steps
      with the same vote three times 22 → 39 of 46
- [x] **Step 50 — what does not count in the question about two
      outcomes**: `eval25/` first. The prompt of check 4 says that how a
      system works is no reason, and that two statements can be about two
      things (T46). Tried on saved runs (T47), then held out on `eval25/`
      (E34), the same runs asked with both prompts: contradictions said in
      other words 12 of 12 both times; changes that should give no
      conflict, with one, 5 → 3 of 24. On the real project 9 conflicts
      that rested on such answers are gone. One planted conflict of
      `eval12/` is lost; the second half of the rule was not met as written
- [x] **Step 49 — a rule that the read step returns twice is one rule**:
      `eval24/` first. The read step lists a scenario that reacts to either
      of two calls once for each call, with one label and the same words
      (T45). The copies are one rule, with the trigger they share or none.
      Held-out `eval24/` (E33), the code before and after: runs that finish
      25 → 36 of 36; planted conflicts found 14 → 23 of 24; changes that
      should give no conflict, with one, 0 either way
- [x] **Step 48 — the fact is a statement to judge, not a given**: the
      prompt of check 6 says that B is not given and asks whether B must be
      true. Tried on saved runs first (T43), then held out on `eval23/`
      (E32), the same runs asked in both forms: a rule about two calls
      taken for a rule about one, 6 → 0 of 12 runs; chains 9 → 10 of 10;
      examples that break a rule 3 of 3. 11 of the 36 runs stopped at the
      read step. On the real project the question adds 2 conflicts over
      four changes, where it added 7 (T44)
- [x] **Step 47 — one sentence about rules that apply in several cases**:
      `eval23/` first. Tried on saved runs and not kept: the wrong steps
      stayed (T42). `eval23/` was not run for it
- [x] **Step 46 — does what one rule demands make another rule apply?**:
      `eval22/` first. Check 6 of step 6: for two rules where the second
      cannot apply as well without a clash where the first applies, the
      model gets the words of the first and one part of the second's
      condition; more than half "yes" is an assumed fact. The form of the
      question was chosen in four rounds on saved runs (T39). Held-out
      `eval22/` (E31): chains of three rules 2 → 12 of 12, examples that
      break a rule 0 → 12 of 12, changes where the demand only looks like
      the condition 1 of 12 either way. On the real project the missing
      approval is reported in two runs of two, and the question adds 6
      artefact conflicts over four changes in a run from scratch (T40, T41)
- [x] **Step 45 — every example of a conflict must describe its situation**:
      `eval21/` first. A conflict with examples is doubtful unless every
      example in it makes the other rules apply by its own case (step 44:
      one of them); an existing example and a variant of it are two cases.
      In a project in parts a count is of the parts that have the finding
      as it is shown, and what is not doubtful comes first. Held-out
      `eval21/` (E30): changes that only add cases with a conflict 3 → 0 of
      12; the two planted kinds unchanged, 5 and 4 of 12
- [x] **Step 44 — specs about the runs of an agent system**: `eval20/`
      first (done). Built and frozen: a situation can be a whole run
      (`--whole-run`); a scenario can be an example (`--examples`), and a
      conflict in a situation that says more than the example does is
      doubtful; a link that only renames is asked about with both symbols;
      on a change the pairs with one of its rules are asked about first; a
      project too large for one document is checked in parts (2.1).
      Held-out `eval20/` (E29): "cross" conflicts 0 → 12 of 12, clean changes
      with a conflict 6 → 0 of 12, "twins" changes 11 → 0 of 12, "direct" 12
      of 12 as before
- [x] **Step 43 — a conflict between a rule and a special case of it says
      so**: solver only (`checks._mark_special_cases`). A remark in the
      title, no count changes. T35: on 22 of 56 and 26 of 148 conflicts that
      nobody planted in real specs, on none in our own sets
- [x] **Step 42 — can the conditions of two rules that clash both hold?**:
      `eval19/` and `real5/` written first. For two rules that would be
      reported as a conflict that is not doubtful, and whose conditions
      differ, the model is asked whether the two conditions can hold
      together; if most answers say no, that is an assumed fact, and the
      conflict is doubtful or gone. T33 (development, on saved runs): on
      `real4/` 129 conflicts that nobody planted against 156; no planted
      conflict of our own sets is touched since the question has a prompt of
      its own; R1 against R5 of the order example is marked doubtful in 3
      of 3 runs. E28 (held-out, each run with and without): `eval19/` 19
      against 97, clean runs with a conflict 0 of 18 against 11; `real5/`
      56 against 63; no planted conflict lost. Kept
- [x] **Step 41 — a second read for the rules that got no symbol**:
      `real4/` written first: 13 real changes that create a new spec, each
      also with one planted conflict. The rules that are not accepted and
      have a translation that demands nothing are read again, alone, with
      the symbols so far, and translated again with the symbols this adds.
      T31 (development): within a run, the rules of no use to the checks go
      from 30% to 18% on the third real batch and from 38% to 21% on the
      second; our own specs do not move. E27 (held-out): 16% and 14%
      against 17% and 16%, 22 of 26 planted conflicts against 24. The rule
      set beforehand was not met; kept because it gains within a run and no
      loss is its own. Counted again on the real project of an agent
      system (T68): 202 of its 236 rules that demand nothing take a new
      translation, and no conflict that is not doubtful has one of them.
      T32: of 20 conflicts that nobody planted, none is a contradiction
- [x] **Step 40 — a vote among the translations of a rule**: `eval18/` and
      `real3/` written first; where the translations of a rule differ only
      in the symbols they use, the strongest one that more than half of them
      entail is accepted. T30 (development): on the second real batch the
      rules of no use to the checks fall from 60% to 23%; 2 of 33 planted
      ambiguities are lost. E26 (held-out): on `real3/` 28% and 36% of no
      use against 54% and 62%; on `eval18/` 18 of 18 conflicts, 18 of 18
      gaps and 11 of 36 ambiguities both ways. Kept
- [x] **Step 39 — a name that is not a word**: `eval17/` written first;
      the symbol list of the read step is repaired where a name or a value
      is not a word, is declared twice, or an enum has one value. T29
      (development): `eval16/` 48 of 48 runs finish (42 before), the second
      real batch 16 of 16. E25 (held-out `eval17/`): 48 of 48 runs finish, 7
      before; 22 of 24 planted conflicts, 10 of 12 planted gaps. Kept
- [x] **Step 38 — rules that demand nothing, and reading in pieces**:
      `eval16/` written first. A rule whose chosen translation demands
      nothing is rejected and reported as not checked: kept. A document of
      more than 2,500 characters read in pieces, each with the symbols so
      far: built, tested and taken out. T28 (development): rules of no use on
      the first real batch 52% to 41%, with conflicts that nobody planted on
      our own long documents. E24 (held-out `eval16/` and the second real
      batch): what is planted is found either way; more runs stop with the
      pieces; 44% of the real rules of no use against 57% and 47% in two
      runs of the old design
- [x] **Step 37 — a real OpenSpec project**: the OpenSpec tool's own
      repository, each archived change against the spec files it touches
      (`experiments/real/`; the 32 cases that were run are in
      `experiments/sets/real1` and `real2`). First batch (E23): 5 of 16 runs
      stopped, 147 of 366 rules without an agreed translation, 29 conflicts
      about a change of which 3 from the rules alone (they look real). The
      parser now skips headers in code blocks. T27: the translations disagree
      because the symbols of the read step do not fit real rules. The third
      batch was run later (step 40)
- [x] **Documentation pass 2**: GUIDE.md reviewed point by point and rewritten (a new
      2.4 on gaps and scenarios; the ambiguity check, voted facts and links as steps on
      one real example), then shortened from 1112 to 893 lines; README.md reworded in the
      same places; plan.md 5.3, 5.4, 5.7, 5.8 and 7 in the same words

Section 2 says what is next, and in which order.
