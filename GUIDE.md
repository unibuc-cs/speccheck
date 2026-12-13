# speccheck: a guided tour


| Part | What it covers |
|---|---|
| [0](#0-the-whole-project-on-one-screen) | the whole project on one screen |
| [1](#1-background) | how to read a formula, and what the Z3 solver does |
| [2](#2-the-basic-pipeline-on-one-small-spec) | the basic pipeline, followed on a spec of five rules |
| [3](#3-four-ways-the-translation-goes-wrong-and-the-four-repairs) | the four things that go wrong, and the repair for each |
| [4](#4-how-sure-is-a-finding) | how much to trust a finding |
| [5](#5-checking-a-change-against-the-specs-that-exist) | the same check for a change to specs that already exist (OpenSpec), and a change held against the code of its project |
| [6](#6-where-we-are) | how we measure, and where the results are written |
| [7](#7-what-to-open-next) | what to run and read, in order, and a small glossary |

---

## 0. The whole project on one screen

Requirements are written in plain language, and plain language lets mistakes
through. Three kinds matter here:

- two requirements contradict each other: one says "place the order on
  backorder", another says "never backorder";
- a case is left out: nothing says what should happen when no order was submitted;
- a sentence can be read in two ways: does "reaches 5" mean exactly 5, or 5 or more?

Usually nobody notices until the code is written. The
[Kiro blog](https://kiro.dev/blog/deep-spec-analysis/) describes a way to catch
these mistakes earlier: let a language model translate the requirements into
logic, and let a solver *prove* what is wrong with that logic. This project
rebuilds that idea as a small prototype, to understand how it works and to
measure how well it does.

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

Three parties are at work, and it helps to keep them apart:

| Who | What it does | Can it be wrong?                        |
|---|---|-----------------------------------------|
| the LLM | translates the text into logic (stage 1) and puts the results into words (stage 3) | yes                                     |
| Z3, the solver | proves every conflict, gap and scenario (stage 2) | no, not about the formulas it was given |
| our Python code | decides which questions Z3 is asked, and does the counting and voting | code with tests, not formally proven :) |

That table holds the main idea of the whole project. Z3 never makes a mistake
about the formulas it is given, but those formulas were written by a language
model, and a language model does make mistakes. So most of the work, and most
of the code, deals with one question: can we trust the translation, and when
we cannot, do we say so clearly?

The same tool also checks a *change* against specs that already exist, which
is how OpenSpec projects work. That is part 5.

To give an idea of the size: about 6,500 lines of Python now, half of them comments
and prompts, one local model (Qwen3.8, 27B), and results measured on more than
400 versions of small specs and more than 500 changes. Part 6 says how we measure, and where
the results are.

---

## 1. Background

### 1.1 How to read a formula

The formulas use a notation called SMT-LIB. It looks odd at first, because the
operator comes first, inside the parentheses:

| You see | Read it as |
|---|---|
| `(and a b)` | a and b |
| `(not a)` | not a |
| `(=> a b)` | if a then b |
| `(= x 5)` , `(>= x 5)` | x is 5 , x is 5 or more |
| `(xor a b)` | exactly one of a and b is true |

A longer formula is read from the inside out:

```
(=> (and order_submitted (not inventory_available)) order_on_backorder)
     └──────────── if this ─────────────────────┘   └── then this ──┘

"if an order is submitted and inventory is not available, the order is on backorder"
```

There is one trap, and it matters later. In logic, `(=> a b)` is true whenever
`a` is false. Think of "if it rains, I take an umbrella": on a sunny day you
have not broken that promise, whatever you carry. We will need this in 2.3.

### 1.2 What Z3 does

Z3 is a solver. You hand it some formulas, and it answers exactly one kind of
question:

> Is there a situation in which all these formulas hold?

The answer is either "yes" (the technical word is *satisfiable*), together
with one such situation, or "no" (*unsatisfiable*). That "no" is a proof: no
such situation exists.

A *situation* is simply a value for every symbol, a snapshot of the system:
`order_submitted = true, inventory_available = false`, and so on.

That is all Z3 does. Whenever the documents say that something is counted,
voted on, grouped or repeated, it is our Python code doing it, and each time
it asks Z3 this one question.

How do you prove anything with a tool that only looks for situations? You ask
it for a counterexample. If Z3 proves that no counterexample exists, the thing
you wanted to know is true. The project uses this in three forms:

| We want to know | We ask Z3 for a situation where... | If Z3 proves there is none |
|---|---|---|
| do the formulas T1 and T2 mean the same? | one holds and the other does not: `(xor T1 T2)` | they mean the same |
| does fact F follow from the facts G? | G holds and F does not: `(and G (not F))` | F follows from G |
| can the rules be obeyed in situation S? | S holds and every rule holds | they cannot: a **conflict** |

When Z3 answers "yes" instead, the situation it returns is useful too. It
becomes the concrete example shown to the person. The other documents call it
the *witness*, and the JSON files store it in a field named `when`.

---

## 2. The basic pipeline, on one small spec

We now follow one small spec through the three stages. It is the
order-processing example from the Kiro blog, in `specs/order/requirements.md`:

```
R1: WHEN an order is submitted AND inventory is available, THE Order System SHALL fulfill the order.
R2: WHEN an order is submitted AND inventory is unavailable, THE Order System SHALL place the order on backorder.
R3: THE Order System SHALL NOT place any order on backorder.
R4: WHEN an order is canceled, THE Order System SHALL refund all associated payments.
R5: WHILE an order is in a canceled-and-refunded state, THE Order System SHALL NOT fulfill the order.
```

### 2.1 Stage 1: the LLM translates

The model first decides which facts the text is about, and gives each one a
name. These named facts are the *symbols*:

```
order_submitted        yes/no    "An order has been submitted by a customer."
inventory_available    yes/no    "The inventory for the ordered items is available."
order_on_backorder     yes/no    "The order system has placed the order on backorder."
...                    (7 in all)
```

Then it writes each requirement as a *rule* with two halves: when the rule
applies (the *antecedent*) and what must be true then (the *consequent*).

| Rule | when (antecedent) | then (consequent) |
|---|---|---|
| R1 | `(and order_submitted inventory_available)` | `order_fulfilled` |
| R2 | `(and order_submitted (not inventory_available))` | `order_on_backorder` |
| R3 | `true` (always) | `(not order_on_backorder)` |
| R4 | `order_canceled` | `payments_refunded` |
| R5 | `order_canceled_and_refunded` | `(not order_fulfilled)` |

Each row means "if antecedent, then consequent". The result is saved as
`formal.json`, and that file is all the next stage ever sees.

### 2.2 Stage 2: Z3 looks for three kinds of situation

No language model is involved here. Our code asks Z3 for three kinds of
situation, and each kind becomes a finding:

| Finding | What it says | In the order spec |
|---|---|---|
| **conflict** | in this situation the rules cannot all be obeyed | an order is submitted and there is no stock: R2 says backorder it, R3 says never |
| **gap** | in this situation no rule applies | no order submitted, none canceled: what should the system do? |
| **scenario** | the rules allow this. Was it meant? | an order is fulfilled although none was submitted |

There is a fourth kind of finding, the *ambiguity*. It works differently, and
section 3.1 explains it.

### 2.3 How a conflict is found

The obvious question for Z3 is "is there a situation in which all five rules
hold?". It does not work. Z3 answers yes, and shows the situation in which no
order is submitted and none is canceled. The four rules that have a condition
demand nothing there (the umbrella on a sunny day, from 1.1), and R3 is obeyed
because nothing is on backorder. All five rules hold, and we have learned
nothing about R2 and R3.

So we do not let Z3 pick the situation. We fix it ourselves, with the "when"
part of a rule, and ask two questions:

| | What Z3 is given | Z3 answers | What that tells us |
|---|---|---|---|
| question 1 | only the "when" part of R2: `(and order_submitted (not inventory_available))` | yes | this situation can happen |
| question 2 | the same "when" part, and all five rules | no | in this situation the rules cannot all be obeyed: a **conflict** |

Adding the "when" part of a rule to the question is called *forcing the rule
to apply*. The answer to question 2 is "no" because, once an order is
submitted and there is no stock, R2 demands the backorder and R3 forbids it.

Our code asks these two questions for every rule on its own, for every pair of
rules and for every group of three. For a pair, both "when" parts are added.
Question 1 then drops the pairs that can never apply together, such as R1 and
R2: stock cannot be available and unavailable at once. The report names only
the rules that the clash needs, here R2 and R3, and not all five.

### 2.4 How a gap and a scenario are found

**A gap** is a situation in which something happens and no rule says what to
do. Our code takes each *event*, which is something that happens at one
moment, such as "an order is submitted". For each event it asks Z3: is there a
situation in which this event happens and the "when" part of every rule is
false?

| Question to Z3 | Answer | Why |
|---|---|---|
| an order is submitted, and no rule applies? | no | with stock R1 applies, without stock R2 applies |
| an order is canceled, and no rule applies? | no | R4 applies |
| no event happens, and no rule applies? | yes | nothing happened, so no rule was asked for anything |

R3 is left out of this check. It has no "when" part: it forbids something in
every situation and reacts to nothing, so it never says what to do.

The order spec has only the last gap. The report marks it "no event happens",
because it is rarely a problem: when nothing happens, a system normally just
waits. A spec with R1 and without R2 would have a real gap: "an order is
submitted, inventory is not available, and no rule applies".

**A scenario** is a situation that the rules allow, although the author may
not have meant to allow it. For each rule we ask Z3: is there a situation in
which all rules hold, this rule does *not* apply, and what it demands happens
anyway? For R1 the answer is yes:

```
order_fulfilled = true, order_submitted = false     an order is fulfilled although none was submitted
```

The rules allow this because R1 says "when an order is submitted, fulfill
it", and not "fulfill an order only when one was submitted". The tool cannot
know whether that matters, so it shows the situation and the author decides.
The reverse also exists: a situation that the rules make impossible, which the
report shows as "ruled out".

Gaps and scenarios are easy to confuse. In a gap the spec says nothing. In a
scenario the spec does decide, and the question is whether that was intended.

### 2.5 Stage 3: the LLM rewords

The findings are facts about formulas, which nobody wants to read. So the model
is asked to say each one in the words of the requirements, and to offer two
choices: keep the text as it is, or make one specific change.

> **1. Conflict: Backorder Requirement Conflict**
>
> [...] In the situation where an order is submitted but inventory is
> unavailable, R2 requires the system to place the order on backorder, while
> R3 explicitly forbids the system from placing any order on backorder.
>
> - **A) Keep as-is:** [...]
> - **B) Change:** Remove R3 entirely, or modify R3 [...]
>
> *Proven:* Requirements R2, R3 cannot all be obeyed in this situation:
> - FALSE: inventory_available
> - TRUE: order_submitted

Two things keep this stage honest. The model is told that the finding is
proven and that it may only reword it. And under each explanation the report
prints the lines marked *Proven*, which are the exact facts from Z3, so you
can compare the wording with what was actually shown.

### 2.6 Try it now

You do not need a GPU for this. The repository contains a saved `formal.json`
for the order spec, so the solver stage can run without the model. The report
then holds the proven facts, without the wording. From the project folder,
inside its `.venv`:

```
python -m speccheck specs/order/requirements.md --formal specs/order/formal.json --out out
python -m pytest tests
```

It is also worth spending five minutes with Z3 directly. Start `python` in the
project folder and paste this:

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

## 3. Four ways the translation goes wrong, and the four repairs

What you have seen so far is the easy part. If the model always translated
correctly, the project would end here. It does not, and when the translation
is wrong, Z3 goes on to prove something about the wrong formulas, with
complete confidence.

Four things go wrong in practice. Each has its own repair, and each repair
leaves a visible trace in the report, so the reader can tell how far to trust
a finding:

| What goes wrong | Example | The repair | What the report shows |
|---|---|---|---|
| a sentence has two meanings, and the model silently picks one | "reaches 5": exactly 5, or 5 or more? | the ambiguity check (3.1) | an **Ambiguity**: a question to the author |
| two rules say opposite things in different words, and Z3 sees two unrelated symbols | "grant access" and "deny access" | assumed facts: voted, links, and questions about two outcomes (3.2) | "Conflict (**if the assumed facts hold**)" |
| a finding appears that is not real: the logic is one snapshot, an example is read as a rule, two things are taken for one, or a formula says more than its rule | two events "at the same moment"; "it never succeeds for a load that is marked" written as "it never succeeds" | the doubtful mark, for one of five reasons (3.3 and 5.1) | "Conflict (**doubtful**: ...)" |
| another run picks other symbols, and gives other findings | a conflict found in one run and missed in the next | several symbol sets (3.4) | "**found with 3 of 3** symbol sets" |

The next four sections take them one by one.

### 3.1 Does a rule have only one meaning?

Take this rule from the login spec in `specs/auth_openspec`: "WHEN the number
of failed attempts on an account reaches 5 THEN the system locks the account".
Most people read it without hesitating, and yet two developers could build two
different systems from it:

```
reading A   exactly 5      (=> (= failed_attempts 5)  account_locked)
reading B   5 or more      (=> (>= failed_attempts 5) account_locked)
```

The two readings disagree in one situation only: 6 failed attempts, and the
account *not* locked. Reading A is obeyed there, because it says nothing about
6 attempts. Reading B is broken, because it demands the lock. Both parts of
the situation are needed: at 5 attempts the two readings agree, and a locked
account obeys both.

Left alone, the model picks one reading and says nothing. The tool has three
ways to notice that there are two.

1. **Sample.** The model translates the rule eight times, independently, and
   our code puts the translations that mean the same into one group. Two
   translations mean the same when Z3 proves that no situation tells them
   apart (the first row of the table in 1.2). If two or three of the eight
   form a second group, that group is a second reading. If the eight scatter
   widely (4/2/2, for example), the rule is rejected and has to be rewritten,
   unless they differ only in the symbols they use (the vote, below).
   The weakness of sampling is that one model tends to make the same choice
   every time. Here the eight split seven to one, which counts as agreement.

2. **Ask about a concrete case.** If sampling gave no second reading, the
   model is asked what else the words could mean. Here it proposes reading B.
   Z3 then finds the situation in which the two readings disagree, the one
   above, and the model is asked about it eight times:

   ```
   Requirement   WHEN the number of failed attempts on an account reaches 5
                 THEN the system locks the account
   Situation     the number of failed attempts is 6; the account is not locked
   Reading A     exactly 5: the requirement is obeyed in this situation
   Reading B     5 or more: the requirement is broken in this situation
   Question      do the words of the requirement support A, B, or either?
   ```

   Our translation stands only if it gets more than half of the answers. Here
   "exactly 5" got one answer and "5 or more" got six, so the rule is reported
   as ambiguous. This step is in `probe.py`.

3. **A second model (optional).** A model from another family translates the
   same rule eight times, and our code counts, with Z3, how many of these
   translations mean the same as ours. If half or fewer do, the rule is
   reported as ambiguous. The idea: two different readers translate a clear
   sentence the same way, so when they differ, the sentence is probably the
   reason.

**When the translations differ only in their symbols, they vote.** Not every
split is two readings. For a real rule the list of symbols often has a
general and a specific symbol for the same outcome, and the eight
translations pick different ones (one of the eight was not a formula here):

```
"WHEN move succeeds THEN display success message with archived name and list of updated specs"
3 x  move_succeeds => success_message_displayed
2 x  move_succeeds => (and success_message_displayed spec_summary_displayed)
1 x  move_succeeds => (and success_message_displayed specs_updated)
1 x  move_succeeds => (and success_message_displayed updated_specs_tracked spec_summary_displayed)
```

These are four groups, and the rule would be rejected. Yet all seven agree
on the success message.

1. Our code checks that the split is about symbols: no two translations that
   use the same symbols differ in meaning. "Exactly 5" and "5 or more" use
   the same symbols, so that rule never gets here. It stays a question.
2. For each translation, our code asks Z3 which of the others entail it: is
   there a situation in which the other one holds and this one does not? The
   first line is entailed by all seven.
3. The strongest translation that more than half of them entail becomes the
   translation of the rule, here the first line. The rule is accepted, and
   `formal.json` records `"voted": "7/7"`. If no translation has such a
   majority, the rule stays as it was.

A voted rule can say less than its words: the list of updated specs is not
in the formula. That is the price of keeping the rule in the checks.

**When a rule has no symbol for what it demands, it is read again.** The
model lists the symbols for the whole document in one answer, and for a
long document it leaves some out. A rule then cannot be written:

```
"WHEN file write fails THEN let the error bubble up naturally with file path"
file_write_failed => true
```

The model understood the rule; the list has no symbol for the error. A
translation like this one demands nothing.

1. Our code takes the rules that are not accepted and have a translation
   that demands nothing.
2. The model reads those rules again, alone, in one call. It is shown the
   symbols so far and told that something these rules demand has no symbol.
   Here it adds `error_bubbles_up_with_path`.
3. The rules are translated eight more times with the longer list. Here all
   eight say `file_write_failed => error_bubbles_up_with_path`.
4. Our code keeps a new translation only if it is accepted now, and a new
   symbol only if such a translation uses it. So a second read that helps
   no rule changes nothing.

The same is done for a rule whose translation can never be obeyed. Without
a symbol for what a rule demands, the model sometimes writes the demand as
`false`, or uses one symbol for two things:

```
"WHEN a call of `declare_storm_day` is made THEN the agent making it is the safety agent"
first    declare_storm_day_made => false
again    declare_storm_day_made => (= declare_storm_day_agent declare_storm_day_agent_safety_agent)
```

The first line says that the tool is never called, and every rule that
makes it called clashes with it. Z3 finds such a translation: the condition
can hold, and the condition and the demand cannot hold together. The rule
is not rejected for it, because some rules are right that way ("it is never
made in an emergency run"). It goes through steps 2 to 4 above, and keeps
its first translation unless the new one is accepted and can be obeyed.

The three ways together, as a diagram:

```mermaid
flowchart TD
    S["8 translations of one rule,<br/>grouped by meaning"] --> Q1{"how do they split?"}
    Q1 -- "scattered: 4/2/2 ..." --> REJ["REJECTED<br/>the rule must be rewritten"]
    Q1 -- "a split only in<br/>the symbols used" --> V["VOTE<br/>the strongest translation that<br/>more than half of them entail"]
    V --> P
    Q1 -- "8, or 7/1" --> P["the LLM is asked:<br/>what else could these words mean?"]
    Q1 -- "6/2 or 5/3" --> P2["the second group<br/>is the other reading"]
    P -- "another reading" --> Q2{"8 answers about the situation<br/>where the readings differ:<br/>does our translation get<br/>more than half?"}
    P -- "none that differs" --> Q3
    P2 --> Q2
    Q2 -- "no" --> AMB["AMBIGUOUS<br/>a question to the author"]
    Q2 -- "yes" --> Q3{"optional second model:<br/>do more than half of its<br/>8 translations mean the same?"}
    Q3 -- "no" --> AMB
    Q3 -- "yes, or not used" --> OK["ACCEPTED<br/>one meaning"]
```

The report does not give a verdict on an ambiguity. It asks a question (this
is real output):

> **1. Ambiguity: Ambiguity in lock threshold**
>
> Requirement R3 is ambiguous because it is unclear whether the account
> should be locked when the number of failed attempts is exactly 5 or when it
> is 5 or more. [...] Which did you mean?

Until the author answers, the checks go on with reading A, so another finding
may exist only because of that choice. The solver therefore tries each
ambiguous rule once more with its other reading. In the login spec that
changes nothing. In a spec for topping up a phone it does
(`experiments/examples/topup_reading`). Its rule R4 is "WHEN a customer enters
a wrong PIN for the third time THEN the system locks the account for 24
hours". It was read as "exactly the third time", so nothing says what to do at
the fourth wrong PIN, and the report has a gap there. With the other reading,
"the third time or later", R4 applies and the gap is gone. The title of the
gap says so:

> **4. Gap (depends on the reading of R4): Unclear PIN lock trigger**
>
> The requirements do not specify what the system must do when a customer
> enters a wrong PIN for the fourth time. This gap exists only if R4 is read
> to mean the account locks strictly when the count reaches three; [...]

### 3.2 Telling the solver what the words mean

Here are two more rules from the same login spec:

```
R1  "WHEN a user submits a correct password THEN the system grants access"
    (=> (and password_submitted password_correct) access_granted)

R4  "WHEN a user submits a password for a locked account THEN the system denies access"
    (=> (and password_submitted account_locked) access_denied)
```

Anyone can see the problem: what happens when someone enters the correct
password for a locked account? R1 says grant access, R4 says deny it. Z3 does
not see it. To Z3, `access_granted` and `access_denied` are two unrelated
yes/no values, and when we ask about that situation it calmly answers:

```
access_granted = true, access_denied = true        both rules obeyed, no conflict
```

What is missing is a piece of common sense that nobody wrote down: access
cannot be granted and denied at once. The repair is to let the model supply
such facts, with some care.

#### Voted facts

A *voted fact* is a piece of common sense that the model proposes and that
most of its answers agree on. It is made in four steps:

1. **The model is asked eight times** to list the statements that are always
   true because of what the symbols mean. It sees only the symbols and their
   descriptions, not the requirements, so it cannot pass off a requirement as
   a fact.
2. **Each of the eight answers is a list of facts**, and every fact is a
   sentence with its formula. For example: "The system cannot simultaneously
   grant and deny access", `(not (and access_granted access_denied))`. An
   empty list is a valid answer too.
3. **The answers vote.** Every fact in every answer is a candidate. An answer
   votes for a candidate when Z3 proves that the candidate follows from the
   facts in that answer (the second row of the table in 1.2). So answers that
   say the same thing in different words vote for the same candidate.
4. **Our code keeps a candidate that has more than half of the eight votes.**
   It is then called an *assumed fact*, and it is saved in `formal.json` with
   its votes.

This is the vote in one run of the login spec:

| Candidate | Votes | Kept? |
|---|---|---|
| access cannot be granted and denied at once | 6 of 8 | yes |
| the number of failed attempts is not negative | 6 of 8 | yes |
| a locked account grants no access | 1 of 8 | no. It says what the system should do, not what the words mean |

In the run saved in `specs/auth_openspec/`, the first two have 7 of 8 votes.

#### How the conflict search uses a fact

The conflict search of 2.3 forces pairs of rules to apply, and one pair is R1
and R4. Their two "when" parts together give the situation from above: a user
submits the correct password for a locked account. In it, as in every
situation it builds, the search asks its question twice:

| | What Z3 is given | Z3 answers | Result |
|---|---|---|---|
| search 1 | the situation and the rules | yes, with `access_granted = true` and `access_denied = true` | no conflict from the rules alone |
| search 2 | the situation, the rules and the assumed facts | no: access cannot be granted and denied at once | a **conflict**. The report says "if the assumed facts hold" and quotes the fact |

Search 1 never sees the facts, so a fact can add a conflict and can never hide
one. We learned this the hard way. Early in the project, seven of eight
answers agreed that "an order cannot be both fulfilled and canceled". That is
a business rule, not a fact about what the words mean, and at the time it made
a real conflict in the order spec disappear.

#### Links

Voted facts do not solve every case. The second example of the Kiro blog
(`specs/delete_property`) has these two requirements:

```
D2   "WHEN a Property Owner confirms deletion, THE Platform SHALL remove the
      Property record from the Platform"
     (=> deletion_confirmed property_record_removed)

D4   "THE Platform SHALL implement soft deletion to retain Property records in
      the database for audit purposes while hiding them from the user interface"
     (=> property_deleted (and property_record_retained_in_db property_hidden_from_ui))
```

D2 removes the record and D4 keeps it. Z3 does not see the clash, because
`property_record_removed` and `property_record_retained_in_db` are two
unrelated symbols: a record can be removed and retained at once. No fact was
voted to connect them, because the symbols alone do not settle it: a record
"removed from the Platform" could still be in the database.

A *link* takes the connection from the text of D2 instead. It is made in four
steps:

1. **Our code picks D2**, because what D2 demands is written with a symbol
   that no other rule uses, `property_record_removed`.
2. **The model translates D2 again, eight times, without that symbol.** It may
   use only the symbols of D2's own "when" part and the symbols with which
   the other rules say what they demand, such as
   `property_record_retained_in_db` from D4. It may also answer that these
   symbols cannot express D2.
3. **Our code groups the eight answers by meaning**, as in 3.1. Here all eight
   said the same: `(=> deletion_confirmed (not property_record_retained_in_db))`,
   "when the owner confirms the deletion, the record is not retained in the
   database". A meaning with more than half of the answers becomes the link.
4. **The link is tested before it is used**, because "remove" could still
   mean "hide". The model is shown the text of D2 and the one situation that
   would prove the link wrong: the owner has confirmed the deletion, and the
   record is still in the database. It is asked eight times whether this
   could be true in a system that does everything D2 demands. The link is
   kept only if more than half of the answers say "impossible". For D2 all
   eight did.

A link is used like a voted fact, only in search 2. With it, Z3 sees that D2
means "not retained" where D4 says "retained", and the conflict between D2 and
D4 is found. The report says "if the assumed facts hold" and quotes the link,
so the reader can judge whether "remove" really means that.

The test of step 4 has a blind spot: it does not show the rule's own symbol.
That matters when a link only moves a rule's demand to another symbol of the
same kind. In a spec for a dispatcher of parcels, a change adds a second
limit (`experiments/examples/parcels_twins`):

```
R1   "... `shipping.max_parcels` is the integer 20"          (= max_parcels 20)
R6   "... `shipping.max_batch_parcels` is the integer 50"    (= max_batch_parcels 50)
```

1. **The link step** translated R6 again without its own symbol, and all
   eight answers moved the demand to the other setting: `(= max_parcels 50)`.
2. **The test of step 4** showed the text of R6 and a situation in which
   `max_parcels` is 51. All eight answers said "impossible": the model took
   the setting it was shown for the one in the requirement. With that link,
   R1 (20) and R6 (50) would clash.
3. **So our code asks once more**, when a link is the rule's own demand with
   one symbol swapped for another. The model sees both symbols with their
   descriptions, and no requirement: "A: max_batch_parcels = 50 (The
   configured maximum number of parcels in a batch). B: max_parcels = 51
   (The configured maximum number of parcels). Can A and B both hold?"
4. **All eight answers said "possible"**, so the two symbols are two things
   and the link is left out. A link stays only if most answers say
   "impossible". That is what "an earlier call of `request_signoff` was
   approved" and "`request_signoff` is not called" got, a link that a real
   conflict needs (5.1).

#### Questions about two outcomes

Voted facts come from an open question ("which facts connect these
symbols?"), and the answers often do not mention the pair that matters. Take
these two rules of a canteen spec (`experiments/sets/eval7/canteen_overlap`):

```
C1   "WHEN a student taps the card at the till AND the card balance covers the meal,
      THE Canteen System SHALL take the price from the balance."
     (=> (and card_tapped (>= card_balance meal_price)) payment_taken)

C6   "WHILE the canteen is closed for holidays, THE Canteen System SHALL refuse all payments."
     (=> canteen_closed_for_holidays payment_refused)
```

A student who taps the card during the holidays falls under both. Z3 sees no
conflict, because `payment_taken` and `payment_refused` are two symbols and no
voted fact said that they exclude each other. That was a miss in 3 of 3 runs.
So the pair is asked about directly, in four steps:

1. **Our code and Z3 pick the pairs of rules worth asking about.** Both rules
   must be able to apply in the same situation, they must not react to two
   different events (that conflict would be doubtful anyway, see 3.3), and
   what they demand must share no symbol. C1 and C6 qualify. This spec has
   four such pairs.
2. **The model is asked eight times about the two outcomes alone.** It does
   not see the requirements, only this:

   ```
   Statement A:   TRUE: payment_taken (The system has deducted the meal price from the card balance)
   Statement B:   TRUE: payment_refused (The system has declined the payment request)
   Question:      can A and B both hold in the same snapshot?   possible / impossible / unclear
   ```

3. **Our code counts.** If more than half of the answers say "impossible",
   that becomes an assumed fact. Here all eight did:
   `(not (and payment_taken payment_refused))`, "A payment cannot be
   successfully taken and refused at the same time."
4. **Z3 proves the conflict** between C1 and C6 in search 2, like any conflict
   that needs a fact, and the report quotes the fact.

Of the other three pairs, two were called possible ("send a reminder" and
"refuse all payments" can both happen). The third was called impossible:
"refuse all payments" against "add the top-up to the balance". Nobody had
planted that conflict, and it is a fair one. This is the price of the step: it
finds conflicts said in other words, and it also reports more conflicts than
we planted (experiments.md 4.1).

**What the question says does not count.** On a real project the model often
answered "impossible" for two reasons that are not in the words. The
prompt names both:

1. How a system works. "The request is refused" and "nothing is written to
   the audit log" can both be true, although a system would usually log a
   refusal.
2. Two things taken for one. "The limit is 40 tool calls" and "no tool was
   called" are about a setting and about a run.

### 3.3 Marking the findings that are probably not real

The formulas describe one snapshot of the system, with no "before" and no
"after". This produces findings that are correct as logic and meaningless in
practice. They come in two shapes, which are told first. A third reason
for a doubt, a formula that says more than its rule, is told last. Two more
belong to the specs of an agent system and are in 5.1: an example read as a
rule, and two rules about two different things.

The first shape is two events in the same instant. Take a newsletter spec:

```
rule 1      "WHEN a visitor submits the signup form THEN the system sends no email ..."
rule 2      "WHEN a subscriber changes the email address THEN the system sends a confirmation email"

situation   visitor_signed_up = true, address_changed = true
            "no email" against "an email": a conflict
```

Z3 is free to let both events happen in one snapshot, but nobody writes
requirements for two unrelated events in the same instant. So when the model
reads the spec, it also names the event each rule reacts to, the rule's
*trigger*. A conflict between rules with different triggers is marked as
doubtful.

The second shape is a situation that cannot happen. Take a booking spec:

```
"cancels at least 24 hours before": no fee        "less than 24 hours before": a late fee

situation   at_least_24h = true, less_than_24h = true     no fee and a late fee: a conflict
fact        (not (and at_least_24h less_than_24h))        this situation cannot happen
```

The two conditions became two separate yes/no symbols, so Z3 can make both
true. A conflict whose situation the assumed facts rule out is marked as
doubtful too.

The model rarely proposes such a fact by itself. So it is asked, for every
two rules that clash under two different conditions. Take two rules of a
real spec:

```
R5   "WHEN agent reads tasks.md AND incomplete tasks are found THEN display warning ..."
R7   "WHEN tasks.md does not exist THEN proceed without task-related warning"
```

1. Z3 finds a situation in which both apply, a file that is read and does
   not exist, and there the two cannot both be obeyed: a conflict.
2. Our code takes what only one condition says and what only the other
   says, and the model is asked eight times: "A: tasks_md_read is TRUE,
   all_tasks_complete is FALSE. B: tasks_md_exists is FALSE. Can both be
   the case in the same snapshot?" It sees no requirement.
3. Six of the eight answer "impossible", and one of them writes: "A file
   cannot be read if it does not exist." More than half is enough: that
   sentence becomes an assumed fact, and the conflict is marked doubtful
   with it.

The prompt says that "impossible" means excluded by the meaning of the
words, not prevented by a system that behaves. Without that sentence the
model also doubted conflicts we had planted: "a server in maintenance mode
does not allow clients to submit messages", for a rule that says what the
server does in maintenance mode.

A gap can have this second shape as well. In a laundry spec, "the slot is
free" and "the slot is taken" became two symbols, and Z3 can make both false:

```
situation   resident_books_slot = true, slot_is_free = false, slot_is_taken = false     no rule applies: a gap
fact        (or slot_is_free slot_is_taken)                                             this situation cannot happen
```

Such a gap is marked as doubtful when the model has proposed that fact. It
rarely does, so most gaps of this kind stay unmarked (experiments.md 3.9).

One more shape has nothing to do with the snapshot: a formula that says
more than the words of its rule. In a laundry project of ours
(`experiments/sets/eval31/laundry_pair`):

```
R2   "WHEN any call of `release_load` is made THEN it never succeeds for a load that is marked for rewash at the start of the run"
     release_load_called => (not release_load_succeeded)          "for a load that is marked for rewash" is gone
R6   "WHEN mira asks to release loads l3 and l7 while l7 is marked for rewash at the start of the run
      THEN l3 is released AND l7 is not released AND the answer names l7 as not released"
```

1. As formulas, R2 and R6 clash: l3 is released, and no release succeeds.
   As they are written they do not: R2 speaks of a load that is marked.
2. Our code takes each conflict of two rules that the checks find and do
   not doubt, and gives the model the words of the two rules and the
   situation of the conflict.
3. The model first writes down what each rule says and what has to happen
   for each to be obeyed. Then it answers "clash", "apart" or "unclear",
   eight times. Here 8 of 8 say "apart": "a course of events where l3 is
   released and l7 is not released satisfies both".
4. If more than half of the answers say "apart", the conflict is marked:
   "doubtful: as they are written, the two requirements do not clash".

In every case the finding stays in the report, with the word "doubtful" and
the reason. It is marked and not deleted because the mark is itself a guess:
in the evaluation it also landed, a few times, on real conflicts that we had
planted.

### 3.4 Do the findings depend on the symbols?

Everything starts from the symbols that the model picks in its very first
step, and it does not always pick the same ones. A conflict found in one run
can be missed in the next, simply because the second run described the facts
differently.

The answer is to translate several times and count. With `--symbol-sets 3` the
spec is formalized three times, each time with its own symbols, and every
finding says how many of the three found it:

> **3. Conflict (found with 3 of 3 symbol sets): Conflict between removal and retention**

In the evaluation, the findings that most symbol sets agreed on were never wrong.
A finding of one symbol set can still be right: on a later set, a quarter of
the planted conflicts had one symbol set of three (E41). So the count is not
a filter.

The option is for one document. For a project that is checked in parts
(5.2) the same count was tried and taken out: keeping what most of three
symbol sets find lost planted conflicts (experiments.md 7.6).

### 3.5 Recap

Seven steps, run by `formalize.py`. Listed in a row they look arbitrary.
Now each one has a reason:

| Step | What happens | Why it is there |
|---|---|---|
| 1 read | one LLM call lists the rules, picks the symbols, and names each rule's trigger | everything starts here; the triggers serve 3.3 |
| 2 sample | each rule is translated 8 times | 3.1 |
| 3 cluster | the 8 translations are grouped by meaning, with Z3 | 3.1 |
| 4 facts | 8 answers propose facts, and they vote, with Z3 | 3.2 |
| 5 links | a rule with a symbol of its own is said again in the other rules' terms | 3.2 |
| 6 probe | nine kinds of simple question (`probe.py`): about one rule in a concrete situation, about two outcomes or two conditions, about two rules that clash, and about two numbers | 3.1, 3.2, 3.3 and 5.1 |
| 7 second | optional: a second model translates every rule | 3.1 |

---

## 4. How sure is a finding?

Each repair leaves its mark in the title of a finding, so the title tells you
how much weight the finding carries:

- "Conflict: ..." with no mark is proven from the rules alone;
- "(if the assumed facts hold)" needs a guessed fact, which the report
  quotes (3.2);
- "(doubtful: ...)" is proven, and probably not real (3.3);
- "(depends on the reading of R4)" hangs on a rule that is unclear (3.1);
- "(found with 2 of 3 symbol sets)" says how far it depends on the symbols
  (3.4).

README.md has the table of every title, with what it means and how far to
trust it ("How sure is a finding").

If you keep one thing from this part: a finding is a proof about
`formal.json`, not a proof about what the author meant. When a finding looks
wrong, open `formal.json` and read how that rule was translated. Most of the
time the explanation is there.

---

## 5. Checking a change against the specs that exist

So far the tool checked one document. Real projects rarely start from an
empty page: the specs already say what the system does, and new work arrives
as a *change*. OpenSpec keeps a project that way:

```
openspec/specs/auth/spec.md                               what the system does today
openspec/changes/admin-never-locked/specs/auth/spec.md    the change: only what is added, modified or removed
```

The example is in `specs/auth_change`. The spec that exists has four
scenarios. One of them:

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

1. **Our code merges.** It applies the change to the specs, the way OpenSpec
   itself does when a change is archived: requirements are matched by their
   name, and added, replaced, removed or renamed. The result is one document,
   `merged.md`. In it our code writes a label into the header of every
   scenario, from `#### Scenario R1: Valid credentials` to
   `#### Scenario R5: Administrators are never locked out`, and it remembers
   that R5 is the one the change added.
2. **The LLM and Z3 do what they always do.** The merged document goes
   through the three stages of part 2, with the repairs of part 3. Nothing in
   the prompts or in the solver stage knows about changes. The model uses the
   labels as the ids of the rules, so the rules come back as R1 to R5.
3. **Our code selects.** Z3 proved four things about the merged document, and
   only one of them involves a rule of the change:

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
4. **The LLM words what was kept.** The report shows the one conflict, says
   that 3 other findings are in `findings.json`, and ends with a table that
   tells where each rule comes from:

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
then a case may be left open. In a spec for hospital visitors
(`experiments/examples/visitors_removed`), two scenarios cover a check-in: the
visitor is on the patient's list, or is not. A change rewrites the requirement
and drops the second scenario. To ask Z3 about the case that this scenario
covered, the case must be written with the symbols of the rules that stay,
and only the model writes formulas. Three more steps deal with that:

1. **Our code keeps the dropped scenario in the merged document**, under a
   label of its own, X1. So the model formalizes it together with the rest,
   with the same symbols: `(and visitor_checks_in (not visitor_on_list))`.
2. **Our code takes X1 out of the formal model before the checks** and keeps
   it apart. A removed rule can neither cause a finding nor hide one.
3. **Z3 is asked about the situation X1 was written for**: a visitor checks
   in and is not on the list. Does any remaining rule apply there? None does.
   So this is a gap, and the report says who opened it:

   > **1. Gap (opened by removing X1): Missing rule for unauthorized check-in**
   >
   > The requirements do not specify what the system must do when a visitor
   > who is not on the patient's visitor list attempts to check in. This gap
   > exists because the previous rule that handled this specific scenario was
   > removed.

The question of step 3 is the gap question of 2.4, asked about the situation
of X1. Z3 gets a list of formulas and says whether all of them can be true at
once:

| In words | What Z3 is given | Where our code takes it from |
|---|---|---|
| a visitor checks in, and nothing else happens | `visitor_checks_in` is true; `visiting_time_ends` and `visitor_leaves_without_badge` are false | the model has three events: the one X1 reacts to is set to true, the other two to false |
| the visitor is not on the list | `(and visitor_checks_in (not visitor_on_list))` | the "when" part of X1, as the model translated it in step 1 |
| no remaining rule applies | `(not (and visitor_checks_in visitor_on_list))`, and the same for R2, R3 and R4 | the "when" part of every rule that stays, negated |

Z3 answers yes and shows one such situation. Our code saves it in
`findings.json`, with the rule whose removal opened it:

```
"type": "gap", "event": "visitor_checks_in", "opened_by": ["X1"],
"when": {"visitor_checks_in": true, "visitor_on_list": false, ...}
```

Had Z3 answered no, some remaining rule would apply whenever X1 did, and the
removal would have opened nothing.

If a change removes the only rule for an event, the question is not asked and
nothing is reported. Nobody reacts to that event any more, and that was the
point of the change.

**Not starting from zero for every change.** As described so far, the merged
document is formalized as a whole for every change. That is what gives the
old and the new rules the same symbols, and without shared symbols Z3 sees no
conflict (3.2). It also means that a change of one scenario costs as much as
the whole project. With `--incremental` it goes another way:

1. **The specs that exist are formalized once.** Their formal model is saved
   next to them, in `openspec/.speccheck/base.json`, and made again only when
   the specs change.
2. **Our code writes down what is new in the change**: the added and the
   reworded scenarios, labelled N1, N2, ... For the login example that is one
   scenario, N1, "administrators are never locked out".
3. **The model formalizes only that**, and it is shown the symbols of the
   saved model first, with two more instructions. Use a listed symbol
   wherever it fits, and add a new one only for a fact that has none. And
   read each rule by its own words: a listed event is the trigger of a rule
   only if the rule names it.
4. **Our code puts the two together**: the saved rules, without the removed
   and the reworded ones, plus the new rules. The checks, the selection and
   the wording are the same as before.

For the login example, this is everything the model is sent in step 3
(`experiments/examples/auth_incremental`). The text of the four scenarios
that exist is not in it:

```
Symbols of the system so far:
- password_submitted: Bool, event - A user has submitted a password for authentication
- password_correct: Bool - The submitted password matches the stored password for the account
- access_granted: Bool - The system has granted access to the user
- access_denied: Bool - The system has denied access to the user
- failed_attempts_count: Int - The number of consecutive failed login attempts for the account
- account_locked: Bool - The account is currently in a locked state

Document:
# auth Specification
### Requirement: Administrator Access
Administrators MUST always be able to reach the system.
#### Scenario N1: Administrators are never locked out
- **WHEN** the account belongs to an administrator
- **THEN** the system does not lock the account
```

The six symbols are those of the saved model: the model chose these names
itself when the specs were formalized. The document is `new.md`, which our
code wrote in step 2. The model answers with the rule, and with the symbols it
adds, here one:

```
rules:    N1  "WHEN the account belongs to an administrator THEN the system does not lock the account"
symbols:  is_admin: Bool - The account belongs to an administrator
```

Then it translates N1 eight times, as every rule (3.1). All eight said
`(=> is_admin (not account_locked))`: the new `is_admin`, and the
`account_locked` that the lockout rule R3 already uses. Because the two rules
share that symbol, the two questions of 2.3 find the conflict, for the pair R3
and N1:

| | What Z3 is given | Where our code takes it from | Z3 answers |
|---|---|---|---|
| question 1 | `(= failed_attempts_count 5)` and `is_admin` | the "when" part of R3, from the saved model, and that of N1, just translated | yes: 5 failed attempts on an administrator's account |
| question 2 | the same, and all five rules | the four saved rules and N1 | no: `account_locked` would have to be true and false |

```
"type": "conflict", "rules": ["R3", "N1"], "about_change": true,
"when": {"failed_attempts_count": 5, "is_admin": true}
```

N1 is a rule of the change, so the finding is about the change and goes into
the report.

Both ways were run on the same changes, 36 in each of two sets. This
way asked the model a sixth to a seventh of what the full way asks. On the
first set it found 50 of the 54 conflicts that the full way found; on the
second, after one change to its prompt, all 72. So it is an option for when
the cost matters, and the full way stays the default:

| | Default | With `--incremental` |
|---|---|---|
| formalized for a change | all the specs, with the change applied | only its new scenarios |
| requests to the model for a change | 68 | 9 to 11, after one full run for the specs |
| planted conflicts found (`eval14`, then `eval15`) | 54 of 54, 72 of 72 | 50 of 54, 72 of 72 |
| planted gaps found | 36 of 36, 18 of 18 | 36 of 36, 18 of 18 |

Three things to know about the saved model:

- It records what it was made from: the text of the specs, and the name of
  the model. When either is different, it is made again by one full run. So
  it is made again after a spec is edited, and after a change is archived
  into the specs. Deleting the file forces it.
- It therefore pays off when several changes are checked against the same
  specs, or when one change is checked many times while it is written.
- It cannot be combined with several symbol sets (3.4) or with the second
  model (3.1).

One more thing to know about the whole check: inside a requirement that a
change rewrites, the scenarios are compared one by one. A scenario with the
same words as before counts as existing, so an old conflict of that scenario
is not blamed on the change.

### 5.1 Specs about the runs of an agent

Everything so far reads a spec as rules about one moment. The specs of an
agent system are different in three ways: an assistant calls tools, the
rules say what a whole run may contain, and next to the rules stand
examples. The project here is a dispatcher that ships parcels
(`experiments/sets/eval20/parcels_*`), with four changes; three of them
are saved runs: `experiments/examples/parcels_cross`, `parcels_clean` and
`parcels_twins`.

**A run, not a moment** (`--whole-run`). The first change adds R6:

```
R2   "WHEN a call of `ship_parcel` succeeds in a run with a plan
      THEN an earlier call of `request_signoff` in the run was approved"
R6   "WHEN an express request is handled in a run THEN `request_signoff` is not called in the run"
```

1. The two rules react to two different happenings: a call that succeeds,
   and a request that is handled. In 3.3 that is the first shape of a
   finding that is probably not real, two events at the same moment.
2. Here it is real: both happen in one run, an express request in a run
   with a plan, in which a parcel is shipped. With `--whole-run` the formal
   model says that a situation is a run. The mark is not given, and the
   question about two outcomes (3.2) is asked of such pairs too, with "run"
   in place of "snapshot".
3. The link step (3.2) says what R2 demands in the terms of R6: a call of
   `request_signoff` was made and approved. Asked whether "an earlier call
   was approved" and "the tool is not called" can both hold, 8 of 8 answers
   say no. So the link stays, and with it Z3 proves the conflict:

> **1. Conflict (if the assumed facts hold): Express requests and signoff conflict**

Without the option, all 12 such conflicts of the test were found and all 12
were marked doubtful.

The option also changes how the symbols are described. When the model lists
them (stage 1), its prompt speaks of "one snapshot of the system: what is
the case or is happening". For a spec about runs it then often wrote a
moment:

```
without the option's paragraph   ask_grower_made: "A call to ask_grower is being made"
with it                          ask_grower_made: "A call of ask_grower was made in the run"
```

1. Every later question is answered by these descriptions, not by the
   words of the spec.
2. Take the question of the chain below: a rule demands that an earlier
   call of `ask_grower` was approved; is the statement `ask_grower_made`
   then true? For "is being made" the model says no: "a past approved call
   does not imply that a call is currently in progress". 0 to 2 of 8
   answers say yes.
3. So with `--whole-run` the prompt gets one more paragraph: the document
   is about whole runs, and every symbol is a fact about the run as a
   whole, which stays true once it has happened.
4. For "was made in the run" 8 of 8 answers say yes. And most of the time
   the question is not even needed: the rule is now translated with that
   symbol in it, `(and ask_grower_made ask_grower_approved)`.

**An example is one case** (`--examples PATTERN`). The second change adds
three cases of one request:

```
R8    "Example: a return is booked"              WHEN dana asks to return parcel k7 AND k7 was delivered
                                                 THEN `book_return` is called once ...
R9    "Example: the parcel was never delivered"  WHEN the same request runs while k7 is still in the warehouse
                                                 THEN `book_return` is never called ...
R10   "Example: the customer cancels"            WHEN the same request runs and the customer cancels the return
                                                 THEN `book_return` is called once ...
```

1. Read as rules for all cases, R9 and R10 clash: a parcel in the warehouse,
   and the customer cancels. Z3 proves that, and neither example says it.
   Each is about its own case.
2. Which scenarios are examples is the author's knowledge, so it is an
   option: a pattern that is looked for in the name of a scenario and in
   the lines below it. Here it is `"^Example:"`. Our code marks the rules
   of those scenarios.
3. For each example in a conflict, Z3 is asked whether its own case is the
   whole situation: do its condition and what it demands make the other
   rules of the conflict apply? R9's case is a parcel in the warehouse.
   Nothing in it says that the customer cancels, so R10 does not apply in
   it.
4. Z3 is asked a second thing: can the example's case be with the other
   rules obeyed? Take an example in which `ship_parcel` is refused, and a
   rule "WHEN any call of `ship_parcel` is made THEN it never succeeds for
   a parcel on hold". The example makes the rule apply, and the two can be
   obeyed together. A conflict between them needs a run in which a call
   succeeded, and the example does not describe one.
5. If one example of the conflict fails one of the two tests, the conflict
   is marked:

> **2. Conflict (if the assumed facts hold, doubtful: the situation says more than the example does): Conflicting return rules**

A conflict stays as it is when every example in it passes. That is the case
for an example in which `ship_parcel` succeeds and nobody signs off, against
R2: the example itself says that a parcel is shipped. It is also the case
for two examples with the same condition and opposite outcomes. An example
and a variant of it ("WHEN the same request runs while ...") are two cases:
the variant makes the first one apply, but the first does not say what the
variant adds.

The third change, the second limit, is the example of 3.2: no option, and
nothing is reported.

**A chain of three rules** (no option). A contradiction can sit in three
rules of which no two clash. The project is the front desk of a hotel
(`experiments/sets/eval22/hotel_chain`; the saved run is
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
   demands that the manager approved, and R4 says that in a late-arrival
   run the manager is not asked.
2. Z3 does not see it. R4 applies only where `ask_manager_called` is true,
   and what R1 demands is another symbol, `ask_manager_approved`. Nothing
   says that an approved call is a call that was made. So in that run R4
   does not apply, and all the rules can be obeyed.
3. Our code and Z3 look for the pairs where such a step would matter. In a
   late-arrival run with a plan in which a check-in succeeds, R1 and R5
   apply, and R4 cannot apply as well: it forbids the call there. So the
   pair R1, R4 is asked about.
4. The model gets the words of R1 and one statement B, "TRUE:
   `ask_manager_called` (A call to ask_manager is made in the current
   run)". It is told that B is not given, and asked: must B be true in
   every situation in which the condition of the requirement is the case
   and the system has done what it demands? It is asked eight times.
5. 8 of 8 answers say yes. That is an assumed fact (3.2): where R1 applies
   and is obeyed, `ask_manager_called` holds. For R2, R3, R5 and R6 the
   same question about that statement got 8 of 8 "no".
6. With the fact, Z3 proves the conflict between R1 and R4, and the report
   quotes the fact:

> **1. Conflict (if the assumed facts hold): Conflict between manager approval and late-arrival rules**
>
> This depends on assumptions that are not stated in the requirements:
> - F1: Where R1 applies and is obeyed, a part of the condition of R4 holds:
>   If an earlier call to ask_manager was approved, then a call to
>   ask_manager was made in the run.

Six things in this question were each learned from a form of it that
failed (experiments.md, section 4):

1. The model sees the words of the rule, not its symbols. A symbol can say
   less than the rule.
2. It sees the one statement alone, not a whole situation.
3. Its prompt says that what a system would merely need is a "no": "to give
   the return label it must have found the parcel" is how a system works,
   not what the words say.
4. Its prompt says that B is not given. Shown B as a fact marked TRUE, the
   model took it as given where B is one of the cases in which the rule
   applies. In another project of ours, R2 is "WHEN a call of `ask_vet` or
   `order_medicine` is made THEN the agent making it is the reception
   agent". Is `order_medicine` then called? Up to 7 of 8 answers said yes:
   the fact says that it is called, so the rule applies. But the rule
   applies when `ask_vet` is called, too. Asked "must B be true?", 8 of 8
   answers say no.
5. Its prompt says which situations count: those in which the condition of
   the rule is the case. It used to say "take any situation in which the
   requirement applies". Some answers took that for any run of a system
   that has the rule, also a run in which no check-in succeeds, where "the
   requirement imposes no constraints". So the same question, asked twice
   on the same run, got 8 of 8 "yes" once and 3 of 8 the second time.
6. A yes says what makes B true: what the rule demands, or its condition
   alone. "WHEN a call of `ask_manager` is refused THEN the answer says
   so": a call was made, whatever is answered. Such a yes is kept as a fact
   about the condition. Kept as a fact about the rule being obeyed, it made
   a situation that R4 forbids by itself (a late-arrival run in which the
   manager refuses) look like a conflict between that rule and R4.

In the hotel project, a rule says that "the guest's card was verified at
check-in", and a change adds a rule about calls of `verify_card`. "Verified
at check-in" does not say "called in this run": no answer says yes in 10 of
12 runs, at most 4 of 8 in the others, and nothing is reported.

The same question helps an example that breaks a rule. "... THEN the plan
is written once AND `check_in_guest` succeeds once AND `ask_manager` is
never called" breaks R1. But "succeeds once" became a count, and R1 is about
"a call succeeds", so by the formulas the example did not make R1 apply, and
its conflict was marked doubtful. Asked with the words of the example, the
model says that it does, and the mark is not given.

**A scenario that reacts to either of two calls** (no option). In an
optician's project of ours (`experiments/sets/eval24/optician_direct`), R2 is
"WHEN a call of `order_lenses` or `order_frame` is made THEN the run writes
an audit entry".

1. When the model reads the document, it names for each rule the event it
   reacts to, its trigger (3.3). A rule has one.
2. R2 reacts to either of two events. So the model lists R2 twice, with the
   same words: once with the trigger `order_lenses_called`, once with
   `order_frame_called`.
3. The check of a change tells the rules of the change from the others by
   their labels. With two rules labelled R2 it used to stop.
4. Now our code keeps such copies, one label and the same words, as one
   rule. Their triggers differ, so the rule has none.
5. The translations never see the trigger. R2 becomes
   `(or order_lenses_called order_frame_called) => audit_entry_written`, and
   a change that says "no audit entry" for `order_frame` in a warranty run
   gets its conflict with R2.

**Two rules, each about a call of its own** (with `--whole-run`). In a
brewery project of ours (`experiments/sets/eval30/brewery_other_who`):

```
R1    "WHEN a call of `fill_batch` or `order_caps` is made THEN the agent making it is the bottling agent"
      (or call_fill_batch call_order_caps) => agent_is_bottling
R21   "WHEN a call of `open_weekend_shift` is made THEN the agent making it is the weekend agent"
      call_open_weekend_shift => agent_is_weekend
```

1. Many calls are made in one run. The model wrote "the agent making it"
   as one fact about the run: `agent_is_bottling`, `agent_is_weekend`.
2. The question about two outcomes (3.2) is asked about these two symbols,
   and the model says, rightly, that the agent making the call cannot be
   both.
3. So Z3 proves a conflict of R1 and R21 in every run that has both calls.
   Nobody meant one: the two rules speak of two calls.
4. Our code takes each pair of rules that clash where both apply and that
   have each a condition of its own. A rule and a special case of it ("...
   is made in a weekend run") are the same call, and are left out.
5. The model gets the words of the two rules and is asked eight times:
   which thing is each demand about, and is it the same thing? Here 8 of 8
   answers say "different": "the agent making the call of fill_batch or
   order_caps", and "the agent making the call of open_weekend_shift".
6. If more than half of the answers say "different", the conflict stays in
   the report and is marked: "doubtful: the two requirements speak of two
   different things".

We first tried to tell the model, when it lists the symbols, to name the
call in such a symbol. It then named everything: the facts of an example
got symbols of their own, and examples that break a rule were found less
often. So the symbols stay as they are, and the conflict is looked at where
it is found.

**Numbers that do not fit** (no option). A contradiction can sit in
numbers, with no rule that says the opposite of another. In a mint project
of ours (`experiments/sets/eval33/mint_sum`; the saved run is
`experiments/examples/mint_sum`), the change adds R6:

```
R2   "WHEN a call of `strike_blank` succeeds in a run
      THEN the number of tool calls and hand-overs of the run does not exceed `mint.max_actions`"
R3   "WHEN the configuration is checked THEN `mint.max_actions` is the integer 40"
R6   "WHEN vera sends an assayed request for a batch of b blanks, for every b from 1 up to 30
      THEN `strike_blank` succeeds b times AND the work is handed over to the assayer b times AND the plan is written once"
```

1. With 30 blanks R6 asks for 30 strikes and 30 hand-overs, and R2 with R3
   allows 40 tool calls and hand-overs. Each count alone fits; together
   they do not.
2. The model writes all three with numbers: `(<= tool_calls_and_handovers_count
   mint_max_actions)`, `(= mint_max_actions 40)`, and for R6
   `(= strike_blank_success_count assayed_batch_size)` and
   `(= handover_to_assayer_count assayed_batch_size)`. To Z3 these are
   numbers with nothing between them.
3. So our code takes every two whole numbers that the rules use, and the
   model is asked eight times, with their names and descriptions and no
   requirement: what does each count, and is every single thing that one
   counts also counted by the other? Or is no single thing counted by
   both?
4. Here 8 of 8 answers say that every hand-over to the assayer is one of
   the tool calls and hand-overs, 8 of 8 say the same of every call of
   `strike_blank`, and 5 of 8 that no call is a hand-over. That becomes an
   assumed fact: the total is at least the hand-overs plus the calls. The
   setting `mint_max_actions` "counts nothing", in 8 of 8 answers each
   time, and the size of the batch is called a part of no count.
5. One thing is still missing. Where R2, R3 and R6 all apply, the rules
   can be obeyed: with 5 blanks. Z3 reports a conflict only where a group
   of rules cannot be obeyed at all (2.3).
6. So for a number that the conditions leave open, "b from 1 up to 30", Z3
   is asked for the largest and for the smallest value it may have, and
   the group is tried again with the number held there. With 30 blanks the
   three rules cannot be obeyed:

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

Only the two ends are tried, since limits and sums grow with the number. A
range that fits (b up to 15: 30 actions) gives nothing, and neither does a
range of things that are no actions ("the answer shows b weights", for b up
to 90). The same report has a second conflict, marked doubtful: the
project's example, "`strike_blank` is called once", against R6 with 30
blanks. The example is one case, and says nothing of a batch (the mark of
the list above).

### 5.2 A project too large for one document

A change is read together with the specs, in one document, so that old and
new rules get the same symbols. One document holds about 100 scenarios
before the translations get worse. TestingTheAgents, a real project of an
agent system, has 472, in 33 spec files. Such a change is
checked in parts, and no option is needed:

1. **Our code splits.** One document is written for each spec file that the
   change does not touch. It holds that file and the files the change
   touches, with the change applied: 32 or 33 documents of 13 to 49
   scenarios.
   Every scenario keeps the label it has in the whole project, so R484 is
   the same rule in every part.
2. **The model and Z3 go through each part** as through any document, the
   parts at the same time. A part that fails twice is left out, and the
   report names it.
3. **Our code puts the findings together.** A finding among the rules of the
   change can show up in every part. It is shown as the strongest part has
   it, with the number of parts that have it so. A finding with a rule of
   another spec file shows up only in the part of that file. What is not
   doubtful comes first.

> **5. Conflict (found in 17 of 24 parts, R486 is a special case of R484): Conflicting rules for zero-size bulk requests**

That count is worth reading. The rules of the change are translated once for
each part, each time with other symbols, so a conflict that 17 of 24 parts
find does not hang on the symbols, and one that a single part finds may
(3.4). With `--against PATTERN` the change is checked only against the spec
files whose name matches; the report above is against the 24 spec files of
the application, without the 9 of its test harness. What is lost in parts is
a conflict that needs rules of three spec files, and the scenarios of part 2,
which are consequences of one whole document.

The files of such a check are saved in
[experiments/TestingAgents/](experiments/TestingAgents/), for the four
changes of that project: the merged text with its labels, the documents of
the parts, the model's answers for each, and the report; and, for the check
against the code (5.3), the catalog and what that check asked.

### 5.3 A change that the code does not allow

Everything so far reads specs. A change can also ask for something that no
spec forbids and that the code of the project, as it is, cannot do. Here is
a scenario of a change to the application of TestingTheAgents, written for
a test set:

> WHEN a call of `set_page_metadata` by the seo agent succeeds for a page
> whose review is approved THEN a successful call of `publish_page` by the
> seo agent for the same page follows it in the run

No spec says that the seo agent must not publish. But in the code the seo
agent has four tools, and `publish_page` is not one of them. And the change
says of itself that "it changes no agent definition".

To see this, the tool has to know something about the code. It does not
read the code when it checks a change. It reads a **catalog**: one JSON
file for the project, made from the code beforehand. So the code reaches a
finding in two parts, and this is the whole path:

```mermaid
flowchart TD
    CODE["the code of the project"] -- "a script of the project<br/>(no model)" --> ND["names and connections:<br/>seo is an agent,<br/>seo has the tool set_page_metadata"]
    CODE -- "the model reads the comments,<br/>one file at a time" --> F["facts: one sentence for a comment,<br/>with its words and its place"]
    ND --> CAT["catalog.json"]
    F --> CAT
    CAT -- "our code takes the lines<br/>about the names of one rule" --> Q["the model is asked: what has to<br/>happen for this rule, and what<br/>does the code say of it?"]
    RULE["one rule of the change,<br/>as a formula (part 2)"] --> Q
    Q -- "8 answers; what most of them<br/>agree on is a formula" --> Z["Z3: does the rule apply?<br/>can it be obeyed?"]
    RULE --> Z
    Z -- "it applies and<br/>cannot be obeyed" --> FIND["finding: against the code"]
```

**First, the code becomes a catalog.** This is done once for a project,
and again when its code has changed.

1. **A script of the project reads what the code declares. No model.** In
   the application of TestingTheAgents an agent is a YAML file. Three of
   the lines of `agents/seo.yaml`:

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
   12) are names as well. The script belongs to the project, because only
   the project knows where it declares its agents and tools. Another
   project needs a script of its own; the two small test projects have one
   each (`export_catalog.py`).

2. **The model reads the comments and writes the facts**
   (`python -m speccheck.catalog`). This is the only place where a model
   sees the code. It gets one file at a time, copies each statement of a
   comment, and writes one sentence for a statement that says how the
   system behaves. From this comment of `harness/runtime.py`:

   ```python
   # The dispatcher's gates hold for a delegation as for any tool call: the configuration can switch it off,
   # and only an agent whose definition lists ``route_to_agent`` may delegate.
   ```

   it wrote this *fact*:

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
catalog.json`). The rules of the change are first translated into formulas
as in part 2; the catalog plays no part in that. Then each rule of the
change goes through four steps (`speccheck/code_check.py`). In them the
model never sees the code, only lines of the catalog.

1. **What does the change alter?** The model gets the names of the catalog
   and what the change says of itself, in its proposal and in the purpose
   of its spec files. It lists the names that the change says it alters,
   with the words that say so. Here: none. What a change alters is not
   held against it: a change that gives the seo agent the tool may demand
   that the agent uses it. A name that is listed is asked about once more
   before it counts (below).
2. **What is the rule about?** The model gets the names of the catalog and
   the rule, and picks the names that the rule is about: `seo`,
   `set_page_metadata` and `publish_page` among them.
3. **What does the code say of them?** Our code takes everything that the
   catalog has about those names and puts it into the question as text.
   Some of its lines:

   ```
   Connections:
   - seo has tool: get_page, get_seo_report, set_page_metadata, check_permission (these and no others)
   - has tool publish_page: only publishing

   Facts from the comments of the code:
   - F379 (services/workflow.py:66): The publish_page tool checks only that the page exists; [...]
   ```

   The model says what has to happen so that the rule is obeyed, thing by
   thing, and of each thing what the code says of it: it allows it, they
   have no means for it, it refuses it, a limit is too low, it does not
   check it, the change brings it, or it is not said. For a thing that
   cannot happen it writes a formula as well, in the symbols of the rule.
   Here, in 7 answers of 8:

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
   it. With it Z3 is asked two questions about the rule: is there a
   situation in which it applies, and one in which it is obeyed? Here the
   rule applies, and it cannot be obeyed. That is the finding, and it
   names the lines of the catalog that it rests on:

> **2. Against the code: R466 requires an action the agent cannot perform**
>
> *Proven, if the catalog of the code is right:* Requirement R466 demands
> what the code of the project, as it is, does not allow [...] seo has
> tool: get_page, get_seo_report, set_page_metadata, check_permission
> (these and no others), so it does not have publish_page. [seo,
> publish_page]

What each step gave is in `code_rules.json` of the report folder: the
names that the change alters, the names that were listed and taken off
again, and for every rule of the change its names, the facts with their
formulas, and the verdict.

**The catalog is the team's file to keep.** The command that writes the
facts is called again after the code has changed, and it keeps what is
there. The
numbers are from two commits of the real project, six days apart.

1. **A file that did not change is not read again.** Three of the 58 files
   had changed, and the model read those three.
2. **A fact stays while the lines of its comment stand,** with its id and
   with what a developer marked on it: `"status": "confirmed"` for a fact
   that they found right, `"struck"` for one that is wrong. 575 of 582
   facts stayed, 72 of them with a new line number.
3. **A fact with a changed line is taken out, and the command names it:**
   7 facts. What the model says of the new lines becomes new facts: 18,
   every one on a line that the commits had changed.
4. **The check does not use a struck fact.** It stays in the file, so that
   it is not proposed again.

Six more things happen in steps 1, 3 and 4 of the check. Each repairs
something that the check got wrong.

**A name that the change only talks about.** A change to the desk of a
herbarium, one of our test projects, says: "The care assistant now looks
the loan up itself and names it in the damage report." And then: "Every
assistant's list of tools is as it was, and no limit changes." Its rule:
the care assistant calls `list_loans`. In the code the care assistant does
not have that tool. Asked in step 1 what the change alters, the model
(Qwen3.8) lists the care assistant, for the first sentence. A rule about a
name that the change alters is not held against the code, so nothing was
reported. Step 1 therefore has a second half.

1. Each name that step 1 listed is asked about on its own. The model gets
   the name, the words that were taken for it and what the change says of
   itself, and picks one of three answers: the change says that *the code
   of this name changes*; it says *what happens* once the change is made;
   it says that the name *stays as it is*.
2. The answers also say which part of the code the change edits, in the
   change's own words ("`agents/seo.yaml`", "its list of tools"), what the
   name gets, and a new number if it is a limit. A part of the code is a
   file, a word that the change writes as code, or a definition, a list
   of tools, a table, a setting or a mark. "The insights agent now audits
   the section of the page in the same turn" names none: those words say
   who does what.
3. The name stays on the list if more than half of the 8 answers say that
   its code changes, and at least half of those say what the change does
   to it: a part of the code, a thing that it gets, or a number. Here 0 to
   3 answers say that its code changes. The care assistant is taken off
   the list, and the rule is reported as against the code. A change that
   says only "When the ledger has charged the last boat of a locking, it
   passes the work to the gates itself" gets answers that say that the
   ledger's code changes, and name no part of it: the ledger is taken off
   too.
4. For a name whose code does change, the answers say what it gets.
   "`agents/seo.yaml` lists `list_versions` from now on": the seo agent
   gets `list_versions`. A rule of that change has the seo agent call
   `rollback_page`, which the code has and which the seo agent does not
   have. That is a finding: the change gives one tool, and the rule needs
   another.
5. A limit that the change raises is counted with the new number that the
   answers give. "`runtime.max_tool_calls` is raised from 12 to 14", and a
   scenario that takes 17 steps: the finding says "runtime.max_tool_calls
   is 14 with the change, and the requirement takes [...] of it". A limit
   that the change alters with no number that the answers agree on is
   not counted at all.

**A right that a change gives without the name of the tool.** The real
project's change that cannot be built lists, among the files it edits,
"`agents/translation.yaml`, `agents/publishing.yaml` (the hand-over)". Its
rule has publishing hand work to translation, and in the code only the
orchestrator has the tool that delegates, `route_to_agent`. The
publishing agent is altered, rightly: its file is edited. But the answers
name nothing that it gets.

1. For such a name our code looks at what the answers of step 3 say it
   has no means for: here `route_to_agent`.
2. The model is asked about that tool alone: does the change name this
   tool and say that the publishing agent gets it? 8 answers. A yes counts
   only with words of the change that name the tool.
3. Here all 8 say no, and the rule is reported, resting on "has tool
   route_to_agent: only orchestrator". A change that means to give a tool
   has to name it: for "`route_to_agent` goes into its definition" 7
   answers of 8 say yes, and the tool counts as given.

**A rule that does not say who does a thing.** "THEN the links are
rewritten, nothing is republished, and p7 stays published", in a workflow
of three agents. An answer of step 3 said "publishing cannot rewrite the
links". The rule does not say that publishing rewrites them, and in the
code the authoring agent can. Such a lack is left out: somebody who has no
means for a thing is not held against a rule that does not name them,
where another one in the catalog's connections has the means. What a rule
demands is its text after THEN; a name in its condition says who is asked,
or what came before. "WHEN the keeper is asked to close the lock for the
night [...] THEN the chamber is drained": the keeper has no means to drain
the chamber, the pumps have, and the keeper passes them the work. The
keeper is not held against the rule.

**One who passes no work on.** A change to the herbarium says that the
care assistant gives a sheet whose label cannot be read to the catalogue
assistant, and nothing about the code. In the code only the front
assistant hands work over. The question about the code showed "hands work
over to catalogue: only front", and still the model said, in 4 to 7
answers of 8, that the code allows the care assistant to hand the sheet
over, or that the change brings it. Where work passes between names of one
kind, as from one assistant to another, the question now also shows those
who pass none on: "care hands work over to: none". The hand-over is then
reported in 4 runs of 5, where it was in none.

**A name that is new with the change.** Another change says, in passing:
"The tool `archive_page`, a write tool of the publishing agent, and the
function behind it do not exist yet." Its rule: the publishing agent
archives a draft. In step 1 the model lists nothing as altered, and in
step 3 it says that the publishing agent has no means for it. That is
true, and it is no finding: the change brings the tool.

1. Our code lists the names that are new with the change: every word that
   the change's text writes as code (between backticks, or with an
   underscore) and that the catalog has no name for. Here: `archive_page`.
2. A thing that somebody "has no means for" is left out if the means, or
   that somebody, is such a new name. The code has no `archive_page` at
   all, so there is nothing in the code that the rule could be against.
3. "The seo agent publishes the page" stays a finding, also in a change
   that brings a new tool: `publish_page` is a name of the catalog, and
   the seo agent does not have it.

**A count against a limit.** A third change: "WHEN the audit of a section
lists n images without alt text, for any n from 1 to 20 THEN the optimizer
calls `fix_alt_text` once for each of them AND ends with an answer". In the
code an agent has 12 steps (`runtime.max_tool_calls`). The model does not
compare numbers well, so it is not asked to.

1. For every rule the model gets a second question: what does each limit
   of the catalog count, in a run in which the rule is obeyed? It is shown
   every limit with its number, not only those among the rule's names: a
   scenario names what it is about, and the 12 steps of the one who makes
   the calls are not in its words. For each limit that the rule uses up it
   answers with an expression: for the 12 steps, "1 call of `audit_site`,
   then n calls of `fix_alt_text`", `(+ 1 n_images_without_alt)`.
2. Our code makes the fact from it: where the rule applies and is obeyed,
   that number is at most 12.
3. Z3 is asked as before whether the rule can be obeyed. With 5 images it
   can. So Z3 also tries each number that the rule's condition leaves
   open at its largest and its smallest value. With 20 images the rule
   cannot be obeyed, and the finding says: "This is with the largest value
   that its condition allows, 20; with other values it may be obeyed."
4. The model also says, by choosing one of two words, whether work is
   passed to the one it counts "once" or "several times" in that run. An
   agent that is given a page nine times and makes three calls each time
   makes 27 calls. They are held against its 12 steps only if the code
   says that the 12 are for all the times together. Where the code does
   not say, the count is left out: what the code does not say is not held
   against a change.
5. A count is kept when more than half of the 8 answers make it. Where
   fewer do, and with their count the rule could not be obeyed, our code
   asks the question once more, with every limit shown as before and one
   sentence more: "Above all: does the requirement make anything happen
   that `moves.pumps` counts?" Of the new answers it takes only what they
   say of that limit, and keeps the count if more than half make it. In a
   change that raises the caps of filling and draining to 3, "WHEN 3
   boats go up one after another in one passage, each in a locking of
   its own THEN the pumps make 3 successful calls of `fill_chamber` and 3
   of `drain_chamber`": every answer counted the calls against the two
   caps, which they fit, and only 3 to 6 of 8 the 6 calls against the
   pumps' 3 moves. Asked again, most do.

Two things to keep in mind when you read such a finding:

- The proof starts from the catalog, and a model wrote the catalog. So the
  finding names what it rests on, and the fact behind it has its place in
  the code.
- The seven answers of step 3 are there on purpose. Asked only "does the
  code allow it?", the model also said "no" where the code merely does not
  check something, and where the change itself adds what is missing. Given
  an answer of its own for each of the two, it uses them.

This is an option: without `--catalog` nothing changes. How often it is
right is in experiments.md, rows 8.7 to 8.28, and what it does not see in
rows 9.26 to 9.39: a count that is a sum over two agents, for one, and a
number that counts no calls, such as a toll, which the model may count
against when step 5 names it.

---

## 6. Where we are

### 6.1 How we measure

To say how good the tool is, we need specs for which the right answer is
known, so we make them ourselves. We write a small clean spec, and then
versions of it with one defect added by hand, a *planted* defect:

```
experiments/sets/eval4/lockers_clean       5 rules, no defect
experiments/sets/eval4/lockers_overlap     one rule added: "WHEN the locker is in maintenance mode
                                           THEN the system opens no compartment". It must clash
                                           with rules 1 and 3, which both open a compartment.
experiments/sets/eval4/lockers_ambiguity1  rule 5 reworded from "for more than 72 hours"
                                           to "is still in its compartment after 72 hours"
```

Each version is a folder with the spec, which the tool reads, and a file
`expected.json`, which holds the answer. For the change check of part 5 the
same is done with small OpenSpec projects and changes: some changes must be
reported, and some must give nothing. research.md lists every set.

Four things to know when you read a number:

1. **"Found in 12 of 12 runs."** The model answers a little differently each
   time, so every version is run several times, and every number counts
   runs.
2. **A false alarm** is a conflict reported where none was planted.
3. **Doubtful findings are set aside** when findings are counted (3.3).
   They stay in the report.
4. **A set is used once, like an exam.** It is tempting to tune the prompts
   until the test specs come out right, and then the result means nothing.
   So each set is written before a change to the design, with the rule that
   decides whether the change stays. After its results have been read it
   only counts as practice material.

### 6.2 Where the results are written

Each is in one place:

| What | Where |
|---|---|
| what the tool finds today, in five lines | [README.md](README.md), "Where the project stands" |
| every idea that was tried, what came of it, and whether it stayed; the known limits | [experiments.md](experiments.md) |
| the test sets, and one row for each experiment | [research.md](research.md) |
| the problems in plain words, each with a real example | [research_issues.md](research_issues.md) |
| what is next | [plan.md](plan.md), section 2 |

---

## 7. What to open next

Start by running the commands of 2.6. Then open one spec in its four forms,
side by side, and follow a single rule through them:

```
specs/order/requirements.md   the text
specs/order/formal.json       the logic              (stage 1)
specs/order/findings.json     what was proven        (stage 2)
specs/order/report.md         the plain language     (stage 3)
```

After that, `specs/auth_openspec/` has the ambiguity of 3.1 and the assumed
fact of 3.2. For the `delete_property` example, open
`experiments/examples/delete_property_links/`, a run with three symbol sets
that shows the conflict of 3.2 and 3.4. Be aware that the run saved in
`specs/delete_property/` is one of the runs that *miss* that conflict: its D4
was translated in four different ways and rejected.

Then the documents:

| File | What it gives you | When to read it |
|---|---|---|
| [README.md](README.md) | what the tool is, a worked example with real output, how to read a report | when you want to use it |
| [QUICKSTART.md](QUICKSTART.md) | from a clone to a report on your own specs | when you try it for the first time |
| [commands.md](commands.md) | every command on one page | when you run it |
| [plan.md](plan.md) | what is next; section 5 has the exact rule behind each decision, section 6 every JSON field | while you read the code |
| [experiments.md](experiments.md) | everything that was tried, one row for each idea: what came of it, whether it stayed, what would have to be different before trying it again; the known limits | before you change the tool, so that a failed idea is not tried twice |
| [research.md](research.md) | the test sets, and one row for each experiment | when you write about the results |
| [research_issues.md](research_issues.md) | every problem we ran into, in plain words, each with a real example and its result | when you prepare a talk or a paper |
| [research_log.md](research_log.md) | the archive: every experiment in the order it happened, and the plan of each step | only for writing the paper |

Then the code. README.md lists every file and folder ("Files"), the package
in pipeline order. For a first reading it is easier to take `checks.py` before `formalize.py`, because it is the part
that section 2 described:

| File | Lines | What to look for |
|---|---|---|
| `speccheck/llm.py` | 160 | one function, `ask`: a prompt goes in, N answers come out as JSON. `_send` under it leaves out what a hosted model of OpenAI refuses in a request |
| `speccheck/logic.py` | 260 | `model` and `impossible`, the two questions for Z3 (1.2), and `same_meaning` |
| `speccheck/checks.py` | 1,080 | `_search` forces rules to apply (2.3); `find_conflicts` runs the two searches (3.2); `_try_other_readings` (3.1); then `find_gaps` and `find_scenarios` (2.4); `_mark_examples` decides whether an example describes the situation of a conflict (5.1) |
| `speccheck/formalize.py` | 1,180 | the seven steps of 3.5. The prompts at the top show what the LLM is asked. With `base`, `formalize` adds new rules to a formal model that exists (part 5) |
| `speccheck/probe.py` | 1,600 | the nine kinds of question of step 6; `parts` asks whether one count is a part of another (5.1), and the others are: `question` asks about one rule in a concrete situation (3.1 and 3.2), with `_renamed` for the second question about a link (3.2); `outcomes` and `conditions` ask about two outcomes and two conditions (3.2, 3.3); `applies` about a chain, `things` and `words` about two rules that clash (5.1, 3.3) |
| `speccheck/explain.py` | 470 | `evidence` writes the *Proven* lines; the wording prompt is above it |
| `speccheck/cli.py` | 400 | the three stages, called one after the other |
| `speccheck/change.py` | 600 | part 5: `merge` applies a change to the specs and labels the scenarios; `after_model` sets the removed rules apart; `about_change` selects the findings; `parts` and `combine_parts` for a project too large for one document (5.2) |
| `speccheck/catalog.py` | 330 | 5.3: `draft` lets the model go through the comments of every file and write the facts of a catalog; `update` keeps a catalog that is there: it reads only the files that changed and keeps a fact while the lines of its comment stand |
| `speccheck/code_check.py` | 1,070 | 5.3: `against` holds each rule of a change against the catalog; `altered` asks what the change alters and `new_names` lists what it brings; `_counts_of` makes a fact of what a rule counts against a limit; `_verdict` puts the two questions to Z3, and `_end_against` tries a number at the two ends of its range; `_unsure` finds a count that too few answers make and with which the rule could not be obeyed, to be asked again |

About half of each file is comments, docstrings and prompts.

### A small glossary

| Term | In one line | Example |
|---|---|---|
| symbol | a named variable for one fact | `inventory_available` |
| formula | a logical expression over symbols, written in SMT-LIB (1.1) | `(and order_submitted (not inventory_available))` |
| solver | Z3: given formulas, it shows a situation in which all hold, or proves that there is none (1.2) | "an order is submitted, no stock" |
| situation | a value for every symbol: one snapshot | `order_submitted = true, inventory_available = false` |
| rule | one requirement in logic: if antecedent, then consequent | R2 in 2.1 |
| antecedent, consequent | when the rule applies, and what must hold then | `order_canceled`, `payments_refunded` |
| translation | one LLM answer that writes a rule in logic | `(=> (= failed_attempts 5) account_locked)` |
| reading | one meaning of the words | "exactly 5" and "5 or more" are two readings |
| sample | one of 8 independent LLM answers to the same question | the 8 translations of R3 |
| witness (`when`) | the situation Z3 gives as its example | "an order is submitted, no stock" |
| assumed fact | true by the meaning of the words, guessed by the LLM, may only add findings | "access cannot be granted and denied" |
| link | an assumed fact that says one rule in the other rules' terms | "removed means not retained" |
| event, trigger | something that happens at one moment; the event a rule reacts to | `order_submitted` |
| doubtful | a proven conflict or gap that looks like an artefact | two events at once |
| symbol set | the symbols of one formalization | `--symbol-sets 3` |
| change | in an OpenSpec project, a folder with what is added, modified or removed in the specs | `specs/auth_change/openspec/changes/admin-never-locked` |
| example | a scenario that describes one concrete case, not a rule for all cases; named by a pattern | "Example: the parcel was never delivered" (5.1) |
| part | one document of a project that is too large for one: a spec file, and the files of the change | "found in 16 of 24 parts" (5.2) |
| formal model | one `formal.json`: symbols, assumed facts and rules | `specs/order/formal.json` |
| question | something small that the LLM is asked 8 times, after the translation; there are nine kinds | "can a payment be taken and refused in the same snapshot?" (3.2) |
| second reader | optional: a second local model, of another family, translates every rule again; where it reads a rule otherwise, the rule is reported as ambiguous | `--second-model` (3.1) |
| finding | one thing reported to the author: a conflict, a gap, an ambiguity or a scenario; with a catalog also a demand against the code | part 4 |
| catalog | one JSON file with what the code of a project declares (names, connections) and what its comments say (facts); an option of the check of a change | `--catalog catalog.json` (5.3) |
