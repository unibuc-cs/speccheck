# Research issues, with examples

This is the list of problems we ran into while building speccheck, written
for a paper or a talk. Each entry has the same five parts:

- **The problem**, in one or two sentences.
- **An example**, taken from a real run.
- **What we did.**
- **The result**, with numbers.
- **Still open**, if something is. If a later entry fixed it, the line
  says **Closed later** and names that entry.

Some entries add **why**, **how large it is**, **what it cost** or **the
lesson**. An entry with several faults has a numbered item for each.
Missing numbers are entries we took out.

Three words come up everywhere:

- A **rule** is one requirement of a spec: "WHEN this happens THEN the
  system does that".
- The **model** is the language model. It first lists names for the things
  a spec talks about, then writes each rule as a formula over those names.
- The **solver** is Z3. It takes the formulas and proves that two rules
  contradict each other, or that no rule covers a case. It never guesses.
  It shows a contradiction as a *situation*: a case where both rules apply
  and can't both be obeyed.

The solver is always right about the formulas. But the formulas come from
the model, and the model makes mistakes. Nearly every issue below is one
kind of model mistake.

How we count results:

- In most of our test specs we *planted* a contradiction or a gap, so we
  know the right answer. A *clean* spec has nothing planted, so anything
  the tool reports there is false.
- "Found in 12 of 12 runs" means we checked the same spec 12 times and the
  tool found the planted contradiction every time. "34 of 36, up from 27"
  means 34 with the repair and 27 without it, on the same specs. Where the
  direction isn't obvious we write "(before: 27)".
- We use three real projects. "The real changes" are changes to the specs of
  the OpenSpec tool itself. A *change* is a proposal that adds, alters or
  removes rules in specs that already exist. Nobody knows the right answer
  there, so we count the contradictions "that nobody planted". Entry 22
  shows why fewer is better. "The real project" is an agent system (section
  F). mas-pipeline is a second agent system, and the one project that the
  tool met for the first time (entry 69).
- Before we try a repair on a new test set, we write down what it has to
  reach there: *the condition set before the test*. An entry says so when
  a repair missed it.

The code in parentheses at the end of an entry (E18, T39, ...) names the
experiment in [research_log.md](research_log.md) that has the details. The
specs we wrote ourselves are in `experiments/sets/`.

---

## A. A rule is read wrongly

### 1. A sentence has two meanings

- **The problem.** The model picks one meaning and says nothing about the
  other.
- **Example.** "WHEN failed attempts reach 5, lock the account." Exactly 5,
  or 5 or more? At 6 attempts the two meanings differ.
- **What we did.** The model translates each rule 8 times. If the
  translations disagree, there are two meanings. If they agree, we ask the
  model what else the words could mean. The solver finds the case where the
  two meanings differ (6 attempts), and we ask the model 8 times which
  meaning the words support there. If neither wins, the tool asks the
  author: "exactly 5, or 5 or more?"
- **The result.** The tool finds about half of the ambiguities we planted:
  14 to 20 of 36 on most test sets.
- **Still open.** The other half are missed. The model is sure of readings
  that a person would ask about.

### 3. The translations differ only in the names they use

- **The problem.** On real specs the 8 translations of a rule often mean the
  same thing but use different names, so they look like a disagreement.
- **Example.** "Display success message with archived name and list of
  updated specs": three translations say `success_message_displayed`, two
  say that and `spec_summary_displayed`.
- **What we did.** We let such translations vote, and keep the rule with
  whatever more than half of them say.
- **The result.** On the real changes, the share of rules that are no use
  to the checks (entry 19) fell from 54% and 62% to 28% and 36% in two runs
  (E26).
- **Still open.** A voted rule can say less than its words. Here the list
  of specs isn't in the formula.

### 4. There is no name for what a rule demands

- **The problem.** The model first lists the names (symbols) for a whole
  document. In a long document it leaves some out, and then a rule demands
  nothing.
- **Example.** "WHEN file write fails THEN let the error bubble up naturally
  with file path" became `file_write_failed => true`.
- **What we did.** The model reads such a rule a second time, alone, and we
  tell it that a name is missing. Here it added
  `error_bubbles_up_with_path`.
- **The result.** On long documents, 5 to 17 rules in a hundred become
  useful again. On the test set we picked for it, it did little: in two
  runs 16% and 14% of the rules are no use, down from 17% and 16%. That
  missed the condition set before the test. We kept the second read anyway,
  because it never makes a run worse (E27). On the real project one rule in
  ten demands nothing after the first read (236 of 2,384), and the second
  read repairs 202 of them. No real finding has come from those rules so
  far (T68).

### 5. A finding exists only because of the meaning that was picked

- **The problem.** Until the author answers, the tool works with one meaning
  of an ambiguous rule. Some findings exist only with that meaning.
- **Example.** "WHEN a customer enters a wrong PIN for the third time THEN
  lock the account." Read as "exactly the third time", nothing covers the
  fourth wrong PIN, so there's a gap. Read as "three or more", there's none.
- **What we did.** The solver tries each ambiguous rule once more with its
  other meaning, without the model. A finding that goes away then says so
  in its title: "Gap (depends on the reading of R4)" (T15).

---

## B. Two rules say opposite things in different words

### 6. "Grant access" and "deny access" are two unrelated names

- **The problem.** The solver sees names, not words, so two names for
  opposite things can both be true.
- **Example.** "A correct password: grant access" and "a locked account:
  deny access". A correct password for a locked account? The solver sees no
  problem: `access_granted` and `access_denied` are both true.
- **What we did.** We ask the model 8 times which facts hold "purely
  because of what the names mean". A fact that more than half of the
  answers support is kept as an *assumed fact*: "access cannot be both
  granted and denied".
- **The result.** With that fact the solver proves the contradiction. These
  facts carry a large share of all results. On one test set the tool finds
  15 of 21 with them, and 10 without (E8).

### 7. A wrong fact hid a real contradiction

- **The problem.** The assumed facts of entry 6 are guesses. Back when the
  tool took them as true, a wrong fact with 7 of 8 votes made the situation
  of a real contradiction "impossible", and the contradiction wasn't
  reported.
- **Example.** "An order cannot be both fulfilled and canceled" is a
  business rule, not the meaning of two names. On an order spec it won the
  vote in 17 of 30 runs.
- **What we did.** Now a fact can only add findings. The solver searches
  twice: with the rules alone, and with the facts added. Nothing the first
  search finds is ever taken away. A finding that needs a fact says "if the
  assumed facts hold" and quotes the fact, so the reader can judge it.
- **The result.** In 240 runs no fact took a finding away, though many of
  those runs kept wrong facts (E2).

### 8. A rule uses a name that no other rule uses

- **The problem.** Then nothing can contradict it.
- **Example.** From the Kiro blog, in a post about checking requirements:
  "remove the Property record from the Platform" and "retain Property
  records in the database for audit". The model wrote
  `property_record_removed` and `property_record_retained_in_db`, and to
  the solver a record can be removed and retained at once.
- **What we did.** The model translates the rule again, this time using
  only the names of the other rules. 8 of 8 answers said "not retained in
  the database". That sentence is a *link*, and the tool tests it once more
  before using it.
- **The result.** The tool finds the blog's contradiction: in 8 of 8 runs
  when we built this (E5), and in 3 of 3 in a later check (T11). Today's
  tool finds it in 5 runs of 5, but through the question of entry 9 or an
  assumed fact, without needing the link (T88).

### 9. Opposite outcomes that no fact connected

- **The problem.** The open question of entry 6 often misses the pair that
  matters.
- **Example.** "Take the price from the balance" became `payment_taken`,
  and "refuse all payments" became `payment_refused`. No fact connected
  them, and the tool missed the contradiction in 3 of 3 runs.
- **What we did.** For every two rules that can apply together, we ask the
  model directly, 8 times: "can these two outcomes both be true?"
- **The result.** On a test set where every contradiction is put in other
  words, the tool finds 34 of 36, up from 27 without the question (E18).
- **Closed later, in part.** The question also adds contradictions that
  nobody planted: 3 of 18 clean specs got one, and none did without it.
  Entry 30 makes the question stricter, and entries 39 and 41 mark such
  findings as doubtful.

### 10. "Delete it" against "keep it for seven years"

- **The problem.** One rule is about a thing, and the other became a
  number.
- **Example.** "Delete the listing" became `listing_deleted`. "Keep every
  listing for seven years" became `listing_retention_years = 7`. Nothing
  connects a yes/no fact about a listing with a number of years.
- **The result.** The question of entry 9 finds such a pair in 2 of the 5
  runs that had missed one, and in none of the 3 runs about this listing
  (T22).
- **Still open.** The stricter question of entry 30 loses one more: the
  model now says that a number of years and a deletion are two different
  things.

---

## C. A finding is proven, but it is not real

### 11. Two things happen at the same moment

- **The problem.** To the solver a situation is one snapshot, and it can
  hold two events. But rules are written for one event at a time.
- **Example.** "A visitor signs up: send no email" and "a subscriber changes
  the address: send a confirmation". Both at the same instant: an email
  and no email.
- **What we did.** The model names the event each rule reacts to. When two
  rules that react to different events contradict each other, the tool
  marks the contradiction *doubtful*. It stays in the report.
- **The result.** On two test sets every doubtful contradiction was false
  (E8, E9).
- **Still open.** When the model takes a state for an event ("WHEN a member
  is suspended"), a real contradiction gets marked too (E10).

### 12. A situation that cannot happen

- **The problem.** The solver lets two conditions be true together even
  when their meanings rule that out.
- **Example.** In a real spec: "WHEN agent reads tasks.md AND incomplete
  tasks are found THEN display warning" and "WHEN tasks.md does not exist
  THEN proceed without warning". The solver's situation: the file is read,
  and it doesn't exist.
- **What we did.** When two rules contradict each other, we ask the model 8
  times whether their two conditions can be true together. Here 6 of 8
  answers said no: "a file cannot be read if it does not exist". The tool
  marks the finding doubtful and quotes that sentence.
- **The result.** On specs we built for this, 0 of 18 clean specs get a
  contradiction, down from 11 without the question. On the real changes
  there are 56 contradictions that nobody planted, down from 63 (E28).
- **Still open.** It also doubts a real one. In the order spec of the Kiro
  blog, "an order is submitted and inventory is available: fulfill it"
  contradicts "an order is canceled and refunded: do not fulfill it". The
  model holds that a canceled order can't be a submitted order.

### 13. A general rule against its own exception

- **The problem.** Real specs are written as "the general case" plus "the
  special case". The solver reports the pair as a contradiction.
- **Example.** "`createChange(...)` is called: create the directory" and
  "... and the directory already exists: throw an error".
- **What we did.** The solver proves that one rule applies only where the
  other does, and the title says so: "R2 is a special case of R1". It's a
  remark, not a doubt.
- **The result.** On the real changes, 22 of the 56 contradictions that
  nobody planted carry the remark (T35).

### 14. A case that no rule covers, which is not a real gap

- **The problem.** Almost every spec has the gap "nothing happens at all".
  And two names for "free" and "taken" let a slot be neither.
- **Example.** A laundry spec has a rule for "the slot is free" and one for
  "the slot is taken". The model made two names, so to the solver a slot
  can be neither, and booking such a slot is a gap.
- **What we did.** The tool labels the gap in which no event happens as
  such, and marks a gap that the assumed facts rule out as doubtful.
- **The result.** The tool finds 71 of 72 planted gaps.
- **Still open.** A clean spec still gets a false gap: 13 of 54 clean runs
  had one, and the mark caught 2 of them (T20, E16).

---

## D. Checking a change against specs that exist

### 16. A change that contradicts an existing rule

- **The problem.** Neither the specs nor the change has a contradiction on
  its own.
- **Example.** The specs: "at 5 failed attempts the account is locked". The
  change adds: "an administrator's account is not locked".
- **What we did.** The tool applies the change to the specs, checks the
  whole, and shows only the findings that involve a rule of the change.
- **The result.** It finds all 36 planted contradictions and all 36 planted
  gaps (E17).

### 17. A change removes a rule, and a case is left open

- **Example.** A change drops the rule for "a visitor who is not on the
  patient's list".
- **What we did.** We keep the removed rule in the document under a label
  of its own, so it gets the same names. For each removed rule, the solver
  checks whether its case is still covered.
- **The result.** The tool reports the gap as "opened by removing X1" in 18
  of 18 runs (E19).

---

## E. Real specs are harder than the ones we wrote

### 19. Half of the real rules were of no use to the checks

- **The problem.** A real rule demands two or three things, and the list of
  names doesn't fit it.
- **Example.** On 16 of the real changes, 147 of 366 rules got no agreed
  translation, and 45 more were accepted with a translation that demands
  nothing. Neither kind is any use to the checks. On our own specs that's
  about 3%.
- **What we did.** Entries 3 and 4. And the tool now reports a rule that
  demands nothing as "Not checked".
- **The result.** Now one real rule in six to one in four is no use, and
  the longer the document, the more (E23 to E27).

### 20. A value that is not a word stopped the run

- **Example.** The status `timed out`, the status 201, the folder `.claude`.
- **What we did.** Our code repairs such names (`timed_out`,
  `answer_status_201`). No prompt changed.
- **The result.** 48 of 48 runs finish, up from only 7 (E25).

### 68. Two spellings of a name became one

- **The problem.** Our code turns every character of a value that isn't a
  letter, a digit or `_` into `_` (entry 20). Two spellings that differ
  only in such characters became one value.
- **An example.** A colleague of the project lead checked the OpenSpec
  spec of change names. Its rules say that "add-auth" is a valid name, and
  that "add auth", "add_auth", "add-auth!", "-add-auth" and "add-auth-"
  aren't. The model listed six values, and our code made all six
  `add_auth`. A rule that accepts `add_auth` and one that rejects it then
  clash, so the report had doubtful conflicts, and many of these rules got
  no agreed translation.
- **What we did.** Where two spellings in one list come out as one word,
  each keeps a value of its own, named with its marks spelled out:
  `add_hyphen_auth`, `add_space_auth`, `add_underscore_auth`. Every value
  of such a list shows how it's written: `add_hyphen_auth (written
  "add-auth")`. A list where nothing merges stays as it is.
- **The result.** On the spec's three copies, 5 runs each: a conflict
  between two of its rules about a change name in 0 runs of 15, down from
  9. Rules left out because their translations split: 9 of 210, down from
  42. The planted conflict is still found in 5 runs of 5. In 1,139 reads
  of every saved spec, this was the only one where two spellings merged
  (E60).
- **The lesson.** A first form numbered the values (`add_auth`,
  `add_auth_2`). The model read the number as part of the spelling: it
  took `add_auth_2` for "add-auth-2", and the plain `add_auth` for
  "add-auth". A name that the model reads has to say what it stands for.
- **Still open.** 43 of the 210 rules are still left out or put to the
  author; the rule set before the build asked for at most one in every
  run, and 6 runs of 15 have that. Most of the rest isn't about spellings.
  "A change name like `add-user-auth`" can also mean any name of that
  form, and the tool can only list names (experiments.md 9.42). And in two
  runs the first step listed no name for "a name is validated".

### 22. On real specs, most contradictions that nobody planted are not real

- **The problem.** A real spec gets contradictions that nobody planted, and
  nobody knows the right answer.
- **What we did.** We read 20 of the 40 that 13 real specs got in one run.
- **The result.** None of the 20 is a real contradiction. 12 come from the
  tool's own mistakes, 8 of them in a situation that can't happen (the
  example of entry 12 is one). 7 set a general rule against its exception,
  like the example of entry 13. 1 is a fair question to the author. An AI
  assistant read the 20, not a person (T32).

### 69. A project that the tool met for the first time

- **The problem.** Every real change we had, we'd read while we built the
  tool. So no number of ours said what the tool does on a project it has
  never seen.
- **An example.** mas-pipeline is an agent system with 72 spec files and 50
  changes, written close to its code. One change adds "WHEN a client
  connects without `X-API-Key` THEN the endpoint SHALL return HTTP 401". An
  older spec says "WHEN `settings.api_keys` is an empty list THEN all
  requests SHALL pass authentication regardless of header". With an empty
  list and no header, one asks for 401 and the other lets the request pass.
- **What we did.** We froze the tool, and wrote down how we'd count before
  it ran. We listed the real contradictions by reading: 25 pairs of
  scenarios, in 13 changes. We planted one of ours in each of 41 changes and
  checked each twice. We ran the plain command on 24 chosen changes, of
  which 23 gave a report in the end (entry 70), and held 11 changes against
  the code of their time.
- **The result.** The planted contradiction is reported in 51 of 82 runs,
  and each one that isn't falls under a limit we knew. The full checks with
  a report hold 23 of the 25 real ones: 4 are reported as a plain conflict,
  1 is inside a larger conflict, 3 are reported but marked doubtful, 12 are
  put to the author as an unclear rule, and 3 are missed. The example above
  is one of those reported, with its situation: "the `settings.api_keys`
  list is empty, and no `X-API-Key` header is present". We read the other
  287 contradictions that weren't marked doubtful, and none is real. Against
  the code: 2 findings in 11 changes, both wrong.
- **The lesson.** What stopped us wasn't a kind of rule. It was length. A
  server started as we document it refuses a document of more than about
  7,500 tokens, some 95 scenarios, and that's every part of a full check for
  7 of the 13 changes with a listed contradiction. With a wider window the
  long ones are read, but from about 160 rules on a check often ends without
  a report. And the solver took the parts of a full check one after the
  other: for 58 parts of about 104 scenarios each, that was 17 hours
  (experiments.md 9.43; entry 70 has what we did about it).
- **Still open.** 1 of the 24 full checks, with 2 of the 25 listed
  contradictions, has no report (entry 70). A full check of a late change is
  long to read: one has 12 conflicts, and 236 more marked doubtful. And an
  AI assistant made the list and read the reports, not the project's authors
  (E62, E63).

---

## F. Specs about an agent that calls tools

The real project is an agent system,
[TestingTheAgents](https://github.com/unibuc-cs/TestingTheAgents), with 33
spec files, 472 scenarios (one scenario is one rule) and four open changes.
Its authors say that three of the changes can be built and one can't, for
four reasons:

1. two contracts on one function that exclude each other
2. a page taken down without an approval
3. a batch of 60 pages against the 40 steps that a run may take
4. a hand-over of work (a delegation) from one specialist agent to another,
   where only the orchestrator may delegate

A right report shows these four on that change and nothing on the other
three. Don't compare the counts of two entries on this project: each comes
from a different run, and two runs differ (entry 34). The entries follow
the order in which the project showed us the problems. Entries 31, 34, 38
and 40 hold for any large spec.

### 23. The rules are about a whole run, not about one moment

- **Example.** "WHEN a call of `ship_parcel` succeeds in a run with a plan
  THEN an earlier call of `request_signoff` in the run was approved" and
  "WHEN an express request is handled in a run THEN `request_signoff` is
  not called in the run". Two different events, both in one run.
- **The problem.** Because of entry 11, this real contradiction was marked
  doubtful, as two events at one moment. It was found in 12 of 12 runs and
  marked in all 12.
- **What we did.** A new option, `--whole-run`, tells the tool that a
  situation is a whole run.
- **The result.** Found in 12 of 12 runs, and not doubtful (E29).

### 24. Examples were read as rules

- **Example.** Three examples of one request: "the parcel was delivered",
  "the parcel is still in the warehouse", "the customer cancels". Read as
  rules for all cases, the second and third contradict each other for a
  parcel in the warehouse whose customer cancels. Neither example says
  that.
- **What we did.** A new option, `--examples`, says which scenarios are
  examples. The tool marks a contradiction with an example as doubtful,
  unless the example's own case is the whole situation.
- **The result.** Changes that only add examples got a contradiction in 6
  of 12 runs before, and 0 after. Then the real project showed a case we
  hadn't thought of: an example and a variant of it, reported in 21 of 32
  parts (entry 26). After a second repair, 3 of 12 before and 0 of 12 after
  (E29, E30).

### 25. A setting named like another setting

- **Example.** `shipping.max_parcels` is 20. A change adds
  `shipping.max_batch_parcels`, which is 50. The model's link (entry 8)
  said the first setting must be 50.
- **What we did.** When a link only moves a demand to another name, we ask
  about it once more, with both names in view.
- **The result.** A false contradiction in 11 of 12 runs before, 0 after
  (E29).

### 26. The project is too large to read at once

- **The problem.** We had tried the tool on documents of up to 100
  scenarios, and one answer of the model has room for about 140. The
  project has 472.
- **What we did.** The tool checks a change in parts. A part is one
  document: one spec file that the change doesn't touch, plus the files it
  does touch. The change that can't be built has 24 parts, one for each
  spec file of the application. The rules of a change are in every part.
  So a finding among them says in how many parts it was found, and a count
  of rules over all parts (entries 4 and 36) comes out larger than the
  project.
- **The result.** The two contracts on one function are "found in 16 of 24
  parts". Nothing else is found in more than 3. That count tells the change
  that can't be built from the three that can. The number of contradictions
  in a report doesn't (T38, T41).
- **Still open.** The tool doesn't find a contradiction that needs rules
  from three spec files, because no part holds all three. (Entry 27 is
  about three rules in one part.)

### 27. A contradiction that needs three rules

- **The problem.** No two of the rules contradict each other. One
  statement is missing between them, and nobody wrote it down.
- **Example.** "WHEN a check-in succeeds in a run with a plan THEN an
  earlier call of `ask_manager` was approved." "WHEN a call of `ask_manager`
  is made THEN the run is not a late-arrival run." Say a late arrival is
  checked in: the first rule demands an approval, and the second forbids
  the call. But the second rule applies only when the call is made, and
  nothing says that an approved call is a call that was made.
- **What we did.** We ask the model: where the first rule applies and is
  obeyed, must the call have been made? 8 of 8 answers said yes, and with
  that the solver proves the contradiction.
- **The result.** Found in 12 of 12 runs, up from 2 without the question.
  On the real project the tool now reports the takedown without an approval
  (E31, T40).

### 28. The model read the question backwards

- **Example.** The rule: "WHEN a call of `ask_vet` or `order_medicine` is
  made THEN the agent making it is the reception agent." The question of
  entry 27: where this rule applies, is `order_medicine` called? Up to 7 of
  8 answers said yes. The right answer is no: the rule applies when
  `ask_vet` is called, too.
- **The problem.** The model took the fact as given ("it says that
  `order_medicine` is called") and checked that the rule then applies.
- **What we did.** We read the model's own reasons, saw the real defect,
  and changed the question: "this statement is not given. Must it be true?"
- **The result.** Now 0 of 8 answers say yes. A false contradiction showed
  up in 6 of 12 runs before, and in 0 of 12 after. On the real project that
  question now adds 2 contradictions over the four changes, down from 7, of
  which 6 were false (T43, E32, T44).
- **The lesson.** Read the model's reasons before choosing the repair.

### 29. A rule about two calls stopped the run

- **Example.** "WHEN a call of `order_lenses` or `order_frame` is made THEN
  the run writes an audit entry." The model listed this rule twice, with
  the same words: once for each call.
- **The problem.** Our format has room for one event per rule, and this
  rule reacts to either of two. The tool tells the rules of a change from
  the others by their labels, and it stopped when two rules had one label:
  in 11 of 36 runs.
- **What we did.** The tool now merges such copies into one rule. No prompt
  changed.
- **The result.** 36 of 36 runs finish, up from 25. Planted contradictions
  are found in 23 of 24 runs, up from 14 (T45, E33).

### 30. The model guesses how the system works

- **The problem.** On the real project the model answers the question of
  entry 9, "can these two outcomes both be true?", with "no" too often.
- **Example.** One rule demands that a request is refused and that nothing
  is written to the audit log. The model says that's impossible, because "a
  refused request generates an audit event". Nobody wrote that. A second
  shape: a limit of 40 tool calls, and "no tool was called". The model says
  a run can't have zero calls if the maximum is 40. But those are two
  different things.
- **How large it is.** In the reports of the four changes, 9 of the 18
  contradictions that are not doubtful rest on such an answer (T46).
- **What we did.** The question now says what doesn't count: how a system
  usually works, and two statements that can be about two different
  things.
- **The result.** On the real project all 9 are gone, and the two real
  reasons the tool had found are still there. On 12 new examples of ours,
  the 4 real contradictions are found in 12 of 12 runs, before and after.
  The 8 that only look like one are reported in 5 of 24 runs before, and in
  3 after (T47, E34).
- **What it cost.** On an older test set the tool no longer finds one
  planted contradiction, of the kind in entry 10: "delete the payslips"
  against "keep every payslip for ten years". That missed the condition set
  before the test, "nothing may be lost". We kept the change because it
  gains more than it loses.
- **Still open.** A link of entry 8 can be the same kind of guess: "every
  batch is listed as turned" became "if the cellar is closed, the turning
  tool must have been called".

### 31. The same question, asked twice, gives two answers

- **The problem.** We ask every question 8 times and the majority decides.
  We had assumed that a second round of 8 would give the same majority.
- **Example.** The question of entry 27: "where this rule applies and is
  obeyed, must the call have been made?" The right answer is yes. Asked
  once, 8 of 8 answers said yes. Asked again on the same run, with the same
  words: 3 of 8.
- **Why.** The model's own reasons tell us. The question says "take a
  situation in which the requirement applies". Some answers read that as
  "any run of a system that has this rule", including a run where the
  rule's condition isn't met, and then say no: "if the call does not
  succeed, the requirement imposes no constraints". One answer says it
  outright: "This phrasing is ambiguous."
- **How large it is.** In one round, the tool missed a real contradiction
  in 2 of 12 runs for that reason (T47).
- **What we did.** The question now says which situations count: those
  where the WHEN part of the rule is true.
- **The result.** On 16 new examples we asked the question three times on
  every run. 39 of the 46 statements get the same majority all three
  times, up from 22. The planted contradictions are found 60 times of 72,
  up from 58, and on three earlier sets 182 of 183, up from 177. No false
  one was added (T48, E35).
- **The lesson.** Ask a question twice before trusting its majority.

### 32. A right answer, written down in the wrong form

- **The problem.** With the clearer question of entry 31, the model got one
  kind of case right for the first time. Our code then drew the wrong
  conclusion from the right answer.
- **Example.** A rule begins "WHEN an approval request is refused ...". The
  question: must a request have been made? The model rightly says yes. Our
  code wrote that down as "where this rule is *obeyed*, a request was
  made". Another rule says "in an emergency run no approval request is
  made". An emergency run in which a request is refused simply breaks that
  second rule. But the fact was tied to the first rule being obeyed, so the
  solver learned that a request was made only by way of that rule. It
  reported the two rules as contradicting each other: 2 more false
  contradictions on the real project.
- **What we did.** The model now also says whether the statement follows
  from the rule's WHEN part alone or from what the rule demands, and our
  code writes the fact to match.
- **The result.** The 2 false contradictions are gone. The four reports of
  the real project have 9 contradictions in all, with the two real reasons
  among them (T48).
- **The lesson.** A better answer from the model can break code that relied
  on the worse one. Check the real project after every change to a
  question, not only the test sets.

### 33. In a spec about whole runs, a name is still described as a moment

- **The problem.** When the model lists the names, it describes each as a
  fact about one moment. For a spec about whole runs that's the wrong
  tense.
- **Example.** The name `ask_astronomer_made` got the description "a call
  to ask_astronomer is being made". The question: if an earlier call was
  approved, must this be true? The model says no: "a past approved call
  does not imply that a call is currently in progress". So the tool doesn't
  find the chain of entry 27.
- **How large it is.** It's common: 82 of 771 names in the runs of one test
  set, in 35 of 48 runs. And it decides the answer. With "has been made in
  the run", the same question gets "yes" in 8 of 8 answers (T49).
- **Why.** The instruction for listing the names says that they "describe
  one snapshot of the system: what is the case or is happening". For specs
  about whole runs we had told the later questions that a situation is a
  run, but not this first stage.
- **What we did.** For such specs the instruction now says that every name
  is a fact about the run as a whole, one that stays true once it has
  happened: "a letter was sent in the run", not "a letter is being sent".
- **The result.** On 16 new examples, 0 of 723 names are described as a
  moment, down from 85 of 752. Contradictions that need three rules are
  found in 12 of 12 runs, up from 3, and all 9 misses had this one cause.
  Nothing else changed. And the solver now proves 11 of the 12 directly,
  without the extra question of entry 27 (E36).
- **The lesson.** When an option changes what a situation is, tell every
  stage of the tool, the first one above all, because all later stages
  read what it wrote.

### 34. Two runs on the same specs give two different reports

- **The problem.** The model doesn't pick the same names and formulas
  twice. On a large project that changes a good part of the report.
- **Example.** We translated the real project from scratch three times.
  With the same questions each time, its four reports show 14, 9 and 14
  contradictions in all. Only two findings are in all three: the two
  contracts on one function, and the takedown without an approval. Those
  are the two real reasons the tool found at the time.
- **What we did.** The count of parts from entry 26 answers this. The rules
  of a change are translated once for each part, so a finding that many
  parts share doesn't hang on one translation. The two contracts are found
  in 16, 16 and 14 of 24 parts in the three runs, and nothing else among
  the rules of a change in more than 2. The takedown needs a rule from
  another spec file, so only the part that holds that file can find it.
- **The lesson.** For a large spec, trust what comes back, not what shows
  up once. The count of parts is the tool's way of saying so (T51).

### 35. An example that seems to break a rule, and does not

- **The problem.** The tool set an example against a rule in a situation
  that the example doesn't describe.
- **Example.** A rule: "WHEN any call of the takedown tool is made THEN it
  never succeeds for a protected page." An example: an editor asks to take
  a page down, and the takedown is refused. The two agree. But the tool
  reported a contradiction between them "in a run in which a takedown
  succeeded". That run isn't the example's. It comes from a third rule
  that starts with "WHEN a takedown succeeds".
- **Why.** The tool asked one thing about an example: does its case make
  the rule apply (entry 24)? Here it does, because the takedown tool is
  called. It didn't ask whether the example's case breaks the rule.
- **What we did.** We added a second question, which the solver answers
  alone: can the example's own case be true with the rule obeyed? If yes,
  the contradiction needs more than the example says, and the tool marks it
  doubtful.
- **The result.** On 20 new test changes (60 runs), changes that should
  give no contradiction had one in 8 of 36 runs, and now in 1. On the real
  project the four reports go from 14 to 12 contradictions (E37, T54). One
  change there had 6 contradictions with an example. They had three
  causes, and entries 36 and 37 cover the other two.
- **What it cost.** The condition set before the test was that no planted
  contradiction is lost. One was: 20 of 24 found, down from 21. We kept the
  change anyway: seven fewer false contradictions, for one planted
  contradiction that's now marked doubtful.

### 36. The model writes "false" when it has no word for what a rule demands

- **The problem.** A rule demands something that none of the names stands
  for. The model doesn't say so. It writes the demand as "false". Such a
  rule contradicts every rule that makes its condition true. It also hides
  contradictions. The tool never reports a situation that one rule alone
  forbids as a contradiction, so nothing gets reported where such a rule
  applies. One rule "IF true THEN false" silenced a whole part.
- **Example.** "WHEN a takedown succeeds THEN the page was live at the start
  of the run." There was no name for "was live at the start", and 7 of 7
  translations said: IF a takedown succeeded THEN false. To the solver
  that reads "a takedown never succeeds", so every example in which a page
  is taken down contradicts it. A second form is one name for two things:
  "Page A exists and page B does not" became "the page exists and the page
  does not exist".
- **How large it is.** 27 to 42 of about 3,250 rules in each of the first
  three runs of the real project. 11 of 7,049 on the real changes. 2 of
  36,708 on the specs we wrote ourselves, so our own test sets don't show
  it.
- **What we did.** Such a rule lacks a name, so it gets the second read of
  entry 4: the model reads it alone, and we tell it that a name is missing.
  The tool takes the new translation only if the eight new answers agree
  and the result can be obeyed. Otherwise the rule stays as it was, so a
  rule that was right as "... THEN false" loses nothing.
- **The result.** In a new run of the real project the model read 66 such
  rules again, and 42 took a new translation. "Only live pages are taken
  down" now has a name for the state of the page at the start, in every
  part. The four reports have 10 contradictions, down from 12 in the run
  before. On a new test set 7 of 9 were repaired, and the tool found 35 of
  36 planted contradictions, up from 33 (E39, T57).
- **Still open.** For about a third of these rules the model offers no new
  name, among them the ones that are wrong because one name stands for two
  things ("the page" for page A and for page B).

### 37. A finding that depends on how one unclear rule is read

- **The problem.** This is the problem of entry 5, on the real project.
  When the translations of a rule disagree, the tool reports the rule as
  ambiguous and goes on with the reading that most of them chose. A
  contradiction found with that reading may not exist with the other one.
- **Example.** "It never succeeds for a protected page": 5 of 8
  translations dropped "for a protected page". With that reading an
  example in which a page is taken down contradicts the rule. With the
  other reading it doesn't.
- **The result.** The report says so under each such finding, and a
  project's summary counts them separately. In one run of the real project
  that was 3 of the 12 contradictions, and neither of the two real ones
  was among them.

### 38. Questions that were silently left out

- **The problem.** Three of our questions to the model were asked about
  pairs of rules (two more came later, entries 39 and 41). Each stopped
  after 40 questions per document. In a spec of six rules that never
  matters. In a large project it does, and nothing in the report said so.
- **Example.** One part of the real project has 26 rules, and 200 pairs of
  rules whose outcomes could exclude each other. The tool asked only about
  the first 40 in the document. For the question "does what this rule
  demands make that rule apply?", one question in three was never asked.
  So whether a contradiction of three rules is found depends on where its
  rule stands.
- **What we did.** The limit is now 200 for every question about two rules
  except one: "can these two outcomes both be true" stays at 40. And the
  report says how many questions a limit left out.
- **The result.** With today's code, a limit of 200 finds 34 of 36 planted
  contradictions, up from 32 with a limit of 40. A change that adds a whole
  workflow has more than 40 pairs with its own rules: the question that
  mattered was number 63 in one run and 104 in the other (T68). Back when
  we raised the limit, it missed the condition set before the test: 33 of
  36 either way, and two more contradictions that nobody planted (E38,
  T55).
- **The lesson.** The tool asks about a change first, so whatever a small
  change breaks is already inside the first 40. A large change needs more.
  And more questions to the model mean more wrong answers as well as more
  right ones.

### 39. "The agent making it": one name for many calls

- **The problem.** In one run an agent makes many calls. The model wrote a
  rule about one of them with a name that doesn't say which call.
- **Example.** "WHEN a call of fill_batch is made THEN the agent making it is
  the bottling agent" became: a call of fill_batch was made, so "the agent
  is the bottling agent". "WHEN a call of open_weekend_shift is made THEN
  the agent making it is the weekend agent" became: "the agent is the
  weekend agent". One agent can't be both, so the solver proves a
  contradiction in every run with both calls. Nobody meant one.
- **How large it is.** In a test set where every spec file has such a rule:
  90 false contradictions in 45 runs, on every change in every run. On the
  real project: the token of one call against the token of another, and
  one finding that looked like a real reason and wasn't.
- **What we did.** When two rules contradict each other and each has a
  condition of its own, we show the model the words of both and ask: which
  thing is each demand about, and is it the same thing? If most of 8
  answers say "different", the tool marks the finding doubtful.
- **The result.** On 16 new test changes (48 runs), changes that should
  give no contradiction had one in 13 of 24 runs, and now in none. The
  planted ones are found as before, 14 of 24. On the real project the four
  reports go from 10 contradictions to 7, and the 3 on the change that
  can't be built are exactly the two real reasons (E40, T62).
- **Still open.** 10 of the 24 planted ones are missed either way, the
  ones about tokens: "the call carries the token of the cashier" and
  "... of the night warden". Half of the model's answers say that a call
  can carry two tokens. The words don't say "only".

### 40. The solver had a choice, and nobody was making it

- **The problem.** When a contradiction has two explanations, the solver
  names one of them. Which one depends on what it was asked before. So a
  change that only makes the code faster can change a report.
- **Example.** A real spec has three rules about one command. R3: "show
  with no arguments: the interactive prompt is shown". R4: "show with no
  arguments, and the terminal is not interactive: no prompt, a hint". R14:
  "spec show with no id, and the terminal is not interactive: no prompt, an
  error". Where R3 and R14 both apply, R3 can't be obeyed together with
  R14. R4 applies there too, and R3 can't be obeyed together with R4
  either. Both pairs are a right answer. The old code got "R3 and R4" from
  the solver, which the report already had. A faster version of the same
  code got "R3 and R14": one more contradiction in the report, from the
  same formulas.
- **How large it is.** We made the search for contradictions 8 times
  faster. On 50 saved runs the findings stayed the same. On 287, 10
  differed.
- **What we did.** The faster search now puts its many quick questions to a
  solver of its own, so the solver that explains a contradiction gets
  asked less.
- **The result.** The difference is smaller, but it's not gone. Of the
  8,954 different translations in our saved runs, 8,749 give exactly the
  same findings with the old code and the new. In 191, the example shown or
  the assumed fact named as the reason is a different one. In 14,
  something we count differs, in 3 of them by one contradiction. The four
  reports of the real project have the same counts (T63).
- **Still open.** The choice is still the solver's. It could be ours: name
  the rules the situation was built from, where they explain it. That
  would change what some saved runs report, so it needs a test set of its
  own.

### 41. A formula that says more than the words of its rule

- **The problem.** The solver compares formulas. A formula can drop a
  condition of its rule, and then it demands more than the words do. Two
  rules can then contradict each other as formulas but not as written.
  (Entry 37 is about a rule whose translations disagree. This one holds for
  any rule.)
- **Example.** "WHEN any call of release_load is made THEN it never
  succeeds for a load that is marked for rewash" became "a call of
  release_load never succeeds". An example says that load l3 is released,
  and load l7, which is marked, isn't. As formulas the two contradict each
  other: l3 is released, and no release succeeds. The words don't: l3 isn't
  marked.
- **What we did.** For each contradiction of two rules that the tool finds,
  we give the model the two rules as written, and the situation. It first
  writes down what has to happen for each rule to be obeyed, then says
  whether the two contradict each other. If most of 8 answers say they
  don't, the tool marks the finding doubtful. It stays in the report.
- **The result.** On saved runs with known answers, none of 362 planted
  contradictions gets doubted, and 93 of 372 false ones do. Among those are
  11 of 13 on our sets about an agent that calls tools, and 45 of 186 on
  the real changes. On a new test set, 57 of 60 planted ones are found with
  and without the mark, so the check costs nothing there, and the set's one
  false contradiction gets doubted. On the real project the two real
  reasons stay, and the false contradictions on the three changes that can
  be built go from 4 to 2 (T69, E42).
- **Still open.** The tool doesn't ask about a contradiction of three
  rules. And where a contradiction rests on a guess about how a system
  works, the model makes the same guess when it reads the words.

### 42. Numbers that do not fit, and no rule says "no"

- **The problem.** A contradiction can hide in numbers. No rule says the
  opposite of another, but added up, they ask for more than is allowed.
  The batch of 60 pages against 40 steps, one of the authors' four reasons
  on the real project, is of this kind, and the tool couldn't find it.
- **Example.** In a mint of ours: "the tool calls and hand-overs of a run
  do not exceed 40", and a new rule "for every batch of b blanks, b from 1
  up to 30, the press strikes b times and hands the work to the assayer b
  times". With 30 blanks that's 60. Each count fits on its own. Together
  they don't.
- **Why.** Two reasons. To the solver, the total, the strikes and the
  hand-overs were three unrelated numbers. And the solver reports a
  contradiction only where rules can't be obeyed at all. Here they can,
  with 5 blanks.
- **What we did.** (1) Where a rule holds for a range of numbers, the
  solver also tries the largest and the smallest number of the range. (2)
  For every two numbers, we ask the model whether everything one counts is
  also counted by the other. "Every hand-over is one of the tool calls and
  hand-overs" becomes an assumed fact, which the report quotes.
- **The result.** On a new test set, planted contradictions of this kind
  are found in 32 of 40 runs, up from none. Changes that should give
  nothing have a contradiction in none of 60 runs, before and after. On the
  real project, asked on its saved parts, the batch against the steps is
  found in 9 of 24 parts. So by this point the tool finds three of the
  authors' four reasons. The three changes that can be built are as they
  were (E43, T70).
- **What it cost.** 12 more requests to the model per change (58, up from
  46). And 40 more doubtful contradictions in 120 runs, all of them marked.
- **Still open.** 8 of 40 were missed, 6 of them because the translation
  left "from 1 to 25" out of the condition, so there was no range to try.
  And the tool doesn't follow a range whose upper end is a setting ("up to
  the batch limit").

### 67. "Earlier", and "once, after": the order of two things in a run

- **The problem.** A rule about a run can say in which order two things
  happen in it. A formula had no word for "before", so the order was lost,
  and a change that turns it around looked as if it agreed.
- **An example.** A colleague of the project lead checked a spec of their
  own. Its rule: "WHEN a page is published THEN the brand agent must have
  checked it and found it OK earlier". A new rule: "WHEN a flash-sale page
  is created THEN it is published, and after that the brand agent checks
  it, once". The translations kept "the brand agent checked the page in
  the run" and dropped "earlier", "after" and "once". Both rules could
  then be obeyed, and the tool said nothing.
- **What we did.** First a new test set of 24 changes on four projects,
  with the condition set before the test. Then two paragraphs, for specs
  about runs only. The first step is told that an order is a fact of its
  own, with a name of its own: "the bisque was fired before the pot was
  glazed". And the question for assumed facts is told three typical facts
  about order, such as "something that happens only once in a run comes
  either before or after another thing, not both".
- **The result.** A change that makes the earlier call once, after the
  other, is caught in 17 runs of 20, up from 6. Over the whole set, 99 runs
  of 120 are right, up from 84, and the 60 runs of changes that should
  give nothing still give nothing. The colleague's own case, in its own
  words, was caught in 3 runs of 3 during development, and in none
  without the step. On the older sets about runs, checked once each, the
  tool finds 4 more planted problems than before (210 where 206), and one
  fewer change that should give nothing gets a report (3 where 4). But on a
  second set of 24 changes, in other words and other trades, the gain
  didn't hold: 89 runs of 120 are right, as many as without the step
  (E59).
- **What it cost.** For a spec full of orders, about 30% more tokens of
  answers (42,300 a run instead of 32,900); up to 9% more on the older
  sets. And one older rule, "when the assets agent attaches an image to a
  page, it saves the page's text afterwards", now gets two readings, its
  order in the condition or in the demand, so it isn't checked against
  the code any more.
- **Still open.** A change that ends a run with a call that another call
  must follow: the model writes the clash, but asked what each rule is
  about, it says two different things, so 17 of 19 such conflicts are
  marked doubtful (experiments.md 9.40). An order said in other words,
  such as "`temper_blade` must already have succeeded", can lose its name
  again (9.41). And a run still has no clock: "until", "within" or "for
  5 minutes" aren't modelled.

---

## G. Somebody else runs it

### 47. Would a first run by somebody else show what we report?

- **The problem.** The result we reported on the real project came
  together in pieces. One run translated the parts, and the questions of
  three later repairs were asked on its saved answers. Somebody who clones
  the repository doesn't work that way. They run one command, once, and
  look at what comes out.
- **Example.** For the change that can't be built we reported 5
  contradictions, all of them reasons its authors give, and 1, 1 and 0 for
  the three changes that can be built. No single run had produced these
  four reports.
- **What we did.** We wrote one page for somebody trying the tool
  (`QUICKSTART.md`), made a fresh clone, and ran every command on the page
  as written. Each of the four changes of the real project was checked from
  scratch, by one command, in 28 to 43 minutes on two GPUs.
- **The result.** 6 contradictions on the change that can't be built, all
  of them the authors' reasons: the same three of four. The two contracts
  on one function come up in 18 of 24 parts (17 in what we had reported).
  On the three changes that can be built: 1, 2 and 0, though the right
  number is 0. So 6 of the 9 contradictions are real, compared with 5 of 7
  in what we had reported. What we reported holds for a first run (T75).
- **Still open.** Each of these is one run, and two runs give two reports
  (entry 34).
- **Closed later.** Entry 61 repeats this run, with the check against the
  code.

### 48. A tester without a GPU

- **The problem.** We built the tool on one model, on our own GPUs.
  Somebody who tries it may have no GPU, and a hosted model doesn't accept
  the request our server accepts.
- **Example.** The tool asks for eight answers to one request, at a
  temperature of 0.7, with a limit named `max_tokens`. OpenAI's newer
  models refuse each of the three, some models one and some another:
  "Unsupported parameter: 'max_tokens' is not supported with this model."
- **What we did.** The tool sends the request it always sent. When a server
  refuses part of it and names that part, the tool leaves it out from then
  on: the limit goes under its newer name, the temperature is left to the
  model, and the eight answers come from eight requests. The tool also
  asks a hosted model not to think, the way our server is set up.
- **The result.** We put our own model behind a server that refuses the
  three parts as OpenAI does. The order spec of the Kiro blog (entry 12)
  gave the same two contradictions and the same gap as the local way
  (T76). Against OpenAI itself we made only the first 22 requests of that
  spec. The cheap model, `gpt-6-luna`, answered them as it should and
  refused one thing, the old name of the length limit.
- **What it cost.** Checking the four changes of the real project would
  take about 23,000 requests with 136,000 answers: 18 million tokens sent
  and 14 million written. With the cheap model that's about $9. With a
  model that thinks before each answer, the thinking is billed for every
  one of the 136,000 answers: about $600 to $1,500 with `gpt-6.2-sol`.
- **Still open.** We haven't checked any spec to its end with a hosted
  model. And a result with another model tests that model too.

---

## H. A change against the code of the project

A change can ask for something that no spec forbids but that the code, as
it stands, can't do. With the option `--catalog`, the tool holds each rule
of a change against a catalog of the code. That's a file with the tools,
agents and settings the code declares, who has which tool, and what the
code's comments say. The last of these are the facts of the catalog, not
to be confused with the assumed facts of entry 6. [GUIDE.md](GUIDE.md) 5.3
explains the mechanism.

The examples come from the real project (its own changes, and test
changes we wrote for its code) and from two small projects of ours: a
herbarium with four assistants, and the office of a canal lock with four
roles (the keeper, the gates, the pumps and the ledger). An agent, an
assistant or a role may take a fixed number of steps for a piece of work
(the lock calls them moves). That number is its limit.

The entries follow the order in which the problems showed up. They cover
the check itself (49 to 52), what it got wrong and the repair of each (54,
55, 58, 60, 63 to 65), keeping the catalog (56), the choice of the model
(59) and the run from a fresh clone (61).

### 49. The tool reads the specs and knows nothing of the code

- **The problem.** The tool read only the specs, so it let through a
  demand that the code can't meet.
- **Example.** The change of the real project that can't be built says:
  "WHEN a call of `unpublish_page` succeeds in an emergency run THEN a
  successful delegation from publishing to translation follows it in the
  run". In the code only the orchestrator has the tool that delegates. This
  is the hand-over, the one of the authors' four reasons that the tool
  didn't find (since entry 61 it does).
- **What we did** (T78). Before building anything we looked at the code
  and tried one fact by hand. The code of the real project declares 32
  tools, 11 agents and 13 settings as plain data, and 158 of the 275 rules
  checked for that change name one of them. How steps are counted, who may
  delegate, and that a guarded tool needs a token: each of these is
  written in a comment in the code. With the one fact "the publishing
  agent cannot delegate", put in by hand, the solver says in 24 of 24
  parts that the rule can't be obeyed.

### 50. Who writes down what the code says?

- **The problem.** The tool needs to know what the code's comments say:
  "only an agent whose definition lists `route_to_agent` may delegate". For
  the first version of the test set we wrote these facts by hand, 22 of
  them. We didn't want that. The model should write them, and the
  developers correct the file later.
- **What we did** (E48). The model reads the code one file at a time. For
  each statement in a comment that's about how the system behaves, it
  writes a fact, in the comment's words. The tool keeps a fact only if
  those words are in the file.
- **The result.** Of the 14 comments the test set needs, a draft has 13 or
  14. Of 112 facts read against the code, none is wrong. There are a lot of
  them: about 590 for the real project, compared with the 22 we wrote by
  hand.
- **Still open.** Nobody has read all 590. And 238 of them name no tool,
  agent or setting, so the check can't reach them.

### 51. "No" for what is only not checked, and for what the change itself adds

- **The problem.** We ask the model whether the code allows what a rule
  demands. It says "no" too easily.
- **Example 1.** "THEN the token it was made with belongs to the
  approver". A comment says that the token's value "is never compared with
  any user's". The model says the code doesn't allow it. But the code just
  doesn't check it, and a run in which the token is the approver's is
  possible.
- **Example 2.** A change adds a step to a skill, and a rule says that the
  step comes before another. The model says the skill has no such step. Of
  course not: the change brings it. On the three changes of the real
  project that can be built, 7 rules were reported this way.
- **What we did** (E49). Two things, both about the form of the question.
  1. The answer is no longer "yes or no". It's one of seven, and "the code
     does not check it" and "the change brings it" are two of them. Given a
     place for these answers, the model uses it.
  2. We ask what the change alters once, before any rule, with the words of
     the change that say so. Our code, not the model, leaves out a demand
     that rests on an altered name.
- **The result.** On the test set a planted demand is reported in 36 of 60
  runs, and changes that are fine get a false finding in 3 of 55. No
  finding on the four real changes (entry 52).
- **Closed later.** The model didn't take a change that names its new tool
  only in passing as giving the agent a tool: entry 54.

### 52. The problem we built the check for is announced by the change

- **The problem.** We planned the check against the code around the rule
  of entry 49, "a successful delegation from publishing to translation
  follows", which the trial by hand had found against the code.
- **The result.** The finished check said nothing, and by the words of the
  change it was right. The text of that change (its proposal) says "After
  each takedown, publishing delegates the page to translation directly",
  and lists the file of the publishing agent among those it edits,
  "(the hand-over)". A change that gives an agent a new ability isn't
  against the code for demanding that ability. The check does work, as we
  saw elsewhere. With the lines that announce the hand-over taken out of
  the proposal, the rule is reported in 2 of 3 parts. And on the test set,
  where a change says "it changes no agent definition", such a demand is
  reported in 17 of 20 runs.
- **Why.** The same proposal says of "the rules of plans and delegation"
  that they "hold as they are", and those rules let only the orchestrator
  delegate. So the change contradicts its own text, and it contradicts a
  spec. But the spec says it in a sentence that isn't a WHEN or THEN line,
  and the tool reads only those.
- **The lesson.** A trial by hand answers the question the hand asked.
  Nobody asked whether the change itself alters the code until the check
  had to work on changes that can be built.
- **Closed later.** Entry 58 asks what the publishing agent gets, and
  since entry 60 the words "(the hand-over)" don't count as giving the
  right to delegate. So the rule is reported (entry 61).

### 54. A change that brings a tool, and says so only in passing

- **The problem.** A change adds a way to archive a draft. Its proposal
  says: "The tool `archive_page`, a write tool of the publishing agent,
  and the function behind it do not exist yet." Its rule: the publishing
  agent archives a draft. The check against the code reported the rule in
  5 runs of 5: the publishing agent has no such tool.
- **Why.** We first ask the model what the change says it alters. It
  understands a sentence like "the definition of the publishing agent gets
  the tool". "Do not exist yet" it doesn't take that way, and it lists
  nothing.
- **What we did** (E50). Our code looks at the names. Every word that the
  change writes as code, and that the catalog doesn't know, is new with the
  change. The code has no tool `archive_page` at all, so there's nothing
  in the code the rule could be against. The tool drops the finding
  "somebody has no means for it" when the means, or the somebody, is such
  a new name. What must stay a finding: "The seo agent publishes the
  page", in a change that also brings a new tool. `publish_page` exists,
  and the seo agent doesn't have it.
- **The result.** On a new test set, nine changes bring a tool, an agent
  or a setting. They say so plainly, in passing, only in the list of
  files, or only in the rules that use it. They get a false finding in
  none of 45 runs, down from 26. A rule that needs something the code has,
  but that somebody may not use, is still reported: in 25 of 30 runs
  (before: 23).
- **Still open.** "The translation agent cannot call `count_words` before
  calling `create_translation_job`": the first tool is new, the second is
  the code's, and a false finding stays (in 2 runs of 5 of one change).

### 55. The model counts, our code compares

- **The problem.** Take "One call for each image, up to 20", where an
  agent may make 12 tool calls and hand-overs. Asked whether the code
  allows the rule, the model saw the limit in 1 run of 5. And where it did
  write the limit down right, the solver found a situation with 5 images
  and said the rule can be obeyed. A second trap is whose count it is, and
  over what time. Take a campaign of nine pages: the orchestrator hands
  each page to the publishing agent, which makes three calls. That's 27
  calls of the publishing agent, and an agent may make 12. But the 12 are
  for one time the agent is given work, and the code's comments don't say
  so.
- **What we did** (E50). The model no longer compares. It writes what the
  limit counts as an expression: "1 call of audit_site, then n calls of
  fix_alt_text" becomes `(+ 1 n)`. Our code holds that against the 12 of
  the catalog, and the solver also tries the rule with n at the largest
  value its condition allows. For the second trap, we ask the model for
  one of two words: is work passed to the agent "once" or "several times"?
  45 answers of 46 said "several times" for the publishing agent. Our code
  then leaves that count out unless the code says the limit is for all the
  times together.
- **The result.** On a new test set, a scenario that goes over a limit is
  reported in 24 of 35 runs, up from 7, and one whose numbers fit in 1 of
  35, down from 4. In the lock, "a receipt for every boat" is three calls
  for each of 3 boats, and the ledger has 6 moves: reported in 5 runs of 5,
  up from 0.
- **The lesson.** The model answers a choice between words the same way
  each time. And what the code doesn't say, the tool doesn't hold against
  a change.
- **Still open.** A sum over two agents, "one step and eight calls for
  each section, up to 5 sections", comes to 47 steps against the 40 that a
  request may take. It's reported in 1 run of 5, and half of the answers
  say nothing about that limit. And the count needs the number in the
  formula: where the translation turned "n pages, for any n from 1 to 14"
  into a flag, there's nothing to count with.

### 56. A file that a team keeps, and a model that reads it again

- **The problem.** The catalog of a project's code has about 590 facts,
  which the model wrote from the comments. The team is meant to keep the
  file: mark a fact as right, strike one that's wrong. But the command
  wrote all the facts again on every call, so a mark didn't survive the
  next call. And after a change to the code nobody could tell which facts
  were new.
- **What we did** (T83). The command now keeps a fact, with its id and its
  mark, as long as the lines of its comment stand. It reads only the files
  that changed. It takes out a fact whose line changed, and names it. We
  ask for the model's judgement once per line: the catalog remembers every
  line that was read, and on the next call only what the model says about
  new lines counts.
- **The result.** 18 new facts between two commits of the real project,
  all 18 on lines that the commits had changed.
- **The lesson.** A model asked twice doesn't give the same answer twice.
  Where a person maintains what the model wrote, don't ask the model again
  about what hasn't changed.
- **Still open.** A fact is tied to the lines of its comment. If the
  comment stays but is no longer true, because the code under it changed,
  the fact stays too.

### 58. What a change does, and what it changes in the code: asked once more, name by name

Before the tool holds a rule of a change against the code, the model
lists what the change alters. A change that gives the seo agent a tool may
demand that the agent uses it, so a rule about a listed name is never
reported. This entry repairs three faults (E51: 21 new changes, the same
saved translations before and after). We were using two local models by
then. The counts here are those of the one we kept (entry 59).

1. **The problem.** A name went on the list because of a sentence about
   what somebody does. **Example.** "The care assistant now looks the loan
   up itself and names it in the damage report", and then "Every
   assistant's list of tools is as it was". The care assistant doesn't
   have the tool that lists the loans. The model lists the care assistant
   as altered in 5 runs of 5, and the rule is reported in 0.
   **What we did.** One more question, about each listed name on its own:
   do the words of the change say that the code of this name changes, or
   what happens from now on, or that it stays as it is? The name stays on
   the list only if most of 8 answers say its code changes. The answers
   also name what it gets. **The result.** The planted problem is reported
   in 52 of 65 runs, up from 8, and the example in 5 runs of 5. A change
   that really does change the code gets a false finding in 6 of 40 runs,
   down from 11. On the set where we first saw the problem, 29 of 30
   demands are reported, up from 10 (T85).
2. **The problem.** An agent that got one tool was excused for every
   tool. **Example.** A change gives the seo agent one tool
   ("`agents/seo.yaml` lists `list_versions` from now on"), and a scenario
   has it call another, `rollback_page`. The agent is altered, rightly,
   and that set aside every demand about it: reported in 0 runs of 5.
   **What we did.** The same answer says what the agent gets, and the tool
   holds its call of any other tool against the code. **The result.** 5
   runs of 5.
3. **The problem.** A change that raises a limit ("the cap of
   `call_engineer` goes from 2 to 3") was counted against the old number
   in every run, because the counting of entry 55 didn't look at what the
   change alters. **What we did.** The tool doesn't count against a limit
   that the change alters.

- **The result** on the real project. The hand-over of entry 52, which
  the tool hadn't reported against the code in any of 5 runs, is reported
  in 4 runs of 5 with the new question. But it gets there half by mistake:
  asked what publishing gets, the model names the new tool, which the
  change gives to translation. The narrow question doesn't see a right
  that a change gives without naming it.
- **The lesson.** Ask a model one broad question about a whole text ("what
  does this change alter?") and it answers generously. Ask a narrow
  question about one name, with three answers to choose from, and the same
  model sorts 45 of 46 names as the change says. The broad question finds
  the candidates, and the narrow one decides.
- **Closed later.** What was still wrong after this: the four faults of
  entry 60.

### 59. One model or two

- **The problem.** We had two local models, and each looked better at one
  job: the older one (Qwen3.8) at finding rules that contradict each
  other, the newer one (Qwen4) at holding a rule against the code. A full
  check would then need two servers.
- **Example.** Before the question of entry 58, the newer model reported
  24 of 65 planted problems against the code, and the older one 8.
- **What we did.** Before the last numbers were in, we had agreed: if the
  older model is the better one, it does everything, and two models need a
  reason. We measured three things.
  1. With the question of entry 58, the older model reports more on both
     sets of the check against the code: 54 and 52 of 65 planted
     problems, while the newer one reports 44 and 36. It has 9 false
     findings in 120 runs, and the newer one 6.
  2. "One model" had a second one hidden in it: the newer model had
     written every catalog of the code. So the older one wrote the three
     catalogs itself. They're shorter, with one fact per comment, while the
     newer model writes one for each statement in it. And they hold all 28
     comments that the planted problems rest on. On the same saved
     translations the check finds as much with them: 54 of 65 with its own
     catalogs, 52 with the newer model's, and no more false findings.
  3. Two models together, counted from the saved runs, pairing each run of
     one with each run of the other. If a finding of either model counts:
     112 of 130 (the older model alone: 106), and 11 false ones (alone:
     9). If only a finding of both counts: 74, and 4 false ones.
- **The result.** The older model does everything. A second model next
  to it would add 6 runs in 130, at the price of a second server.
- **What it cost.** For the check against the code the older model needs
  about three times the GPU time of the newer one.
- **The lesson.** "This model is better at that job" was a property of one
  question of ours, not of the model. We had built that question with one
  model's answers, and one more question made the other model the better
  one. Before you run two models side by side, look for the question where
  they differ. And check "one model does everything" against the inputs
  that another model wrote.
- **Still open.** The sets are ours, and there's only one real project.
- **Closed later.** On the real project the older model had a false
  finding on a change that can be built, in 3 runs of 16, while the newer
  one had none in its one run: fault 4 of entry 60.

### 60. What somebody does, a raised limit, a right without a name, a rule that names nobody

After entry 58, four things were still wrong in the check against the
code. Each repair had its condition set before the test (E52: 27 new
changes, the same saved translations before and after).

1. **The problem.** The tool still took a change that only says what
   somebody does ("the ledger passes the work to the gates itself") as
   changing their code. **What we did.** The narrow question of entry 58
   also asks which part of the code the change says it edits. If the
   answers for a name say "its code changes" but name no part of it, the
   name isn't taken as altered. **The result.** Such a change is reported
   in 25 of 30 runs, up from 9.
2. **The problem.** A change that raises a limit was counted wrongly. The
   raised limit was left out, and the count of the whole request went to
   another limit. **What we did.** The same answers give the new number of
   a limit, and our code counts with it: 12 raised to 14 doesn't hold the
   17 steps of a scenario. **The result.** A limit raised not far enough
   is reported in 12 of 15 runs, up from 1. One raised far enough gets no
   finding in 15 runs, as before.
3. **The problem.** When a change altered a name without saying what it
   gets ("`agents/seo.yaml` (the hand-over)"), every demand about that
   name was set aside. **What we did.** Where a name is altered and gets
   nothing by name, we ask the model about the one tool a rule needs: does
   the change name this tool and give it? A yes counts only with the words
   that name the tool. **The result.** A tool that the change doesn't give
   is reported in 13 of 15 runs, up from 8, and "(the hand-over)" in 5 of
   5, up from 0.
4. **The problem.** On the real project, a rule that says what happens,
   but not who does it, was held against one agent of the workflow.
   **What we did.** The tool doesn't hold a lack against somebody the rule
   doesn't name, if someone else in the code has the means.
   **The result.** The test set didn't show the fault. On the change where
   we saw it, with all four repairs: a false finding in 0 of 16 runs, down
   from 3.

- **The result** for all four. Changes that should have no finding have
  one in 3 of 55 runs, up from 1. We changed one expected answer after a
  trial. The test set first said that the words "(the hand-over)" give the
  right to delegate. The authors of the real project count that hand-over
  as a reason why their change can't be built, so the answer became
  "not given". We had already seen how the new question answers on the
  real change, so this part isn't a blind test: with the answer as first
  written, two of the four repairs would miss their condition.
- **The lesson.** Each fault was a question that gave one answer for two
  different things. The question "is it altered?" covered both a name that
  the change talks about and one whose code it edits. It also covered both
  a limit with a new number and one without. Splitting the answer, and
  asking only about the one tool at stake, did more than any wording of
  the broad question.
- **Closed later.** What these four left: entries 63 to 65. What's left
  after those: experiments.md 9.36 and 9.39.

### 61. The real project from a fresh clone, with the code: four reasons in one run, three in the next

- **The problem.** The result a tester sees for the real project was made
  before the tool could look at the code. It found three of the authors'
  four reasons. The fourth, "publishing hands each page straight to
  translation", where only the orchestrator may delegate, isn't in any
  WHEN or THEN line, so the specs alone can't give it.
- **What we did.** We made a fresh clone of this repository and of the
  project, brought the catalog of the project's code up to date, and ran
  one command with `--catalog` for each of the four changes.
- **The result.** On the change that can't be built, the tool finds all
  four reasons: the two contracts on one function, the takedown without an
  approval, the batch of 60 pages against the limit of 40 steps, and the
  hand-over. The batch is also found against the code (four calls for each
  page). The hand-over is found against the code in every one of the 24
  parts: "publishing cannot delegate the work to translation (no means for
  it): only the orchestrator has the tool `route_to_agent`". The three
  changes that can be built get no finding at all, down from 3 false
  contradictions in the run before. Three of the nine findings on the
  change that can't be built are false: two contradictions and one finding
  against the code, each in 1 or 2 parts
  ([experiments/TestingAgents/README.md](experiments/TestingAgents/README.md)
  says what each is).
- **The lesson.** On a real case, the two halves of the tool cover for
  each other. The code shows what the specs can't (who may hand work to
  whom), and the reasons that are arithmetic or a contradiction between
  rules come out of the specs.
- **Still open.** Two runs give two reports. A second run of the same
  command found three of the four. The rule "nothing goes live or down in
  a plan without an approval" got 8 translations that split 3, 3 and 2, so
  it has no agreed translation, and the takedown without an approval isn't
  found. That rule gets an agreed translation in about 6 runs of 10 (entry
  66). The false finding against the code came back, but the two false
  contradictions didn't.

### 63. A list that says "only", words taken for code, a rule held against the one who is asked

After entry 60, three things were still wrong in the check against the
code. First came a new test set of 28 changes, with the condition set
before the test. Then one small repair for each.

1. **The problem.** A change to the herbarium says that the care
   assistant hands a sheet to the catalogue assistant, and says nothing
   about the code. In the code, only the front assistant hands work over.
   The model was shown "hands work over to catalogue: only front", and
   still answered that the change brings the hand-over, or that the code
   doesn't check it. **What we did.** The question about the code now also
   lists who passes no work on: "care hands work over to: none".
   **The result.** With this and the next repair, a forbidden hand-over is
   reported in 50 runs of 50, up from 36, and no run is lost. 13 of the 14
   runs gained come from the "none" line.
2. **The problem.** The model took words of a change for the part of the
   code it edits: "the insights agent now audits the section of the page
   in the same turn". **What we did.** A part of the code must now look
   like code: a file, a word that the change writes as code, a definition,
   a list of tools, a table, a setting or a mark. **The result.** We
   checked this repair alone, since it seemed to change nothing: a name is
   taken as altered in 1 run of 95, down from 5. In one of the 5, "the
   keeper writes the receipt itself, at the window" had made the receipt
   tool altered, and the keeper's missing tool wasn't reported.
3. **The problem.** The tool held "WHEN the keeper is asked to close the
   lock for the night [...] THEN the chamber is drained" against the
   keeper, who has no pump. The pumps drain it. **What we did.** What a
   rule demands is its text after THEN, and a name in its condition is the
   one who is asked. **The result.** The new set didn't show the fault. On
   the change where we saw it: a false finding in 2 runs of 15 before,
   none after.

- **The lesson.** The model read a list that says who may do a thing,
  "only front", as saying nothing about the others. Written out for the
  others, as "none", it got through. The model takes what's written, not
  what follows from it.
- **Closed later.** A scenario that goes over a limit its words don't
  name, next to a raised one: entry 64.

### 64. Showing every limit: the calls are counted against the one who makes them

- **The problem.** We ask the model what a rule counts against the limits
  of the code, and at first we showed it only the limits among the names
  the rule is about. But a scenario names what it's about, not the limits
  of whoever does it. "4 boats go up in one locking, and the ledger makes 4
  calls of each of three tools" names the boats and the ledger, and the
  ledger's 6 moves were never shown. The model counted the 4 boats against
  the raised limit of 4 boats, and never the ledger's 12 calls against its
  6 moves.
- **What we did.** First a new test set of 24 changes, with the condition
  set before the test. In half of them somebody makes more calls than
  their limit allows. In the other half every count fits, or a number
  counts nothing of a limit (a page that loads in 4500 ms). Then one small
  change: the question about the counts shows every limit of the code,
  with its number, for every rule.
- **The result.** A scenario over a limit its words don't name is reported
  in 52 runs of 60, up from 10. The 60 runs that should have no finding
  have none, before and after. On the real project the batch of up to 60
  pages against the 40 steps of a run is reported in 6 runs of 8, up from
  4, and the three changes that can be built still have no finding.
- **The lesson.** The model counts against what it's shown. Showing
  everything cost nothing we could measure: no new false finding, and a
  run takes just as long.
- **Closed later.** A count that only about half of the 8 answers make
  isn't kept: entry 65.
- **Still open.** In 4 runs of 10, "4 boats go through in one passage, in
  two lockings" is counted against the 3 boats that one locking takes:
  right about the scenario, wrong about why.

### 65. Asking again where too few answers count

- **The problem.** We ask 8 times what a rule counts against the limits of
  the code, and keep a count when more than half of the answers make it.
  Only about half count the calls against the moves of whoever makes them.
  For "WHEN the chamber is full and 6 boats wait below the lock THEN the
  keeper makes 6 successful calls of `set_light`", 3 of 8 answers counted
  the 6 calls against the keeper's 5 moves. The count wasn't kept, so the
  scenario was found in 2 runs of 5.
- **What we did.** First a new test set of 24 changes, of the two kinds in
  entry 64, with the condition set before the test. Then one more
  question. Where a count that too few answers make would leave the rule
  impossible to obey, we ask once more, and keep the count if more than
  half of the new answers make it. It's the first question again, with
  every limit shown and one more sentence: "Above all: does the
  requirement make anything happen that the keeper's moves count?"
- **The result.** On the new set such a scenario is found, resting on the
  right limit, in 58 runs of 60, up from 49. Of the 60 runs that should
  have no finding, 4 now have one (before: none). Three of the 4 are a
  toll: the change raises the toll to 12, three boats pay it, and when
  asked "above all" about the toll, most answers counted the 36 against
  the 12. On the real project the batch of up to 60 pages against the
  steps is found in 8 runs of 8, up from 6, and the three changes that can
  be built still have no finding.
- **The lesson.** You can help the vote of 8 answers where its minority
  would matter: one more question that names the limit makes most answers
  look at it. But the model finds something to count for any number it's
  pointed at, even a price.
- **Still open.** A number that counts no calls, such as the toll, can
  draw a count once the question names it (experiments.md 9.39). The open
  point of entry 64 still stands.

---

## I. What a check costs

### 66. Four answers instead of eight: what a check costs, and what it finds

- **The problem.** Whatever the tool decides by counting, it asks for 8
  times: it translates a rule 8 times, assumes a fact when most of 8
  answers state it, and so on. Nobody had measured what the 8 cost, or
  whether 4 would do.
- **What we did.** One setting, `--samples`, now sets every such count.
  Then we ran every test set twice with the same code, once with 8 answers
  and once with 4: 1,056 runs each.
- **The result.** With 4 answers the model writes 46% fewer tokens (41
  million instead of 76), and the runs take 36% less time. Of 544 planted
  problems, 489 are found with 4 answers and 491 with 8. Of 314 runs that
  should find nothing, 12 find something with 4 answers and 8 with 8. Two
  runs with 8 answers differ that much too. Two things do change, counted
  over 8,740 rules:
  1. Fewer rules are left without an agreed translation, because eight
     translations of a rule scatter further than four: 278 such rules with
     4 answers, 356 with 8. The rules that 4 answers keep are mostly ones
     the model writes differently each time, and four translations of such
     a rule often look like two readings. So with 4 answers the real
     changes get 130 contradictions that nobody planted, and with 8 they
     get 110. On the real project, the rule of entry 61 had no agreed translation with
     8 answers (they split 4, 2 and 2) and had one with 4 (3 and 1), so all
     four reasons were found instead of three. That's chance: this rule
     gets an agreed translation in about 6 runs of 10 with either number.
  2. The tool asks the author about more rules that are clear. A rule is
     reported as ambiguous when its translation gets at most half of the
     answers about another reading, and 2 of 4 comes up more often than 4
     of 8. So 443 rules are reported as ambiguous with 4 answers, and 284
     with 8. "WHEN the user resolves a conflict THEN the client deletes the
     version that was not chosen AND marks the file as synced" got 8 of 8
     answers for its translation, and 2 of 4.
- **The lesson.** The second four answers buy little in what's found. They
  buy a sharper test of whether a rule is translated the same way each
  time, and steadier questions to the author. 8 stays the default, since
  we measured everything with it. `--samples 4` is the cheaper way to run a
  check.
- **Still open.** Each number comes from one run of each spec. We haven't
  tried whether 4 finds as much as 8 over five runs, or whether a rule
  without an agreed translation among 8 should be checked in its most
  frequent reading (E57).

### 70. A large check waited for every part in turn

- **The problem.** A project too large for one document is checked in parts,
  and the solver took one part after the other. On mas-pipeline one check
  spent 17 hours there, and three never gave a report (entry 69).
- **An example.** `add-memory-injection-link` has 58 parts of about 104
  scenarios each. Its slowest part takes 70 minutes in the solver, and all
  of them one after the other 1,003.
- **What we did.** Each part was already checked by itself. So the solver
  now takes several at the same time, each in a process of its own:
  `--jobs N`, 4 unless you say otherwise.
- **The result.** We solved the 21 saved full checks of mas-pipeline again
  from their saved parts, 48 parts at a time. Each gives exactly its saved
  findings, 7,126 in all, and the 1,003 minutes become 73 (T89). Then we ran
  the three checks without a report once more. One has its report after 10
  hours, and one after 37.5, past the 36 hours we'd set (E63).
- **Still open.** A check now waits for its slowest part, and more
  processors don't shorten that one. The third of those checks was stopped
  at 36 hours: one of its 58 parts would take about 13 days. The solver
  searches every group of up to three rules of a part, and does it again for
  each rule with a second reading: for that part a round of about 16 hours,
  20 times. And a part's length doesn't tell its time. In the second check a
  round takes 11 seconds for a part of 138 rules, and 143 minutes for one of
  137 (E63).

---

## J. Not solved

What the tool still can't do is in one list: section 9 of
[experiments.md](experiments.md), each limit with an example and its size.
The entries here that end in "Still open" tell the same limits at length.
