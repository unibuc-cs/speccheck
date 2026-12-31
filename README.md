# speccheck: a minimal Kiro-style requirements checker

speccheck reads a requirements document written in plain language and tells
you what's wrong with it:

- requirements that contradict each other (*conflicts*)
- situations that no requirement covers (*gaps*)
- sentences you can read in two ways (*ambiguities*)
- consequences the author may not have intended (*scenarios*)

Each finding comes in plain language, with two choices: "A) keep as-is" or
"B) change".

**To run it**, follow [QUICKSTART.md](QUICKSTART.md). It takes you from a
clone to a report on your own specs. **To understand it**, read
[GUIDE.md](GUIDE.md). It explains the ideas on this page one at a time, each
from an example, with diagrams.

It follows the formal part of
[Kiro's requirements analysis](https://kiro.dev/blog/deep-spec-analysis/). A
language model turns the spec into logic, the Z3 solver checks the logic, and
the model puts the results back into words:

```
spec text ──formalize.py──► formal.json ──checks.py──► findings.json ──explain.py──► report.md
             LLM + Z3                     Z3 only                      LLM
```

Z3 does the proving, with no language model involved. It answers one kind
of question: "is there a situation in which all these formulas hold?" Either
it shows you such a situation, or it proves there's none.

speccheck also checks a *change* to an
[OpenSpec](https://github.com/Fission-AI/OpenSpec) project. There, the specs
are files under `openspec/specs/`, and a change is a folder under
`openspec/changes/` that says which requirements it adds, rewrites or
removes. speccheck applies the change to the specs and reports what the
change breaks. With one more option, it also holds the change against the
project's code, and reports any rule that demands something the code, as it
is, doesn't allow. [Run it](#run-it) shows the three ways to use it.

Everything quoted on this page is real output from Qwen3.8-27B-FP8 on vLLM.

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

Then come the rules. The model translates each requirement 8 times,
independently (`--samples` changes that number). Each translation has an
`antecedent`, when the rule applies, and a `consequent`, what must hold then:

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

Our code then sorts the 8 translations into groups that mean the same. Two
land in the same group when Z3 proves that no situation tells them apart.
`"clusters": [8]` says all 8 mean the same. A split such as `[5, 3]` would
show two readings (GUIDE.md 3.1).

The file also holds the *assumed facts*: common sense that no requirement
states, such as "access cannot be both granted and denied". The model
proposes them in 8 answers, and the tool keeps what most of the answers agree
on (GUIDE.md 3.2).

### Stage 2: Z3 checks the logic (`findings.json`)

There's no LLM in this stage. Our code asks Z3 for three kinds of situation.
Here they are for the order spec:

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

speccheck looks for a gap once for each event the rules react to: "is there a
situation in which an order is submitted and no rule applies?" Here every
event is covered. The only gap left is the one where nothing happens at all.
That one rarely needs fixing, because a system normally just waits then. The
report marks it "no event happens".

A gap and a scenario aren't the same thing. In a gap, the spec says nothing
about the situation. In a scenario, the spec does decide: it allows the
situation, or makes it impossible. It just may not decide the way the author
meant.

Here's what `checks.py` writes. The field `when` is the situation Z3 found:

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
In the third, `quiet` marks the gap where no event happens. In the fourth,
`verdict` says what the rules make of the situation: they allow it
(`accepted`), or they rule it out.

To find a conflict, speccheck makes rules apply. It takes every rule, every
pair and every group of three rules whose conditions can hold together, and
asks Z3 whether all the rules of the spec can be obeyed there. If they
can't, the finding names only the rules that the clash needs (GUIDE.md
2.3).

The second conflict carries a mark, `doubted_by`. At the end of stage 1, the
tool asks the model about every two rules that clash: can their conditions
hold together? For R1 and R5, all 8 answers say no: an order that's canceled
and refunded isn't one that's being submitted. That answer goes into
`formal.json` as the assumed fact F4, and stage 2 marks the conflict as
doubtful ([How sure is a finding](#how-sure-is-a-finding)). The Kiro blog
calls this conflict a real one, so here the tool doubts a real conflict
(experiments.md 4.5).

### Stage 3: the LLM says it in plain language (`report.md`)

The model only rewords each proven finding. Here's the conflict:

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

The second conflict is marked as doubtful, and its last lines say why:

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

Then the gap. No event happens in it, and the title says so:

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

And the scenario. The solver proved it, and the model judged it worth
showing:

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

The title of each finding tells you how far to trust it. These are real
titles from several specs, so R1, R2 and R4 below aren't the rules of the
order example.

| A title | What its mark means | How far to trust it |
|---|---|---|
| "Conflict: Backorder Conflict" | no mark: proven from the rules alone | a lot. It's wrong only if a rule was mistranslated |
| "Conflict (if the assumed facts hold): ..." | proven only with an assumed fact, which the report quotes | read the quoted fact and judge it |
| "Conflict (doubtful: ...)", "Gap (doubtful: ...)" | proven, but probably an artefact of the formulas. The title names the reason, one of five (GUIDE.md 3.3) | not much. On our test sets nearly all were false alarms |
| "Conflict (if the assumed facts hold, R2 is a special case of R1)" | the remark after the comma, only on a conflict of two rules: the solver proves that R2 applies only where R1 does | the remark changes nothing. If the author meant R2 as an exception, R1 is missing an "unless" |
| "Gap (depends on the reading of R4): ..." | R4 is ambiguous. The gap is proven with its first reading, and gone with the other (GUIDE.md 3.1) | answer the question about R4 first |
| "Conflict (found in 17 of 24 parts, ...)" | only for a project checked in parts: 24 parts hold all the rules of this finding, and 17 of them found it (GUIDE.md 5.2) | the more parts, the better |
| "Gap (opened by removing X1): ..." | only when you check a change: a rule that the change removes used to cover this situation (GUIDE.md, part 5) | certain: the change left this case open |
| "Against the code: R466 requires an action the agent cannot perform" | only with `--catalog`: the rule applies, and given what the catalog says about the code, it can't be obeyed. The report quotes those lines (GUIDE.md 5.3) | as far as you trust the catalog, which a model wrote. Read the quoted lines |
| "Gap (no event happens): ..." | nothing happens, and no rule applies | certain, but rarely worth fixing. Almost every spec has this gap, so the report shows it once, after the other gaps |
| "Ambiguity: ..." | not a proof: a question to the author about a rule with two readings | a fair question. But some come up about clear rules, and about half of the unclear rules get none (experiments.md 9.3) |
| "Not checked: ..." | not a finding about the spec: the requirement couldn't be written in logic, so it took no part in the checks | nothing was found because nothing was looked for. Rewrite the requirement so it demands one plain outcome, and run again |
| "Scenario, allowed: ...", "Scenario, ruled out: ..." | proven: the rules allow this situation, or make it impossible | the proof is certain. The model picks which scenarios to show, and you decide whether one is a problem |

Three things hold for every finding:

- **A finding is a proof about `formal.json`, not about what you meant.**
  If the model mistranslates a rule, the solver proves something about the
  wrong formula. When a finding looks wrong, open `formal.json` and see how
  the model translated that rule.
- **An assumed fact can be wrong**, even when most answers state it. The
  report quotes every one a finding needs, so you can judge it.
- **There's little time in the logic.** A situation is one moment, or with
  `--whole-run` one run, in which the order of two things is a fact of its
  own (GUIDE.md 5.1). An order said in other words can still be lost:
  "`temper_blade` must already have succeeded in the run" was read as
  "`temper_blade` succeeded" in 5 runs of 5. experiments.md 9.41 tells the
  two solutions we measured, and what each got. "Until", "within" and
  "for 5 minutes" aren't modelled.

A condition can leave a number open ("a batch of 1 up to 30 blanks"). A
conflict may then hold for just one value, and its *Proven* lines say so:
"This is the largest value they allow, 30; with other values the
requirements may be obeyed." (GUIDE.md 5.1)

A rule that gives a value as an example ("WHEN a change name like
`add-user-auth` is validated") is checked for that value alone, and it's
often put to you as an ambiguity, because the logic can't say "any name of
that form". We tried leaving that question out, and it also lost fair ones:
"a room such as a double room" can mean any room. experiments.md 9.42 has
the numbers.

A document of more than about 7,500 tokens, some 95 scenarios, needs a model
server with a wider window than QUICKSTART.md's 32768: we used
`--max-model-len 65536`. From about 160 scenarios in one document on, a
check often ends without a report, or its first step lists too few names: in
parts of 188 to 235 scenarios, 42% of the rules got no agreed translation.
And the solver can be slow on a long part, though the length doesn't tell
how slow. Of 97 parts of 161 to 235 scenarios that we timed, 74 need less
than 6 hours, some only minutes, and 6 more than a day. One more would take
about 13 days. The solver takes several parts at the same time (`--jobs`),
so a check waits for its slowest part: a project of 58 parts with about 104
scenarios in each is solved in 73 minutes, where one part after the other
took 17 hours. A large project is checked in parts, but the spec files that
a change touches are in every part, however long they are. experiments.md
9.43 has the numbers.

For what the tool doesn't find, each with an example and its size, see
section 9 of [experiments.md](experiments.md).

## What can go wrong, and what the tool does about it

A proof is only as good as the translation it starts from. That's why most
of the project deals with what can go wrong there:

| What goes wrong | What speccheck does about it | More |
|---|---|---|
| a sentence has two meanings, and the model picks one | it looks for a second reading. If the words don't decide, it reports an *ambiguity* | GUIDE.md 3.1 |
| the list of symbols has several for one thing, or none for what a rule demands | if the 8 translations differ only in their symbols, it looks at those that more than half of the 8 imply, and takes the one that says the most. A rule that couldn't be written gets read a second time | GUIDE.md 3.1 |
| two rules say opposite things in different words | the model proposes *assumed facts* ("access cannot be both granted and denied"), and the tool uses what most answers agree on. Such a fact can add a conflict, but never hides one | GUIDE.md 3.2 |
| a contradiction needs a step that no rule states: one rule demands "an earlier call of `ask_manager` was approved", another applies "when a call of `ask_manager` is made", and nothing says an approved call was made | the tool asks the model whether the first rule's words say so. If most answers say yes, that's an assumed fact | GUIDE.md 5.1 |
| the logic has little time, and a formula can say more than its rule's words, so some proven conflicts aren't real | they're marked *doubtful*, not hidden. For two rules that clash, the tool asks the model whether their conditions can hold together, and whether the two clash as written | GUIDE.md 3.3 |
| the spec is about the runs of an agent that calls tools: rules about a whole run, examples next to rules, hundreds of scenarios | you say so with two options (`--whole-run`, `--examples`). A project with more than 100 scenarios is checked in parts | GUIDE.md 5.1, 5.2 |
| a change demands something no spec forbids and the code doesn't allow: "the seo agent publishes the page itself", when that agent has no tool that publishes | with `--catalog`, the tool holds each rule of the change against a *catalog* of the code: its names, how they're connected, and what its comments say | GUIDE.md 5.3 |

## Run it

There are three ways to run it, and each one builds on the one before:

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
| 2. a change | `python -m speccheck --change path/to/openspec/changes/NAME --base-url URL` | every spec, checked with the change applied. You see the findings that involve a rule of the change |
| 3. a change against the code | the same, with `--catalog path/to/catalog.json` | also the rules of the change that the code, as it is, doesn't allow |

In an OpenSpec file, each `#### Scenario` block is one rule. speccheck labels
them R1, R2, ... across the whole project, and the report on a change ends
with a table that says which block each label is. (The finding called
*scenario* is something else.)

[QUICKSTART.md](QUICKSTART.md) takes you from a clone to a report. It covers
the install, two examples that need no GPU, what a model server must offer,
and how to use a hosted OpenAI model instead. It also has the commands for
your own specs, and how long a check takes.
[commands.md](commands.md) has every other command: the model on our
cluster, the LLM review of the text (`--review`, off by default), the
catalog of a project's code, the evaluations, and the real project.

The tool writes its output next to the spec, or into `--out`:

| File | Content |
|---|---|
| `formal.json` | the spec as logic: symbols, assumed facts, rules |
| `findings.json` | what the solver proved, with its wording |
| `report.md` | the same, in plain language (also printed) |
| `usage.json` | what the check asked of the model: requests, tokens, seconds |
| `merged.md` | only with `--change`: the specs with the change applied, every scenario labelled |
| `parts/` | only for a project checked in parts: the document and the formal model of each part |
| `code_rules.json` | only with `--catalog`: for each rule of the change, the catalog names it's about, what the code says about them, and the verdict |
| `refined.md` | only with `--review`: the rules, with the model's review notes |

## Where the project stands

| Tested on | Found, of what was planted or known | False findings |
|---|---|---|
| the Kiro blog's two examples | what the blog finds, on both | |
| changes we wrote for projects about tool-calling assistants, in two sets (`eval32`, `eval33`): some with a planted contradiction, some that should give nothing | 57 of 60 and 52 of 60 planted contradictions | no conflict on a change that should give nothing |
| changes we wrote that disagree with a rule only on the order of two calls in a run, in two sets (`eval43`; `eval44`, with the orders in other words) | 39 of 60 and 30 of 60 planted contradictions; where the earlier call comes once, after the other, 17 and 10 of 20. On `eval44` the tool found as many before the order of two things was a fact of its own | a conflict on a change that should give nothing in 1 of 120 runs |
| real OpenSpec changes, a contradiction planted in each | the planted one, in 46 of 52 runs | we read the 20 reported conflicts that nobody planted: none is a real contradiction |
| changes we wrote for three projects, held against their code (`--catalog`): five sets, 620 runs | a demand the code doesn't allow, in 348 of 360 runs | a finding on a change the code allows, in 9 of 260 runs |
| a real project, an agent system: [TestingTheAgents](https://github.com/unibuc-cs/TestingTheAgents). Its authors give four reasons why one of its changes can't be built | all four in one run, three of the four in a second run | 3 of the 9 findings on that change, each in 1 or 2 of its 24 parts. Nothing on the three changes that can be built |
| a second real project of that kind, [mas-pipeline](https://github.com/CodingCodingK/mas-pipeline), which we hadn't read: the tool was frozen before it ran there. 72 spec files and 50 changes. A contradiction of ours planted in each of 41 changes and checked twice; 24 chosen changes checked in full, 23 of them with a report | the planted one, in 51 of 82 runs. The full checks with a report hold 23 of the 25 real contradictions that we listed by reading before any run: 4 are reported as a plain conflict, 1 is inside a larger conflict, 3 are reported but marked doubtful, 12 are put to the author as an unclear rule, and 3 are missed | the other 287 conflicts of all these runs that aren't marked doubtful, each read: none is a real contradiction. A full check of a late change also has up to 236 conflicts marked doubtful. 11 changes held against the code of their time: 2 findings, both wrong |

On real OpenSpec specs, one rule in five or six is of no use to the checks:
it gets no agreed translation, or one that demands nothing (experiments.md
9.6). Every number comes from one local model, Qwen3.8, which does every
step. We wrote the prompts with it, too. The check of the real project is in
[experiments/TestingAgents/](experiments/TestingAgents/): the rules, the
documents, the catalog, the model's answers and the reports.

The second real project is in [research_log.md](research_log.md), entries
E62 and E63. 21 of its 24 full checks gave a report while the solver took
one part after the other. With the parts side by side (`--jobs`), two more
did: one after 10 hours, and one after 37.5, past the 36 hours we'd set. The
last was stopped at 36 hours, as one of its 58 parts would take about 13
days in the solver (experiments.md 9.43).

Each experiment behind these rows has a row in [research.md](research.md).
What we tried to get here, what failed, and what the tool can't do are in
[experiments.md](experiments.md).

## Read next

| Read | For |
|---|---|
| [QUICKSTART.md](QUICKSTART.md) | to try it: install, see it work without a GPU, connect a model, check your own specs |
| [GUIDE.md](GUIDE.md) | how it works: every mechanism once, from an example, in small steps. Start here if you're new |
| [commands.md](commands.md) | every command on one page, including the ones for our own work: the model on our cluster, the other options, the evaluations, the real project |
| [experiments.md](experiments.md) | everything we tried: a row for each idea that stayed, one line for each that didn't, and the known limits. Look here before you change the tool |
| [plan.md](plan.md) | what's next, the exact rule behind each decision, the data formats |
| [research.md](research.md), [research_issues.md](research_issues.md) | for a paper or a talk: the test sets and the experiments, and the problems in plain words |
| [research_log.md](research_log.md) | the archive: the experiments behind what stayed, in detail. You don't need it to understand the project |

## Files

The package comes first, in the order we'd read it. GUIDE.md, part 7, says
what to look for in each of its files.

| File | What it does |
|---|---|
| `speccheck/llm.py` | the one place that calls the model, on a local server or at OpenAI (answers forced into a JSON schema) |
| `speccheck/logic.py` | symbols to Z3 variables, formula parsing, solver questions |
| `speccheck/formalize.py` | stage 1: read, sample, cluster, vote, facts, links |
| `speccheck/probe.py` | stage 1, step 6: the questions to the model about concrete situations and about two rules |
| `speccheck/checks.py` | stage 2: conflicts, gaps, scenarios. Also which findings are doubtful, and which depend on a reading |
| `speccheck/explain.py` | stage 3: wording, the scenario judge, the Markdown report |
| `speccheck/cli.py` | runs the three stages |
| `speccheck/change.py` | for `--change`: applies an OpenSpec change to the specs, labels the scenarios and picks the findings about the change. It also splits a large project into parts and puts their findings together |
| `speccheck/catalog.py` | writes the facts of a catalog of a project's code, and keeps them when the code changes |
| `speccheck/code_check.py` | for `--change --catalog`: holds each rule of a change against the catalog |
| `speccheck/refine.py` | optional LLM review, off by default |
| `experiments/slurm/` | start the model's vLLM server: `serve.sbatch` on the cluster, through the queue, and `serve_direct.sh` straight on a machine with free GPUs |
| `specs/` | the three small specs we developed the prompts on, each with its saved output, and `auth_change`, a small OpenSpec project with a change |
| `tests/` | 225 tests of everything that needs no LLM, including the 13 saved examples that this page and GUIDE.md quote |
| `experiments/sets/` | the evaluation sets. Its README says what each set plants |
| `experiments/make_eval*.py`, `experiments/set_writer.py` | write the sets, without an LLM |
| `experiments/evaluate.py`, `experiments/eval35.py`, `experiments/rounds.py` | run and score an evaluation, and re-score saved runs without a GPU (commands.md, section 8) |
| `experiments/compare_samples.py` | every set checked with 8 answers to every question and with 4 (`--samples`), side by side |
| `experiments/results/` | the tables of every experiment (`.md`). The raw runs behind them (`.json`, 2 GB) aren't on any branch, so a clone doesn't fetch them. `bash experiments/large_files.sh load` does |
| `experiments/large_files.sh` | fetches the files that are too large for the history, or saves new ones: the raw runs, and the zip files of `docs/management/` |
| `experiments/real/` | the trial on a real OpenSpec project: each archived change next to the specs before it, and the real changes with a conflict planted in them. Also the scripts for the second real agent system, mas-pipeline (commands.md, section 10) |
| `experiments/agents/` | speccheck on TestingTheAgents: how it's run, the script that puts its reports into one table, and the script that reads the names and connections of its catalog off the code |
| `experiments/TestingAgents/` | the latest check of that project's four changes, with the catalog it used. Its README says which finding is which of the authors' reasons |
| `experiments/stability.py` | the first experiments (E1 to E3) |
| `experiments/examples/` | saved runs that this page, GUIDE.md and research_log.md refer to |
| `docs/handover/` | three notes for whoever takes over the work: what to read first and the working rules, the state and where the data is, what's measured and what's open |
| `docs/management/` | a paper and a slide deck about the project, with their sources. Start with its own README |

## Licence

speccheck is under the MIT licence ([LICENSE](LICENSE)). Texts from other
projects stay under their own terms:

- `experiments/sets/real1` to `real5` are changes from the OpenSpec
  repository (`LICENSE-OpenSpec` in each folder).
- `experiments/TestingAgents/` holds the specs of TestingTheAgents and a
  catalog of its code, which quotes the code's comments.
- The raw runs of E62 and E63 (`experiments/results/E62_*.json` and
  `E63_full.json`, which `bash experiments/large_files.sh load` fetches)
  hold the specs of mas-pipeline, under its MIT licence: each file has it
  as `LICENSE-mas-pipeline`.
  `experiments/real/mas_pipeline_listed.json` and `mas_pipeline_read.json`
  quote some of its scenarios.
