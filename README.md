# speccheck: a minimal Kiro-style requirements checker

speccheck reads a requirements document written in plain language and reports
what is wrong with it: requirements that contradict each other (*conflicts*),
situations that no requirement covers (*gaps*), sentences that can be read in
two ways (*ambiguities*), and consequences the author may not have intended
(*scenarios*). Every finding is given in plain language, with two choices:
"A) keep as-is" or "B) change".

**To run it**, [QUICKSTART.md](QUICKSTART.md) goes from a clone to a report
on your own specs. **To understand it**, [GUIDE.md](GUIDE.md) explains the
ideas of this page one at a time, each from an example, with diagrams.

It follows the formal part of
[Kiro's requirements analysis](https://kiro.dev/blog/deep-spec-analysis/). A
language model turns the spec into logic, the Z3 solver checks the logic, and
the model puts the results back into words:

```
spec text ──formalize.py──► formal.json ──checks.py──► findings.json ──explain.py──► report.md
             LLM + Z3                     Z3 only                      LLM
```

Z3 does the proving, and no language model is involved in that. Z3 can
answer one kind of question: "is there a situation in which all these formulas
hold?" Either it shows such a situation, or it proves that none exists.

It also checks a *change* of an
[OpenSpec](https://github.com/Fission-AI/OpenSpec) project. There the specs
are files under `openspec/specs/`, and a change is a folder under
`openspec/changes/` that says which requirements it adds, rewrites or
removes. speccheck applies the change to the specs and reports what the
change breaks. As an option, it holds the change against the code of the
project as well, and reports a rule that demands what the code, as it is,
does not allow. [Run it](#run-it) shows the three ways.

Everything quoted on this page is real output, produced with Qwen3.8-27B-FP8
on vLLM.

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
 "description": "The inventory for the submitted order is available."}
```

`sort` is the kind of value, here true or false. `event` says whether the
symbol is something that happens at one moment (an order is submitted) or a
state, like this one.

Then come the rules. Each requirement is translated 8 times, independently
(8 unless `--samples` sets another number), into an `antecedent` (when it
applies) and a `consequent` (what must hold then):

```json
{"id": "R2",
 "antecedent": "(and order_submitted (not inventory_available))",
 "consequent": "order_on_backorder",
 "clusters": [8]}
{"id": "R3",
 "antecedent": "true",
 "consequent": "(not order_on_backorder)",
 "clusters": [8]}
```

Our code puts the 8 translations into groups that mean the same. Two go into
the same group when Z3 proves that no situation tells them apart.
`"clusters": [8]` says that all 8 mean the same; a split such as `[5, 3]`
would show two readings (GUIDE.md 3.1).

The file also holds the *assumed facts*: common sense that no requirement
states, such as "access cannot be both granted and denied". The model
proposes them, and what most of its 8 answers agree on is kept (GUIDE.md
3.2).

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
{"type": "conflict", "rules": ["R1", "R5"], "doubted_by": ["F4"],
 "when": {"inventory_available": true, "order_canceled_and_refunded": true, "order_submitted": true}}
{"type": "gap", "quiet": true,
 "when": {"order_canceled": false, "order_canceled_and_refunded": false, "order_submitted": false}}
{"type": "scenario", "verdict": "accepted", "rules": ["R1"],
 "when": {"inventory_available": false, "order_fulfilled": true, "order_submitted": false}}
```

The first three findings are the ones the Kiro blog reports for this spec.
In the third, `quiet` marks the gap in which no event happens. In the
fourth, `verdict` says what the rules make of the situation: they allow it
(`accepted`), or they rule it out.

A conflict is looked for by making rules apply. For every rule, every pair
and every group of three rules whose conditions can hold together, Z3 is
asked whether all the rules of the spec can be obeyed there. If they
cannot, the finding names only the rules that the clash needs (GUIDE.md
2.3).

The second conflict has a mark, `doubted_by`. At the end of stage 1 the
model is asked, about every two rules that clash, whether their conditions
can hold together. For R1 and R5 all 8 answers say no: an order that is
canceled and refunded is not one that is being submitted. That answer is
saved in `formal.json` as the assumed fact F4, and stage 2 marks the
conflict as doubtful ([How sure is a finding](#how-sure-is-a-finding)). The
Kiro blog reports this conflict as a real one, so here the tool doubts a
real conflict (experiments.md 4.5).

### Stage 3: the LLM says it in plain language (`report.md`)

The model only rewords each proven finding. This is the conflict:

> **1. Conflict: Backorder Conflict**
>
> Requirement R2 states that when an order is submitted and inventory is
> unavailable, the system must place the order on backorder. However,
> Requirement R3 explicitly forbids the system from placing any order on
> backorder. In the situation where an order is submitted without available
> inventory, these two requirements directly contradict each other, making it
> impossible to satisfy both simultaneously.
>
> - **A) Keep as-is:** Keeping the requirements as written means the system
>   will face a logical error whenever an order is placed without stock, as it
>   is forced to both create and prohibit a backorder.
> - **B) Change:** Remove Requirement R3 to allow the system to place orders
>   on backorder when inventory is unavailable, or modify Requirement R2 to
>   specify a different action such as rejecting the order.
>
> *Proven:* Requirements R2, R3 cannot all be obeyed in this situation:
> - FALSE: inventory_available (The inventory for the submitted order is
>   available.)
> - TRUE: order_submitted (An order has been submitted by a customer.)

The second conflict is marked, and its last lines say why:

> **2. Conflict (doubtful: the assumed facts say this situation cannot happen): Conflict between fulfillment and refund rules**
>
> [...]
>
> *Proven:* Requirements R1, R5 cannot all be obeyed in this situation:
> - TRUE: inventory_available (The inventory for the submitted order is
>   available.)
> - TRUE: order_canceled_and_refunded (The order is in a state where it has
>   been canceled and refunded.)
> - TRUE: order_submitted (An order has been submitted by a customer.)
>
> But these assumed facts say that this situation cannot happen, so the
> conflict may be a false alarm:
> - F4: The conditions of R1 and R5 cannot both hold: An order cannot be both
>   available for fulfillment and canceled/refunded at the same time.

The gap. No event happens in it, and the title says so:

> **3. Gap (no event happens): Undefined System Behavior**
>
> The requirements do not specify what the Order System must do when no order
> has been submitted, canceled, or refunded. This finding indicates a gap in
> the specification for the initial or idle state of the system. It may be a
> false alarm if the system is simply expected to wait for an event, as no
> action is triggered in this situation.
>
> - **A) Keep as-is:** Keep the requirements as written, implying that the
>   system performs no specific actions when no orders are submitted,
>   canceled, or refunded.
> - **B) Change:** Add a requirement stating that the Order System SHALL
>   remain in an idle state and wait for an order submission or cancellation
>   event when no orders are currently being processed.

And the scenario. The solver proved it, and the model judged that it is
worth showing:

> **4. Scenario, allowed: Fulfillment without submission**
>
> The requirements allow the system to fulfill an order even when no order has
> been submitted and inventory is unavailable. This defeats the purpose of R1,
> which ties fulfillment to a submitted order with available inventory, and
> creates a logical inconsistency where a non-existent order is processed.
>
> - **A) Keep as-is:** Keep the requirements, allowing the system to fulfill
>   orders without a submission event.
> - **B) Change:** Add a requirement stating that the Order System SHALL NOT
>   fulfill any order unless an order has been submitted.

The full report is in [specs/order/report.md](specs/order/report.md).

## How sure is a finding

The title of each finding says how far to trust it. These are real titles,
from several specs: R1, R2 and R4 below are not the rules of the order
example.

| A title | What its mark means | How far to trust it |
|---|---|---|
| "Conflict: Backorder Conflict" | no mark: proven from the rules alone | a lot. It is wrong only if a rule was translated wrongly |
| "Conflict (if the assumed facts hold): ..." | proven only with an assumed fact, which the report quotes | read the quoted fact and judge it |
| "Conflict (doubtful: ...)", "Gap (doubtful: ...)" | proven, but probably an artefact of the formulas. The title names the reason, one of five (GUIDE.md 3.3) | little. On our test sets nearly all of them were false alarms |
| "Conflict (if the assumed facts hold, R2 is a special case of R1)" | the remark after the comma, only for a conflict of two rules: R2 applies only where R1 does, which the solver proves | the remark changes nothing. If R2 is an exception that its author meant, R1 lacks an "unless" |
| "Gap (depends on the reading of R4): ..." | proven with the first reading of R4, which is ambiguous; gone with its other reading (GUIDE.md 3.1) | answer the question about R4 first |
| "Conflict (found in 17 of 24 parts, ...)" | only for a project that is checked in parts: 24 parts hold all the rules of this finding, and 17 of them found it (GUIDE.md 5.2) | the more parts, the better |
| "Gap (opened by removing X1): ..." | only when a change is checked: a rule that the change removes used to cover this situation (GUIDE.md, part 5) | certain: the change left this case open |
| "Against the code: R466 requires an action the agent cannot perform" | only with `--catalog`: the rule applies, and cannot be obeyed with what the catalog says of the code. The report quotes those lines (GUIDE.md 5.3) | as far as you trust the catalog, which a model wrote: read the quoted lines |
| "Gap (no event happens): ..." | nothing happens, and no rule applies | certain, but rarely something to fix. Almost every spec has this gap, so it is shown once, after the other gaps |
| "Ambiguity: ..." | not a proof: a question to the author about a rule that has two readings | a fair question, though some are asked about clear rules, and about half of the unclear rules get no question (experiments.md 9.3) |
| "Not checked: ..." | not a finding about the spec: the requirement could not be written in logic, and took no part in the checks | nothing was found about it because nothing was looked for. Rewrite the requirement so that what it demands is one plain outcome, and run again |
| "Scenario, allowed: ...", "Scenario, ruled out: ..." | proven: the rules allow this situation, or make it impossible | the proof is certain. Which scenarios are shown is the model's choice, and whether one is a problem is for you to decide |

Three things hold for every finding:

- **A finding is a proof about `formal.json`, not about what you meant.**
  If the model mistranslates a rule, the solver proves something about the
  wrong formula. When a finding looks wrong, open `formal.json` and read
  how that rule was translated.
- **An assumed fact can be wrong** although most answers state it. The
  report quotes every one that a finding needs, so that you can judge it.
- **There is no time in the logic**: "then", "after" and "until" are not
  modelled.

A condition can leave a number open ("a batch of 1 up to 30 blanks"). A
conflict may then hold for one value only, and its *Proven* lines say so:
"This is the largest value they allow, 30; with other values the
requirements may be obeyed." (GUIDE.md 5.1)

What the tool does not find, each with an example and its size, is section 9
of [experiments.md](experiments.md).

## What can go wrong, and what the tool does about it

A proof is only as good as the translation it starts from, so most of the
project deals with what can go wrong there:

| What goes wrong | What speccheck does about it | More |
|---|---|---|
| a sentence has two meanings, and the model picks one | it looks for a second reading and, if the words do not decide, reports an *ambiguity* | GUIDE.md 3.1 |
| the list of symbols has several for one thing, or none for what a rule demands | where the 8 translations differ only in the symbols they use, of those that more than half of them imply, the one that says most is taken; a rule that could not be written is read a second time | GUIDE.md 3.1 |
| two rules say opposite things in different words | the model proposes *assumed facts* ("access cannot be both granted and denied"); what most answers agree on is used: it can add a conflict, and never hides one | GUIDE.md 3.2 |
| a contradiction needs a step that no rule states: one rule demands "an earlier call of `ask_manager` was approved", another applies "when a call of `ask_manager` is made", and nothing says that an approved call was made | the model is asked whether the words of the first rule say so. A yes of most answers is an assumed fact | GUIDE.md 5.1 |
| the logic has no time, and a formula can say more than the words of its rule, so some proven conflicts are not real | they are marked *doubtful*, not hidden. For two rules that clash, the model is asked whether their conditions can hold together, and whether the two clash as they are written | GUIDE.md 3.3 |
| the spec is about the runs of an agent that calls tools: rules about a whole run, examples next to rules, hundreds of scenarios | you say so with two options (`--whole-run`, `--examples`), and a project with more than 100 scenarios is checked in parts | GUIDE.md 5.1, 5.2 |
| a change demands what no spec forbids and the code does not allow: "the seo agent publishes the page itself", where that agent has no tool that publishes | with `--catalog`, each rule of the change is held against a *catalog* of the code: its names, how they are connected, and what its comments say | GUIDE.md 5.3 |

## Run it

There are three ways, and each one adds to the one before:

```mermaid
flowchart TD
    SP["a spec"] -- "1. python -m speccheck SPEC" --> ST
    CH["an OpenSpec change,<br/>and the specs that exist"] -- "2. ... --change DIR<br/>the change is applied to the specs" --> ST
    ST["stage 1: the model translates<br/>stage 2: Z3 proves<br/>stage 3: the model rewords"]
    ST -- "the findings" --> R["report.md"]
    ST -- "the rules of the change,<br/>as formulas" --> K
    CAT["a catalog of the code"] -- "3. ... --change DIR<br/>--catalog FILE" --> K
    K["each rule of the change against the catalog:<br/>the model reads, Z3 proves"]
    K -- "the findings<br/>Against the code" --> R
```

| Way | Command | What the report holds |
|---|---|---|
| 1. a spec | `python -m speccheck path/to/spec.md --base-url URL` | the findings about the spec |
| 2. a change | `python -m speccheck --change path/to/openspec/changes/NAME --base-url URL` | all the specs are checked with the change applied; shown are the findings with a rule of the change |
| 3. a change against the code | the same, with `--catalog path/to/catalog.json` | also the rules of the change that the code, as it is, does not allow |

In an OpenSpec file each `#### Scenario` block is one rule. speccheck labels
them R1, R2, ... over the whole project, and the report of a change ends
with a table that says which block each label is. (The finding called
*scenario* is another thing.)

[QUICKSTART.md](QUICKSTART.md) has the way from a clone to a report: the
install, two examples that need no GPU, what a model server must offer, how
to use a hosted model of OpenAI in its place, the commands for your own
specs, and how long a check takes.
[commands.md](commands.md) has every other command: the model on our
cluster, the LLM review of the text (`--review`, off by default), the
catalog of a project's code, the evaluations, and the real project.

The output is written next to the spec, or into `--out`:

| File | Content |
|---|---|
| `formal.json` | the spec as logic: symbols, assumed facts, rules |
| `findings.json` | what the solver proved, with its wording |
| `report.md` | the same, in plain language (also printed) |
| `usage.json` | what the check asked of the model: requests, tokens, seconds |
| `merged.md` | only with `--change`: the specs with the change applied, every scenario labelled |
| `parts/` | only for a project that is checked in parts: the document and the formal model of each part |
| `code_rules.json` | only with `--catalog`: for each rule of the change the names of the catalog it is about, what the code says about them, and the verdict |
| `refined.md` | only with `--review`: the rules with the notes of the model's review |

## Where the project stands

| Tested on | Found, of what was planted or known | False findings |
|---|---|---|
| the two examples of the Kiro blog | what the blog finds, on both | |
| changes that we wrote for projects about an assistant that calls tools, some with a contradiction planted and some that should give nothing: two sets (`eval32`, `eval33`) | 57 of 60 and 52 of 60 planted contradictions | no conflict on a change that should give nothing |
| real OpenSpec changes, a contradiction planted in each | the planted one, in 46 of 52 runs | of 20 reported conflicts that nobody planted, which we read, none is a real contradiction |
| changes that we wrote for three projects, held against their code (`--catalog`): five sets, 620 runs | a demand that the code does not allow, in 348 of 360 runs | a finding on a change that the code allows, in 9 of 260 runs |
| a real project of an agent system, [TestingTheAgents](https://github.com/unibuc-cs/TestingTheAgents), whose authors give four reasons why one of its changes cannot be built | all four in one run, and three of the four in a second run | 3 of the 9 findings on that change, each in 1 or 2 of its 24 parts; nothing on the three changes that can be built |

On real OpenSpec specs one rule in five or six is of no use to the checks:
it gets no agreed translation, or one that demands nothing (experiments.md
9.6). Every number is from one local model, Qwen3.8, which does every step;
the prompts were written with it. The check of the real project is in
[experiments/TestingAgents/](experiments/TestingAgents/): the rules, the
documents, the catalog, the model's answers and the reports.

Each experiment behind these rows has a row in [research.md](research.md).
What was tried to get there, what failed, and what the tool cannot do is in
[experiments.md](experiments.md).

## Read next

| Read | For |
|---|---|
| [QUICKSTART.md](QUICKSTART.md) | to try it: install, see it work without a GPU, connect a model, check your own specs |
| [GUIDE.md](GUIDE.md) | how it works: every mechanism once, from an example, in small steps. Start here if you are new |
| [commands.md](commands.md) | every command on one page, also those of our own work: the model on our cluster, the other options, the evaluations, the real project |
| [experiments.md](experiments.md) | everything that was tried: a row for each idea that stayed, one line for each that did not, and the known limits. Look here before you change the tool |
| [plan.md](plan.md) | what is next, the exact rule behind each decision, the data formats |
| [research.md](research.md), [research_issues.md](research_issues.md) | for a paper or a talk: the test sets and the experiments; the problems in plain words |
| [research_log.md](research_log.md) | the archive: the experiments of what stayed, in detail. Not needed to understand the project |

## Files

The package comes first, in the order to read it. GUIDE.md, part 7, says
what to look for in each of its files.

| File | What it does |
|---|---|
| `speccheck/llm.py` | the one place that calls the model, on a local server or at OpenAI (answers forced into a JSON schema) |
| `speccheck/logic.py` | symbols to Z3 variables, formula parsing, solver questions |
| `speccheck/formalize.py` | stage 1: read, sample, cluster, vote, facts, links |
| `speccheck/probe.py` | stage 1, step 6: the questions to the model about concrete situations and about two rules |
| `speccheck/checks.py` | stage 2: conflicts, gaps, scenarios; which findings are doubtful, and which depend on a reading |
| `speccheck/explain.py` | stage 3: wording, the scenario judge, the Markdown report |
| `speccheck/cli.py` | runs the three stages |
| `speccheck/change.py` | for `--change`: applies an OpenSpec change to the specs, labels the scenarios, selects the findings about the change; splits a large project into parts and puts their findings together |
| `speccheck/catalog.py` | writes the facts of a catalog of a project's code, and keeps them when the code changes |
| `speccheck/code_check.py` | for `--change --catalog`: holds each rule of a change against the catalog |
| `speccheck/refine.py` | optional LLM review, off by default |
| `experiments/slurm/` | start the vLLM server of the model: `serve.sbatch` on the cluster, through the queue; `serve_direct.sh` directly on a machine with free GPUs |
| `specs/` | the three small specs the prompts were developed on, each with its saved output, and `auth_change`, a small OpenSpec project with a change |
| `tests/` | 221 tests of everything that needs no LLM. Among them are the 13 saved examples that this page and GUIDE.md quote |
| `experiments/sets/` | the evaluation sets. Its README says what each set plants |
| `experiments/make_eval*.py`, `experiments/set_writer.py` | write the sets, without an LLM |
| `experiments/evaluate.py`, `experiments/eval35.py`, `experiments/rounds.py` | run and score an evaluation, and score saved runs again without a GPU (commands.md, section 8) |
| `experiments/compare_samples.py` | every set checked with 8 answers to every question and with 4 (`--samples`), side by side |
| `experiments/results/` | the tables of every experiment (`.md`). The raw runs behind them (`.json`, 1.7 GB) are on no branch, so a clone does not fetch them: `bash experiments/large_files.sh load` does |
| `experiments/large_files.sh` | fetches the files that are too large for the history, or saves new ones: the raw runs, and the zip files of `docs/management/` |
| `experiments/real/` | the trial on a real OpenSpec project: each archived change next to the specs before it, and the real changes with a conflict planted in them |
| `experiments/agents/` | speccheck on TestingTheAgents: how it is run, the script that puts its reports into one table, and the script that reads the names and connections of its catalog off the code |
| `experiments/TestingAgents/` | the newest check of the four changes of that project, with the catalog that it used. Its README says which finding is which of the authors' reasons |
| `experiments/stability.py` | the first experiments (E1 to E3) |
| `experiments/examples/` | saved runs that this page, GUIDE.md and research_log.md refer to |
| `docs/handover/` | three notes for whoever takes the work over: what to read first and the working rules, the state and where the data is, what is measured and what is open |
| `docs/management/` | a paper and a slide deck about the project, with their sources. Start with its own README |

## Licence

speccheck is under the MIT licence ([LICENSE](LICENSE)). Two folders hold
texts of other projects, which stay under their own terms:
`experiments/sets/real1` to `real5` are changes from the OpenSpec repository
(`LICENSE-OpenSpec` in each folder), and `experiments/TestingAgents/` holds
the specs of TestingTheAgents and a catalog of its code, which quotes the
code's comments.
