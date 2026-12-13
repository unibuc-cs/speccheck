# speccheck: how it works, and where we are

speccheck reads a requirements document written in natural language and
reports what is wrong with it. It follows the formal part of
[Kiro's requirements analysis](https://kiro.dev/blog/deep-spec-analysis/): an
LLM turns the text into logic, the Z3 solver checks the logic, and the results
come back in plain language, each with "A) keep as-is / B) change". It can
also check a *change* against the specs that already exist, as OpenSpec
projects have them (5.10).

Each document has one job, and a fact is told in one of them:

| File | Its job |
|---|---|
| [README.md](README.md) | what the tool is, one worked example with real output, how to read a report |
| [GUIDE.md](GUIDE.md) | how it works: every mechanism once, from an example, in small steps |
| `plan.md` (this file) | where we are, what is next, the exact rule behind each decision, the data formats |
| [experiments.md](experiments.md) | everything that was tried, one row for each idea: what came of it, whether it stayed, the known limits |
| [research.md](research.md) | for a paper: the test sets, and one row for each experiment |
| [research_issues.md](research_issues.md) | every problem we ran into, in plain words, each with a real example |
| [QUICKSTART.md](QUICKSTART.md) | for somebody who tries the tool: install, two examples without a GPU, what the model server must offer, the commands for one's own specs |
| [commands.md](commands.md) | every command on one page, also those of our own work |
| [research_log.md](research_log.md) | the archive: every experiment in detail, and the plan of each step as it was written. Not needed to understand the project |

---

## 1. Where we are

| Goal | Status |
|---|---|
| **G1** A minimal working prototype of Kiro's formal analysis: spec, formal check, answer in plain language | **Done.** Conflicts, gaps, ambiguities and scenarios; both examples of the Kiro blog are found by the solver |
| **G2** Data-driven: any spec, any format | **Done for the prototype.** Kiro EARS and OpenSpec, with no change to code or prompts; a change checked against the specs that exist (5.10); specs about the runs of an agent system, and a project too large for one document, in parts (5.2, 5.10) |
| **G3** Code and documents a person can read | **Done** for the current state: one job for each document (the table above) |
| **G4** Research for a paper, on the local model | **Well under way.** 37 tests on sets written before the step they test; what each step gave is in experiments.md, one row for each experiment in research.md. On the real project of an agent system all four of its authors' reasons are found in one run, the fourth against the code (experiments.md 8.21). Two other models, with nothing changed for them, find a fifth and three fifths of what Qwen finds (E44, E45). Still small: one real project of each kind |
| **G5** Only the formal part | **Done.** An LLM review of the text was built, measured, and switched off |

---

## 2. What is next

1. **For the paper: a second real project of an agent system** (G4). The
   four changes of the one real project of that kind have been read.
   Results are to be counted for each planted conflict: the runs of one
   spec mostly agree, so more specs help more than more runs.

   The other item for the paper, **another main model**, is measured with
   two models, each doing every step with nothing changed for it
   (2026-12-03). `thelamapi/next-70b` finds 29 of 162 planted conflicts
   and `openai/gpt-oss-120b` 90, where Qwen finds 147 (E44, E45;
   experiments.md 1.14 and 1.15). The loss is in the first step both
   times. The second model copies the sentence of a requirement where the
   prompt asks for the scenario, and its translations use names that it
   did not list. Both list a state that is said with WHEN as an event, and
   a conflict that needs two events in one moment is set aside as
   doubtful.

   **Step 60, the first step holds to the document, was tried for this and
   taken out** (2026-12-03; test set `eval34/`, E46). The words of a
   labelled rule were taken from the document, and a rule whose
   translations use names that are not listed was read again. With it the
   second model finds 34 of 72 planted conflicts, where 23; the rule set
   before the build asked for 15 more. For Qwen nothing changes
   (experiments.md 1.16 and 2.14). The plans as they were written before
   the runs, and the tables, are in research_log.md under E44, E45, T73
   and E46.

   What could follow is a step for the state that is listed as an event,
   with a new set first (experiments.md 1.15). It is not agreed.

2. **Knowledge of the code** (agreed with the user on 2026-12-09; the
   project to work on is TestingTheAgents). The tool reads the specs and
   nothing else. A change can ask for what the code as it is cannot do:
   "a successful delegation from publishing to translation follows", where
   only the orchestrator has the tool that delegates. The tool is to get
   what the code declares and what its comments say, not what it
   computes: the code is not formalized.

   **The catalog.** One JSON file for a project, with its names (tools,
   agents, settings), their connections (which agent has which tool), and
   facts. Every entry says where it comes from, because the three sources
   are trusted and kept up to date differently:

   | Source | Example | Who writes it |
   |---|---|---|
   | declared in the code as data | "the publishing agent has these 8 tools"; "`runtime.max_run_tool_calls` is 40" | a script, each time anew. Never by hand |
   | said in a comment or a docstring | "only an agent whose definition lists `route_to_agent` may delegate" | a model writes the first version, each fact with the comment it rests on and its place; the developers confirm |
   | known to the developers only | what no comment says | the developers, with a model's help |

   A fact also keeps a mark of the lines it was read from, so that the
   tool can say "these lines changed: look at the fact again".

   **Where it is used**, in this order:

   1. *One rule against the code*, a check of its own: does the rule apply
      in a situation that the code allows, and can it be obeyed there? A
      new kind of finding, with the fact and its place in the code, and
      the remark that the code may be meant to change. Not among the
      assumed facts: there it hides real findings (experiments.md 8.4).
   2. *Names*: the model is given the names that exist, so that one thing
      has one name in every document.
   3. Later, and only if 1 and 2 hold: the choice of the spec files that a
      change is checked against; the formal clause under a scenario.

   **The stages.** All four are done (2026-12-09).

   1. Measured before anything was built (T78): the knowledge is in the
      code and its comments, and the specs speak of it.
   2. The format of the catalog and the test set `eval35/`
      (experiments/sets/eval35/README.md), written before any design: 22
      new changes to ContentOps, the application of TestingTheAgents, and
      10 to a small project of our own, the desk of a herbarium (the
      user: "add a small project but main should be testingtheagent real
      project").
   3. Step 61, the model writes the facts of a catalog
      (`python -m speccheck.catalog`). No fact is written by hand (the
      user: "do not leave hand written facts or others. use AI, the new
      model to do that"). Its rule is met: a draft holds 9 or 10 of the
      10 comments that the set needs, and of 112 facts read none is wrong
      (E48).
   4. Step 62, one rule of a change against the code (the option
      `--catalog`). Its rule is met: a planted demand is reported in 36
      of 60 runs, a change that is fine in 3 of 55, a change that says
      what it alters in 5 of 30 (E49).

   The runs were made with `Qwen/Qwen4-35B-A3B`, which the user asked
   for. It is served since 2026-12-09 (T80) and finds 118 of the 162
   planted contradictions of the older sets, where Qwen3.8 finds 147
   (E47). The default model of the tool is still Qwen3.8.

   **The plan from here** (2026-12-09, in the evening; the user: "let's
   create a solid plan and follow it"). The aim: a developer of the real
   project runs one command on a change, with one model, and gets a report
   that also knows the code and that can be believed. Four things stand
   between today and that, and they are taken in this order.

   1. **The check against the code is wrong in two known ways.** Each is
      a step with a rule of its own. Both are tested on one new set,
      `eval36/`, which is written first, with the rules
      (experiments/sets/eval36/README.md).

      - *Step 63, what a change brings with it.* A change says "The tool
        `archive_page`, a write tool of the publishing agent, and the
        function behind it do not exist yet", and its rule "the publishing
        agent archives a draft" is reported in 5 runs of 5: the publishing
        agent has no such tool (experiments.md 9.28). The code has no tool
        of that name at all, so there is nothing in the code that the rule
        could be against. The step: a thing that a rule needs, that the
        catalog has no name for and that the change's own text names, is
        taken as brought by the change. What must not be lost: "the seo
        agent publishes the page" is still reported, because the tool that
        publishes exists and the seo agent does not have it.
      - *Step 64, our code does the counting.* "One call for each image,
        up to 20", where an agent has 12 steps, is reported in 1 run of 5,
        and the three changes of this kind in 3 runs of 15 (experiments.md
        9.26). In most runs the model does not see the limit, and where it
        writes it down rightly, "not 13 or more images and an answer", the
        solver finds a situation with fewer images and calls the rule
        fine. The step: the model says how many steps a rule takes and
        which limit of the catalog counts them; the comparing is done by
        the solver, also at the largest number that the rule allows.

      **Done (E50): both rules are met, both steps stay.** On `eval36/`,
      a change that brings a tool, an agent or a setting has a finding
      against the code in 0 of 45 runs where it was 26, and a scenario
      over a budget is reported in 24 of 35 runs where it was 7; a demand
      of a thing that the code has in 25 of 30 (23), a scenario that fits
      in 1 of 35 (4). What is left is experiments.md 9.26, 9.28 and 9.29:
      a sum over two agents, for one, is found in 1 run of 5.

   2. **One model for everything**, a measurement and no step. The checks
      of the specs were developed with Qwen3.8, which finds 147 of 162
      planted contradictions where Qwen4 finds 118; the check against the
      code was measured with Qwen4 only. So a full check needs two model
      servers today. Measured on `eval35/`, which has been read: the check
      against the code with Qwen3.8, and the facts of a catalog written by
      Qwen3.8. The result is put to the user, who chooses the model.

      **Measured (T81); the choice is the user's.** On `eval35/` with the
      code of step 62, Qwen3.8 reports a planted demand in 33 of 60 runs
      where Qwen4 has 36, has a false finding in 3 of 55 runs as Qwen4
      has, and none of Qwen4's 5 on the change that names its tool in
      passing. It needs about three times as long (3 hours 40 minutes for
      the 160 runs where 1 hour 11). Its draft of a catalog holds all the
      comments that the set needs.

      On `eval36/` with the code of steps 63 and 64 (T84) the counting
      holds with Qwen3.8: a scenario over a budget is reported in 23 of 35
      runs where Qwen4 has 24. A demand of a thing that somebody has not
      is reported in 10 of 30 runs where Qwen4 has 25: Qwen3.8 reads "with
      this change the pumps open the lower gate themselves" as the change
      altering the pumps, and what a change alters is not held against it.
      So no model is the better one for everything (the specs: 147 of 162
      against 118; the check against the code on `eval36/`: 33 of 65
      against 49). Three ways, for the user to choose: (a) each check with
      the model that it was built with, today as two calls of the tool,
      one without `--catalog` on Qwen3.8 and one with it on Qwen4; (b)
      Qwen3.8 for everything, with a step that takes that habit away (a
      new set, `eval37/`, and one try); (c) Qwen4 for everything, with the
      weaker checks of the specs.

      **The step of way (b) was tried and stays (step 67, E51).** The
      user asked for "another layer/heuristic" (2026-12-10). Each name
      that the model lists as altered by a change is asked about again,
      alone: does the change say that the code of this name changes, or
      what happens from now on, or that it stays as it is? On `eval37/`,
      written first (21 changes on the three projects, the same
      translations before and after), Qwen3.8 reports the planted
      scenario in 52 of 65 runs where 8, and Qwen4 in 36 where 24; a
      change that says that the code changes has a finding in 6 of 40
      runs where 11, and in 4 where 9. Its rule is met.

      On `eval36/` with the step (T85) Qwen3.8 reports 29 of the 30
      demands where it had 10, and 54 of the 65 planted scenarios of the
      set where Qwen4 has 44; a change that should have no finding has
      one in 3 of 80 runs and in 2 of 80. So with the step Qwen3.8 is
      ahead on the specs (147 of 162 against 118) and on both sets of the
      check against the code, and for that check it needs about three
      times the GPU time.

      **Decided (2026-12-10): Qwen3.8 does everything.** The user's
      rule: "if qwen 3.8 is better we use that, if no, we could possibly
      use 2 models but the reasoning must be done about that". It is the
      better one on what was measured, and the two things that were
      still open are measured too (T86). The check finds as much with
      catalogs whose facts Qwen3.8 wrote itself: on `eval37/` 54 of 65
      planted scenarios where 52 with Qwen4's catalogs, 6 of 40 false
      findings as before; on the counts of `eval36/` 27 of 35 where 25,
      and 0 of 35 false. And a second model next to it would add 6
      reported runs in 130, with 2 more false ones and a second server.
      Qwen4 stays a second server that can be asked instead, for about
      a third of the time and fewer findings (commands.md, section 7).

      What the step leaves (experiments.md 9.31 to 9.34), each of which
      would need a new set first: a change that says what somebody does
      and nothing of the code, where it is also to be agreed what the
      right answer is; a change that raises one of two limits; a name
      that is altered without a word of what it gets; and a right that a
      change gives without a name for it, which is why the hand-over of
      the real change that cannot be built is now reported in about half
      the runs.

      **The four were repaired, one step each (steps 68 to 71, E52).**
      The user: "let's continue only with 3.8 if better. Then let's fix
      the things" (2026-12-10). `eval38/` was written first, with a rule
      for each repair. On it, with Qwen3.8 and the same translations
      before and after: a change that says nothing of the code is
      reported in 25 of 30 runs where 9; a limit raised not far enough in
      12 of 15 where 1, and one raised far enough has no finding; a tool
      that the change does not give, also where the change names no tool
      ("(the hand-over)"), in 18 of 20 where 8. Changes that should have
      no finding have one in 3 of 55 runs where 1. On the real project the hand-over of the change that cannot be built is reported in 8 runs of 8, on the right fact, and the three changes that can be built have no finding in 32 runs. What is
      left is experiments.md 9.35 to 9.38.

      **Then two more, in this order** (the user, 2026-12-11: "go with
      option 2 and then 3"). Option 2, eight more translations for a rule
      whose first eight split (step 72, set `eval39/`, E53): the rules left
      out went from 84 to 61, but the rules that came back brought 10 new
      contradictions, all wrong, against 3 planted ones gained. It missed
      its rule and was taken out (experiments.md 2.15). Option 3, the four
      faults 9.35 to 9.38, one repair each (steps 73 to 76, set `eval40/`,
      E54): three stay. A hand-over that the code forbids, in a change
      that says nothing of the code, is reported in 50 runs of 50 where
      36, mostly because the question now says also who passes no work
      on ("care hands work over to: none"); a rule that names somebody in
      its condition only is no longer held against them (decided on
      development data: the set did not show it). Reading the new number
      of a limit written with words gained nothing and was taken out
      (experiments.md 8.23). Left: 9.36, the count of a scenario goes to
      the limit that it names in words (9 runs of 30).

      **Then one more** (the user, 2026-12-12: "ok, then try the idea
      with all limits shown"; step 77, set `eval41/`, E55). The question
      about what a rule counts now shows every limit of the code, not
      only the limits among the rule's names. A scenario that goes over a
      limit which its words do not name is reported in 52 runs of 60
      where 10, and no run that should have no finding has one; it stays.
      Left of 9.36: only about half of the answers count against the
      moves of the one who makes the calls, so the keeper's 6 red lights
      against its 5 moves are found in 2 runs of 5.

      **And one more** (the user, 2026-12-13: "1. ok"; step 78, set
      `eval42/`, E56). A count that too few of the 8 answers make, and
      with which the rule could not be obeyed, is asked about again,
      every limit shown and that one named. A scenario that goes over the
      limit of the one who makes the calls is found on that limit in 58
      runs of 60 where 49; it stays. Left: a toll, named so, is counted
      against in 3 runs of 5 of a change that raises it (9.39).

   3. **Step 65, the catalog is kept, and not written anew.** The user
      wanted a file that "the team of developers can maintain over time
      with AI help". Today the model writes all facts again at each call,
      and nothing reads a fact's `status`. The step: after a change of the
      code, the facts whose comment still stands are kept with what the
      developers marked on them, the model is asked only about comments
      that are new or changed, a fact whose comment is gone is taken out
      and named, and the check leaves out a fact that a developer struck.
      With it, what the script of a project has to read off the code: in
      the herbarium the catalog did not show who may hand work over, and a
      hand-over was judged wrongly in 7 runs of 10 (experiments.md 9.27).
      Tried on the history of the real project's code, between two of its
      commits. This is not a step with a model's judgement in it, so it
      has tests and no test set.

      **Done (T83), and it stays.** Between two commits of the real
      project the model read 3 of 58 files again, 575 of 582 facts were
      kept (the 12 marked ones with their mark), 7 were taken out and
      named, and 18 are new, all on lines that the commits changed. With
      who may hand work over written as connections, the hand-over of the
      herbarium is reported in 3 runs of 5 where it was 0 (experiments.md
      9.27 has the price).

   4. **Step 66, the names when the rules are translated**, the second
      use of the catalog. On the real project the hand-over from one agent
      to another has 14 different names in the 24 parts of one check
      (experiments.md 8.5). First measured on saved runs, with nothing
      built: in how many rules that get no agreed translation, and in how
      many contradictions that are missed, do the translations differ in
      the name of a thing that the catalog has? The step is built only if
      that is the case for at least 1 rule in 10 of those that fail; then
      with a new set first.

      **Measured (T82), and not built.** Of 91 rules of the real changes
      whose answers do not agree, 14 differ in a symbol with a name of the
      catalog in it, and read one by one none of them is one thing under
      two names (experiments.md 8.8). The count by the symbols alone is
      over the bar and the reading is under it; the reading was taken,
      and the user can overrule it.

   Not in this plan, and why:

   - *The fourth reason of the real project*, the hand-over that a clause
     of a spec forbids: reading the clauses was tried in four forms and
     closed (experiments.md 8.2). It is found against the code since
     step 70, which no longer takes "(the hand-over)" in the change's list
     of files as giving publishing the tool that delegates: in 24 of 24
     documents of a run from scratch (experiments.md 8.19 and 8.21).
   - *A second real project and another model to download*: both need the
     user's yes first.
   - *A step for the state that is listed as an event* (item 1). It
     depends on which model is chosen in point 2.

Nothing else is agreed. **Before a step is planned, look it up in
experiments.md**: what was tried, what came of it, and what would have to
be different before it is tried again; the known limits are its section 9.
Every attempt gets a row there, also one that fails.

How a step is made:

1. A new test set is written and committed first (the next one is
   `eval43/`), with the rule that decides whether the step stays. No
   example of a test set goes into a prompt.
2. The design is tried on saved runs, then frozen.
3. The frozen design is run on the new set. A step that misses its rule is
   taken out of the code, not kept as an option.

A test on real changes needs another project: the changes of the OpenSpec
tool's repository that fit, and the four of the real project of an agent
system, have been read.

Time ("then", "after", "until") is not planned. The model is one snapshot,
or with `--whole-run` one run, with no order inside it.

---

## 3. Terms

Every term used below is in the glossary at the end of
[GUIDE.md](GUIDE.md), each in one line with an example.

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

The files are listed in README.md ("Files"), the package in the order to
read it; GUIDE.md, part 7, says what to look for in each.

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
  parts it saves most of the work (experiments.md 5.3)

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
  taken out (experiments.md 7.6)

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
- the experiments also score the stricter "7 of 8" (a configuration of `experiments/evaluate.py`)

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
- what it finds and what it costs: experiments.md 4.1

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

On the saved runs of `eval2/` to `eval7/`: research_log.md T15.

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
  (experiments.md 7.3)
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

The title of a finding says it. README.md has the table of every title
("How sure is a finding"), and the rule behind each mark is in 5.2 and 5.4.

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
  In experiment E44 it did every step in Qwen's place, with a window of
  16,384 tokens (`MAX_MODEL_LEN`).
- **Or a hosted model of OpenAI:** `--base-url https://api.openai.com/v1
  --model NAME`, with the key in `.env` (QUICKSTART.md, step 3). The request
  is the same. A hosted model refuses parts of it, each model its own
  (`max_tokens`, a temperature of our choice, `n`); the refusal names the
  part, and `llm.LLM._send` leaves it out from then on. The model is asked
  not to think, as our server is set; `--reasoning low` says otherwise, to
  any server. No experiment ran this way: such a run
  sends the text of the spec out and is billed to the key, so it is made
  only when the user asks for it.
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
- what we measured with it: experiments.md 8.3

---

## TODO

- [ ] **For the paper**: a second main model, and a second real project of
      an agent system (section 2)

The steps that are done, 1 to 59, are listed at the end of research_log.md,
and what each one tried and gave is in experiments.md.
