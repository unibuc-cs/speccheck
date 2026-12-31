# speccheck: what is next, and the exact rule behind each decision

speccheck reads a requirements document written in natural language and
reports what's wrong with it. It follows the formal part of
[Kiro's requirements analysis](https://kiro.dev/blog/deep-spec-analysis/). An
LLM turns the text into logic, the Z3 solver checks the logic, and the
results come back in plain language, each with "A) keep as-is / B) change".
It can also check a *change* against the specs that already exist, the way
OpenSpec projects keep them (5.8).

Each document has one job, and each fact lives in just one of them:

| File | Its job |
|---|---|
| [README.md](README.md) | what the tool is, one worked example with real output, how to read a report, where the project stands |
| [GUIDE.md](GUIDE.md) | how it works: every mechanism once, from an example, in small steps |
| `plan.md` (this file) | what's next, the exact rule behind each decision, the data formats |
| [experiments.md](experiments.md) | everything we tried, one row per idea: what came of it, whether it stayed, the known limits |
| [research.md](research.md) | for a paper: the test sets, and one row per experiment |
| [research_issues.md](research_issues.md) | every problem we ran into, in plain words, each with a real example |
| [QUICKSTART.md](QUICKSTART.md) | for someone trying the tool: install, two examples without a GPU, what the model server must offer, the commands for your own specs |
| [commands.md](commands.md) | every command on one page, including the ones for our own work |
| [research_log.md](research_log.md) | the archive: every experiment behind what stayed, in detail, and the list of steps. You don't need it to understand the project |

---

## 1. The goals

| Goal | State |
|---|---|
| **G1** A minimal working prototype of Kiro's formal analysis: spec, formal check, answer in plain language | done |
| **G2** Data-driven: any spec, any format | done for the prototype: Kiro EARS and OpenSpec, with the same code and prompts. Also a change against the existing specs (5.8) and against the project's code (5.9), specs about the runs of an agent system, and a project too large for one document |
| **G3** Code and documents a person can read | done for the current state: each document has one job (the table above) |
| **G4** Research for a paper, on the local model | under way: a second real project, an agent system, is measured (E62); 3 of its 24 full checks have no report, as the solver is too slow for them (section 2) |
| **G5** Only the formal part | done: we built an LLM review of the text, measured it, and switched it off |

README.md has what the tool finds today, in one table ("Where the project
stands").

---

## 2. What is next

Measured: **a second real project, an agent system** (G4):
[mas-pipeline](https://github.com/CodingCodingK/mas-pipeline), with the tool
frozen as it stood in commit `ba4bbcb`. research_log.md, entry E62, has the
rule that we wrote before the tool ran there, and what came out. README's
table has its row.

What it left open:

- **3 of the 24 full checks have no report**, and they hold 5 of the 25 real
  contradictions that we listed. They're the checks with the longest parts:
  `add-clawbot-third-party-chat` was stopped after 36 hours without a
  report, and `activate-permission-and-mcp-github` and
  `add-subagent-data-parity` weren't started, as the times measured on the
  others said they'd take longer. A full check solved its parts one after
  the other then, and a part of 130 scenarios or more can take hours there.
  Since step 83 the solver takes the parts side by side (experiments.md
  7.9), so a check waits for its slowest part alone.
- **Long documents** (experiments.md 9.43). The spec files that a change
  touches are in every part of a full check, however long they are. No step
  for that is agreed.

Agreed: **the three checks without a report are run once more**, now that
the solver takes the parts side by side. The rule, written before any of
them starts:

1. The tool is commit `8de4cb0`: the tool of E62 with step 83, and nothing
   else.
2. The model server is that of E62's later checks: two GPUs, a window of
   65,536 tokens, 48 requests at once for each GPU.
3. `add-clawbot-third-party-chat` goes on from the 61 parts that E62 read
   (`--formal`), so it runs its solver and its wording.
   `activate-permission-and-mcp-github` and `add-subagent-data-parity` run
   in full with the plain command. The second of them starts when the first
   has read its parts, as E62's long checks did.
4. The solver takes 40 parts of the first check at a time and 30 of each of
   the other two (`--jobs`). That's 100 processes on a machine of 112 cores
   that other jobs use too: a solver question has a limit of 5 seconds, so
   it mustn't wait for a processor.
5. As in E62, a check that ends without a report is started again, twice at
   most. A check without a report 36 hours after its first start is stopped
   and counted as "no report".
6. Reported as in E62: what each check makes of its listed pairs (1, 2 and 2
   of them), and every other conflict that isn't marked doubtful, read after
   the run. No number decides about a step.

Point 5 was changed on 2026-12-30, 21 hours into the runs, on the project
lead's word: the two checks still running aren't stopped at 36 hours, they
run to their end. One that has no report at 36 hours is still told as "no
report at 36 hours", with what its late report holds next to that. The
reason: the first check had its report after 10 hours, and a timing of one
search round for each part of `activate-permission-and-mcp-github`, taken
next to the run, showed that its solver step has an end and that its slowest
part ends within an hour or two of the limit. Nothing was known then about
what either report will hold.

Point 5 was changed again on 2026-12-31, an hour before the 36 hours of
`add-subagent-data-parity`, on the project lead's word: that check is
stopped at its 36 hours after all, as the point first said. The reason: its
reading waited about 16 hours for one search round of one part, and that
part's solver step repeats the round 20 times, which is about 13 days.
`activate-permission-and-mcp-github` had ended by then, with a report 89
minutes after its 36 hours.

Nothing else is agreed. The next new test set is `eval46/`.

- Not planned: time beyond the order of two things in a run ("until",
  "within", "for 5 minutes"). A formal model is one snapshot (or one run,
  with `--whole-run`), with no clock inside it.

A step of the work is one change to the design. research_log.md lists the
steps that are done. **Before you plan a step, look it up in
experiments.md**: what we tried, what came of it, and what would have to
change before we try it again. Its section 9 has the known limits, and each
attempt that didn't stay has one line in its list of what didn't stay.

How we make a step:

1. We write a new test set and commit it first, with the rule that decides
   whether the step stays. No example from a test set goes into a prompt.
2. We try the design on the saved results of earlier evaluations, then
   freeze it.
3. We check the new set with the frozen design. A step that misses its rule
   comes out of the code. We don't keep it as an option. Only the project
   lead can decide to keep such a step, when its gains are larger than its
   losses. Its row in experiments.md then says "kept, rule not met".

---

## 3. Terms

We use three numberings below:

- **stage 1, 2, 3**: `formalize.py`, `checks.py` and `explain.py`, the
  three boxes of the diagram in section 4.
- **step 1 to 6**: the steps of `formalize.py` in that diagram. In 5.8 and
  5.9 a table numbers its own steps, and the text under that table means
  those.
- **check 1 to 9**: the nine kinds of question in step 6, numbered as in
  that diagram. "The checks", with no number, means the searches in
  `checks.py`.

Every other term is in the glossary at the end of [GUIDE.md](GUIDE.md), in
one line with an example.

---

## 4. The pipeline

```
 requirements document      any format: Kiro EARS, OpenSpec, plain text
        │
        ▼
┌──────── stage 1: formalize.py ─────────────────────────┐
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
┌──────── stage 2: checks.py (Z3 only, no LLM) ──────────┐
│ ambiguity : samples split, or step 6 answers say the   │──► logic.py (Z3)
│             words do not decide (checks.settled)       │
│ conflict  : force 1, 2 or 3 rules to apply,            │
│             smallest clashing set; a group whose rules │
│             can be obeyed is tried again with each     │
│             whole number that its conditions leave     │
│             open, at the two ends of its range         │
│             search 1: rules alone     (proven)         │
│             search 2: + assumed facts (adds only)      │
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
┌──────── stage 3: explain.py ───────────────────────────┐
│ explain  LLM x1 per defect → explanation, A) and B)    │──► llm.py
│ judge    LLM x1 per scenario → keep the surprising     │
│ render   → findings.json, report.md                    │
└────────────────────────────────────────────────────────┘
```

README.md lists the files ("Files"), with the package in reading order.
GUIDE.md, part 7, says what to look for in each.

**Who decides what**
- The LLM translates and proposes facts and links (stage 1). It also words
  the results and scores how surprising each scenario to confirm is
  (stage 3).
- Z3 alone decides every conflict, gap and scenario to confirm (stage 2).
- The LLM comes back for a conflict of two rules that Z3 found. It says
  whether the two speak of the same thing, and whether they clash as
  they're written (checks 7 and 8). Its answer can only mark the conflict
  as doubtful.
- So a finding is a proof *about `formal.json`*. To judge whether
  `formal.json` says what the author meant, use the ambiguity check, the
  support counts and the listed assumptions.

---

## 5. How each decision is made

Each rule *i* is `A_i => C_i`: its condition (`antecedent`) and what it
demands (`consequent`, called "outcome" in the names of fields). A rule is
one requirement in logic. In an OpenSpec file, each scenario is a rule
(5.8).

Where this section says 8 answers or samples, that's the value of
`--samples`, which is 8 unless you set it. In 5.1 and 5.3 it's called "N".
"More than half" is `checks.more_than_half`: `2 * count > of`.

### 5.1 Is a requirement ambiguous? (`formalize.py`, steps 2 and 3)

- The model translates the rule N times.
- Two translations *a* and *b* mean the same when no situation is allowed
  by one and forbidden by the other:

```
(A_a => C_a)  differs from  (A_b => C_b)      unsatisfiable?
```

- Our code sorts the N translations into groups. A translation joins the
  first group whose first member Z3 proves to mean the same. If no group
  fits, it starts a new one. An answer that isn't a formula over the listed
  symbols doesn't count.
- Our code takes the entropy of the group sizes (natural logarithm). Up to
  0.4 the rule is accepted (`formalize.LOW_ENTROPY = 0.4`). Up to 1.0 it's
  ambiguous (`HIGH_ENTROPY = 1.0`), and above that it's rejected. A rule
  with no usable translation is rejected too. With 8 samples, for example:

| Split | Entropy | Status | Effect |
|---|---|---|---|
| 8, 7/1 | 0.00, 0.38 | accepted | we use the largest group |
| 6/2, 5/3 | 0.56, 0.66 | ambiguous | used. The second group is the other reading, and check 1 (5.6) decides |
| 4/2/2 | 1.04 | rejected | left out of the checks, and has to be rewritten |

  With 4 samples, the same limits give: 4 accepted, 3/1 and 2/2 ambiguous,
  2/1/1 and wider rejected. So with 4 samples one translation that differs
  is a second reading, and with 8 it's noise (experiments.md 10.7).

- Sampling finds where the model is unsure. A split isn't final, since it
  can be noise: check 1 decides between the two groups. Only a split for
  which no question could be built is reported as it is
  (`found_by: samples`).
- Sampling finds nothing where all 8 samples agree on one reading of
  ambiguous words. That's what the questions (5.6) are for.
- A rule that the limits don't accept gets a vote when its translations
  differ only in which symbols they use (GUIDE.md 3.1 has the example):

```
condition    no two translations that use the same symbols are in different groups
vote         for each group g:  votes(g) = the translations t with   t and (not g)   unsatisfiable
chosen       the group with votes(g) > N_usable / 2 that entails most of the other such groups
effect       the rule is accepted with it, and carries "voted": "7/8"
```

  N_usable is the number of answers that count. If no group gets more than
  N_usable / 2 votes, or the condition fails ("= 5" against ">= 5"), the
  limits decide.
- A rule that has no symbol for what it demands is read again
  (`formalize._read_again`):

```
which rules   not accepted, and a translation whose demand is always true (demand_nothing);
              or the chosen translation can never be obeyed where the rule applies
              (never_obeyed; such a rule keeps its status)
second read   the read step, shown the symbols so far and only these rules:
              "something that each of them demands has no symbol in the list"
again         8 new translations of each with the longer list, judged as above
taken         a new translation only if it is accepted and can be obeyed;
              an added symbol only if such a translation uses it
```

- A rule whose chosen translation demands nothing is rejected, however its
  samples split (`empty`). If the second read doesn't help, the report
  lists it as "Not checked" (`found_by: empty`).

### 5.2 Do requirements conflict? (`checks.py`)

- Asking "can all rules hold together?" is useless, because every
  implication holds when nothing applies.
- So the check forces rules to apply. For every single rule, every pair
  and every triple of rules `G`, Z3 gets two questions:

```
1. A_G                  satisfiable?    the situation can happen
2. A_G and all rules    unsatisfiable?  nothing the system does would obey them all
```

- When both hold, Z3 names the rules it needed for the contradiction. That's
  the "unsat core", which our code shrinks until no rule can be dropped. A
  situation from question 1 is the witness.
- It isn't a conflict when one rule alone rules the situation out: `A_G`
  and that rule, with the facts that the search takes as true (5.3), are
  unsatisfiable. "The account is locked and belongs to an administrator",
  with the rule "never lock administrators", is a scenario that's ruled out
  (5.5).
- This has to be quick: a document of 39 rules has 9,900 groups of up to
  three, and nearly all have no conflict. So we make two solvers once: one
  with the facts, and one with the facts and all rules. For each
  group, they answer whether it can have a conflict, and whether one rule
  alone rules its situation out (`checks._Screen`). Only for a group that
  passes do we work out the rules of the contradiction (experiments.md
  5.4).
- A condition can leave a whole number open: "for any n from 1 to 30". With
  n = 5 the rules of a group may be obeyed, and with n = 30 they may not. So
  question 2 says "satisfiable", and nothing is found. We try such a group
  again with each such number at the two ends of its range
  (`checks.clashing_end`):

```
for each whole number s in the conditions of G:
    largest      the largest value of s with A_G and the facts      (none: not tried on this side)
    3. A_G and s = largest and all rules      unsatisfiable?        a conflict in the situation "s = largest"
    the same with the smallest value
```

- The finding then has `at_end: {symbol, value, end}`, and its witness has
  the number at that value. The *Proven* line says that the conditions
  leave the number open, and which value this is.
- We only try the two ends. Limits and sums grow with the number, so if
  there's a clash anywhere, there's one at an end. A number with no end on
  one side isn't tried on that side. Two cases aren't followed: an end that
  is a setting whose value another rule gives ("n up to `max_batch`", and a
  rule that `max_batch` is 60), and a range that the translation left out
  of the condition (experiments.md 5.6 and 9.15).
- We drop a conflict that contains a smaller reported conflict.
- Rules that share no symbol, directly or through other rules and the
  facts, aren't tried together. They can't contradict each other, so forcing
  them to apply together could only find again what each shows alone. In a
  document about one subject this changes nothing. In a document made of
  unrelated parts, it saves most of the work (experiments.md 5.3).
- A conflict between two rules *a* and *b* gets a remark when one is a
  special case of the other (`checks._mark_special_cases`). The remark isn't
  a doubt: the conflict is still reported and counted.

```
A_b entails A_a     A_b and (not A_a)    unsatisfiable
not the other way   A_a and (not A_b)    satisfiable
A_a is a condition  (not A_a)            satisfiable        (a rule that always applies is left out)
remark              "b is a special case of a"; the finding has special_case: {general: a, special: b}
```

#### Doubtful: the five marks

A marked conflict stays in the report, and its title says why we doubt it.
The marks build on things explained further down: the two searches and the
assumed facts (5.3), checks 7 and 8 (5.6), and the examples of a change
(5.8).

| Field of the finding | Words in the title | Who decides | Told in |
|---|---|---|---|
| `simultaneous_events` | needs two events at the same moment | our code, from the triggers | below |
| `doubted_by` | the assumed facts say this situation cannot happen | Z3 | below |
| `beyond_example` | the situation says more than the example does | Z3 | below |
| `different_things` | the two requirements speak of two different things | the model, check 7 | 5.6 |
| `apart_in_words` | as they are written, the two requirements do not clash | the model, check 8 | 5.6 |

- **Two events at the same moment**
  - One snapshot lets any events happen together: "a visitor signs up" and
    "a subscriber changes the address", with "send no email" against "send
    a confirmation email".
  - Requirements are written for one event at a time, so we mark a conflict
    between rules that react to two different events.
  - The read step names the event that each rule reacts to (its
    *trigger*). Our code compares the triggers of the rules that clash:
    ```
    N1  "WHEN a visitor signs up ..."                 trigger: visitor_signed_up
    N5  "WHEN a subscriber changes the address ..."   trigger: address_changed
    conflict {N1, N5}: two different triggers  → doubtful
    ```
  - The trigger counts even when the translation leaves the event out: "the
    doors fail to close for the third time" is often translated as the count
    alone, `(= door_close_failures 3)`, which looks like a state.
  - A rule that reacts to a state ("WHILE ...") has no trigger.
  - A rule that reacts to either of two events ("WHEN a call of
    `order_lenses` or `order_frame` is made THEN ...") comes back from the
    read step once for each event. Our code keeps one rule
    (`formalize._drop_duplicate_rules`), with a trigger only if all copies name the same
    one. Without a trigger, its conflict with a rule about another event
    doesn't get this mark. The gap search and the questions take its events
    from its condition (experiments.md 1.11).
  - In an older formal model, whose rules have no `trigger`, Z3 looks for
    the events in the conditions (`checks._simultaneous_events`).
  - What the mark finds: experiments.md 6.1.
- **A situation the facts call impossible**
  - With "at least 24 hours" and "less than 24 hours" as two yes/no
    symbols, both can be true for the solver. An assumed fact (5.3) says
    that they exclude each other.
  - Search 1 doesn't take the facts as true (5.3). For each conflict it
    finds, Z3 is asked whether the conditions that were forced to apply can
    hold together with the assumed facts. If not, the conflict is marked,
    with the facts that rule the situation out.
  - A gap can get the same mark (5.4).
- **A situation that says more than an example does** (`--examples PATTERN`,
  when a change is checked)
  - The spec of an agent system also holds scenarios that describe one
    concrete case, not a rule for all cases:
    ```
    "WHEN dana asks to return parcel k7 AND k7 was delivered THEN `book_return` is called once ..."
    "WHEN the same request runs while k7 is still in the warehouse THEN `book_return` is never called ..."
    "WHEN the same request runs and the customer cancels the return THEN `book_return` is called once ..."
    ```
  - Read as rules, the second and the third clash where a parcel is in the
    warehouse and the customer cancels. Neither example says that: each is
    about its own case.
  - A scenario is an example when the pattern is found in its text, which
    is its name and the lines below it (`change.merge`). Its rule then has
    `example: true` (`change.with_examples`).
  - The case of an example *e* is `A_e and C_e and the assumed facts`. The
    example describes the whole situation of a conflict when its case can
    happen and two tests hold (Z3, `checks._mark_examples`):
    ```
    1. its case makes every other rule r of the conflict apply:
       A_e and C_e and the facts and (not A_r)                    unsatisfiable
    2. in its case those rules cannot all be obeyed:
       A_e and C_e and the facts and every other (A_r => C_r)     unsatisfiable
    ```
  - If an example of the conflict fails a test, the conflict is marked,
    with the examples that fail.
  - Test 2 is for an example that makes a rule apply and obeys it: "a call
    is refused" makes "WHEN any call is made THEN it never succeeds for an
    item on hold" apply, and breaks nothing.
  - So an example and a variant of it ("WHEN the same request runs while the
    book is reserved ...") are two cases. The variant makes the first one
    apply, but the first doesn't say what the variant adds.
  - It stays a plain conflict when the example itself makes the other rules
    apply ("WHEN dana sends an express request THEN `ship_parcel` succeeds
    three times", against a rule about every successful `ship_parcel`). The
    same goes for two examples with the same condition.

#### A situation can be a whole run (`--whole-run`)

- The rules of an agent system are about a whole run, in which several
  things happen one after the other:
  ```
  R2  "WHEN a call of `ship_parcel` succeeds in a run with a plan
       THEN an earlier call of `request_signoff` in the run was approved"
  R6  "WHEN an express request is handled in a run THEN `request_signoff` is not called in the run"
  ```
- The two react to two different happenings, and both can be in one run.
  Read as moments, their conflict would be marked for two events at once.
- With `--whole-run`, the formal model says `situation: run`. Then that
  mark isn't given, and checks 4 and 5 ask about such pairs as about any
  other, with "run" in place of "snapshot" in their prompts (5.6).
- In a run, an order of two things is a fact of its own. The first step is
  told to give it a name ("`fire_bisque` succeeded before `glaze_pot`"),
  one name whichever words say it, and the question for assumed facts
  (5.3) is told three typical facts about order: if one thing came before
  another, both happened; something that happens only once comes either
  before or after another thing, not both; nothing happens after the last
  thing of a run.

### 5.3 Which facts are assumed, and how are they used?

- Two requirements can demand opposite things in different words. With
  "grant access" and "deny access" as two symbols, the solver sees no clash.
- An assumed fact connects them:

```
R1:  password_correct => access_granted   ─┐
R4:  account_locked   => access_denied    ─┼─► unsatisfiable when both apply
F2:  not (access_granted and              ─┘   → conflict {R1, R4}, depends on F2
          access_denied)
```

**Choosing the facts** (`formalize.py`, step 4)
- We ask the LLM N times for facts that hold "purely because of what the
  symbols mean".
- It sees only the symbols, not the requirements.
- Every fact in every answer is a candidate, and the N answers vote on it.
  Answer k votes for a candidate when the candidate follows from answer k's
  own facts.
- A formula that doesn't parse is dropped. The one repair: a formula that
  lacks its outer parentheses (`>= x 0`) gets them back (experiments.md
  3.8).

```
facts of answer k  and  not candidate      unsatisfiable?     answer k votes for it
```

- A candidate is kept when more than half of the N answers vote for it.

- So "a and b exclude each other" and "a implies not b" count as the same
  vote.

**Using the facts** (`checks.py`): facts are guesses, so they may only add:

```
search 1   conflict search with the rules alone   → proven findings
search 2   the same search with the facts added   → keep only conflicts that need a fact
                                                    and contain no conflict of search 1
```

- A fact never removes or changes a finding of search 1. It can mark one as
  doubtful (5.2).
- A conflict of search 2 names the facts it needed.
- One rule against the facts isn't reported, only two or more rules. With
  one snapshot, "WHEN the door is open, close it" contradicts "a closed door
  is not open" by design.
- A fact never removes a gap either. It can only mark one as doubtful (5.4).

**Links: a second source of facts** (`formalize.py`, step 5)
- A symbol that only one rule uses hides meaning: "the record is removed",
  as a symbol of its own, can't clash with "the record is retained".
- So we translate such a rule N more times. This time the model may use
  only the rule's own condition and the *outcomes of the other rules*:

```
rule D2          confirmed => record_removed             (record_removed is private)
asked again      "remove the Property record", with the other rules' outcomes
8 of 8 answers   confirmed => (not record_retained)         (experiments/examples/delete_property_links)
link (a fact)    (confirmed and record_removed) => (not record_retained)
```

- When more than half of the answers agree on one meaning, it becomes an
  assumed fact with its support. It's used like the others: add-only, and
  named by every conflict that needs it.
- An answer of "cannot be expressed" is valid, and counts against a link.
- Why this works where the read step doesn't: when it chooses symbols, the
  model describes "removed" to fit another rule of that spec, which keeps
  the records (soft deletion). Asked to say D2 with the other rules'
  outcomes, it takes the words literally.
- A link can still be wrong ("a confirmation message" taken for "a
  confirmation prompt"). So a question checks each link before it's used
  (check 2, 5.6).
- A link is kept even when the voted facts already imply it, because a fact
  may be rejected later (check 3).

**Questions: a third source of facts** (`probe.py`, step 6). Checks 4, 5, 6
and 9 add assumed facts, and check 3 takes a voted fact out. The table at
the top of 5.6 says which answer does that.

### 5.4 Is a situation uncovered? (`checks.py`)

```
not A_1 and ... and not A_n      satisfiable?
```

Nearly every spec has a gap in which nothing happens at all. No rule applies
there because nothing happened, and a system normally just waits, so this
gap is rarely something to fix. The gaps worth reading are those in which
something happens. Requirements are written for one event at a time. So
when the rules react to events, we ask the question once for each event,
with no other event at the same moment:

```
rules    "WHEN a courier scans a parcel AND a compartment is free THEN ..."
         (the rule for "no compartment is free" is missing)
event    parcel_scanned
ask      parcel_scanned and no other event, and no rule applies:   satisfiable?
gap      parcel_scanned TRUE, compartment_free FALSE
```

- There's at most one gap for each event that some rule reacts to: the
  event named as a rule's trigger, or used in a rule's condition.
- Then comes one gap in which no event happens, marked "no event happens".
  For the order spec, this is the gap of the Kiro blog: "no order
  submitted, none canceled".
- The situation found is trimmed to the symbols that matter. The event
  stays.
- Rules that always apply, like "SHALL NOT backorder", don't count as
  coverage.
- Sometimes there are no events to go by: a formal model made before events
  were marked, or rules that react to states only. Then the search is over
  all situations. Each gap found is excluded and the question asked again,
  up to 3 gaps (`checks.MAX_GAPS = 3`).
- The assumed facts only mark a gap. When they rule out every uncovered
  situation for an event, the gap is still reported, marked doubtful, with
  the facts that rule it out (`doubted_by`). In the laundry spec,
  `slot_is_free` and `slot_is_taken` are two symbols, so "books a slot"
  with neither is uncovered. The fact `(or slot_is_free slot_is_taken)`
  rules that out. The model rarely votes for such a fact (experiments.md
  3.9).

### 5.5 What do the requirements allow or rule out? (`checks.py`, `explain.py`)

- A scenario to confirm isn't a defect. It's a consequence of the rules that
  the author may not have intended. (The WHEN/THEN block of an OpenSpec file
  is also called a scenario, 5.8. That one is a rule.)
- Gap or scenario? A gap is a situation no rule speaks about. A scenario is
  something the rules do decide (allowed, or impossible), maybe not as
  meant. In the order spec, "an order fulfilled that was never submitted" is
  allowed.
- The solver proves two kinds:

```
allowed     all rules  and  not A_i  and  C_i            satisfiable?
            what rule i demands may also happen when rule i does not apply
            ("the order is fulfilled although it was never submitted")

ruled out   A_q and A_r  satisfiable,  but  A_q and A_r and C_r  unsatisfiable
            rule q would apply in a situation that rule r alone makes impossible
            ("a locked administrator account")
```

- In `findings.json` the two kinds are `verdict: accepted` (allowed) and
  `verdict: rejected` (ruled out). This isn't the status of a rule (5.1).
- There's one candidate per rule or pair, and most are unremarkable.
- The model scores each candidate from 0 to 3 against the document's goal,
  in a single answer. We show those with 2 or more
  (`explain.MIN_SURPRISE = 2`), the highest first, at most 3
  (`MAX_SCENARIOS = 3`).
- The scenario itself is proven. The score only decides whether it's shown.

### 5.6 Nine checks by questions (`probe.py`, step 6)

All 8 samples can agree and still be wrong, because one model tends to make
the same choice every time. So step 6 doesn't ask for more translations.
Instead, the model gets something small and says what the words decide.
Each question is asked 8 times, and our code counts the answers. Each check
is a function of `probe.py`, and `formalize` calls them in the order of
this table:

| Check | Function | The model is shown | More than half of the answers |
|---|---|---|---|
| 1 | `ask_about_each_rule` | a rule, a situation, two readings | for the translation: it stands. If not, the rule is ambiguous |
| 2 | `ask_about_each_rule` | a rule, a situation that its link forbids | "impossible": the link is used |
| 3 | `ask_about_each_rule` | a rule, a voted fact | "contradicts": the fact is left out |
| 9 | `ask_part_of_count` | two numbers | a part: a fact, `about: parts` |
| 4 | `ask_demands_together` | two demands | "impossible": a fact |
| 5 | `ask_conditions_together` | two conditions | "impossible": a fact, `about: conditions` |
| 6 | `ask_demand_meets_condition` | a rule, one statement | "yes": a fact, `about: applies` |
| 7 | `ask_same_thing` | the words of two rules | "different": the mark `different_things` |
| 8 | `ask_clash_in_words` | the words of two rules, the situation | "apart": the mark `apart_in_words` |

Checks 1 to 3 are about one rule, and Z3 picks the situation. Checks 4 to 8
are about two rules, and check 9 is about two numbers. For those, our code
and Z3 pick what to ask about.

**Check 1 (`probe.ask_about_each_rule`): is the translation the only reading of the words?**

```
rule           "WHEN the number of failed attempts reaches 5 THEN lock the account"
translation    (= failed_attempts 5) => account_locked     step 3: 8 of 8 samples
other reading  (>= failed_attempts 5) => account_locked    proposed by the LLM
situation      failed_attempts = 6, account_locked FALSE   picked by Z3
               translation says: obeyed     other reading says: broken
question       Do the words decide which reading is meant?  A / B / either
```

- When the samples of step 3 split, their second group is the other
  reading. For a rule whose samples agreed, the model proposes other
  readings in one answer. We try at most 3 of them
  (`probe.MAX_READINGS = 3`), and only those written with the translation's
  own symbols that Z3 can tell apart from it.
- Each other reading gets 8 answers, half of them with the two readings
  swapped.
- The translation stands when it gets more than half of the answers about
  every other reading (`checks.settled`). Otherwise the rule is reported as
  ambiguous (`found_by: questions`).

**Check 2 (`probe.ask_about_each_rule`): does the rule demand what its link says?**

```
link of D2     (confirmed and record_removed) => (not record_retained)      (5.3)
situation      confirmed TRUE, record_retained TRUE
               picked by Z3: D2 applies, and the link's claim is false
question       D2, fully obeyed: could this situation still be true?
               possible / impossible / unclear
verdict        more than half say "impossible" → the link is used; otherwise not
```

- The question doesn't show the symbol that the rule itself uses for its
  demand. So a link that only moves the demand to another symbol passes it:
  the model takes the symbol it sees for the one in the rule.
- That's why such a link gets a second question, with both symbols in view
  (`probe._renamed`):

```
rule           "... `shipping.max_parcels` is the integer 20"     (= shipping_max_parcels 20)
its link       the same demand on another symbol                (= shipping_max_batch_parcels 20)
question       Statement A: shipping_max_parcels = 20 (with its description)
               Statement B: shipping_max_batch_parcels = 21 (with its description)
               Can A and B both hold?  possible / impossible / unclear       (the prompt of check 4)
verdict        the link is used only if more than half say "impossible" here too:
               then the two symbols stand for one thing
```

- We ask it only when the link's demand is the rule's own demand with one
  symbol swapped for another of the same kind. A link that says the demand
  in other terms ("removed" as "not retained") gets only the first question.

**Check 3 (`probe.ask_about_each_rule`): does a rule agree with the facts that contradict it?**

```
rule           D4 "retain Property records in the database for audit purposes"
voted facts    "a deleted property has its record removed"
               "a removed record is not retained"
               proven by Z3: together they make D4 impossible to obey
question       for each of these facts: does D4 agree with it?
               agrees / contradicts / unclear
verdict        more than half say "contradicts" → the fact is left out
```

- Why: a rule that the facts make impossible to obey has no conflict any
  more. A conflict needs two rules that clash, and one rule against the
  facts isn't reported (5.3).
- For each rule, Z3 checks whether the voted facts make it impossible to
  obey. If they do, our code cuts the facts down to the smallest set that
  still does it.
- It takes "more than half" to go against a voted fact, because the fact
  already has a majority behind it.

**Check 4 (`probe.ask_demands_together`): can what two rules demand both be the case?**

The first three checks are about one rule. This one is about two, and it
adds assumed facts. From `experiments/sets/eval7/canteen_overlap`:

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
conflict    C1 and C6, "if the assumed facts hold"                    (5.3, search 2)
```

- Our code and Z3 pick the pairs of rules *a*, *b*:

```
they can apply together     A_a and A_b and the facts             satisfiable
not two different events    as in 5.2; this line falls away in a spec about whole runs
nothing ties the demands    C_a and C_b share no symbol, and C_a and C_b and the facts   satisfiable
two definite states         C_a and C_b each fix one value for each of their symbols (not "x or y")
```

- The model sees only the two demands, as facts with their descriptions.
  It doesn't see the rules: as in step 4, it's asked what the symbols mean,
  not what the system should do.
- If more than half of the 8 answers say "impossible", that's an assumed
  fact. It's used like the others: add-only, and quoted by every conflict
  that needs it.
- The prompt (`OUTCOMES_SYSTEM`) names what doesn't count, and says
  "possible" for it:
  - How a system works: one statement would usually cause, need or leave a
    trace of the other, or of its opposite ("a request that is refused
    generates an audit event, so the audit log cannot be empty" is no
    reason).
  - Two things taken for one: the two can be about two objects, a limit and
    what happened, or all of one kind and some of another ("a run cannot
    have zero tool calls if the maximum is 40" is no reason).
  - One statement that alone looks like something no system would do.
- The second question about a link that only renames (check 2) uses the
  same prompt.
- We ask about at most 40 pairs, the first ones in the document
  (`MAX_PAIRS`). When a change is checked, the pairs with one of its rules
  come first, since its rules are the last in the document. The report
  says how many pairs the limit left out.
- What it finds and what it costs: experiments.md 4.1 and 4.3.

**Check 5 (`probe.ask_conditions_together`): can the conditions of two rules that clash both hold?**

- It's asked after check 4, for every pair of rules *a*, *b* that would be
  reported as a conflict that isn't doubtful, and whose conditions differ:

```
they can apply together   A_a and A_b and the facts           satisfiable
they clash there          A_a and A_b and C_a and C_b and the facts   unsatisfiable
not two different events  as in 5.2; this line falls away in a spec about whole runs
two definite states       A_a and A_b each fix one value for each of their symbols,
                          and each says something that the other does not
```

- The model sees what only A_a says and what only A_b says, as facts with
  their descriptions, and no rule. It answers 8 times: possible, impossible
  or unclear (`CONDITIONS_SYSTEM`).
- If more than half say "impossible", that's an assumed fact,
  `(not (and A_a A_b))`, with `between` and `about: conditions`.
- The effect comes through the two searches of 5.3. A conflict of the rules
  alone gets the fact in `doubted_by` and is doubtful. A conflict that needs
  an assumed fact isn't found in a situation that the facts rule out.
- Two rules with the same condition, or a rule and a special case of it,
  aren't asked about.
- What it finds and what it costs: experiments.md 4.5.

**Check 6 (`probe.ask_demand_meets_condition`): does what one rule demands make another rule apply?**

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
conflict    R1 and R4, "if the assumed facts hold"                    (5.3, search 2)
```

- Our code and Z3 pick the pairs of rules *a*, *b*, with three questions to
  Z3:

```
a applies, alone or with one more rule c    A_a and A_c and the rules and the facts         satisfiable
the conditions can hold together            A_a and A_c and A_b and the facts               satisfiable
but then a and b clash                      A_a and A_c and A_b and (A_a => C_a) and (A_b => C_b)
                                            and the facts                                   unsatisfiable
```

- Also, the condition of b has to be one definite state, with a yes/no part
  *p* that a neither gives nor excludes. There's one question for each such
  p.
- The model sees the words of a, and p, which the prompt calls "Statement
  B". It gets the words of what a demands, not the symbols, because a
  symbol can say less ("an approval was granted", for a rule that an
  earlier request for approval in the run was approved; a count of calls,
  for "succeeds once"). And it gets the statement alone, not a situation.
- The prompt (`APPLIES_SYSTEM`) says that p isn't given, asks whether p
  must be true in every situation that counts, and defines "no" by a
  counterexample. The situations that count are those in which the
  condition of a is the case and the system has done what a demands.
  Something a system would merely need is a "no" ("to give the return
  label it must have found the parcel").
- If more than half say "yes", that's an assumed fact with
  `between: [a, b]` and `about: applies`, used like the others. A yes also
  says what makes p true: the condition of a, or what a demands. If more of
  the yes answers say "condition" than "demand", the fact is `A_a => p`
  ("WHEN a call returns a refusal THEN ...", and p "a call is made").
  Otherwise it's `(A_a and C_a) => p`. We leave the demand out where the
  condition is enough. With it, the solver would need rule a to see that b
  applies, and a situation that b forbids by itself would be reported as a
  conflict of a and b (5.2 sets such situations aside).
- It also lifts a doubt. An example whose own demand makes a rule apply
  through such a fact describes the whole situation of their conflict
  (5.2). "... THEN the plan is written once AND `check_in_guest` succeeds
  once AND `ask_manager` is never called" does that against R1.
- At most 200 questions for a document (`MAX_QUESTIONS`, the same limit as
  for checks 5, 7, 8 and 9). When a change is checked, only the pairs with
  one of its rules are asked about.
- A known limit: a statement marked FALSE is now and then taken for true
  (experiments.md 9.13).
- What it finds, and what the form of the prompt and the limit of 200 were
  measured against: experiments.md 4.7, 4.10 and 4.11.

**Check 7 (`probe.ask_same_thing`): do two rules that clash speak of the same thing?** (only in a spec about runs)

- Many calls are made in a run, and a rule about one of them is written
  with a symbol that doesn't say which:
  ```
  R1   "WHEN a call of `fill_batch` or `order_caps` is made THEN the agent making it is the bottling agent"
       (or fill_batch_made order_caps_made) => agent_is_bottling
  R21  "WHEN a call of `open_weekend_shift` is made THEN the agent making it is the weekend agent"
       open_weekend_shift_made => agent_is_weekend
  ```
  Check 4 says that the agent can't be both, so R1 and R21 clash in a run
  that has both calls.
- We ask about a pair (a, b) when both rules can apply in one situation
  that the facts allow, they can't both be obeyed there, and neither
  condition entails the other. A rule and a special case of it ("... in a
  weekend run") are about the same happening, so we don't ask about them.
- The model gets the words of both rules and nothing else. It first says
  which thing each demand is about, then answers same, different or
  unclear. The prompt says that the conditions don't matter for this.
- No fact comes of the answers. If more than half say "different", the
  conflict of exactly these two rules is marked (`different_things`, 5.2):
  "doubtful: the two requirements speak of two different things".
- At most 200 questions for a document. For a change, only pairs with one
  of its rules.
- What it finds and what it costs: experiments.md 4.12.

**Check 8 (`probe.ask_clash_in_words`): do two rules that clash say so in their own words?**

- Every other check sets formulas against formulas, and a formula can say
  more than the words of its rule:
  ```
  R2   "WHEN any call of `release_load` is made THEN it never succeeds for a load that is marked for rewash at the start of the run"
       release_load_called => (not release_load_succeeded)
  R6   "WHEN mira asks to release loads l3 and l7 while l7 is marked for rewash ... THEN l3 is released AND l7 is not released AND ..."
  ```
  The formula of R2 lost "for a load that is marked", so the two clash as
  formulas: l3 is released, and no release succeeds.
- We ask about every conflict of two rules that the checks find and don't
  doubt, in the formal model as it is at the end of step 6
  (`checks.analyze`). For a change, only those with one of its rules. We
  don't ask about a conflict of three rules.
- The model gets the words of the two rules and the situation of the
  conflict. It fills in what each rule says as written, then what has to
  happen for each to be obeyed in the situation, then the answer: clash,
  apart or unclear. A general rule clashes with a special case of it that
  demands the opposite. A situation that breaks one of the two by itself is
  no clash of the two.
- No fact comes of the answers. If more than half say "apart", the
  conflict of exactly these two rules is marked (`apart_in_words`, 5.2):
  "doubtful: as they are written, the two requirements do not clash".
- What it finds and what it costs: experiments.md 4.14.

**Check 9 (`probe.ask_part_of_count`): is one count a part of another?** (asked before
checks 4 to 8, whose findings its facts can change)

- Numbers can fail to fit where no rule says the opposite of another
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
  To Z3, the total, the calls and the hand-overs are three numbers with
  nothing between them.
- We ask about every two whole numbers that occur in a rule that is in the
  checks (a rejected rule takes no part). For a change, the pairs with a
  number of one of its rules come first. At most 200 questions for a
  document.
- The model gets the two names and descriptions, and no rule. It first
  writes what each one counts ("nothing" for a limit, a setting, a size
  that a request asks for, an age). Then it answers `a_in_b` (every single
  thing that A counts is also counted by B), `b_in_a`, `apart` (no single
  thing is counted by both) or `other`. The prompt says not to assume how
  the system works: that one thing is done for each of another is no
  reason (`PARTS_SYSTEM`).
- More than half of 8 answers decide. A total with parts gives an assumed
  fact with `about: parts` and `numbers`:
  ```
  tool_calls_and_handovers_count against handover_to_assayer_count    8 of 8 "b_in_a"
  tool_calls_and_handovers_count against strike_blank_call_count      8 of 8 "b_in_a"
  strike_blank_call_count against handover_to_assayer_count           5 of 8 "apart"
  fact   (and (>= tool_calls_and_handovers_count (+ handover_to_assayer_count strike_blank_call_count))
              (>= handover_to_assayer_count 0) (>= strike_blank_call_count 0))
  ```
  Two parts are added up only if most answers call them `apart`. A part
  that isn't apart from the others gives a fact of its own,
  `(>= total part)`.
- That fact, a voted fact (the calls of `strike_blank` are at least those
  that succeeded) and the search at the ends of a range (5.2) together give
  a conflict of R2, R3 and R6, "if the assumed facts hold", with 30 blanks.
- What it finds and what it costs: experiments.md 4.17.

### 5.7 Which findings depend on the reading of an ambiguous rule? (`checks.py`)

An ambiguous rule has two readings, and the checks use the first one. Which
one the author meant is exactly what we don't know, so a conflict or a gap
may exist only because of that choice. The report has to say so, the same
way it says "if the assumed facts hold".

After the checks, we try each ambiguous rule once more with its other
reading, one rule at a time, with all the other rules as they are. This is
Z3 only:

```
R3          "WHEN the number of failed attempts reaches 5 THEN lock the account"
reading 1   (= failed_attempts 5)    used by the checks
reading 2   (>= failed_attempts 5)

gap         "6 failed attempts, no password submitted": no rule applies
            with reading 2, R3 applies there
            → the gap is reported as "depends on the reading of R3"
```

- A conflict that isn't found with the other reading, and a gap in which a
  rule applies with the other reading, are marked with the rule's id.
- The ambiguity itself lists what its other reading changes: the conflicts
  that are gone, the conflicts that appear, and the number of gaps covered.
- Ambiguities whose answer changes another finding come first. The others
  say "changes no conflict and no gap", so the author can see that the
  question is less urgent.
- Nothing is removed and no finding is added, so the counts of the
  evaluation are the same with and without it.
- Not covered: a finding that needs the other reading of two rules at once.

What it marks: experiments.md 2.7.

### 5.8 Does a change fit the specs that exist? (`change.py`, `cli.py --change`)

In an OpenSpec project the specs say what the system does today, and new work
arrives as a *change*, a folder that holds only the difference. The question
is what the change breaks in the existing specs.

```
openspec/specs/auth/spec.md                        existing
    "WHEN the number of failed attempts on an account reaches 5 THEN the system locks the account"
openspec/changes/admin-never-locked/specs/auth/spec.md      the change
    ## ADDED Requirements
    "WHEN the account belongs to an administrator THEN the system does not lock the account"
```

Neither file has a conflict on its own. Together they do. On
`specs/auth_change`:

| Step | Who | What |
|---|---|---|
| 1 merge | our code (`change.merge`) | applies the change and writes all spec files into one document, `merged.md`, every scenario with a label |
| 2 formalize | the LLM and Z3 | `merged.md` goes through stage 1 like any spec, and the labels become the rule ids |
| 3 set apart | our code (`change.after_model`) | takes the removed rules out of the formal model, into `removed_rules` |
| 4 check | Z3 (`checks.py`) | as always, on the rules that are left, and one question for each removed rule |
| 5 select | our code (`change.about_change`) | keeps the findings about the change: here 1 of 4, the conflict of R3 with R5 |
| 6 word | the LLM | as always, and the report ends with a table of the rules |

- Step 1: the change is applied in the order RENAMED, REMOVED, MODIFIED,
  ADDED, matched by the requirement's name. A label goes into every
  scenario header (`#### Scenario R3: Lockout threshold`). What the change
  removes stays in the document, labelled X1, X2, ...
- Step 2: the prompts and `formalize.py` know nothing about changes.
- Step 3: the links of a removed rule, and the facts of checks 4 to 6 that
  name it, go with it.
- Step 4: the question is whether the situation that the removed rule was
  written for is still covered (below).
- Step 5: the three other findings (a conflict, an ambiguity, a gap) are
  among existing rules only. The report counts them, and they stay in
  `findings.json`.
- Step 6: the table has each rule's spec file, requirement and scenario, and
  whether the change added, modified or removed it.

**The state of a scenario.** In an OpenSpec file, a requirement is a block
that holds one or more scenarios, and each scenario is a rule. Requirements
are matched by name. Inside a MODIFIED requirement, so are its scenarios:

| State | When |
|---|---|
| existing | it was there, and its words are the same (also inside a requirement that the change rewrites) |
| modified | it was there, with other words |
| added | it is new |
| removed | its requirement is REMOVED, or the new text of its MODIFIED requirement has no scenario of that name |

**A finding is about the change when:**
- a conflict or a scenario to confirm has an added or modified rule;
- an ambiguity is about such a rule;
- a gap is for an event that such a rule reacts to (its trigger, or an event
  in its condition), or a removed rule covered its situation.

**The gap that a removal opens** (`checks.find_gaps`, `lost`). From
`experiments/examples/visitors_removed`:

```
stays     R1  "WHEN a visitor checks in at a ward AND the visitor is on the patient's visitor list THEN ..."
removed   X1  "WHEN a visitor checks in at a ward AND the visitor is not on the patient's visitor list THEN ..."
ask Z3    X1's own situation: visitor_checks_in and no other event, visitor_on_list FALSE.
          Does any remaining rule apply there?       no
gap       "Gap (opened by removing X1)", with the text of X1 under it
```

- The removed rules take no part in any other check. They can't cause or
  hide a finding.
- The situation is the removed rule's own, with all of its events. Say the
  model reads "the payment is refused" as an event. Then the removed rule
  needs "buys credit" and "payment refused" together, and a search that
  lets one event happen at a time never gets there (experiments.md 7.2).
- A removed rule whose events no remaining rule reacts to gives no gap.
  Nothing reacts to that event any more, and that's deliberate.
- A removed rule that was rejected (its translations scattered) can't be
  asked about.

**A project too large for one document** (`change.parts`,
`change.combine_parts`, `cli._formalize_part`,
`cli._analyze_parts`)

| Step | Who | What |
|---|---|---|
| 1 split | our code | one document for each spec file that the change does not touch: that file, and the files that the change touches |
| 2 formalize | the LLM and Z3 | each part goes through `formalize.py` by itself, the parts at the same time, each in a process of its own |
| 3 check | Z3 | each part by itself, `--jobs` of them at the same time (4 unless given) |
| 4 put together | our code | findings are matched by their rules, and each is shown once |
| 5 as before | our code, the LLM | the selection, and the wording, each finding with the rules of its own part |

- No option turns it on: it starts when the specs with the change have
  more than 100 scenarios (`PART_LIMIT`, the longest document that one read
  was tested on). `--against PATTERN` names the spec files to check against
  ("billing-*"). The files of the change are always in.
- Step 1: a scenario keeps the label it has in the document of the whole
  project, so a rule of the change is the same rule in every part.
- Step 2: a part that fails twice is left out, and the report names it.
  The rules of the change are formalized once for each part, each time with
  other symbols.
- Step 4: a finding whose rules are all rules of the change can be in every
  part. It's shown as it is in the part where it's least in doubt: not
  doubtful beats doubtful, then proven from the rules alone beats "if the
  assumed facts hold" (`checks.weakness`). It also carries the count of the
  parts that have it that way: "found in 7 of 32 parts". The count says how
  far the finding depends on the symbols.
- Step 4: a finding with a rule of another file is only in the part of
  that file. A gap about the change is kept only if every part has it:
  where a part has none, a rule of its other file covers the situation.
  What isn't doubtful comes first.
- Three things are lost: a conflict that needs rules of three spec files,
  the review, and the scenarios to confirm (5.5), which are consequences of
  one whole document.

**When a label or a change does not fit:**
- If a label doesn't come back as a rule id, the tool stops, because it
  couldn't tell the change's rules from the others
  (`change.changed_rules`). In a project that is checked in parts, that
  part is tried once more and then left out.
- The read step may take a requirement's SHALL sentence for a rule of its
  own, without a label. It counts as changed when it's the sentence of an
  added requirement or the new sentence of a modified one. It counts as
  removed when it's the sentence of a removed requirement.
- A change that names a requirement which isn't there, or adds one that
  is, is refused, just as `openspec archive` refuses it.

### 5.9 Does a change ask for what the code cannot do? (`catalog.py`, `code_check.py`, `--catalog`)

GUIDE.md 5.3 follows one rule through this check: how the code becomes a
catalog, and the four steps below. That rule comes from a change to the
real project's code, one that we wrote for a test set.

| Step | Who | What |
|---|---|---|
| 1 altered | the LLM, 8 answers (`altered`, `confirmed`) | the names of the catalog that the change says it alters |
| 2 names | the LLM, 8 answers (`_ask_names`) | the names of the catalog that a rule of the change is about |
| 3 code | our code (`catalog_excerpt`), then the LLM, 8 answers (`CODE_SYSTEM`) | what has to happen for the rule to be obeyed, and what the code says of each thing |
| 4 verdict | Z3 (`_verdict`) | whether the rule applies, and whether it can then be obeyed |

- Step 1: the model is shown the names of the catalog and what the change
  says of itself, in its proposal and in the purpose of its spec files. A
  name is listed when at least a quarter of the answers give it, with
  words that are in the change (`NAMES_SHARE = 0.25`). What a change
  alters isn't held against it.
- Step 2: a name is taken when at least a quarter of the answers give it.
- Step 3: our code puts every line of the catalog about those names into
  the question. For each thing, the model picks one of seven answers.
  Three make it impossible and come with a formula in the symbols of the
  rule (`IMPOSSIBLE`): whoever has to do it has no means for it, the code
  refuses it, or a limit is too low. Four don't: the code allows it,
  doesn't check it, the change brings it, or it isn't said.
- Step 4: a formula is kept if more than half of the 8 answers vote for
  it, as for an assumed fact (5.3). With the formulas, Z3 asks whether
  there's a situation in which the rule applies, and one in which it's
  obeyed. A rule that applies and can't be obeyed is a finding against the
  code.

Seven more rules apply in steps 1, 3 and 4.

**A name that the change only talks about** (`confirmed`; experiments.md
8.14, 8.17, 8.22). Each name that step 1 listed is asked about once more,
on its own. The model gets the name, the words that were taken for it, and
what the change says of itself. It answers that the change says *the code
of this name changes*, or says *what happens* once the change is made, or
says that the name *stays as it is*. The name stays listed if more than
half of the 8 answers say that its code changes, and at least half of
those say what the change does to it: a part of the code that it edits, a
thing that the name gets, or a new number. A part of the code is a file, a
word that the change writes as code, or a definition, a list of tools, a
table, a setting or a mark (`_names_a_part`). A sentence like "the
insights agent now audits the section of the page in the same turn" names
none.

A change to a herbarium, one of our test projects, says: "The care
assistant now looks the loan up itself and names it in the damage report."
And then: "Every assistant's list of tools is as it was, and no limit
changes." Its rule has the care assistant call `list_loans`, which the care
assistant doesn't have in the code. Step 1 lists the care assistant because
of the first sentence. Asked again, 0 to 3 of the 8 answers say that its
code changes. So it comes off the list, and the rule is reported as against
the code. A change to a lock, another test project, says only "When the
ledger has charged the last boat of a locking, it passes the work to the
gates itself". Its answers say that the ledger's code changes, but they
name no part of it, so the ledger comes off too.

A name that stays gets what at least half of those answers say it gets.
Only those things aren't held against the change. Anything else that it
has no means for still is (`_covered`). Take a change that says
"`agents/seo.yaml` lists `list_versions` from now on". The seo agent gets
`list_versions`. A rule of that change in which the seo agent calls
`rollback_page`, which the code has and the seo agent doesn't, is a
finding.

**A limit that the change raises** (`confirmed`, `catalog_excerpt`;
experiments.md 8.18). It's counted with the whole number that at least half
of those answers give as its new value. The questions of step 3 show it
like this: "value 14 with the change (12 before it)". Take
"`runtime.max_tool_calls` is raised from 12 to 14", and a rule that takes
17 calls. The finding says "runtime.max_tool_calls is 14 with the change,
and the requirement takes [...] of it". A limit that the change alters,
with no number that the answers agree on, isn't counted at all.

**A right that a change gives without the name of the tool** (`gives`;
experiments.md 8.19). Sometimes a name's code changes and the answers name
nothing that it gets. Then the model is asked about each tool that the
answers of step 3 say the name has no means for: does the change name this
tool and say that the name gets it? A yes counts only with words of the
change that name the tool. The tool is given if more than half of the 8
answers say yes. The real project's change that can't be built lists,
among the files it edits, "`agents/translation.yaml`,
`agents/publishing.yaml` (the hand-over)". Its rule has publishing hand
work to translation, and in the code only the orchestrator has the tool
that delegates, `route_to_agent`. Asked about that tool, all 8 answers say
no. So the rule is reported, resting on "has tool route_to_agent: only
orchestrator". For a change that says "`route_to_agent` goes into its
definition", 7 answers of 8 say yes.

**A rule that does not say who does a thing** (`_names_nobody`;
experiments.md 8.20, 8.24). Somebody who has no means for a thing isn't
held against a rule that doesn't name them, as long as another one in the
catalog's connections has the means. What a rule demands is its text after
THEN. A name in its condition says who is asked, or what came before. Take
"THEN the links are rewritten, nothing is republished, and p7 stays
published", in a workflow of three agents. An answer of step 3 says
"publishing cannot rewrite the links", and in the code the authoring agent
can. Or take "WHEN the keeper is asked to close the lock for the night
[...] THEN the chamber is drained". The keeper has no means to drain the
chamber but the pumps have, so the keeper isn't held against the rule.

**One who passes no work on** (`catalog_excerpt`; experiments.md 8.25). Where
work passes between names of one kind, as from one assistant to another,
the question of step 3 also shows the names of that kind that pass none
on. A change to the herbarium has the care assistant give a sheet whose
label can't be read to the catalogue assistant. In the code, only the
front assistant hands work over. So the question shows "care hands work
over to: none" next to "hands work over to catalogue: only front".

**A name that is new with the change** (`new_names`; experiments.md 8.9).
Our code lists every word that the change's text writes as code (between
backticks, or with an underscore) and that the catalog has no name for. A
thing that somebody "has no means for" is left out if the means, or that
somebody, is such a new name. Another change says, in passing: "The tool
`archive_page`, a write tool of the publishing agent, and the function
behind it do not exist yet." Its rule has the publishing agent archive a
draft, and step 3 rightly says that the publishing agent has no means for
it. There's no finding, because the change brings the tool. "The seo agent
publishes the page" stays a finding, even in a change that brings a new
tool: `publish_page` is a name of the catalog, and the seo agent doesn't
have it.

**A count against a limit** (`_counts_of`, `_limits_to_ask_again`; experiments.md 8.10,
8.26, 8.28). The model doesn't compare numbers well, so we don't ask it to.
A third change says: "WHEN the audit of a section lists n images without
alt text, for any n from 1 to 20 THEN the optimizer calls `fix_alt_text`
once for each of them AND ends with an answer". In the code, an agent makes
at most 12 tool calls and hand-overs (`runtime.max_tool_calls`).

1. For every rule, the model gets a second question (`LIMITS_SYSTEM`): in a
   run in which the rule is obeyed, what does each limit of the catalog
   count? It sees every limit with its number, not only those among the
   rule's names. A rule names what it's about, and the 12 calls of the one
   who makes them aren't in its words. For each limit that the rule uses
   up, it answers with an expression. For the 12, that's "1 call of
   `audit_site`, then n calls of `fix_alt_text`",
   `(+ 1 n_images_without_alt)`.
2. Our code makes the fact from it: where the rule applies and is obeyed,
   that number is at most 12.
3. Z3 asks, as before, whether the rule can be obeyed. With 5 images it
   can. So Z3 also tries each number that the rule's condition leaves open
   at its largest and its smallest value (`_end_against`). With 20 images
   the rule can't be obeyed, and the finding says: "This is with the
   largest value that its condition allows, 20; with other values it may
   be obeyed."
4. For each limit, the model also picks one of two words: in that run, is
   work passed "once" or "several times" to the one whose count the limit
   is? An agent that is given a page nine times and makes three calls each
   time makes 27 calls. Those count against its 12 only if the code says
   that the 12 are for all the times together. Otherwise the count is left
   out.
5. A count is kept when more than half of the 8 answers make it. Take a
   change to the lock that raises the caps of filling and draining to 3:
   "WHEN 3 boats go up one after another in one passage, each in a locking
   of its own THEN the pumps make 3 successful calls of `fill_chamber` and
   3 of `drain_chamber`". Every answer counts the calls against the two
   caps, which they fit. Only 3 to 6 of 8 count the 6 calls against the
   pumps' 3 moves. So when some answers make a count that isn't kept, and
   with that count the rule couldn't be obeyed, our code asks the question
   once more (`_limits_to_ask_again`). It shows every limit as before, plus one
   sentence: "Above all: does the requirement make anything happen that
   `moves.pumps` counts?" From the new answers it takes only what they say
   about that limit, and keeps the count if more than half make it.

---

## 6. The data between the pieces

There are three files, each made from the one before. The ids tie them
together: a rule is R1, R2, an assumed fact is F1, F2, and both are
formulas over the symbols. A finding names the rules and the facts that it
needs, and gives its situation as a value for each symbol.

```mermaid
flowchart TD
    SP["the spec, in words"] -- "the model translates, Z3 compares<br/>the translations (formalize.py, probe.py)" --> F
    subgraph F["formal.json"]
        SY["symbols<br/>inventory_available: Bool"]
        QA["the answers to the questions about two rules:<br/>outcome_pairs, condition_pairs ..."]
        RU["rules: R1, R2 ...<br/>the words, and a condition and a demand<br/>written with the symbols"]
        BG["background, the assumed facts: F1, F2 ...<br/>formulas written with the symbols"]
        SY --> RU
        SY --> BG
        QA -- "a fact that came of an answer<br/>names its two rules" --> BG
    end
    F -- "Z3 searches (checks.py)" --> FI["findings.json<br/>a conflict: its rules (R1, R4), the facts it needs (F2),<br/>and the situation, a value for each symbol"]
    FI -- "the model words each finding (explain.py)" --> RE["report.md<br/>a title, an explanation, two options,<br/>and what was proven"]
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

| Field | What it holds |
|---|---|
| `symbols[].sort` | `Bool`, `Int`, `Real` or `Enum`; `values` lists the members of an Enum |
| `symbols[].spellings` | for an Enum in which two spellings came out as one word: how each value is written, e.g. `{"add_hyphen_auth": "add-auth", "add_space_auth": "add auth"}`. The model is shown them next to the values |
| `symbols[].event` | true for something that happens at one moment (5.2) |
| `rules[].status` | `accepted`, `ambiguous` (with `alternative` and `differs_when`) or `rejected` (5.1) |
| `rules[].clusters`, `entropy` | how the translations split by meaning, e.g. `[5, 3]`, and the entropy of the split (5.1) |
| `rules[].voted` | for a rule accepted by the vote: e.g. `"7/8"` (5.1) |
| `rules[].demand_nothing`, `never_obeyed`, `empty` | why the rule was read again, or rejected (5.1) |
| `reread`, `rules[].reread` | the rules read again, those of them that could never be obeyed, the symbols that stayed; on a rule, `true` when it took its new translation (5.1) |
| `rules[].trigger` | the event that the rule reacts to, or empty (5.2) |
| `rules[].example` | true for a scenario that describes one case (5.2) |
| `rules[].probes` | check 1: each other reading, the situations asked about, the answers |
| `background` | the assumed facts, with `support`: how many of the answers back each one (5.3, 5.6). You can edit it by hand |
| `background[].restates` | a link: the rule whose demand it says in other terms (5.3) |
| `background[].check` | the answers of check 2 (a link) or of check 3 (a voted fact), and the `verdict` |
| `background[].between`, `about`, `numbers` | for a fact of checks 4 to 6, its two rules. For a fact of check 9, its numbers, the total first. `about`: `conditions`, `applies` or `parts` (checks 5, 6, 9) |
| `outcome_pairs`, `condition_pairs` | checks 4 and 5: each pair of rules asked about, the count of answers |
| `apply_pairs` | check 6: each question: its two rules, the part asked about, the count of answers, and `by` |
| `thing_pairs` | check 7: each pair, the count of answers, and what each demand is about (`about`) |
| `word_pairs` | check 8: each conflict, the count of answers, and what the larger side says (`said`) |
| `part_pairs` | check 9: each two numbers (`numbers`), the count of answers, and what each counts (`counts`) |
| `*_pairs_skipped` | how many questions of checks 4 to 9 the limit for a document left out. The report says so |
| `situation` | `run` with `--whole-run` (5.2), absent otherwise |
| `removed_rules` | with `--change`: the rules that the change removes (5.8) |

`formal.json` is the only input of `checks.py`, so you can repeat the solver stage without a GPU.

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

- A conflict with a `facts` list holds only if those assumed facts are
  true. A conflict without one is proven from the rules alone. It's
  doubtful when it has one of the five fields of the table in 5.2. A
  conflict between a rule and a special case of it has `special_case`, with
  the ids of the `general` and the `special` rule. That's a remark, not a
  doubt. A conflict found with a number that the conditions leave open, held
  at an end of its range, has `at_end`: the `symbol`, its `value` and the
  `end` (largest or smallest, 5.2).
- An ambiguity has `found_by`: `samples` (5.1), `questions` (5.6) or
  `empty` (5.1, reported as "Not checked").
- A scenario to confirm looks like `{"type": "scenario", "verdict": "accepted", "rules": ["R1"], "when": {...}}`.
  For a situation the rules rule out, the verdict is `"rejected"` (5.5).
- In a project that is checked in parts (5.8), `model` is the part. A
  finding whose rules are in several parts has `parts`: "7/32" means found,
  as it is shown, in 7 of the 32 parts that hold all its rules.
- A conflict or gap with `depends_on_reading` is gone with the other
  reading of those ambiguous rules. The field maps each rule id to that
  rule's other reading, in words. An ambiguity with two readings has
  `other_reading`, what its other reading changes (5.7):
  `{"removes": [[rule ids]], "adds": [[rule ids]], "covers_gaps": 1}`.
- A gap has `event` (the event that happens in it) or `quiet: true` (no
  event happens). A gap found by the search over all situations has
  neither (5.4). It's doubtful when it has `doubted_by`, like a conflict.
- After stage 3, every finding also has `title`, `explanation`, `option_a`
  and `option_b`.
- With `--change`, every finding has `about_change` (5.8). Those with
  `false` come last and aren't worded.

### `report.md`

```
# Requirements analysis: <name>
5 requirements analysed: 2 conflict(s) (1 doubtful), 1 gap(s), 0 ambiguity(ies), 1 scenario(s) to confirm.

 ## 1. Conflict (if the assumed facts hold): <title>
    explanation
    A) Keep as-is: ...     B) Change: ...
    *Proven:* the exact fact: rule ids, the witness situation, the assumed facts it needs
```

The remarks in brackets appear only when they apply. A doubtful finding
says "doubtful:" and the words of its mark in the table of 5.2. A gap can
only have `doubted_by`. A conflict or gap that is gone with the other
reading of an ambiguous rule says "depends on the reading of R3".

With `--change`, the output goes into the change's folder, together with
`merged.md` (the specs with the change applied, every scenario labelled).
The report shows only the findings about the change. Under its first line,
it says what the change adds, modifies and removes, and how many other
findings were left out. It ends with a table of the rules: label, spec
file, requirement, scenario, and "added", "modified" or "removed". For a
project that is checked in parts, it also says in how many parts, and which
parts couldn't be formalized. The documents and formal models of the parts
are in `parts/`.

---

## 7. How far to trust a finding

The title of a finding says it. README.md has the table of every title
("How sure is a finding"). The rule behind each title is in the subsection
of 5 that sets it. The doubtful marks are in 5.2, 5.4 and 5.6.

---

## 8. Where the model runs

How to start the server, the tunnel and the key: commands.md, section 3.
The model is Qwen3.8-27B-FP8 on vLLM. Its server settings are in
QUICKSTART.md, step 3, and in the comments of
`experiments/slurm/serve.sbatch`. Thinking is switched off at the server
(`enable_thinking: false`). The queue gives the account 2 GPUs for all its
jobs together, so we start the server with a short limit and stop it when
the work is done (commands.md, section 11).

**How the model is asked** (`llm.py`)

- **A hosted model of OpenAI** (`--base-url https://api.openai.com/v1
  --model NAME`) gets the same request. It refuses some parts of it, and
  which parts depends on the model (`REFUSABLE`: `max_tokens`, a
  temperature of our choice, `n`, the request not to think). The refusal
  names the part, and `LLM._send` leaves it out from then on. Without
  `--reasoning` the model is asked not to think, as our server is set. When
  the tool may use one: rule 1 of docs/handover/handoff_prompt.md.
- **Threads:** only the requests to the model run in threads
  (`in_threads`). Z3 shouldn't be used from several threads, so all solver
  work happens in one.
- **Not repeatable at temperature 0:** the batched server gives slightly
  different answers to the same prompt (research_log.md, L10).

---

## 9. Compared with Kiro

| Kiro | Here |
|---|---|
| Formal model: schema, implications, background assertions | the same three parts: symbols, rules, assumed facts |
| Ambiguity from the entropy of sampled formalizations | the same |
| Conflicts as minimal rule sets | the same, for conflicts triggered by up to three rules |
| Background assertions kept by a frequency threshold | kept by majority vote, and they may only add findings or make one doubtful. Also links, and facts from questions about two rules (checks 4 to 6) |
| Completeness gaps | the same idea, asked once for each event, plus one gap with no event |
| Surprising accepted / rejected scenarios, picked by an LLM judge | the same, and at most 3 are shown |
| (not stated) | numbers that don't fit: a number that a condition leaves open is tried at the two ends of its range, and a question ties a total to its parts |
| Refinement: an LLM rewrites the criteria before formalization | not part of the pipeline. An optional review exists, off by default (below) |
| Reads one `requirements.md` | reads one document, or an OpenSpec change together with the existing specs, and reports only the findings that involve the change (5.8) |
| (not stated) | one snapshot, or one run with `--whole-run`, in which the order of two things is a fact of its own; "until" and "within" aren't modelled |

**The optional review**
- Kiro finds one of its two blog examples (the `delete_property`
  contradiction) with its LLM refinement stage, not with the solver.
- Our version of that stage is `speccheck/refine.py`. It runs only with
  `--review`, and nothing else needs it.
- What we measured with it: experiments.md 8.3.
