# speccheck: a minimal Kiro-style requirements checker

**Want to run it? [QUICKSTART.md](QUICKSTART.md)** goes from a clone to a
report on your own specs. **Want to understand it? Read
[GUIDE.md](GUIDE.md) first.** It explains the same ideas one at a time, each
from an example, with diagrams.

speccheck reads a requirements document written in plain language and reports
what is wrong with it: requirements that contradict each other (*conflicts*),
situations that no requirement covers (*gaps*), sentences that can be read in
two ways (*ambiguities*), and consequences the author may not have intended
(*scenarios*). Every finding is given in plain language, with two choices:
"A) keep as-is" or "B) change".

It follows the formal part of
[Kiro's requirements analysis](https://kiro.dev/blog/deep-spec-analysis/). A
language model turns the spec into logic, the Z3 solver checks the logic, and
the model puts the results back into words:

```
spec text ──formalize.py──► formal.json ──checks.py──► findings.json ──explain.py──► report.md
             LLM + Z3                     Z3 only                      LLM
```

It also checks an OpenSpec *change* against the specs that already exist, and
reports what the change breaks. As an option, it holds the change against
the code of the project as well: it reports a rule that demands what the
code, as it is, does not allow.

## The project in one minute

The model rewrites each requirement as "when *condition* then *demand*", using
named facts such as `order_submitted` and `inventory_available`. These names
are the *symbols*.

Z3 then does the proving, and no language model is involved in that. Z3 can
answer one kind of question: "is there a situation in which all these formulas
hold?" Either it shows such a situation, or it proves that none exists. Our
code asks that question many times, looking for three kinds of situation. In
the order spec used below:

| Finding | What it means | Example |
|---|---|---|
| conflict | the rules cannot all be obeyed | R2 "backorder it" against R3 "never backorder" |
| gap | no rule applies | nothing says what to do when no order is submitted |
| scenario | allowed (or ruled out), though nobody wrote it down | an order is fulfilled that was never submitted |

A proof is only as good as the translation it starts from, so most of the
project deals with what can go wrong there:

| What goes wrong | What speccheck does about it | More |
|---|---|---|
| a sentence has two meanings, and the model picks one | it looks for a second reading and, if the words do not decide between them, reports an *ambiguity*: a question to the author | GUIDE.md 3.1 |
| the list of symbols has several for one thing, or none for what a rule demands | translations that differ only in their symbols vote; a rule that could not be written is read a second time, for the symbols it lacks | GUIDE.md 3.1 |
| two rules say opposite things in different words | it lets the model propose *assumed facts* ("access cannot be both granted and denied"), and asks it directly whether the outcomes of two rules can both hold. It keeps what a majority of answers agree on, and uses it only to find more conflicts | GUIDE.md 3.2 |
| a contradiction is a chain of three rules: what one rule demands is, in other words, what makes another rule apply | it asks the model whether the words of the first rule say that a part of the other rule's condition is the case | GUIDE.md 5.1 |
| the logic has no time, and the solver lets two conditions hold together that exclude each other, so some proven conflicts are not real | it marks them *doubtful* instead of hiding them. For two rules that clash, it asks the model whether their conditions can hold together | [How sure is a finding](#how-sure-is-a-finding) |
| a formula says more than the words of its rule: a circumstance or a restriction got lost | for a conflict of two rules that is found, it asks the model whether the two clash as they are written, and marks the conflict *doubtful* if not | [How sure is a finding](#how-sure-is-a-finding) |
| the findings depend on the symbols the model chose | it can formalize the spec several times and say how often each finding came up | GUIDE.md 3.4 |
| the spec is about the runs of an agent that calls tools: its rules are about a whole run, it mixes rules with examples, and it has hundreds of scenarios | two options say so (`--whole-run`, `--examples`), and a project with more than 100 scenarios is checked in parts | GUIDE.md 5.1 |
| a change demands what no spec forbids and the code of the project, as it is, does not allow: "the seo agent publishes the page itself", where that agent has no tool that publishes | with `--catalog` it holds each rule of the change against a *catalog* of the code: the names that the code declares, how they are connected, and what its comments say, written down by the model. A rule that cannot be obeyed there is reported, unless the change says that it alters that part of the code, or brings the missing thing itself. Whether it says so is asked name by name: "the care assistant now looks the loan up itself" says what the assistant does, and gives it no tool; a change that only lists an agent's file, "(the hand-over)", gives it no tool that it does not name. Steps are counted against each budget of the catalog by our code, with the number that the change gives a limit it raises: "one call for each image, up to 20", where an agent has 12 steps, is reported for 20 images | GUIDE.md 5.3 |

Where the project stands:

- It finds what the Kiro blog finds, on both of the blog's examples.
- On small specs that we wrote, each with a defect planted in it, most
  planted conflicts and gaps are found. On the two newest sets of projects
  about an assistant that calls tools: 57 of 60 and 52 of 60 planted
  conflicts, and no change that should give nothing has a conflict.
- On real OpenSpec changes it does worse. What we plant in them is found
  (46 of 52 runs), but one rule in five or six gives the checks nothing,
  and of 20 reported conflicts that nobody planted, which we read, none is
  a real contradiction.
- On a real project of an agent system,
  [TestingTheAgents](https://github.com/unibuc-cs/TestingTheAgents), whose
  authors give four reasons why one of its changes cannot be built, all
  four are found by one command for each change: three as contradictions
  of the specs, the fourth against the code (`--catalog`). Three of the
  nine findings on that change are wrong, each in 1 or 2 of its 24
  documents, and the three changes that can be built have none. A second
  run of the same command found three of the four. The rules, the
  documents, the catalog, the model's answers and the reports of that
  check are in
  [experiments/TestingAgents/](experiments/TestingAgents/).
- A change held against the code of its project (the option `--catalog`):
  on the changes that we wrote for three projects, with the code as it is
  now, a demand that the code does not allow is reported in 64 of 65 runs
  on one set, 74 of 80 on the next, 94 of 95 on the third, 58 of 60 on
  the fourth and 58 of 60 on the newest, and a change that the code
  allows, or that brings what it needs, has such a finding in 0 of 40, 4
  of 55, 1 of 45, 0 of 60 and 4 of 60 runs. An older set, measured before
  the last nine repairs, has 54 of 65 and 3 of 80. Of the 9 wrong
  findings, 3 are a number that counts no calls, taken for a limit:
  where a change raises the toll to 12 and three boats pay it, the three
  tolls, 36, are held against the 12. On TestingTheAgents: for the
  change that cannot be built it reports the hand-over between two
  specialists, one of the authors' four reasons, in all 24 documents of
  a run, resting on "only the orchestrator has `route_to_agent`"; the
  three changes that can be built have no such finding.
- One model does everything, Qwen3.8: the checks of the specs, the check
  against the code, and the facts of a catalog. Qwen4, which the check
  against the code was first built with, reports 44 and 36 of the 65
  where Qwen3.8 reports 54 and 52 (both before the last nine repairs,
  which were measured with Qwen3.8 only), in about a third of the time;
  the two together would report 6 runs more in 130, with a second server
  (experiments.md 8.14 to 8.16).
- Every number here is from that one local model, and the prompts were
  written with it. Three other local models that do every step, with
  nothing changed for them, find 29, 90 and 118 of 162 planted conflicts
  where it finds 147 (the 118 is Qwen4).

What was tried to get there, what failed, and what the tool cannot do is in
[experiments.md](experiments.md), one row for each idea.

| Read | For |
|---|---|
| [QUICKSTART.md](QUICKSTART.md) | to try it: install, see it work without a GPU, connect a model, check your own specs |
| [GUIDE.md](GUIDE.md) | how it works: every mechanism once, from an example, in small steps. Start here if you are new |
| [commands.md](commands.md) | every command on one page, also those of our own work: the model on our cluster, the other options, the evaluations, the real project |
| [experiments.md](experiments.md) | everything that was tried, one row for each idea: what came of it, whether it stayed, the known limits. Look here before you change the tool |
| [plan.md](plan.md) | what is next, the exact rule behind each decision, the data formats |
| [research.md](research.md), [research_issues.md](research_issues.md) | for a paper or a talk: the test sets and the experiments; the problems in plain words |
| [research_log.md](research_log.md) | the archive: every experiment in detail. Not needed to understand the project |

Everything quoted below is real output, produced with Qwen3.8-27B-FP8 on vLLM.

## A worked example

### The spec

`specs/order/requirements.md` is the order-processing example from the Kiro blog:

```
R1: WHEN an order is submitted AND inventory is available, THE Order System SHALL fulfill the order.
R2: WHEN an order is submitted AND inventory is unavailable, THE Order System SHALL place the order on backorder.
R3: THE Order System SHALL NOT place any order on backorder.
R4: WHEN an order is canceled, THE Order System SHALL refund all associated payments.
R5: WHILE an order is in a canceled-and-refunded state, THE Order System SHALL NOT fulfill the order.
```

### Stage 1: the LLM writes the spec as logic (`formal.json`)

First come the symbols, one variable for each fact the requirements talk about:

```json
{"name": "inventory_available", "sort": "Bool", "event": false,
 "description": "The inventory for the ordered items is available."}
```

`event` says whether the symbol is something that happens at one moment (an
order is submitted) or a state, like this one.

Then come the rules. Each requirement is translated 8 times, independently,
into an `antecedent` (when it applies) and a `consequent` (what must hold then):

```json
{"id": "R2",
 "antecedent": "(and order_submitted (not inventory_available))",
 "consequent": "order_on_backorder",
 "status": "accepted", "clusters": [8], "entropy": 0.0}
{"id": "R3",
 "antecedent": "true",
 "consequent": "(not order_on_backorder)",
 "status": "accepted", "clusters": [8], "entropy": 0.0}
```

Our code puts the 8 translations into groups that mean the same. Two go into
the same group when Z3 proves that no situation tells them apart.
`"clusters": [8]` says that all 8 mean the same; a split such as `[5, 3]`
would show two readings (GUIDE.md 3.1).

The file also holds the assumed facts (GUIDE.md 3.2).

### Stage 2: Z3 checks the logic (`findings.json`)

There is no LLM in this stage. Our code asks Z3 for three kinds of situation.
In the order spec:

```
conflict   situation:  an order is submitted, no stock
           R2 says:    backorder it
           R3 says:    never backorder          → no way to obey both

gap        situation:  no order submitted, none canceled
           the spec:   no rule applies          → what must the system do?

scenario   situation:  an order is fulfilled, but it was never submitted
           the spec:   no rule forbids it       → allowed. Was that meant?
                       (R1 says when to fulfill, not "only then")
```

A gap is looked for once for each event the rules react to: "is there a
situation in which an order is submitted and no rule applies?" Here every
event is covered. The only gap left is the one in which nothing happens at
all. That one is rarely something to fix, because a system normally just waits
then, and the report marks it "no event happens".

A gap and a scenario are not the same thing. In a gap, the spec says nothing
about the situation. In a scenario, the spec does decide (the situation is
allowed, or it is impossible), perhaps not as the author meant.

This is what `checks.py` writes. The field `when` is the situation Z3 found:

```json
{"type": "conflict", "rules": ["R2", "R3"],
 "when": {"inventory_available": false, "order_submitted": true}}
{"type": "conflict", "rules": ["R1", "R5"],
 "when": {"inventory_available": true, "order_canceled_and_refunded": true, "order_submitted": true}}
{"type": "gap", "quiet": true,
 "when": {"order_canceled": false, "order_canceled_and_refunded": false, "order_submitted": false}}
{"type": "scenario", "verdict": "accepted", "rules": ["R1"],
 "when": {"inventory_available": false, "order_fulfilled": true, "order_submitted": false}}
```

To find conflicts, the check takes every rule, every pair and every group of
three rules whose conditions can hold together, and asks Z3 whether all rules
can be obeyed while those conditions hold. If they cannot, Z3 names the rules
it needed for the contradiction, and our code cuts that list down to the
smallest set that still clashes. Where a condition leaves a number open
("for any n from 1 to 30"), the group is also tried with the number at its
largest and at its smallest value (GUIDE.md 5.1). The first three findings
above are the ones the Kiro blog reports for this spec.

These files were saved before the model was asked about the conditions of
two rules that clash ([How sure is a finding](#how-sure-is-a-finding)). A
run made today finds the same, and marks the second conflict, R1 against R5,
as doubtful: the model holds that an order which is canceled and refunded
cannot be one that is being submitted (experiments.md 4.5).

### Stage 3: the LLM says it in plain language (`report.md`)

The model only rewords each proven finding. This is the conflict:

> **1. Conflict: Backorder Requirement Conflict**
>
> The requirements contain a direct contradiction regarding how to handle
> orders when stock is low. In the situation where an order is submitted but
> inventory is unavailable, R2 requires the system to place the order on
> backorder, while R3 explicitly forbids the system from placing any order on
> backorder.
>
> - **A) Keep as-is:** Keeping the requirements as written means the system is
>   logically trapped and cannot legally process any order where inventory is
>   unavailable, as it must simultaneously do and not do the same action.
> - **B) Change:** Remove R3 entirely, or modify R3 to state that the system
>   shall not place orders on backorder only under specific conditions that do
>   not overlap with the scenario in R2.
>
> *Proven:* Requirements R2, R3 cannot all be obeyed in this situation:
> - FALSE: inventory_available (The inventory for the ordered items is available.)
> - TRUE: order_submitted (An order has been submitted by a customer.)

The gap. No event happens in it, and the title says so:

> **3. Gap (no event happens): Undefined System Behavior**
>
> The requirements do not specify what the Order System must do when no order
> has been submitted, canceled, or refunded. This gap appears in the situation
> where none of these events have occurred, leaving the system's behavior
> undefined.
>
> - **A) Keep as-is:** Keeping the requirements as written means the system has
>   no defined action to take when no orders are submitted, canceled, or
>   refunded.
> - **B) Change:** Add a requirement stating that the Order System SHALL remain
>   in an idle state when no orders are submitted, canceled, or refunded.

And the scenario. The solver proved it, and an LLM judge decided that it is
worth showing:

> **4. Scenario, allowed: Fulfillment without submission**
>
> The requirements allow the system to fulfill an order even when no order has
> been submitted and inventory is unavailable. This defeats the purpose of R1,
> which ties fulfillment to a submitted order and available inventory, and
> contradicts the user story's expectation that processing follows submission.
>
> - **A) Keep as-is:** Keep the requirements, allowing the system to fulfill
>   orders without a prior submission or available inventory.
> - **B) Change:** Add a requirement stating that the Order System SHALL NOT
>   fulfill any order unless an order has been submitted and inventory is
>   available.

The full report is in [specs/order/report.md](specs/order/report.md).

## How sure is a finding

The title of each finding says how far to trust it. These are real titles:

| A title | What its mark means | How far to trust it |
|---|---|---|
| "Conflict: Backorder Requirement Conflict" | no mark: proven from the rules alone (R2 against R3 of the order spec) | a lot. It is wrong only if a rule was translated wrongly |
| "Conflict (if the assumed facts hold): Conflict between correct password and locked account" | proven only with an assumed fact, which the report quotes | read the quoted fact and judge it |
| "Conflict (doubtful: ...)", "Gap (doubtful: ...)" | proven, but probably an artefact of the formulas, for one of the five reasons below | little. On our test sets nearly all of them were false alarms |
| "Conflict (if the assumed facts hold, R2 is a special case of R1)" | only for a conflict of two rules: R2 applies only where R1 does, which the solver proves. On a real project: "`createChange(...)` is called: create the directory" against "... and the directory already exists: throw an error" | as much as without the remark. If R2 is the exception that its author meant, R1 lacks an "unless" |
| "Gap (depends on the reading of R4): Unclear PIN lock trigger" | proven with the first reading of R4, which is ambiguous; gone with its other reading (GUIDE.md 3.1) | answer the question about R4 first |
| "Conflict (found with 3 of 3 symbol sets): Conflict between removal and retention" | optional: the spec was translated K times, each time with other symbols, and k of them found it | the higher k, the better. A low k does not mean wrong |
| "Conflict (found in 17 of 24 parts, R486 is a special case of R484)" | only for a project that is checked in parts: K parts hold all the rules of this finding, and k of them found it as it is shown. Here: two contracts of one function, in a change to a real project, checked against its 24 spec files of 261 scenarios (experiments.md, section 8) | the higher k, the better |
| "Gap (opened by removing X1): Missing rule for unauthorized check-in" | only when a change is checked: a rule that the change removes used to cover this situation (GUIDE.md, part 5) | certain: the change left this case open |
| "Against the code: R466 requires an action the agent cannot perform" | only with `--catalog`: the rule applies and cannot be obeyed with what the catalog says of the code. Here: "the seo agent publishes the page", and the report quotes "seo has tool: get_page, get_seo_report, set_page_metadata, check_permission (these and no others)" (GUIDE.md 5.3) | as far as the catalog, which a model wrote: read the quoted lines. On our five latest sets of test changes, with the code as it is now, 620 runs: of 360 runs on a change with a planted demand, 348 report it; of 260 runs on a change that should have none, 9 have such a finding |
| "Gap (no event happens): ..." | nothing happens, and no rule applies | certain, but rarely something to fix. Almost every spec has this gap, so it is shown once, after the other gaps |
| "Ambiguity: ..." | not a proof: a question to the author about a rule that has two readings | a fair question, though some are asked about clear rules. One model finds about half of the unclear rules |
| "Not checked: Uncheckable Success Message Requirement" | not a finding about the spec: the requirement could not be written in logic, because no symbol stands for what it demands, and it took no part in the checks. Here: a rule that demands a message with three prompts in it | nothing was found about it because nothing was looked for. Stating its outcome as one plain fact helps |
| "Scenario, allowed: ...", "Scenario, ruled out: ..." | proven: the rules allow this situation, or make it impossible | the proof is certain. Which scenarios are shown is the model's choice, and whether one is a problem is for you to decide |

A conflict is marked *doubtful* for one of five reasons, and stays in the
report:

1. it needs two events at the same moment;
2. the assumed facts say that its situation cannot happen (a gap can have
   this mark too);
3. its situation says more than an example does (with `--examples`);
4. its two rules speak of two different things;
5. as they are written, its two rules do not clash.

Each is explained from an example in GUIDE.md (3.3 and 5.1).

Three things hold for every finding:

- **A finding is a proof about `formal.json`, not about what you meant.**
  If the model mistranslates a rule, the solver proves something about the
  wrong formula. When a finding looks wrong, open `formal.json` and read
  how that rule was translated.
- **An assumed fact or a link can be wrong** although most answers state
  it. The report quotes every one that a finding needs, so that you can
  judge it.
- **There is no time in the logic**: "then", "after" and "until" are not
  modelled.

A conflict can also hold for one value of a number only. Its *Proven* lines
then say so: "This is the largest value they allow, 30; with other values
the requirements may be obeyed." A finding against the code that counts
steps says the same: "This is with the largest value that its condition
allows, 14; with other values it may be obeyed."

What the tool does not find, each with an example and its size, is section 9
of [experiments.md](experiments.md).

## Run it

[QUICKSTART.md](QUICKSTART.md) has the way from a clone to a report: the
install, two examples that need no GPU, what a model server must offer, how
to use a hosted model of OpenAI in its place, the commands for your own
specs, and how long a check takes.
[commands.md](commands.md) has every other command: the model on our
cluster, the cheaper way to check a change (`--incremental`), several
symbol sets, the second model, the LLM review of the text (`--review`, off
by default), the catalog of a project's code (`--catalog`), the
evaluations, and the real project.

The output is written next to the spec, or into `--out`:

| File | Content |
|---|---|
| `formal.json` | the spec as logic: symbols, assumed facts, rules (`formal_2.json` ... with `--symbol-sets`) |
| `findings.json` | what the solver proved, with its wording |
| `report.md` | the same, in plain language (also printed) |
| `merged.md` | only with `--change`: the specs with the change applied, every scenario labelled. What the change removes is still in it, under the labels X1, X2, ...; the checks leave it out. The output goes into the change's folder |
| `new.md`, `openspec/.speccheck/base.json` | only with `--change --incremental`: the new scenarios of the change, which is all that is formalized for it; and the saved formal model of the specs that exist |
| `parts/merged_01.md`, `parts/formal_01.json`, ... | only for a project that is checked in parts: the document and the formal model of each part. To run the solver again on them: `--formal out/parts/formal_*.json` |
| `code_rules.json` | only with `--change --catalog`: the names that the change says it alters, the names that were listed for it and taken off again, and for each rule of the change the names of the catalog it is about, what the code fixes about it, and the verdict |

## Files

The package comes first, in the order to read it. GUIDE.md, part 7, says
what to look for in each of its files.

| File | What it does |
|---|---|
| `speccheck/llm.py` | the one place that calls the model, on a local server or at OpenAI (answers forced into a JSON schema) |
| `speccheck/logic.py` | symbols to Z3 variables, formula parsing, solver questions |
| `speccheck/formalize.py` | stage 1: read, sample, cluster, vote, facts, links; several symbol sets; adding new rules to a saved formal model |
| `speccheck/probe.py` | stage 1, step 6: questions about concrete situations, about the outcomes of two rules, about the conditions of two rules that clash, whether what one rule demands makes another apply, whether two rules that clash speak of the same thing, whether they clash as they are written, and whether one count is a part of another |
| `speccheck/checks.py` | stage 2: conflicts (also at the two ends of a number that a condition leaves open), gaps, scenarios; which findings depend on a reading; merging several symbol sets |
| `speccheck/explain.py` | stage 3: wording, the scenario judge, the Markdown report |
| `speccheck/cli.py` | runs the three stages |
| `speccheck/change.py` | for `--change`: applies an OpenSpec change to the specs, labels the scenarios, sets apart what the change removes, selects the findings about the change; splits a large project into parts and puts their findings together |
| `speccheck/catalog.py` | writes the facts of a catalog of a project's code: the model reads the comments of every file and writes one fact for each statement about how the system behaves, with the words of the comment and their place. Called again after the code has changed, it reads only the files that changed and keeps every fact whose comment stands, with what a developer marked on it |
| `speccheck/code_check.py` | for `--change --catalog`: holds each rule of a change against the catalog. The model says what the change alters, what a rule is about and what the code says of each thing the rule needs; Z3 says whether the rule applies and can be obeyed. A name that the change is said to alter is asked about again, alone: does the change say that its code changes, and which part, or only what it does? A limit that the change raises is counted with its new number; of a name that the change alters without saying what it gets, the model is asked about each tool that a rule needs from it. What a change brings with it is not held against it, nor a lack of somebody whom the rule does not name, and what a rule counts against each limit of the catalog is compared by our code; a count that too few of the model's 8 answers make, and with which the rule could not be obeyed, is asked about again, with that limit named |
| `speccheck/refine.py` | optional LLM review, off by default |
| `experiments/slurm/serve.sbatch`, `experiments/slurm/serve_second.sbatch`, `experiments/slurm/serve_third.sbatch`, `experiments/slurm/serve_fourth.sbatch` | start the vLLM servers on the cluster: the main model, the second model, the third model of one experiment, and the fourth (`Qwen/Qwen4-35B-A3B-FP8`), which needs the environment that `experiments/slurm/setup_qwen4.sh` makes |
| `experiments/slurm/serve_direct.sh` | the same server for the main model (or for the third or the fourth), started directly on a machine with free GPUs, without the queue |
| `specs/` | the three small specs the prompts were developed on, each with its saved output, and `auth_change`, a small OpenSpec project with a change |
| `tests/` | 192 tests of everything that needs no LLM |
| `experiments/sets/`, `experiments/make_eval.py` | the evaluation sets `eval` to `eval10`, `eval12`, `eval16` to `eval19`, `size` and `size2`; for the change check `eval11`, `eval13`, `eval14`, `eval15`, `eval20` to `eval33`, `mixed` and `change_dev`; `eval34`, which has both kinds; and the script that writes them. `eval35` asks whether a change demands what the code of its project does not allow: two projects, each with a catalog of its code (`experiments/sets/eval35/README.md`; written by `experiments/make_eval35.py`, run and counted by `experiments/eval35.py`, and `experiments/eval35_facts.py` counts which comments a drafted catalog holds). `eval36` asks the same of changes that bring a new tool, agent or setting, and of scenarios whose steps go over a budget or just fit (`experiments/sets/eval36/README.md`; written by `experiments/make_eval36.py`, run by `experiments/eval35.py --set eval36`). `eval37` asks whether a change says that the code changes, or only what somebody does: 21 changes on the three projects of the two sets before (`experiments/sets/eval37/README.md`; written by `experiments/make_eval37.py`, run by `experiments/eval35.py --set eval37`). `eval38` has 27 changes on the same projects, for four repairs: a change that says nothing of the code, a limit raised far enough or not, a right given without the name of its tool, a rule that does not say who acts (`experiments/sets/eval38/README.md`; written by `experiments/make_eval38.py`). `eval39` asks whether a rule that is left out because its eight translations disagree comes back with eight more: 30 changes, checked on their specs alone (`experiments/sets/eval39/README.md`; written by `experiments/make_eval39.py`, run and counted by `experiments/eval35.py --set eval39`). `eval40` has 28 changes on the same projects, for four more repairs: a hand-over that the code forbids, in a change that says nothing of the code, also with words that could be taken for a part of the code; a limit raised next to another that is gone over; a rule that names somebody in its condition only (`experiments/sets/eval40/README.md`; written by `experiments/make_eval40.py`, counted by `experiments/rounds.py`). `eval41` has 24 changes on the same projects whose scenarios go over a limit that their words do not name, or stay within every limit (`experiments/sets/eval41/README.md`; written by `experiments/make_eval41.py`, counted by `experiments/rounds.py`). `eval42` has 24 changes on the same projects whose scenarios go over the limit of the one who makes the calls while they name another limit (`experiments/sets/eval42/README.md`; written by `experiments/make_eval42.py`, counted by `experiments/rounds.py`). `real1` to `real5` are not written by it (`experiments/real/`) |
| `experiments/results/` | the tables of every experiment (`.md`). The raw runs behind them (`.json`, 1.4 GB) are on no branch, so a clone does not fetch them: `bash experiments/large_files.sh load` does |
| `experiments/large_files.sh` | fetches the files that are too large for the history, or saves new ones: the raw runs, and the zip files of `docs/management/`. They are on GitHub on a ref of their own, `refs/data/large-files` |
| `experiments/evaluate.py` | runs and scores the evaluation; re-scores saved runs without a GPU |
| `experiments/two_models.py` | puts two saved results on the same set into one table: two models, or the code before a step and with it |
| `experiments/real/` | the trial on a real OpenSpec project: each archived change next to the specs before it, from the git history; and the real changes with a conflict planted in them |
| `experiments/agents/` | speccheck on a real project of an agent system, TestingTheAgents: how it is run, the script that puts its reports into one table, and the script that reads the names and connections of its catalog off the code (`catalog.py`) |
| `experiments/TestingAgents/` | the newest check of the four changes of that project: for each change its rules in one text, the documents it was checked in, the model's answers, what the check against the code asked, and the report; and the catalog of the application's code that the check used. Its README says where the rules come from, how the documents hang together, and which finding is which of the authors' reasons |
| `docs/handover/` | three notes for whoever takes the work over: where it stands, what is open, the working rules |
| `experiments/stability.py`, `fact_threshold.py` | the earlier experiments |
| `experiments/examples/` | saved runs referred to above and in research_log.md |
| `docs/management/` | a paper and a slide deck about the project, with their LaTeX sources, the evidence files behind their numbers, two snapshots of the source they describe, and the packaged editions (`speccheck-management-*.zip`, about 60 MB each). The zip files come with `experiments/large_files.sh load`. Start with its own README |

## Licence

speccheck is under the MIT licence ([LICENSE](LICENSE)). Two folders hold
texts of other projects, which stay under their own terms:
`experiments/sets/real1` to `real5` are changes from the OpenSpec repository
(`LICENSE-OpenSpec` in each folder), and `experiments/TestingAgents/` holds
the specs of TestingTheAgents and a catalog of its code, which quotes the
code's comments.
