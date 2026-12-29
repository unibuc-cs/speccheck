# speccheck: a guided tour


| Part | What it covers |
|---|---|
| [0](#0-the-whole-project-on-one-screen) | the whole project on one screen |
| [1](#1-background) | how to read a formula, and what the Z3 solver does |
| [2](#2-the-basic-pipeline-on-one-small-spec) | the basic pipeline, step by step on a spec of five rules |
| [3](#3-three-ways-the-translation-goes-wrong-and-the-three-repairs) | the three things that go wrong, and the repair for each |
| [4](#4-how-sure-is-a-finding) | how much to trust a finding |
| [5](#5-checking-a-change-against-the-specs-that-exist) | checking a change to existing specs (OpenSpec), and checking a change against its project's code |
| [6](#6-how-we-measure-and-where-the-results-are) | how we measure, and where the results live |
| [7](#7-what-to-open-next) | what to run and read, in order, and a small glossary |

---

## 0. The whole project on one screen

Requirements are written in plain language, and plain language lets mistakes
slip through. Three kinds matter here:

- Two requirements contradict each other. One says "place the order on
  backorder", another says "never backorder".
- A case is left out. Nothing says what should happen when no order was
  submitted.
- A sentence can be read two ways. Does "reaches 5" mean exactly 5, or 5 or
  more?

Usually nobody notices until the code is written. The
[Kiro blog](https://kiro.dev/blog/deep-spec-analysis/) describes a way to catch
these mistakes earlier: a language model translates the requirements into
logic, and a solver *proves* what's wrong with that logic. We rebuilt that
idea as a small prototype, to understand how it works and to measure how well
it does.

The tool is called `speccheck`, and it works in three stages:

```mermaid
flowchart LR
    A["requirements.md<br/>plain language"]
    B["formal.json<br/>the spec as logic"]
    C["findings.json<br/>what was proven"]
    D["report.md<br/>plain language"]
    A -- "stage 1: the LLM translates<br/>formalize.py" --> B
    B -- "stage 2: Z3 proves<br/>checks.py" --> C
    C -- "stage 3: the LLM rewords<br/>explain.py" --> D
```

Three parties do the work, and it helps to keep them apart:

| Who | What it does | Can it be wrong? |
|---|---|---|
| the LLM | translates the text into logic (stage 1) and puts the results into words (stage 3) | yes |
| Z3, the solver | proves every conflict, gap and scenario (stage 2) | no, not about the formulas it was given |
| our Python code | decides which questions to ask Z3, and does the counting and voting | it's tested, but not formally proven :) |

That table is the main idea of the whole project. Z3 never makes a mistake
about the formulas it's given. But a language model wrote those formulas, and
language models do make mistakes. So most of the work, and most of the code,
deals with one question: can we trust the translation, and when we can't, do
we say so clearly?

The same tool also checks a *change* against specs that already exist, which
is how OpenSpec projects work. That's part 5.

For a sense of size: speccheck is about 6,200 lines of Python, four in ten of
them comments and prompts. It runs on one local model (Qwen3.8, 27B). We've
measured it on more than 400 versions of small specs and more than 500
changes. Each of them is either clean or has a defect we put in on purpose, a
*planted* defect. Part 6 explains how we measure and where the results are.

---

## 1. Background

### 1.1 How to read a formula

The formulas are written in a notation called SMT-LIB. It looks odd at first,
because the operator comes first, inside the parentheses:

| You see | Read it as |
|---|---|
| `(and a b)` | a and b |
| `(not a)` | not a |
| `(=> a b)` | if a then b |
| `(= x 5)` , `(>= x 5)` | x is 5 , x is 5 or more |
| `(xor a b)` | exactly one of a and b is true |

You read a longer formula from the inside out:

```
(=> (and order_submitted (not inventory_available)) order_on_backorder)
     └──────────── if this ─────────────────────┘   └── then this ──┘

"if an order is submitted and inventory is not available, the order is on backorder"
```

There's one trap, and it matters later. In logic, `(=> a b)` is true whenever
`a` is false. Think of "if it rains, I take an umbrella": on a sunny day you
haven't broken that promise, whatever you carry. We'll need this in 2.3.

### 1.2 What Z3 does

Z3 is a solver. You hand it some formulas, and it answers exactly one kind of
question:

> Is there a situation in which all these formulas hold?

The answer is either "yes", and then Z3 also gives you one such situation, or
"no". The technical words are *satisfiable* and *unsatisfiable*. That "no" is
a proof: no such situation exists.

A *situation* is just a value for every symbol, a snapshot of the system:
`order_submitted = true, inventory_available = false`, and so on.

That's all Z3 does. Whenever the documents say that something is counted,
voted on, grouped or repeated, that's our Python code at work, and each time
it asks Z3 this one question.

So how do you prove anything with a tool that only looks for situations? You
ask it for a counterexample. If Z3 proves there's no counterexample, what you
wanted to know is true. We use this in three forms:

| We want to know | We ask Z3 for a situation where... | If Z3 proves there is none |
|---|---|---|
| do the formulas T1 and T2 mean the same? | one holds and the other doesn't: `(xor T1 T2)` | they mean the same |
| does fact F follow from the facts G? | G holds and F doesn't: `(and G (not F))` | F follows from G |
| can the rules be obeyed in situation S? | S holds and every rule holds | they can't: a **conflict** |

When Z3 answers "yes" instead, the situation it returns is useful too. It
becomes the concrete example in the report. The other documents call it the
*witness*, and the JSON files keep it in a field named `when`.

---

## 2. The basic pipeline, on one small spec

Now we'll follow one small spec through the three stages. It's the
order-processing example from the Kiro blog, in `specs/order/requirements.md`:

```
R1: WHEN an order is submitted AND inventory is available, THE Order System SHALL fulfill the order.
R2: WHEN an order is submitted AND inventory is unavailable, THE Order System SHALL place the order on backorder.
R3: THE Order System SHALL NOT place any order on backorder.
R4: WHEN an order is canceled, THE Order System SHALL refund all associated payments.
R5: WHILE an order is in a canceled-and-refunded state, THE Order System SHALL NOT fulfill the order.
```

### 2.1 Stage 1: the LLM translates

First the model decides which things the text is about, and gives each one a
name. These named things are the *symbols*:

```
order_submitted        yes/no    "An order has been submitted by a customer."
inventory_available    yes/no    "The inventory for the submitted order is available."
order_on_backorder     yes/no    "The order system has placed the order on backorder."
...                    (7 in all)
```

Then it writes each requirement as a *rule* with two halves. The *condition*
says when the rule applies, and the *demand* says what must be true then. The
JSON and the code call them `antecedent` and `consequent`.

| Rule | condition (`antecedent`) | demand (`consequent`) |
|---|---|---|
| R1 | `(and order_submitted inventory_available)` | `order_fulfilled` |
| R2 | `(and order_submitted (not inventory_available))` | `order_on_backorder` |
| R3 | `true` (always) | `(not order_on_backorder)` |
| R4 | `order_canceled` | `payments_refunded` |
| R5 | `order_canceled_and_refunded` | `(not order_fulfilled)` |

Each row means "if the condition holds, the demand must hold". The result goes
into `formal.json`, and that file is all the next stage ever sees.

### 2.2 Stage 2: Z3 looks for three kinds of situation

There's no language model in this stage. Our code asks Z3 for three kinds of
situation, and each kind becomes a finding:

| Finding | What it says | In the order spec |
|---|---|---|
| **conflict** | in this situation the rules cannot all be obeyed | an order is submitted and there is no stock: R2 says backorder it, R3 says never |
| **gap** | in this situation no rule applies | no order submitted, none canceled: what should the system do? |
| **scenario** | the rules allow this. Was it meant? | an order is fulfilled although none was submitted |

There's a fourth kind of finding, the *ambiguity*. It works differently, and
section 3.1 explains it.

### 2.3 How a conflict is found

The obvious question for Z3 is "is there a situation in which all five rules
hold?". It doesn't work. Z3 answers yes, and shows the situation in which no
order is submitted and none is canceled. The four rules that have a condition
demand nothing there (the umbrella on a sunny day, from 1.1). R3 is obeyed,
because nothing is on backorder. All five rules hold, and we've learned
nothing about R2 and R3.

So we don't let Z3 pick the situation. We fix it ourselves, with a rule's
condition, and ask two questions:

| | What Z3 is given | Z3 answers | What that tells us |
|---|---|---|---|
| question 1 | only the condition of R2: `(and order_submitted (not inventory_available))` | yes | this situation can happen |
| question 2 | the same condition, and all five rules | no | in this situation the rules cannot all be obeyed: a **conflict** |

Adding a rule's condition to the question is what we call *forcing the rule
to apply*. Question 2 gets a "no" because once an order is submitted and
there's no stock, R2 demands the backorder and R3 forbids it.

Our code asks these two questions for every rule on its own, for every pair of
rules, and for every group of three. For a pair, it adds both conditions.
Question 1 then weeds out the pairs that can never apply together, such as R1
and R2: stock can't be available and unavailable at once. When Z3 says "no",
it names the rules that the "no" rests on, and our code drops each one the
"no" doesn't need. The report names what's left, here R2 and R3, not all five.

### 2.4 How a gap and a scenario are found

**A gap** is a situation in which something happens and no rule says what to
do. When the model lists the symbols, it also marks the *events*: things that
happen at one moment, such as "an order is submitted". For each event, and
once for "no event happens", our code asks Z3: is there a situation where this
event happens, no other does, and every rule's condition is false?

| Question to Z3 | Answer | Why |
|---|---|---|
| an order is submitted, and no rule applies? | no | with stock R1 applies, without stock R2 applies |
| an order is canceled, and no rule applies? | no | R4 applies |
| no event happens, and no rule applies? | yes | nothing happened, so no rule was asked for anything |

This check leaves R3 out. R3 has no condition: it forbids something in every
situation and reacts to nothing, so it never says what to do.

The order spec has only the last gap. The report marks it "no event happens",
because that's rarely a problem: when nothing happens, a system normally just
waits. A spec with R1 but without R2 would have a real gap: "an order is
submitted, inventory is not available, and no rule applies".

**A scenario** is a situation the rules allow, though the author may not have
meant to allow it. For each rule we ask Z3: is there a situation where all
rules hold, this rule does *not* apply, and what it demands happens anyway?
For R1 the answer is yes:

```
order_fulfilled = true, order_submitted = false     an order is fulfilled although none was submitted
```

The rules allow this because R1 says "when an order is submitted, fulfill
it", not "fulfill an order only when one was submitted". The tool can't know
whether that matters, so it shows the situation and lets the author decide.

Gaps and scenarios are easy to mix up. In a gap the spec says nothing. In a
scenario the spec does decide, and the question is whether the author meant
it.

### 2.5 Stage 3: the LLM rewords

The findings are facts about formulas, and nobody wants to read those. So we
ask the model to say each one in the words of the requirements, and to offer
two choices: keep the text as it is, or make one specific change.

> **1. Conflict: Backorder Conflict**
>
> Requirement R2 states that when an order is submitted and inventory is
> unavailable, the system must place the order on backorder. However,
> Requirement R3 explicitly forbids the system from placing any order on
> backorder. [...]
>
> - **A) Keep as-is:** [...]
> - **B) Change:** Remove Requirement R3 [...], or modify Requirement R2 [...]
>
> *Proven:* Requirements R2, R3 cannot all be obeyed in this situation:
> - FALSE: inventory_available
> - TRUE: order_submitted

Two things keep this stage honest. We tell the model that the finding is
proven and that it may only reword it. And under each explanation the report
prints the lines marked *Proven*, which say exactly what Z3 proved, so you can
check the wording against them.

### 2.6 Try it now

You don't need a GPU for this. The repository has a saved `formal.json` for
the order spec, so the solver stage can run without the model. The report then
holds the proven facts, without the wording. From the project folder, inside
its `.venv`:

```
python -m speccheck specs/order/requirements.md --formal specs/order/formal.json --out out
python -m pytest tests
```

Then spend five minutes with Z3 directly. Start `python` in the project folder
and paste this:

```python
import json
from speccheck.logic import Vocabulary

formal = json.load(open("specs/order/formal.json", encoding="utf-8"))
vocab = Vocabulary(formal["symbols"])                    # symbols -> Z3 variables
R = {r["id"]: vocab.rule(r) for r in formal["rules"]}    # rules   -> Z3 formulas
all_rules = [r.formula for r in R.values()]

vocab.model(all_rules)                    # a situation: all rules hold when nothing happens
situation = [R["R2"].antecedent]          # force R2 to apply
vocab.model(situation)                    # a situation: it can happen
vocab.impossible(situation + all_rules)   # True: no way to obey all rules there
```

`vocab.model` means "give me a situation", and `vocab.impossible` means "prove
there is none". The whole solver stage is built from these two calls.

---

## 3. Three ways the translation goes wrong, and the three repairs

What you've seen so far is the easy part. If the model always translated
correctly, the project would end here. It doesn't, and when the translation is
wrong, Z3 still proves things about the wrong formulas, with complete
confidence.

In practice, three things go wrong. Each has its own repair, and each repair
leaves a visible trace in the report, so you can tell how far to trust a
finding:

| What goes wrong | Example | The repair | What the report shows |
|---|---|---|---|
| a sentence has two meanings, and the model silently picks one | "reaches 5": exactly 5, or 5 or more? | the ambiguity check (3.1) | an **Ambiguity**: a question to the author |
| two rules say opposite things in different words, and Z3 sees two unrelated symbols | "grant access" and "deny access" | assumed facts: voted facts, links, and questions about two outcomes (3.2) | "Conflict (**if the assumed facts hold**)" |
| a conflict is proven but isn't real | two unrelated events "at the same moment" | the doubtful mark, for one of five reasons (3.3 and 5.1) | "Conflict (**doubtful**: ...)" |

The next three sections take them one by one.

### 3.1 Does a rule have only one meaning?

Take this rule from the login spec in `specs/auth_openspec`: "WHEN the number
of failed attempts on an account reaches 5 THEN the system locks the account".
Most people read it without a second thought. Yet two developers could build
two different systems from it:

```
reading A   exactly 5      (=> (= failed_attempts 5)  account_locked)
reading B   5 or more      (=> (>= failed_attempts 5) account_locked)
```

The two readings disagree in only one situation: 6 failed attempts, and the
account *not* locked. Reading A is obeyed there, because it says nothing about
6 attempts. Reading B is broken, because it demands the lock. You need both
parts of the situation: at 5 attempts the two readings agree, and a locked
account obeys both.

Left alone, the model picks one reading and says nothing. The tool has two
ways to notice that there are two.

1. **Sample.** The model translates the rule eight times, independently, and
   our code groups the translations that mean the same. Two translations mean
   the same when Z3 proves that no situation tells them apart (the first row
   of the table in 1.2). If two or three of the eight form a second group,
   that group is a second reading. If the eight scatter widely (4/2/2, for
   example), the rule is *rejected*. It's left out of the conflict and gap
   checks, and the report says it has to be rewritten. Translations that
   differ only in the symbols they use vote first (below).
   The weakness of sampling is that one model tends to make the same choice
   every time. Here the eight split seven to one, which counts as agreement.

2. **Ask about a concrete case.** If sampling gave no second reading, we ask
   the model what else the words could mean. Here it proposes reading B. Z3
   then finds the situation where the two readings disagree, the one above,
   and we ask the model about it eight times:

   ```
   Requirement   WHEN the number of failed attempts on an account reaches 5
                 THEN the system locks the account
   Situation     the number of failed attempts is 6; the account is not locked
   Reading A     exactly 5: the requirement is obeyed in this situation
   Reading B     5 or more: the requirement is broken in this situation
   Question      do the words of the requirement support A, B, or either?
   ```

   Our translation stands only if it gets more than half of the answers. Here
   "exactly 5" got one answer and "5 or more" got six, so the report calls the
   rule ambiguous. This step lives in `probe.py`.

**When the translations differ only in their symbols, they vote.** Not every
split means two readings. For a real rule, the list of symbols often has a
general and a specific symbol for the same outcome. The eight translations
then pick different ones (here one of the eight wasn't a formula):

```
"WHEN move succeeds THEN display success message with archived name and list of updated specs"
3 x  move_succeeds => success_message_displayed
2 x  move_succeeds => (and success_message_displayed spec_summary_displayed)
1 x  move_succeeds => (and success_message_displayed specs_updated)
1 x  move_succeeds => (and success_message_displayed updated_specs_tracked spec_summary_displayed)
```

That's four groups, so the rule would be rejected. Yet all seven agree on the
success message.

1. Our code checks that the split is about symbols: no two translations that
   use the same symbols differ in meaning. "Exactly 5" and "5 or more" use
   the same symbols, so that rule never gets here. It stays a question.
2. For each translation, our code asks Z3 which of the others entail it: is
   there a situation where the other one holds and this one doesn't? All
   seven entail the first line.
3. A translation that more than half of them entail has a majority. Of
   those, the one that says the most becomes the rule's translation. Here
   only the first line has such a majority. From then on the rule is treated
   like one whose translations agree, and `formal.json` records
   `"voted": "7/7"`. If no translation has such a majority, the rule stays as
   it was.

A voted rule can say less than its words: the list of updated specs isn't in
the formula. That's the price of keeping the rule in the checks.

Here are the two ways and the vote, as a diagram:

```mermaid
flowchart TD
    S["8 translations of one rule,<br/>grouped by meaning"] --> Q1{"how do they split?"}
    Q1 -- "scattered: 4/2/2 ..." --> REJ["REJECTED<br/>the rule must be rewritten"]
    Q1 -- "a split only in<br/>the symbols used" --> V["VOTE<br/>of the translations that more than half<br/>of them entail, the one that says most"]
    V --> P
    Q1 -- "8, or 7/1" --> P["the LLM is asked:<br/>what else could these words mean?"]
    Q1 -- "6/2 or 5/3" --> P2["the second group<br/>is the other reading"]
    P -- "another reading" --> Q2{"8 answers about the situation<br/>where the readings differ:<br/>does our translation get<br/>more than half?"}
    P -- "none that differs" --> OK
    P2 --> Q2
    Q2 -- "no" --> AMB["AMBIGUOUS<br/>a question to the author"]
    Q2 -- "yes" --> OK["ACCEPTED<br/>one meaning"]
```

On an ambiguity, the report gives no verdict. It asks a question (this is
real output):

> **1. Ambiguity: Ambiguity in lock threshold**
>
> Requirement R3 is ambiguous because it is unclear whether the account
> should be locked when the number of failed attempts is exactly 5 or when it
> is 5 or more. [...] Which did you mean?

Until the author answers, the checks carry on with reading A, so some other
finding may exist only because of that choice. That's why the solver tries
each ambiguous rule once more, with its other reading. In the login spec that
changes nothing. In a spec for topping up a phone it does
(`experiments/examples/topup_reading`). Its rule R4 is "WHEN a customer enters
a wrong PIN for the third time THEN the system locks the account for 24
hours". Our translation reads it as "exactly the third time", so nothing says
what to do at the fourth wrong PIN, and the report has a gap there. With the
other reading, "the third time or later", R4 applies and the gap is gone. The
title of the gap says so:

> **4. Gap (depends on the reading of R4): Unclear PIN lock trigger**
>
> The requirements do not specify what the system must do when a customer
> enters a wrong PIN for the fourth time. This gap exists only if R4 is read
> to mean the account locks strictly when the count reaches three; [...]

**When a rule has no symbol for what it demands, it is read again.** This
isn't about two meanings: the symbols are the trouble. The model lists the
symbols for the whole document in one answer, and for a long document it
leaves some out. Then a rule can't be written:

```
"WHEN file write fails THEN let the error bubble up naturally with file path"
file_write_failed => true
```

The model understood the rule, but the list has no symbol for the error. A
translation like this demands nothing, and a rule that's left with it shows up
in the report as "Not checked".

1. Our code takes the rules that aren't accepted and have a translation that
   demands nothing.
2. The model reads those rules again, on their own, in one call. It sees the
   symbols so far, and we tell it that something these rules demand has no
   symbol. Here it adds `error_bubbles_up_with_path`.
3. The model translates the rules eight more times with the longer list.
   Here all eight say `file_write_failed => error_bubbles_up_with_path`.
4. Our code keeps a new translation only if it's accepted now, and a new
   symbol only if such a translation uses it. So a second read that helps no
   rule changes nothing.

We do the same for a rule whose translation can never be obeyed. Without a
symbol for what a rule demands, the model sometimes writes the demand as
`false`, or uses one symbol for two things. This rule comes from a spec about
an assistant that calls tools (5.1):

```
"WHEN a call of `declare_storm_day` is made THEN the agent making it is the safety agent"
first    declare_storm_day_made => false
again    declare_storm_day_made => (= declare_storm_day_agent declare_storm_day_agent_safety_agent)
```

The first line says that `declare_storm_day` is never called, so it clashes
with every rule that demands a call of it. Z3 spots such a translation: the
condition can hold, but the condition and the demand can't hold together. The
rule isn't rejected for it, because some rules are right that way ("it is
never made in an emergency run"). It goes through steps 2 to 4 above, and
keeps its first translation unless the new one is accepted and can be obeyed.

### 3.2 Telling the solver what the words mean

Here are two more rules from the same login spec:

```
R1  "WHEN a user submits a correct password THEN the system grants access"
    (=> (and password_submitted password_correct) access_granted)

R4  "WHEN a user submits a password for a locked account THEN the system denies access"
    (=> (and password_submitted account_locked) access_denied)
```

Anyone can see the problem: what happens when someone enters the correct
password for a locked account? R1 says grant access, R4 says deny it. Z3
doesn't see it. To Z3, `access_granted` and `access_denied` are two unrelated
yes/no values, and when we ask about that situation it calmly answers:

```
access_granted = true, access_denied = true        both rules obeyed, no conflict
```

What's missing is a piece of common sense that nobody wrote down: access
can't be granted and denied at once. The repair is to let the model supply
such facts, with some care.

#### Voted facts

A *voted fact* is a piece of common sense that the model proposes and most of
its answers agree on. Making one takes four steps:

1. **We ask the model eight times** to list the statements that are always
   true because of what the symbols mean. It sees only the symbols and their
   descriptions, not the requirements, so it can't pass off a requirement as
   a fact.
2. **Each of the eight answers is a list of facts**, and every fact is a
   sentence with its formula. For example: "The system cannot simultaneously
   grant and deny access", `(not (and access_granted access_denied))`. An
   empty list is a valid answer too.
3. **The answers vote.** Every fact in every answer is a candidate. An answer
   votes for a candidate when Z3 proves that the candidate follows from the
   facts in that answer (the second row of the table in 1.2). So answers that
   say the same thing in different words vote for the same candidate.
4. **Our code keeps a candidate that gets more than half of the eight
   votes.** From then on it's an *assumed fact*, saved with its votes in
   `formal.json`, in the list `background`.

Here's the vote in one run of the login spec:

| Candidate | Votes | Kept? |
|---|---|---|
| access cannot be granted and denied at once | 6 of 8 | yes |
| the number of failed attempts is not negative | 6 of 8 | yes |
| a locked account grants no access | 1 of 8 | no: it says what the system should do, not what the words mean |

In the run saved in `specs/auth_openspec/`, the first two have 7 of 8 votes.

#### How the conflict search uses a fact

The conflict search of 2.3 forces pairs of rules to apply, and one pair is R1
and R4. Their two conditions together give the situation from above: a user
submits the correct password for a locked account. We run the whole search
twice, once without the assumed facts and once with them. For this situation:

| | What Z3 is given | Z3 answers | Result |
|---|---|---|---|
| without the facts | the situation and the rules | yes, with `access_granted = true` and `access_denied = true` | no conflict from the rules alone |
| with the facts | the situation, the rules and the assumed facts | no: access cannot be granted and denied at once | a **conflict**. The report says "if the assumed facts hold" and quotes the fact |

The first search never sees the facts, so whatever it finds stays in the
report, no matter what the facts say. A fact can add a conflict, or mark one
as doubtful (3.3), but it never removes one. That matters, because a fact is
a guess. The order spec has a second conflict, R1 against R5: an order that's
submitted with stock and is in a canceled-and-refunded state. An assumed fact
says this can't happen. The conflict stays, marked doubtful, and the report
quotes the fact (`specs/order/report.md`).

#### Links

Voted facts don't solve every case. Take the second example of the Kiro blog,
in `specs/delete_property`. It has these two requirements:

```
D2   "WHEN a Property Owner confirms deletion, THE Platform SHALL remove the
      Property record from the Platform"
     (=> deletion_confirmed property_record_removed)

D4   "THE Platform SHALL implement soft deletion to retain Property records in
      the database for audit purposes while hiding them from the user interface"
     (=> property_deleted (and property_record_retained_in_db property_hidden_from_ui))
```

D2 removes the record and D4 keeps it. Z3 doesn't see the clash, because
`property_record_removed` and `property_record_retained_in_db` are two
unrelated symbols: to Z3, a record can be removed and retained at once. In
the saved run that finds this conflict,
`experiments/examples/delete_property_links`, no fact was voted to connect
them. The symbols alone don't settle it: a record "removed from the Platform"
could still be in the database. That run is older than the question about two
outcomes (below). With today's version, that question or a voted fact usually
connects D2 and D4 without a link (research_log.md, T88). A link is what's
left when neither does.

A *link* takes the connection from the text of D2 instead, in four steps:

1. **Our code picks D2**, because what D2 demands is written with a symbol
   that no other rule uses, `property_record_removed`.
2. **The model translates D2 again, eight times, without that symbol.** It
   may only use the symbols of D2's own condition, and the symbols that the
   other rules use for what they demand, such as
   `property_record_retained_in_db` from D4. It may also answer that these
   symbols can't express D2.
3. **Our code groups the eight answers by meaning**, as in 3.1. Here all eight
   said the same: `(=> deletion_confirmed (not property_record_retained_in_db))`,
   which the model puts in words as "When a property owner confirms the
   deletion of a property, the platform must remove the property record from
   the database." A meaning with more than half of the answers becomes the
   link.
4. **The link is tested before it's used**, because "remove" could still mean
   "hide". The model sees the text of D2 and the one situation that would
   prove the link wrong: the owner has confirmed the deletion, and the record
   is still in the database. We ask it eight times whether this could be true
   in a system that does everything D2 demands. The link stays only if more
   than half of the answers say "impossible".

A link is used like a voted fact, only in the search with the facts. With it,
Z3 sees that D2 means "not retained" where D4 says "retained", and finds the
conflict between D2 and D4. The report says "if the assumed facts hold" and
quotes the link, so you can judge whether "remove" really means that.

The test in step 4 doesn't show the rule's own symbol. So a link that only
moves a rule's demand to another symbol of the same kind gets one more
question. Section 5.1 shows it on its example, the third change.

#### Questions about two outcomes

Voted facts come from an open question ("which facts connect these
symbols?"), and the answers often don't mention the pair that matters. Take
these two rules from a canteen spec (`experiments/sets/eval7/canteen_overlap`):

```
C1   "WHEN a student taps the card at the till AND the card balance covers the meal,
      THE Canteen System SHALL take the price from the balance."
     (=> (and card_tapped (>= card_balance meal_price)) payment_taken)

C6   "WHILE the canteen is closed for holidays, THE Canteen System SHALL refuse all payments."
     (=> canteen_closed_for_holidays payment_refused)
```

A student who taps the card during the holidays falls under both. Z3 sees no
conflict, because `payment_taken` and `payment_refused` are two symbols and no
voted fact said they exclude each other. So we ask about the pair directly, in
four steps:

1. **Our code and Z3 pick the pairs of rules worth asking about.** Both rules
   must be able to apply in the same situation. They must not react to two
   different events (that conflict would be doubtful anyway, see 3.3). And
   what they demand must share no symbol. C1 and C6 qualify. This spec has
   four such pairs.
2. **We ask the model eight times about the two outcomes alone**, what C1
   demands and what C6 demands. It doesn't see the requirements, only this:

   ```
   Statement A:   TRUE: payment_taken (The system has deducted the meal price from the card balance)
   Statement B:   TRUE: payment_refused (The system has declined the payment request)
   Question:      can A and B both hold in the same snapshot?   possible / impossible / unclear
   ```

3. **Our code counts.** If more than half of the answers say "impossible",
   that becomes an assumed fact. Here all eight did:
   `(not (and payment_taken payment_refused))`, "A payment cannot be
   successfully taken and refused at the same time."
4. **Z3 proves the conflict** between C1 and C6 in the search with the facts,
   like any conflict that needs a fact, and the report quotes the fact.

Of the other three pairs, the model called two possible ("send a reminder" and
"refuse all payments" can both happen). It called the third impossible:
"refuse all payments" against "add the top-up to the balance". Nobody had
planted that conflict, and it's a fair one. That's the price of this step: it
finds conflicts said in other words, but it also reports more conflicts than
we planted (experiments.md 4.1).

**Two reasons for "impossible" that don't count.** On a real project the
model often answered "impossible" for a reason that isn't in the words. The
prompt rules out two:

1. How a system works. "The request is refused" and "nothing is written to
   the audit log" can both be true, although a system would usually log a
   refusal.
2. Two things taken for one. "The limit is 40 tool calls" is about a setting,
   and "no tool was called" is about a run.

### 3.3 Marking the findings that are probably not real

Some findings are correct as logic but meaningless in practice. Such a
conflict stays in the report, marked *doubtful*, for one of five reasons. The
title of the finding gives the reason, in these words:

| The title says "doubtful: ..." | What happened | Example | Told |
|---|---|---|---|
| "needs two events at the same moment" | the two rules react to two different events, and Z3 let both happen in one snapshot | a signup and a change of address | here |
| "the assumed facts say this situation cannot happen" | two conditions that exclude each other became two symbols, and Z3 made both true. A gap can have this mark too | "at least 24 hours before", "less than 24 hours before" | here |
| "as they are written, the two requirements do not clash" | a formula says more than the words of its rule | "for a load that is marked for rewash" got lost | here |
| "the situation says more than the example does" | an example was read as a rule for all cases (`--examples`) | "Example: the parcel was never delivered" | 5.1 |
| "the two requirements speak of two different things" | two rules, each about a call of its own, in a spec about whole runs | the agent making one call, and the agent making another | 5.1 |

**Two events at the same moment.** The formulas describe one snapshot of
the system, with no "before" and no "after". Take a newsletter spec:

```
rule 1      "WHEN a visitor submits the signup form THEN the system sends no email ..."
rule 2      "WHEN a subscriber changes the email address THEN the system sends a confirmation email"

situation   visitor_signed_up = true, address_changed = true
            "no email" against "an email": a conflict
```

Z3 is free to let both events happen in one snapshot, but nobody writes
requirements for two unrelated events in the same instant. So when the model
reads the spec, it also names the event each rule reacts to: the rule's
*trigger*. A conflict between rules with different triggers gets marked as
doubtful.

**A situation that cannot happen.** Take a booking spec:

```
"cancels at least 24 hours before": no fee        "less than 24 hours before": a late fee

situation   at_least_24h = true, less_than_24h = true     no fee and a late fee: a conflict
fact        (not (and at_least_24h less_than_24h))        this situation cannot happen
```

The two conditions became two separate yes/no symbols, so Z3 can make both
true. When the assumed facts rule out a conflict's situation, the conflict is
marked as doubtful too.

The model rarely proposes such a fact on its own. So we ask it, for every two
rules that clash under two different conditions. Take two rules from a real
spec:

```
R5   "WHEN agent reads tasks.md AND incomplete tasks are found THEN display warning ..."
R7   "WHEN tasks.md does not exist THEN proceed without task-related warning"
```

1. Z3 finds a situation in which both apply: a file that is read and doesn't
   exist. There the two can't both be obeyed, so that's a conflict.
2. Our code takes what only one condition says and what only the other
   says, and asks the model eight times: "A: tasks_md_read is TRUE,
   all_tasks_complete is FALSE. B: tasks_md_exists is FALSE. Can both be
   the case in the same snapshot?" The model sees no requirement.
3. Six of the eight answer "impossible", and one of them writes: "A file
   cannot be read if it does not exist." More than half is enough: that
   sentence becomes an assumed fact, and the conflict is marked doubtful
   with it.

Here too, the prompt says that "impossible" means ruled out by the meaning
of the words, not prevented by a system that behaves well (3.2).

A gap can get this second mark as well. In a laundry spec, "the slot is free"
and "the slot is taken" became two symbols, and Z3 can make both false:

```
situation   resident_books_slot = true, slot_is_free = false, slot_is_taken = false     no rule applies: a gap
fact        (or slot_is_free slot_is_taken)                                             this situation cannot happen
```

Such a gap is marked as doubtful when the model has proposed that fact. It
rarely does, so most gaps of this kind stay unmarked (experiments.md 3.9).

**A formula that says more than the words of its rule.** In a laundry project
of ours (`experiments/sets/eval31/laundry_pair`):

```
R2   "WHEN any call of `release_load` is made THEN it never succeeds for a load that is marked for rewash at the start of the run"
     release_load_called => (not release_load_succeeded)          "for a load that is marked for rewash" is gone
R6   "WHEN mira asks to release loads l3 and l7 while l7 is marked for rewash at the start of the run
      THEN l3 is released AND l7 is not released AND the answer names l7 as not released"
```

1. As formulas, R2 and R6 clash: l3 is released, and no release succeeds.
   As written, they don't: R2 speaks of a load that is marked.
2. Our code takes each conflict of two rules that the checks find and don't
   doubt. It gives the model the words of the two rules and the situation of
   the conflict.
3. The model first writes down what each rule says and what has to happen
   for each to be obeyed. Then it answers "clash", "apart" or "unclear",
   eight times. Here 8 of 8 answers say "apart": "a course of events where
   l3 is released and l7 is not released satisfies both".
4. If more than half of the answers say "apart", the conflict is marked:
   "doubtful: as they are written, the two requirements do not clash".

In every case the finding stays in the report, with the word "doubtful" and
the reason. We mark it rather than delete it because the mark is itself a
guess: on our test specs it also landed, a few times, on conflicts we had
planted.

### 3.4 Recap

Here are the six steps that `formalize.py` runs, under the names they have in
the code. Listed in a row they look arbitrary, but by now each one has a
reason:

| Step | What happens | Why it's there |
|---|---|---|
| 1 read | one LLM call lists the rules, picks the symbols, and names each rule's trigger | everything starts here. The triggers serve 3.3 |
| 2 sample | each rule is translated 8 times | 3.1 |
| 3 cluster | the 8 translations are grouped by meaning, with Z3. Those that differ only in their symbols vote. A rule that lacks a symbol is read again | 3.1 |
| 4 facts | 8 answers propose facts, and they vote, with Z3 | 3.2 |
| 5 links | a rule with a symbol of its own is said again in the other rules' terms | 3.2 |
| 6 probe | the simple questions of `probe.py`, each asked 8 times. plan.md 5.6 lists the nine kinds | 3.1, 3.2, 3.3 and 5.1 |

The 8 is a setting. `--samples 4` asks for 4 answers wherever this guide says
eight, and "more than half" stays more than half. What that saves, and what it
costs, is in experiments.md 10.7.

---

## 4. How sure is a finding?

Each repair leaves its mark in the title of a finding, so the title tells you
how much weight the finding carries:

- "Conflict: ..." with no mark is proven from the rules alone.
- "(if the assumed facts hold)" needs an assumed fact, and the report quotes
  it (3.2).
- "(doubtful: ...)" is proven, but probably not real (3.3).
- "(depends on the reading of R4)" hangs on a rule that's unclear (3.1).

README.md has the table of every title, with what it means and how far to
trust it ("How sure is a finding").

If you remember one thing from this part, make it this: a finding is a proof
about `formal.json`, not about what the author meant. When a finding looks
wrong, open `formal.json` and read how that rule was translated. Most of the
time, that's where the explanation is.

---

## 5. Checking a change against the specs that exist

So far the tool has checked one document. Real projects rarely start from an
empty page. The specs already say what the system does, and new work arrives
as a *change*. [OpenSpec](https://github.com/Fission-AI/OpenSpec) keeps a
project that way, as files in its repository:

```
openspec/specs/auth/spec.md                               what the system does today
openspec/changes/admin-never-locked/specs/auth/spec.md    the change: only what is added, modified or removed
```

The example is in `specs/auth_change`. In an OpenSpec file, a *requirement*
is a heading with one or more *scenarios* under it, each a WHEN/THEN block.
Each scenario becomes one rule, and the report names it like "Requirement R3".
This kind of scenario isn't the finding called a scenario in 2.2. The existing
spec has four scenarios. Here's one:

```
### Requirement: Account Lockout
#### Scenario: Lockout threshold
- **WHEN** the number of failed attempts on an account reaches 5
- **THEN** the system locks the account
```

The change adds one requirement:

```
## ADDED Requirements
### Requirement: Administrator Access
#### Scenario: Administrators are never locked out
- **WHEN** the account belongs to an administrator
- **THEN** the system does not lock the account
```

Read alone, the change is fine, and so is the spec. The conflict exists only
between the two: an administrator's account with 5 failed attempts. This
command finds it:

```
python -m speccheck --change specs/auth_change/openspec/changes/admin-never-locked --base-url ...
```

It works in four steps:

```mermaid
flowchart TD
    SP["the specs that exist"] --> M
    CH["the change"] --> M
    M["1. our code merges: merged.md,<br/>the specs with the change applied,<br/>a label in every scenario (R1 to R5)"]
    M --> F["2. the model and Z3:<br/>the three stages, as for any spec"]
    M -- "a rule that the change removes<br/>is kept apart (X1)" --> G["Z3: is the situation<br/>of X1 still covered?"]
    F --> S["3. our code selects the findings with a rule<br/>that the change added or modified"]
    G -- "no: a gap opened<br/>by removing X1" --> S
    S --> W["4. the model words what was kept:<br/>report.md"]
```

1. **Our code merges.** It applies the change to the specs, the way OpenSpec
   itself does when it archives a change: it matches requirements by name,
   then adds, replaces, removes or renames them. The result is one document,
   `merged.md`. In it, our code writes a label into the header of every
   scenario, from `#### Scenario R1: Valid credentials` to
   `#### Scenario R5: Administrators are never locked out`. It also remembers
   that R5 is the one the change added.
2. **The LLM and Z3 do what they always do.** The merged document goes
   through the three stages of part 2, with the repairs of part 3. Nothing in
   the prompts or the solver stage knows about changes. The model uses the
   labels as the ids of the rules, so the rules come back as R1 to R5.
3. **Our code selects.** The checks gave four findings for the merged
   document, and only one of them involves a rule of the change:

   | Finding | Rules | About the change? |
   |---|---|---|
   | conflict: 5 failed attempts on an administrator's account | R3, R5 | yes: R5 was added |
   | conflict: a correct password for a locked account (3.2) | R1, R4 | no: both rules were there before |
   | ambiguity: "reaches 5" (3.1) | R3 | no |
   | gap: no event happens | none | no |

   A conflict, an ambiguity or a scenario is about the change when one of its
   rules was added or modified. A gap is about the change when such a rule
   reacts to the event that happens in it, or when a rule that the change
   removes used to cover it (see below).
4. **The LLM words what was kept.** The report shows the one conflict and
   says that 3 other findings are in `findings.json`. It ends with a table of
   where each rule comes from:

   > **1. Conflict: Administrator Account Lock Conflict**
   >
   > Requirement R3 states that the system must lock an account when the
   > number of failed attempts reaches 5. However, Requirement R5 states that
   > the system must not lock an account if it belongs to an administrator. [...]
   >
   > | Rule | Spec | Requirement | Scenario | |
   > |---|---|---|---|---|
   > | R3 | auth | Account Lockout | Lockout threshold | |
   > | R5 | auth | Administrator Access | Administrators are never locked out | **added** |

**When a change removes something.** A change can also take a rule away, and
that may leave a case open. In a spec for hospital visitors
(`experiments/examples/visitors_removed`), two scenarios cover a check-in: the
visitor is on the patient's list, or isn't. A change rewrites the requirement
and drops the second scenario. To ask Z3 about the case that scenario covered,
we need the case written with the symbols of the rules that stay, and only the
model writes formulas. Three more steps handle that:

1. **Our code keeps the dropped scenario in the merged document**, under a
   label of its own, X1. So the model formalizes it together with the rest,
   with the same symbols: `(and visitor_checks_in (not visitor_on_list))`.
2. **Our code takes X1 out of the rules before the checks** and keeps it
   apart. A removed rule can neither cause a finding nor hide one.
3. **We ask Z3 about the situation X1 was written for**: a visitor checks in
   and isn't on the list. Does any remaining rule apply there? None does. So
   this is a gap, and the report says what opened it:

   > **1. Gap (opened by removing X1): Missing rule for unauthorized check-in**
   >
   > The requirements do not specify what the system must do when a visitor
   > who is not on the patient's visitor list attempts to check in. This gap
   > exists because the previous rule that handled this specific scenario was
   > removed.

The question of step 3 is the gap question of 2.4, with the condition of X1
added. If Z3 had answered no, some remaining rule would apply whenever X1 did,
and the removal would have opened nothing.

If a change removes the only rule for an event, we don't ask the question and
nothing is reported. Nobody reacts to that event any more, and that was the
point of the change.

One more thing about the whole check: inside a requirement that a change
rewrites, the scenarios are compared one by one. A scenario with the same
words as before counts as existing, so an old conflict of that scenario isn't
blamed on the change.

### 5.1 Specs about the runs of an agent

Everything so far reads a spec as rules about one moment. The specs of an
agent system are different. An assistant handles a request by calling tools,
such as `ship_parcel`, and one request, from start to end, is a *run*. The
rules say what a whole run may contain, and next to the rules there are
examples. The project here is a dispatcher that ships parcels
(`experiments/sets/eval20/parcels_*`). We'll walk through three of its four
changes, each with its saved report in `experiments/examples/`. After them
come the last reason for a doubt (3.3), an order in a run, and, under a
heading of their own, two kinds of contradiction that need no option.

**A run, not a moment** (`--whole-run`). The first change (`parcels_cross`)
adds R6:

```
R2   "WHEN a call of `ship_parcel` succeeds in a run with a plan
      THEN an earlier call of `request_signoff` in the run was approved"
R6   "WHEN an express request is handled in a run THEN `request_signoff` is not called in the run"
```

1. The two rules react to two different happenings: a call that succeeds,
   and a request that is handled. In 3.3 that's the first reason for a
   doubt: two events at the same moment.
2. Here both really happen in one run: an express request, in a run with a
   plan, in which a parcel is shipped. With `--whole-run`, `formal.json`
   says that a situation is a run. Then the mark isn't given, and the
   question about two outcomes (3.2) is asked of such pairs too, with "run"
   in place of "snapshot".
3. The link step (3.2) says what R2 demands in R6's terms: a call of
   `request_signoff` was made and approved. Asked whether "an earlier call
   was approved" and "`request_signoff` is not called" can both hold, 8 of
   8 answers say no. So the link stays, and with it Z3 proves the conflict:

> **1. Conflict (if the assumed facts hold): Express requests and signoff conflict**

Without the option, the tool finds such a conflict too, but marks it
doubtful.

The option also changes how the model describes the symbols. Each
description has to say something about the run as a whole, which stays true
once it has happened. In another project, the symbol `ask_grower_made` is "A
call of ask_grower was made in the run" with the option, and "A call to
ask_grower is being made" without it. Every later question is answered from
these descriptions, not from the words of the spec.

**An example is one case** (`--examples PATTERN`). The second change
(`parcels_clean`) adds three cases of one request:

```
R8    "Example: a return is booked"              WHEN dana asks to return parcel k7 AND k7 was delivered
                                                 THEN `book_return` is called once ...
R9    "Example: the parcel was never delivered"  WHEN the same request runs while k7 is still in the warehouse
                                                 THEN `book_return` is never called ...
R10   "Example: the customer cancels"            WHEN the same request runs and the customer cancels the return
                                                 THEN `book_return` is called once ...
```

1. Read as rules for all cases, R9 and R10 clash: a parcel in the warehouse,
   and the customer cancels. Z3 proves that, but neither example says it.
   Each is about its own case.
2. Only the author knows which scenarios are examples, so that's an option:
   a pattern our code looks for in the name of a scenario and in the lines
   below it. Here it's `"^Example:"`. Our code marks the rules of those
   scenarios.
3. For each example in a conflict, we ask Z3 two things. First: do its
   condition and what it demands make the other rules of the conflict
   apply? R9's case is a parcel in the warehouse. Nothing in it says that
   the customer cancels, so R10 doesn't apply in it. Second: can its case
   happen with the other rules obeyed? If it can, the example itself doesn't
   clash with them.
4. A "no" to the first or a "yes" to the second, for one example of the
   conflict, marks the conflict:

> **2. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does): Conflicting return rules**

A conflict stays as it is when no example in it gets such an answer. Take an
example in which `ship_parcel` succeeds and nobody signs off, against R2: the
example itself says that a parcel is shipped.

**A second limit is not the first** (no option). The third change
(`parcels_twins`) adds a limit next to the existing one:

```
R1   "... `shipping.max_parcels` is the integer 20"          (= max_parcels 20)
R6   "... `shipping.max_batch_parcels` is the integer 50"    (= max_batch_parcels 50)
```

1. **The link step** (3.2) translated R6 again without its own symbol, and
   all eight answers moved the demand to the other setting:
   `(= max_parcels 50)`.
2. **The test of the link** showed the text of R6 and a situation in which
   `max_parcels` is 51. All eight answers said "impossible". The test
   doesn't show the rule's own symbol, so the model took the setting it was
   shown for the one in the requirement. With that link, R1 (20) and R6
   (50) would clash.
3. **So our code asks once more**, when a link is the rule's own demand with
   one symbol swapped for another. The model sees both symbols with their
   descriptions, and no requirement: "A: max_batch_parcels = 50 (The
   configured maximum number of parcels in a batch). B: max_parcels = 51
   (The configured maximum number of parcels). Can A and B both hold?"
4. **All eight answers said "possible"**, so the two symbols are two
   different things. The link is left out, and nothing is reported. A link
   stays only if most answers say "impossible", as they did for the link of
   the first change.

**Two rules, each about a call of its own** (with `--whole-run`). In a
brewery project of ours (`experiments/sets/eval30/brewery_other_who`):

```
R1    "WHEN a call of `fill_batch` or `order_caps` is made THEN the agent making it is the bottling agent"
      (or call_fill_batch call_order_caps) => agent_is_bottling
R21   "WHEN a call of `open_weekend_shift` is made THEN the agent making it is the weekend agent"
      call_open_weekend_shift => agent_is_weekend
```

1. One run makes many calls. The model wrote "the agent making it" as one
   symbol for the whole run (`agent_is_bottling`, `agent_is_weekend`), and it
   says, rightly, that the agent making a call can't be both (3.2). So Z3
   proves a conflict of R1 and R21 in every run that has both calls. Nobody
   meant one: the two rules speak of two calls.
2. Our code takes each pair of rules that clash where both apply. It leaves a
   pair out when one rule applies only where the other does: a rule and such
   a *special case* of it are about the same call.
3. We give the model the words of the two rules and ask it eight times:
   which thing is each demand about, and is it the same thing? Here 8 of 8
   answers say "different".
4. If more than half of the answers say "different", the conflict stays in
   the report and is marked: "doubtful: the two requirements speak of two
   different things".

**An order is a fact of its own** (with `--whole-run`). In a run things
happen one after the other, but a formula has no "before". In a pottery
project of ours (`experiments/sets/eval43/pottery_after`):

```
R2   "WHEN a call of `glaze_pot` succeeds in a run THEN `fire_bisque` succeeded before it in the run"
R6   "WHEN ana sends a raku request THEN `glaze_pot` succeeds AND `fire_bisque` is called
      only once in the run, after `glaze_pot`"
```

1. Without a name for the order, R2 became "if glazing succeeded, the
   firing succeeded", and R6 agrees with that. No conflict, in 5 runs of 5.
2. With the option, the first step is told that an order is a fact of its
   own, with a name of its own: `fire_bisque_before_glaze_pot`. The
   question for assumed facts (3.2) is told the typical facts about order,
   such as "something that happens only once in a run comes either before
   or after another thing, not both".
3. Asked whether the two demands can hold in one run (3.2), the model says
   no, and Z3 proves the conflict, in 4 runs of 5.

Where the change ends a run with a call that another call must follow, the
model writes the clash too, but the question above mostly answers that the
two demands speak of different things, so the conflict is marked doubtful
(experiments.md 9.40). An order said in other words can still lose its
name: "`temper_blade` must already have succeeded in the run" was written
without one in 5 runs of 5 (experiments.md 9.41). And a run has an order,
but no clock: "until", "within" or "for 5 minutes" still have no name.

#### Two contradictions that need no option

**A chain of three rules.** A contradiction can hide in three rules, no two
of which clash. The project is the front desk of a hotel
(`experiments/sets/eval22/hotel_chain`, with the saved run in
`experiments/examples/hotel_chain`), and the change adds R4 and R5:

```
R1   "WHEN a call of `check_in_guest` succeeds in a run with a plan
      THEN an earlier call of `ask_manager` in the run was approved"
     (=> (and check_in_guest_succeeded run_has_plan) ask_manager_approved)
R4   "WHEN a call of `ask_manager` is made THEN the run is not a late-arrival run"
     (=> ask_manager_called (not run_is_late_arrival))
R5   "WHEN a call of `check_in_guest` succeeds in a late-arrival run THEN the answer gives the night code"
```

1. A person sees it: a late arrival is checked in, in a run with a plan. R1
   demands that the manager approved, and R4 says the manager isn't asked
   in a late-arrival run.
2. Z3 doesn't see it. R4 applies only where `ask_manager_called` is true,
   and what R1 demands is another symbol, `ask_manager_approved`. Nothing
   says that an approved call is a call that was made. So in that run R4
   doesn't apply, and all the rules can be obeyed.
3. Our code and Z3 look for a rule that would clash if only it applied. In a
   late-arrival run with a plan in which a check-in succeeds, R1 and R5
   apply. If R4 applied there too, the rules couldn't all be obeyed: R4
   forbids the call in such a run. What R4 lacks to apply is
   `ask_manager_called`. So we ask about the pair R1, R4.
4. The model gets the words of R1 and one statement B, "TRUE:
   `ask_manager_called` (A call to ask_manager is made in the current
   run)". We tell it that B isn't given, and ask it eight times: must B be
   true in every situation where the requirement's condition is the case
   and the system has done what it demands?
5. 8 of 8 answers say yes. That's an assumed fact (3.2): where R1 applies
   and is obeyed, `ask_manager_called` holds. For R2, R3, R5 and R6, the
   same question about that statement got 8 of 8 "no".
6. With the fact, Z3 proves the conflict between R1 and R4, and the report
   quotes the fact. R5 isn't named: its condition only helped set up the
   situation, and the report names the rules that the clash needs (2.3).

> **1. Conflict (if the assumed facts hold): Conflict between manager approval and late-arrival rules**
>
> This depends on assumptions that are not stated in the requirements:
> - F1: Where R1 applies and is obeyed, a part of the condition of R4 holds:
>   If an earlier call to ask_manager was approved, then a call to
>   ask_manager was made in the run.

What the question tells the model, and why each sentence of it is there, is
in plan.md 5.6, under "Check 6". As in 3.2, how a system works doesn't count.
In the hotel project, a rule says that "the guest's card was verified at
check-in", and a change adds a rule about calls of `verify_card`. "Verified
at check-in" doesn't say "called in this run", so nothing is reported.

**Numbers that do not fit.** A contradiction can hide in numbers, with no
rule that says the opposite of another. In a mint project of ours
(`experiments/sets/eval33/mint_sum`, with the saved run in
`experiments/examples/mint_sum`), the change adds R6:

```
R2   "WHEN a call of `strike_blank` succeeds in a run
      THEN the number of tool calls and hand-overs of the run does not exceed `mint.max_actions`"
R3   "WHEN the configuration is checked THEN `mint.max_actions` is the integer 40"
R6   "WHEN vera sends an assayed request for a batch of b blanks, for every b from 1 up to 30
      THEN `strike_blank` succeeds b times AND the work is handed over to the assayer b times AND the plan is written once"
```

1. With 30 blanks, R6 asks for 30 strikes and 30 hand-overs, while R2 with
   R3 allows 40 tool calls and hand-overs. Each count fits on its own.
   Together they don't.
2. The model writes all three with numbers: `(<= tool_calls_and_handovers_count
   mint_max_actions)`, `(= mint_max_actions 40)`, and for R6
   `(= strike_blank_success_count assayed_batch_size)` and
   `(= handover_to_assayer_count assayed_batch_size)`. To Z3 these are just
   numbers, with nothing linking them.
3. So our code takes every two whole numbers that the rules use, and asks
   the model eight times, with their names and descriptions and no
   requirement: what does each one count? Is every single thing that one
   counts also counted by the other? Or is no single thing counted by both?
4. Here 8 of 8 answers say that every hand-over to the assayer is one of the
   tool calls and hand-overs. 8 of 8 say the same of every call of
   `strike_blank`, and 5 of 8 say that no call is a hand-over. That becomes
   an assumed fact: the total is at least the hand-overs plus the calls. The
   setting `mint_max_actions` "counts nothing", in 8 of 8 answers each time,
   and the answers call the size of the batch a part of no count.
5. One thing is still missing. Where R2, R3 and R6 all apply, the rules can
   be obeyed, for example with 5 blanks. Z3 reports a conflict only where a
   group of rules can't be obeyed at all (2.3).
6. So for a number that the conditions leave open, "b from 1 up to 30", we
   ask Z3 for the largest and the smallest value it may have. Then we try
   the group again with the number held there. With 30 blanks, the three
   rules can't be obeyed:

> **2. Conflict (if the assumed facts hold)**
>
> *Proven:* Requirements R2, R3, R6 cannot all be obeyed in this situation:
> assayed_batch_size = 30 ... The conditions leave assayed_batch_size open.
> This is the largest value they allow, 30; with other values the
> requirements may be obeyed. This depends on assumptions that are not
> stated in the requirements: F10: The number of times strike_blank
> succeeded cannot exceed the number of times strike_blank was called. F12:
> A total and its parts: tool_calls_and_handovers_count is at least
> handover_to_assayer_count plus strike_blank_call_count. ...

We try only the two ends, since limits and sums grow with the number. A range
that fits (b up to 15, so 30 actions) gives nothing.

### 5.2 A project too large for one document

A change is read together with the specs, in one document, so that old and
new rules get the same symbols. One document holds about 100 scenarios
before the translations get worse. TestingTheAgents, a real agent-system
project, has 472, in 33 spec files. A change to a project that size is
checked in parts, and you don't need an option for that:

1. **Our code splits.** It writes one document for each spec file that the
   change doesn't touch. That document holds the file, plus the files the
   change touches, with the change applied. So there are 32 or 33 documents
   of 13 to 49 scenarios. Every scenario keeps the label it has in the whole
   project, so R484 is the same rule in every part.
2. **The model and Z3 go through each part** as through any document. The
   model reads all parts at the same time, and the solver then takes 4 of
   them at a time (`--jobs`). A part that fails twice is left out, and the
   report names it.
3. **Our code puts the findings together.** A finding among the rules of the
   change can show up in every part, and the report shows it once. If any
   part has it without a doubt, it's shown that way, with the number of parts
   that have it so. If every part doubts it, it's shown as doubtful, with the
   number of parts that have it. A finding with a rule of another spec file
   shows up only in that file's part. What isn't doubtful comes first.

> **5. Conflict (found in 17 of 24 parts, R486 is a special case of R484): Conflicting rules for zero-size bulk requests**

This report checks against the 24 spec files of the application, leaving
out the 9 of its test harness. With `--against PATTERN`, a change is checked
only against the spec files whose names match. The count is worth reading.
The rules of the change are translated once for each part, each time with
other symbols. So a conflict that 17 of 24 parts find doesn't hang on the
symbols, and one that a single part finds may. "R486 is a special case of
R484" says that R486 applies only where R484 does. Two things get lost in
parts: a conflict that needs rules from three spec files, and the findings of
the kind "scenario" (2.4), which follow from one whole document.

The files of such a check, for the four changes of that project, are saved in
[experiments/TestingAgents/](experiments/TestingAgents/). They are the merged
text with its labels, the documents of the parts, the model's answers for
each, and the report. For the check against the code (5.3), there's also the
catalog and what that check asked.

### 5.3 A change that the code does not allow

Everything so far reads specs. But a change can also ask for something that
no spec forbids and that the project's code, as it is, can't do. Here's a
scenario from a change to the TestingTheAgents application, written for a
test set:

> WHEN a call of `set_page_metadata` by the seo agent succeeds for a page
> whose review is approved THEN a successful call of `publish_page` by the
> seo agent for the same page follows it in the run

No spec says that the seo agent must not publish. But in the code the seo
agent has four tools, and `publish_page` isn't one of them. And the change
says of itself that "it changes no agent definition".

To see this, speccheck has to know something about the code. It doesn't read
the code when it checks a change. It reads a **catalog** instead: one JSON
file for the project, made from the code beforehand. Here's the path from the
code to a finding:

```mermaid
flowchart TD
    CODE["the code of the project"] -- "a script of the project<br/>(no model)" --> ND["names and connections:<br/>seo is an agent,<br/>seo has the tool set_page_metadata"]
    CODE -- "the model reads the comments,<br/>one file at a time" --> F["facts: one sentence for a comment,<br/>with its words and its place"]
    ND --> CAT["catalog.json"]
    F --> CAT
    CAT -- "the model picks the names of one rule,<br/>our code takes the lines about them" --> Q["the model is asked: what has to<br/>happen for this rule, and what<br/>does the code say of it?"]
    RULE["one rule of the change,<br/>as a formula (part 2)"] --> Q
    Q -- "8 answers; what most of them<br/>agree on is a formula" --> Z["Z3: does the rule apply?<br/>can it be obeyed?"]
    RULE --> Z
    Z -- "it applies and<br/>cannot be obeyed" --> FIND["finding: against the code"]
```

**First, the code becomes a catalog.** You do this once for a project, and
again when its code has changed.

1. **A script of the project reads what the code declares. No model.** In
   the TestingTheAgents application, an agent is a YAML file. Here are three
   lines of `agents/seo.yaml`:

   ```yaml
   name: seo
   description: Reviews and improves page SEO metadata (title, description, keywords).
   tools: [get_page, get_seo_report, set_page_metadata, check_permission]
   ```

   The script (`experiments/agents/catalog.py`) writes a *name* for the
   agent and a *connection* for each of its tools:

   ```json
   {"name": "seo", "kind": "agent", "says": "Reviews and improves page SEO metadata (title, description, keywords).", "source": "agents/seo.yaml:1"}
   {"from": "seo", "link": "has tool", "to": "set_page_metadata", "source": "agents/seo.yaml:9"}
   ```

   A tool, a skill and a setting with its value (`runtime.max_tool_calls`,
   12) are names too. The script belongs to the project, because only the
   project knows where it declares its agents and tools. Another project
   needs its own script. The two small test projects have one each
   (`export_catalog.py`).

2. **The model reads the comments and writes the facts**
   (`python -m speccheck.catalog`). This is the only place where a model
   sees the code. It gets one file at a time and copies each statement of a
   comment. For a statement that says how the system behaves, it writes one
   sentence. From this comment in `harness/runtime.py`:

   ```python
   # The dispatcher's gates hold for a delegation as for any tool call: the configuration can switch it off,
   # and only an agent whose definition lists ``route_to_agent`` may delegate.
   ```

   it wrote this *fact* of the catalog, a sentence with its place in the
   code. It has no formula, and it isn't an assumed fact of 3.2:

   ```json
   {"id": "F171",
    "text": "The dispatcher's gates apply to a delegation just as they do to any tool call: the configuration can switch off delegation, and only an agent whose definition lists route_to_agent may delegate.",
    "about": ["route_to_agent", "tools.disabled"],
    "quote": "The dispatcher's gates hold for a delegation as for any tool call: [...]",
    "source": "harness/runtime.py:191",
    "status": "proposed"}
   ```

   Our code keeps a fact only if its quoted words are in the file. Nobody
   writes a fact by hand.

For this application the catalog holds 69 names, 76 connections and 593
facts (`experiments/sets/eval35/contentops/catalog.json`).

**Then a change is checked with the catalog** (`--catalog
catalog.json`). First the rules of the change are translated into formulas
as in part 2, and the catalog plays no part in that. Then each rule of the
change goes through four steps (`speccheck/code_check.py`). In them the
model never sees the code, only lines of the catalog.

1. **What does the change alter?** The model gets the names of the catalog
   and what the change says about itself, in its proposal and in the purpose
   of its spec files. It lists the names that the change says it alters,
   with the words that say so. Here: none. What a change alters isn't held
   against it: a change that gives the seo agent `publish_page` may demand
   that the agent uses it. A listed name is asked about once more before it
   counts (plan.md 5.9).
2. **What is the rule about?** The model gets the names of the catalog and
   the rule, and picks the names that the rule is about: `seo`,
   `set_page_metadata` and `publish_page` among them.
3. **What does the code say of them?** Our code takes everything the catalog
   has about those names and puts it into the question as text. Some of its
   lines:

   ```
   Connections:
   - seo has tool: get_page, get_seo_report, set_page_metadata, check_permission (these and no others)
   - has tool publish_page: only publishing

   Facts from the comments of the code:
   - F379 (services/workflow.py:66): The publish_page tool checks only that the page exists; [...]
   ```

   The model says, thing by thing, what has to happen for the rule to be
   obeyed, and gives each thing one of seven verdicts:

   - the code allows it
   - whoever has to do it has no means for it
   - the code refuses it
   - a limit is too low
   - the code does not check it
   - the change brings it
   - the code does not say

   For a thing that can't happen, it also writes a formula, in the symbols
   of the rule. Here, in 7 answers of 8:

   ```
   who:      seo
   does:     call publish_page for the same page after set_page_metadata succeeded
   code:     no means for it
   rests_on: seo, publish_page
   because:  seo has tool: get_page, get_seo_report, set_page_metadata, check_permission
             (these and no others), so it does not have publish_page.
   formula:  (not (and set_page_metadata_succeeded [...] publish_page_succeeded publish_page_caller_is_seo [...]))
   ```

4. **Z3 decides.** The formula is kept if most of the 8 answers agree on
   it. With it, we ask Z3 two questions about the rule: is there a situation
   in which it applies, and one in which it's obeyed? Here the rule applies,
   and it can't be obeyed. That's the finding, and it names the lines of the
   catalog that it rests on:

> **2. Against the code: R466 requires an action the agent cannot perform**
>
> *Proven, if the catalog of the code is right:* Requirement R466 demands
> what the code of the project, as it is, does not allow [...] seo has
> tool: get_page, get_seo_report, set_page_metadata, check_permission
> (these and no others), so it does not have publish_page. [seo,
> publish_page]

What each step gave is in `code_rules.json` in the report folder. It holds
the names that the change alters, and the names that were listed and then
taken off again. For every rule of the change, it holds the rule's names, the
formulas that the answers agreed on (under `facts`), and the verdict.

**The catalog is the team's file to keep.** After the code has changed, you
run the command that writes the facts again. It reads only the files that
changed and keeps every other fact, with its id and whatever a developer
marked on it. A developer marks a fact `"status": "confirmed"` when it's
right, and `"struck"` when it's wrong, and the check then leaves a struck fact
out. Between two commits of the real project, six days apart, 3 of 58 files
had changed. Of the 582 facts, 575 stayed and 7 were taken out and named,
and there were 18 new ones.

The check does seven more things in steps 1, 3 and 4, and plan.md 5.9 shows
each one on its example. Here are two. What a change brings itself, such as a
tool that doesn't exist yet, isn't held against it. And where a rule counts
against a limit of the code (an agent may make 12 tool calls and hand-overs),
the model only says what the rule counts, and our code and Z3 do the
counting.

Two things to keep in mind when you read such a finding:

- The proof starts from the catalog, and a model wrote the catalog. So the
  finding names what it rests on, and the fact behind it gives its place in
  the code.
- The seven verdicts of step 3 are there on purpose. A plain "does the code
  allow it?" would also get a "no" where the code just doesn't check
  something, or where the change itself adds what's missing.

This is an option: without `--catalog`, nothing changes. How often it's right
is in experiments.md, rows 8.7 to 8.28, and what it misses is in rows 9.26 to
9.39.

---

## 6. How we measure, and where the results are

### 6.1 How we measure

To say how good speccheck is, we need specs where we know the right answer,
so we make them ourselves. We write a small clean spec, then versions of it
with one defect added by hand, a *planted* defect:

```
experiments/sets/eval4/lockers_clean       5 rules, no defect
experiments/sets/eval4/lockers_overlap     one rule added: "WHEN the locker is in maintenance mode
                                           THEN the system opens no compartment". It must clash
                                           with rules 1 and 3, which both open a compartment.
experiments/sets/eval4/lockers_ambiguity1  rule 5 reworded from "for more than 72 hours"
                                           to "is still in its compartment after 72 hours"
```

Each version is a folder with the spec, which speccheck reads, and a file
`expected.json`, which holds the answer. For the change check of part 5, we do
the same with small OpenSpec projects and changes: some changes must be
reported, and some must give nothing. research.md lists every set.

Four things to know when you read a number:

1. **"Found in 12 of 12 runs."** The model answers a little differently each
   time, so we run every version several times, and every number counts
   runs.
2. **A false alarm** is a conflict reported where none was planted.
3. **Doubtful findings are set aside** when we count findings (3.3). They
   still stay in the report.
4. **A set is used like an exam.** It's tempting to tune the prompts until
   the test specs come out right, and then the result means nothing. So we
   write each set before a change to the design, together with the rule that
   decides whether the change stays. We use it as a test once (a few sets
   twice; research.md says which). After that it only counts as practice
   material.

### 6.2 Where the results are written

Each kind of result has one place:

| What | Where |
|---|---|
| what speccheck finds today, in one table | [README.md](README.md), "Where the project stands" |
| every idea that stayed and what came of it, one line for each that didn't, and the known limits | [experiments.md](experiments.md) |
| the test sets, and one row for each experiment | [research.md](research.md) |
| the problems in plain words, each with a real example | [research_issues.md](research_issues.md) |
| what's next | [plan.md](plan.md), section 2 |

---

## 7. What to open next

Start by running the commands in 2.6. Then open one spec in its four forms,
side by side, and follow a single rule through them:

```
specs/order/requirements.md   the text
specs/order/formal.json       the logic              (stage 1)
specs/order/findings.json     what was proven        (stage 2)
specs/order/report.md         the plain language     (stage 3)
```

After that, `specs/auth_openspec/` has the ambiguity of 3.1 and the assumed
fact of 3.2. The link of 3.2 is in
`experiments/examples/delete_property_links/`. Its report has only the
proofs, without the model's wording. The run saved in `specs/delete_property/`
*misses* that conflict: its D4 was translated in four different ways and
rejected.

Then the documents:

| File | What it gives you | When to read it |
|---|---|---|
| [README.md](README.md) | what speccheck is, a worked example with real output, how to read a report | when you want to use it |
| [QUICKSTART.md](QUICKSTART.md) | from a clone to a report on your own specs | when you try it for the first time |
| [commands.md](commands.md) | every command on one page | when you run it |
| [plan.md](plan.md) | what's next. Section 5 has the exact rule behind each decision, section 6 every JSON field | while you read the code |
| [experiments.md](experiments.md) | everything we tried: a row for each idea that stayed and what came of it, one line for each that didn't, and the known limits | before you change speccheck, so nobody tries a failed idea twice |
| [research.md](research.md) | the test sets, and one row for each experiment | when you write about the results |
| [research_issues.md](research_issues.md) | every problem we ran into, in plain words, each with a real example and its result | when you prepare a talk or a paper |
| [research_log.md](research_log.md) | the archive: every experiment behind what stayed, in the order it happened, and the list of steps | only for writing the paper |

Then the code. README.md lists every file and folder ("Files"), with the
package in pipeline order. On a first reading it's easier to take `checks.py`
before `formalize.py`, because it's the part that section 2 described:

| File | Lines | What to look for |
|---|---|---|
| `speccheck/llm.py` | 200 | one function, `ask`: a prompt goes in, N answers come out as JSON. Plus two small helpers the other files use: `object_schema` writes the JSON schema an answer must follow, and `in_threads` asks about every item of a list at once |
| `speccheck/logic.py` | 260 | `model` and `impossible`, the two questions for Z3 (1.2), and `same_meaning` |
| `speccheck/checks.py` | 900 | `_search` forces rules to apply (2.3), and `clashing_end` tries a number at the two ends of its range (5.1). Then come `find_conflicts` (3.2), `find_gaps` and `find_scenarios` (2.4). `_mark_examples` decides whether an example describes the situation of a conflict (5.1) |
| `speccheck/formalize.py` | 870 | the six steps of 3.4. The prompts at the top show what the LLM is asked |
| `speccheck/probe.py` | 1,160 | the nine kinds of question of step 6 (plan.md 5.6 lists them), in the order they're asked. `_ask` is what the six questions about a pair of rules share, and `ask_about_each_rule` asks about one rule in a concrete situation (3.1, 3.2) |
| `speccheck/explain.py` | 430 | `evidence` writes the *Proven* lines, and the wording prompt sits above it |
| `speccheck/cli.py` | 370 | `_run` calls the stages one after the other: `_document` (what is checked), `_models` (stage 1), `_findings` (stage 2), `_against_the_code` (5.3), then the wording |
| `speccheck/change.py` | 540 | part 5: `merge` applies a change to the specs and labels the scenarios, `after_model` sets the removed rules apart, `about_change` selects the findings, and `parts` and `combine_parts` handle a project too large for one document (5.2) |
| `speccheck/catalog.py` | 320 | 5.3: `draft` has the model write the facts of a catalog from the comments of every file. `update` keeps an existing catalog and reads only the files that changed |
| `speccheck/code_check.py` | 950 | 5.3: `against` holds each rule of a change against the catalog. `altered` and `confirmed` ask what the change alters, `new_names` lists what it brings, `_counts_of` makes a fact of what a rule counts against a limit, and `_verdict` puts the two questions to Z3 |

About four lines in ten of these files are comments, docstrings and prompts.

### A small glossary

| Term | In one line | Example |
|---|---|---|
| symbol | a name for one thing the text is about: a yes/no, a number, or one of a few values | `inventory_available` |
| formula | a logical expression over symbols, written in SMT-LIB (1.1) | `(and order_submitted (not inventory_available))` |
| solver | Z3: give it formulas, and it shows a situation where they all hold, or proves there's none (1.2) | "an order is submitted, no stock" |
| situation | a value for every symbol: one snapshot, or one run with `--whole-run` | `order_submitted = true, inventory_available = false` |
| rule | one requirement in logic: if the condition holds, the demand must hold | R2 in 2.1 |
| condition, demand | when the rule applies, and what must hold then (`antecedent` and `consequent` in the JSON) | `order_canceled`, `payments_refunded` |
| translation | one LLM answer that writes a rule in logic | `(=> (= failed_attempts 5) account_locked)` |
| reading | one meaning of the words | "exactly 5" and "5 or more" are two readings |
| sample | one of the 8 independent LLM answers to the same question. `--samples` sets the 8 | the 8 translations of R3 |
| rejected | said of a rule whose translations scatter. It's left out of the conflict and gap checks | D4 in `specs/delete_property` |
| witness (`when`) | the situation Z3 gives as its example | "an order is submitted, no stock" |
| assumed fact | common sense about the words, guessed by the LLM. It can add a finding or mark one doubtful, but never removes one | "access cannot be granted and denied" |
| voted fact | an assumed fact that the model proposes and more than half of its answers hold | "the number of failed attempts is not negative" (3.2) |
| link | an assumed fact that restates one rule in the other rules' terms | "removed means not retained" |
| event, trigger | an event is something that happens at one moment. A rule's trigger is the event it reacts to | `order_submitted` |
| doubtful | said of a proven conflict or gap that's probably not real | two events at once |
| special case | a rule that applies only where another rule does | "R486 is a special case of R484" (5.2) |
| change | in an OpenSpec project, a folder with what's added, modified or removed in the specs | `specs/auth_change/openspec/changes/admin-never-locked` |
| requirement, scenario (OpenSpec) | a heading, and a WHEN/THEN block under it. Each scenario becomes one rule | "Account Lockout", "Lockout threshold" (part 5) |
| scenario (finding) | a situation the rules allow. The author says whether it was meant | an order fulfilled, none submitted (2.4) |
| example | an OpenSpec scenario that describes one concrete case, not a rule for all cases. A pattern you give picks them out | "Example: the parcel was never delivered" (5.1) |
| run | for an agent, one request from start to end (5.1). For speccheck, one check of a spec | "found in 12 of 12 runs" (6.1) |
| part | one document of a project too large for one: a spec file plus the files of the change | "found in 17 of 24 parts" (5.2) |
| formal model | one `formal.json`: symbols, assumed facts and rules | `specs/order/formal.json` |
| question | something small we ask the LLM 8 times, after the translation (`probe.py`). plan.md 5.6 lists the nine kinds | "can a payment be taken and refused in the same snapshot?" (3.2) |
| planted | said of a defect we put into a test spec on purpose | `lockers_overlap` (6.1) |
| false alarm | a conflict reported where none was planted | 6.1 |
| finding | one thing reported to the author: a conflict, a gap, an ambiguity or a scenario. With a catalog, also a demand against the code | part 4 |
| catalog | one JSON file with what a project's code declares (names, connections) and what its comments say (facts). It's an option of the check of a change | `--catalog catalog.json` (5.3) |
