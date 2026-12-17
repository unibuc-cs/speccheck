# speccheck: what is next, and the exact rule behind each decision

speccheck reads a requirements document written in natural language and
reports what is wrong with it. It follows the formal part of
[Kiro's requirements analysis](https://kiro.dev/blog/deep-spec-analysis/): an
LLM turns the text into logic, the Z3 solver checks the logic, and the results
come back in plain language, each with "A) keep as-is / B) change". It can
also check a *change* against the specs that already exist, as OpenSpec
projects have them (5.8).

Each document has one job, and a fact is told in one of them:

| File | Its job |
|---|---|
| [README.md](README.md) | what the tool is, one worked example with real output, how to read a report, where the project stands |
| [GUIDE.md](GUIDE.md) | how it works: every mechanism once, from an example, in small steps |
| `plan.md` (this file) | what is next, the exact rule behind each decision, the data formats |
| [experiments.md](experiments.md) | everything that was tried, one row for each idea: what came of it, whether it stayed, the known limits |
| [research.md](research.md) | for a paper: the test sets, and one row for each experiment |
| [research_issues.md](research_issues.md) | every problem we ran into, in plain words, each with a real example |
| [QUICKSTART.md](QUICKSTART.md) | for somebody who tries the tool: install, two examples without a GPU, what the model server must offer, the commands for one's own specs |
| [commands.md](commands.md) | every command on one page, also those of our own work |
| [research_log.md](research_log.md) | the archive: every experiment of what stayed, in detail, and the list of steps. Not needed to understand the project |

---

## 1. The goals

| Goal | State |
|---|---|
| **G1** A minimal working prototype of Kiro's formal analysis: spec, formal check, answer in plain language | done |
| **G2** Data-driven: any spec, any format | done for the prototype: Kiro EARS and OpenSpec with no change to code or prompts, a change against the specs that exist (5.8) and against the code of the project (5.9), specs about the runs of an agent system, and a project too large for one document |
| **G3** Code and documents a person can read | done for the current state: one job for each document (the table above) |
| **G4** Research for a paper, on the local model | under way: still one real project of each kind (section 2) |
| **G5** Only the formal part | done: an LLM review of the text was built, measured, and switched off |

What the tool finds today is one table of README.md ("Where the project
stands").

---

## 2. What is next

1. **For the paper: a second real project of an agent system** (G4). The
   four changes of the one real project of that kind have been read.
   Results are to be counted for each planted conflict: the runs of one
   spec mostly agree, so more specs help more than more runs. A project is
   cloned only with the user's yes.

Nothing else is agreed. **Before a step is planned, look it up in
experiments.md**: what was tried, what came of it, and what would have to
be different before it is tried again; the known limits are its section 9.
An attempt that did not stay has one line in its list of what did not stay.
The steps that are done are listed in research_log.md.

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
└───────────────┬────────────────────────────────────────┘
                ▼
          formal.json        the ONLY input of the checks; readable, editable
                │
                ▼
┌───────────────── checks.py (Z3 only, no LLM) ──────────┐
│ ambiguity : samples split, or step 6 answers say the   │──► logic.py (Z3)
│             words do not decide (settled)              │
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
  (checks 7 and 8). Its answer can only mark the conflict as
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
| 6/2, 5/3 | ambiguous | used; the second group is the other reading, and the question of 5.6 decides |
| 4/2/2 and wider | rejected | left out of the checks; must be rewritten |

  N is `--samples`. With 4 samples the same limits give: 4 accepted, 3/1
  and 2/2 ambiguous, 2/1/1 and wider rejected. One translation that
  differs is then a second reading, where with 8 it is noise (experiments.md
  10.7).

- a split is first tried as a vote, when it is about symbols and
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
  nothing, lacks a symbol and is read again:

```
which rules   status != accepted, and some translation whose "then" part is always true
second read   the read step, shown the symbols so far and only these rules:
              "something that each of them demands has no symbol in the list"
again         8 new translations of each with the longer list, judged as above
taken         a new translation only if it is accepted; an added symbol only if such a translation uses it
```

- this finds where the model is unsure
- a split is not final: the question of 5.6 decides between the two groups
  (a split can be noise). Only a split no question could be built for is
  reported as it is (`found_by: samples`)
- it finds nothing where all 8 samples agree on one reading of ambiguous
  words. That is what the questions (5.6) are for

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
  twice more (`checks.clashing_end`):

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
model's answer to a question about the two rules of a conflict (5.6): they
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
    the one they share, or none (T45). So a conflict between such
    a rule and a rule about another event is not marked; its condition
    names both events, which is what the gap search and step 6 look at
  - formal models made before triggers were named: the events in the
    antecedents are used instead
- **A situation the facts call impossible**
  - "at least 24 hours" and "less than 24 hours" as two yes/no symbols: both
    can be true for the solver
  - an assumed fact (5.3) says they exclude each other
- **A situation that says more than an example does** (`--examples PATTERN`,
  when a change is checked)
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
  - why the third line: an example in which a call is refused makes
    "WHEN any call is made THEN it never succeeds for an item on hold"
    apply, and can be obeyed with it; a conflict between the two in a run
    in which a call succeeded needs the condition of a third rule
  - if that fails for one of its examples, the conflict is marked
    (`beyond_example`, with those examples): "doubtful: the situation says
    more than the example does". Every example of the conflict must pass
  - so an example and a variant of it ("WHEN the same request runs while the
    book is reserved ...") are two cases: the variant makes the first one
    apply, but the first does not say what the variant adds
  - it stays a plain conflict when the example itself makes the other rules
    apply ("WHEN dana sends an express request THEN `ship_parcel` succeeds
    three times", against a rule about every successful `ship_parcel`), and
    for two examples with the same condition

**A situation can be a whole run** (`--whole-run`)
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
  other, with "run" in place of "snapshot" in their prompts (5.6)

Result on the held-out `eval3/`: every marked conflict was a false alarm;
setting them aside cut false alarms on clean runs from 9 to 1 of 18 (E8).

- a conflict between two rules *a* and *b* gets a remark when one is a
  special case of the other:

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
  confirmation prompt"), so each link is checked by a question (5.6) before it
  is used
- a link is kept even when the voted facts already imply it: a fact may be
  rejected later (check 3)

**Questions about pairs of outcomes: a third source of facts** (`probe.py`,
step 6, check 4)
- for two rules that can apply together and demand things with no symbol in
  common, the model is asked whether both outcomes can hold; "impossible"
  from more than half of the answers is an assumed fact (5.6)
- checks 5 and 6 add facts in the same way, about two conditions and about
  what makes a rule apply (`about: conditions`, `about: applies`; 5.6)
- check 9 adds facts about numbers: a total is at least the sum of its
  parts (`about: parts`; 5.6)

**Facts that contradict a requirement** (check 3, 5.6)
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

### 5.6 Nine checks by questions (`probe.py`, step 6)

- all 8 samples can agree and still be wrong: one model tends to make the same
  choice every time
- so step 6 does not ask for more translations. The LLM gets something
  small: ONE requirement on its own, with ONE concrete situation that Z3
  picks or one statement (checks 1 to 3), or two statements, or the words
  of two requirements (checks 4 to 8), or the descriptions of two numbers
  (check 9). It says what the words decide
- each question is asked 8 times; the answers are counted
- in the code each check is a function of `probe.py`, named next to its
  heading below. `formalize` calls them in this order: `question` (checks 1
  to 3), `parts` (9), `outcomes` (4), `conditions` (5), `applies` (6),
  `things` (7), `words` (8)

**Check 1 (`probe.question`): is the translation the only reading of the words?**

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

**Check 2 (`probe.question`): does the rule demand what its link says?**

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
- so such a link gets a second question, with both symbols in view (`probe._renamed`):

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

**Check 3 (`probe.question`): does a requirement agree with the facts that contradict it?**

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

**Check 4 (`probe.outcomes`): can what two requirements demand both be the case?**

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
  come first: its rules are the last in the document. The report
  says how many pairs the limit left out
- what it finds and what it costs: experiments.md 4.1

**Check 5 (`probe.conditions`): can the conditions of two rules that clash both hold?**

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

**What check 4 is told does not count.** On a real project the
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

**Check 6 (`probe.applies`): does what one rule demands make another rule apply?**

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
  not a situation. The prompt (`APPLIES_SYSTEM`) says that what a system
  would merely need is a "no" ("to give the return label it must have
  found the parcel"). All three were learned on saved runs (T39)
- the prompt says that B is not given, asks "Must B be true there?", and
  defines "no" by a counterexample: there can be such a situation in which
  B is false. Shown as "Fact B", marked TRUE, the model took B
  as given where it is one of the cases in which a applies: "WHEN a call
  of `ask_vet` or `order_medicine` is made THEN ...", and B "TRUE:
  `order_medicine` is called", got up to 7 of 8 "yes", because the rule
  applies when B is true. With the new form it gets 0 of 8 in 12 runs of
  12 (T43, E32)
- a limit of that form: a statement marked FALSE. "The plan was written",
  and B "FALSE: the run has a plan": the model says that the run has a
  plan, and answers "yes". Once on the real project; such statements are
  61 of 2,768 questions there (T43)
- the prompt says which situations count: those in which the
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
- at most 200 questions for a document (`MAX_QUESTIONS`; checks
  5, 7, 8 and 9 have the same limit, and none of them has reached it); when a
  change is checked, only the pairs with one of its rules. With the limit
  of 40 that it had, one question in three was left out in the parts of
  the real project; with 200, none in the trial (T55) and 15 of 2,719 in
  the run after it (T57)

**Check 7 (`probe.things`): do two rules that clash speak of the same thing?** (only in a spec about runs)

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
  unclear. The prompt says that the conditions do not matter for this
  (T60)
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

**Check 8 (`probe.words`): do two rules that clash say so in their own words?**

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
- the form was chosen on saved runs (T69)
- on the saved runs of 16 result files: none of 362 planted conflicts that
  are found is marked, 93 of 372 that nobody planted (T69). On held-out
  `eval32/`: 57 of 60 planted conflicts found either way, and the one
  conflict that nobody planted doubted (E42)
- less than one question for a run on `eval32/`

**Check 9 (`probe.parts`): is one count a part of another?** (asked before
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

### 5.7 Which findings depend on the reading of an ambiguous rule? (`checks.py`)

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

### 5.8 Does a change fit the specs that exist? (`change.py`, `cli.py --change`)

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

**A project too large for one document** (`change.parts`,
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
  depends on the symbols
- what is lost: a conflict that needs rules of three spec files; the
  scenarios to confirm (5.5), which are consequences of one whole document;
  the review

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

### 5.9 Does a change ask for what the code cannot do? (`catalog.py`, `code_check.py`, `--catalog`)

GUIDE.md 5.3 follows one rule of a real change through this check: how the
code becomes a catalog, and the four steps below.

| Step | Who | What |
|---|---|---|
| 1 altered | the LLM, 8 answers (`altered`, `confirmed`) | the names of the catalog that the change says it alters, in its proposal and in the purpose of its spec files. Each name listed is asked about again, alone. What a change alters is not held against it |
| 2 names | the LLM (`_ask_names`) | the names of the catalog that a rule of the change is about |
| 3 code | the LLM, 8 answers (`knowledge`, `CODE_SYSTEM`) | shown every line of the catalog about those names: what has to happen so that the rule is obeyed, and of each thing what the code says. It allows it, they have no means for it, it refuses it, a limit is too low, it does not check it, the change brings it, or it is not said. For a thing that cannot happen, a formula in the symbols of the rule |
| 4 verdict | Z3 (`_verdict`) | a formula is kept if most of the 8 answers agree on it. With it: is there a situation in which the rule applies, and one in which it is obeyed? A rule that applies and cannot be obeyed is a finding against the code |

Seven more things happen in steps 1, 3 and 4. Each repairs something that
the check got wrong at first.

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

---

## 6. The data between the pieces

Three files, each made from the one before. What ties them together are the
ids: a rule is R1, R2, an assumed fact is F1, F2, and both are formulas over
the symbols. A finding names the rules and the facts that it needs, and
gives its situation as a value for each symbol.

```mermaid
flowchart LR
    SP["the spec, in words"] -- "the model translates,<br/>Z3 compares the translations<br/>(formalize.py, probe.py)" --> F
    subgraph F["formal.json"]
        direction TB
        SY["symbols<br/>inventory_available: Bool"]
        RU["rules: R1, R2 ...<br/>the words, and a condition and<br/>a demand written with the symbols"]
        BG["background, the assumed facts: F1, F2 ...<br/>formulas written with the symbols"]
        QA["the answers to the questions<br/>about two rules: outcome_pairs,<br/>condition_pairs ..."]
        SY --- RU
        SY --- BG
        QA -- "a fact that came of an answer<br/>names its two rules" --> BG
    end
    F -- "Z3 searches<br/>(checks.py)" --> FI["findings.json<br/>a conflict: its rules (R1, R4),<br/>the facts it needs (F2), and<br/>the situation, a value for each symbol"]
    FI -- "the model words<br/>each finding<br/>(explain.py)" --> RE["report.md<br/>a title, an explanation,<br/>two options, and<br/>what was proven"]
```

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
| `background` | the assumed facts; `support` = how many samples agree. A fact with `restates` is a link: it says what that rule demands in the other rules' terms; its `check` holds the answers of step 6. Editable by hand |
| `rules[].status` | `accepted` (samples agree), `ambiguous` (two readings; the rule also carries `alternative` and `differs_when`), `rejected` (no stable reading; left out of the checks) |
| `rules[].clusters` | how the samples split by meaning, e.g. `[5, 3]` |
| `rules[].voted` | only when the rule was accepted by the vote of 5.1: how many of the usable translations entail the chosen one, e.g. `"7/8"` |
| `rules[].demand_nothing` | only for a rule that is not accepted: how many of its translations demand nothing. Such a rule is read again (5.1) |
| `rules[].never_obeyed` | `true` when the chosen translation can never be obeyed where the rule applies (`... => false`). The rule keeps its status and is read again; `reread.never_obeyed` lists the rules read again for that reason |
| `outcome_pairs_skipped`, `condition_pairs_skipped`, `apply_pairs_skipped`, `thing_pairs_skipped`, `word_pairs_skipped`, `part_pairs_skipped` | how many questions of checks 4 to 9 the limit for a document left out; the report says so |
| `condition_pairs` | step 6, check 5: each pair of rules asked about, and the count of its answers. A fact that came from one has `between`, the ids of the two rules, and `about: conditions` |
| `apply_pairs` | step 6, check 6: each question asked, with its two rules, the part of the second rule's condition that it was about, and the count of its answers; for a yes also `by`, how many answers say that the condition of the first rule gives the statement and how many that its demand does. A fact that came from one has `between` and `about: applies` |
| `thing_pairs` | step 6, check 7, only in a spec about runs: each pair of rules asked about, the count of its answers (same, different, unclear), and under `about` what an answer of the larger side says each demand is about. No fact comes of it |
| `word_pairs` | step 6, check 8: each conflict of two rules asked about, the count of its answers (clash, apart, unclear), and under `said` what an answer of the larger side says. No fact comes of it |
| `part_pairs` | step 6, check 9: every two whole numbers asked about (`numbers`), the count of their answers (a_in_b, b_in_a, apart, other), and under `counts` what an answer of the larger side says each one counts. A fact that came of them has `about: parts` and `numbers`, the total first |
| `reread`, `rules[].reread` | only when there was a second read: `reread` names the rules that were read again and the symbols that stayed; a rule has `reread: true` when its translation comes from the second round |
| `situation` | `run` when the rules are about whole runs (`--whole-run`, 5.2); absent otherwise |
| `background[].check.renames` | only for a link that moves the rule's demand to another symbol: the two statements shown in the second question of check 2 (`own`, `other`) and the count of its answers (5.6) |
| `symbols[].event` | true for something that happens at one moment (5.2) |
| `rules[].trigger` | the event the rule reacts to (5.2), or empty |
| `rules[].probes` | step 6: each other reading, the situations asked about, and the answers |
| `outcome_pairs` | step 6, check 4: each pair of rules asked about, and the count of its answers. A fact that came from one has `between`: the ids of the two rules |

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
  as most answers of check 7 say, 5.6) or `apart_in_words` (its two rules
  do not clash as they are written, as most answers of check 8 say, 5.6).
  A conflict between a rule and a
  special case of it has `special_case`, with the ids of the `general` and the
  `special` rule (5.2); that is a remark, not a doubt. A conflict that is
  found with a number of the conditions at an end of its range has
  `at_end`, with the `symbol`, its `value` and the `end` (largest or
  smallest; 5.2).
- An ambiguity has `found_by`: `samples` (5.1) or `questions` (5.6).
- A scenario looks like `{"type": "scenario", "verdict": "accepted", "rules": ["R1"], "when": {...}}`
  (`"rejected"` for a situation the rules rule out).
- In a project that is checked in parts (5.8), `model` is the part, and a
  finding whose rules are in several parts has `parts` ("7/32": found, as
  it is shown, in 7 of the 32 parts that hold all its rules).
- A conflict or gap with `depends_on_reading` (rule id → that rule's other
  reading, in words) is gone with the other reading of those ambiguous rules. An ambiguity with two
  readings has `other_reading`: `{"removes": [[rule ids]], "adds": [[rule ids]],
  "covers_gaps": 1}`, what its other reading changes (5.7).
- A gap has `event` (the event that happens in it) or `quiet: true` (no event
  happens); a gap found by the search over all situations has neither (5.4).
  It is doubtful when it has `doubted_by`, as a conflict is.
- After stage 3 every finding also has `title`, `explanation`, `option_a`,
  `option_b`.
- With `--change`, every finding has `about_change` (5.8). Those with
  `false` come last and are not worded.

### `report.md`

```
# Requirements analysis: <name>
5 requirements analysed: 2 conflict(s) (1 doubtful), 1 gap(s), 0 ambiguity(ies), 1 scenario(s) to confirm.

 ## 1. Conflict (if the assumed facts hold): <title>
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

- **One local model for the pipeline:** `Qwen/Qwen3.8-27B-FP8` on vLLM.
- **Or a hosted model of OpenAI:** `--base-url https://api.openai.com/v1
  --model NAME`, with the key in `.env` (QUICKSTART.md, step 3). The request
  is the same. A hosted model refuses parts of it, each model its own
  (`max_tokens`, a temperature of our choice, `n`); the refusal names the
  part, and `llm.LLM._send` leaves it out from then on. The model is asked
  not to think, as our server is set; `--reasoning low` says otherwise, to
  any server. No experiment ran this way: such a run
  sends the text of the spec out and is billed to the key, so it is made
  only when the user asks for it.
- **2 GPUs:** the account's limit, for all its jobs together.
  `--data-parallel-size 2` gives two replicas behind one address, so the
  Python code needs no load balancing. For E14 a second server with the
  same model and flags ran on two free GPUs of the lab workstation;
  `serve.sbatch` takes `PORT`, so that two servers can also share one node
  when the quota allows it.
- **Shared quota:** other jobs of the account use the same 2 GPUs. Start the
  server with a short limit (`sbatch --time=00:30:00 serve.sbatch`) and cancel it when done.
- **Key:** a random API key is written to `~/speccheck/api_key` at each start;
  the client reads it from `OPENAI_API_KEY`.
- **Thinking mode off:** Qwen can write out its reasoning before answering.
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
| Background assertions kept by a frequency threshold | kept by majority vote, and only allowed to add findings or to make one doubtful; plus links and facts from questions about two rules (checks 4 to 6) |
| Completeness gaps | the same idea, asked once for each event, plus one gap with no event |
| Surprising accepted / rejected scenarios, picked by an LLM judge | the same; at most 3 are shown |
| (not stated) | numbers that do not fit: a number that a condition leaves open is tried at the two ends of its range, and a total is tied to its parts by a question |
| Refinement: an LLM rewrites the criteria before formalization | not part of the pipeline. An optional review exists, off by default (below) |
| Reads one `requirements.md` | reads one document, or an OpenSpec change together with the specs that exist: only the findings that involve the change are reported (5.8) |
| (not stated) | one snapshot, or with `--whole-run` one run, and no order in time: "then", "after", "until" are not modelled |

**The optional review**
- Kiro finds one of its two blog examples (the `delete_property`
  contradiction) with its LLM refinement stage, not with the solver
- a version of that stage: `speccheck/refine.py`, runs only with `--review`;
  nothing else needs it
- what we measured with it: experiments.md 8.3
