# Research issues, with examples

This is the list of problems we ran into while building speccheck, written
for a paper or a talk. Each entry has the same five parts:

- **The problem**, in one or two sentences.
- **An example**, taken from a real run.
- **What we did.**
- **The result**, with numbers.
- **Still open**, if something is. Where a later entry repaired it, the
  line says **Closed later**, and names the entry.

Some entries add **why**, **how large it is**, **what it cost** or **the
lesson**. An entry with several faults has one numbered item for each. A
missing number is an entry that was taken out.

Three words are used all through:

- A **rule** is one requirement of a spec: "WHEN this happens THEN the
  system does that".
- The **model** is the language model. It first lists names for the things
  that a spec speaks of, and then writes each rule as a formula over these
  names.
- The **solver** is Z3. It gets the formulas and proves that two rules
  contradict each other, or that no rule covers a case. It never guesses.
  It shows a contradiction as a *situation*: a case in which both rules
  apply and cannot both be obeyed.

The solver is always right about the formulas. The formulas come from the
model, and the model makes mistakes. Almost every issue below is one kind of
such a mistake.

How the results are counted:

- In most specs that we test on, we *planted* a contradiction or a gap, so
  the right answer is known. A *clean* spec has nothing planted: whatever
  the tool reports there is false.
- "Found in 12 of 12 runs" means: the same spec was checked 12 times, and
  the tool found the planted contradiction every time. "34 of 36, where
  27" means: 34 with the repair and 27 without it, on the same specs.
- Two real projects are used. "The real changes" are changes to the
  OpenSpec tool's own specs; a *change* is a proposal that adds, alters or
  removes rules of specs that exist. There nobody knows the right answer:
  we count the contradictions "that nobody planted", and entry 22 shows why
  fewer is better. "The real project" is an agent system (section F).
- Before a repair is tried on a new test set, we write down what it has to
  reach there: *the condition set before the test*. An entry says so when
  that condition was not met.

The code in brackets at the end of an entry (E18, T39, ...) is the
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
  translations disagree, we have two meanings. If they agree, the model is
  asked what else the words could mean; the solver finds the case where the
  two meanings differ (6 attempts), and the model is asked 8 times which
  meaning the words support there. If neither wins, the tool asks the
  author: "exactly 5, or 5 or more?"
- **The result.** About half of the ambiguities we planted are found: 14 to
  20 of 36 on most test sets.
- **Still open.** Half are missed. The model is confident about readings
  that a person would ask about.

### 3. The translations differ only in the names they use

- **The problem.** On real specs the 8 translations of a rule often mean the
  same thing but use different names, so they look like a disagreement.
- **Example.** "Display success message with archived name and list of
  updated specs": three translations say `success_message_displayed`, two
  say that and `spec_summary_displayed`.
- **What we did.** Such translations vote. The rule is kept with what more
  than half of them say.
- **The result.** On the real changes, in two runs, the rules of no use to
  the checks (entry 19) went from 54% and 62% to 28% and 36% (E26).
- **Still open.** A voted rule can say less than its words: here the list of
  specs is not in the formula.

### 4. There is no name for what a rule demands

- **The problem.** The model first lists the names (symbols) for a whole
  document. For a long document it leaves some out, and a rule then demands
  nothing.
- **Example.** "WHEN file write fails THEN let the error bubble up naturally
  with file path" became `file_write_failed => true`.
- **What we did.** Such rules are read a second time, alone, and the model
  is told that a name is missing. Here it added `error_bubbles_up_with_path`.
- **The result.** On long documents 5 to 17 rules in a hundred are of use
  again. On the test set chosen for it, it did little: in two runs 16% and
  14% of the rules are of no use, where 17% and 16%. The condition set
  before the test was not met; the second read is kept because it never
  makes a run worse (E27). On the real project one rule in ten demands
  nothing after the first read (236 of 2,384), and the second read repairs
  202 of them. No real finding has come from those rules so far (T68).

### 5. A finding exists only because of the meaning that was picked

- **The problem.** Until the author answers, the tool works with one meaning
  of an ambiguous rule. Some findings exist only with that meaning.
- **Example.** "WHEN a customer enters a wrong PIN for the third time THEN
  lock the account." Read as "exactly the third time", nothing covers the
  fourth wrong PIN: a gap. Read as "three or more", there is no gap.
- **What we did.** Each ambiguous rule is tried once more with its other
  meaning, by the solver alone. A finding that goes away says so in its
  title: "Gap (depends on the reading of R4)" (T15).

---

## B. Two rules say opposite things in different words

### 6. "Grant access" and "deny access" are two unrelated names

- **The problem.** The solver sees names, not words. Two names for opposite
  things can both be true for it.
- **Example.** "A correct password: grant access" and "a locked account:
  deny access". A correct password for a locked account? The solver sees no
  problem: `access_granted` and `access_denied` are both true.
- **What we did.** The model is asked 8 times which facts hold "purely
  because of what the names mean". A fact that more than half of the
  answers support is kept as an *assumed fact*: "access cannot be both
  granted and denied".
- **The result.** With that fact the solver proves the contradiction. These
  facts carry a large part of all results: without them one test set gives
  10 of 21 found, with them 15 (E8).

### 7. A wrong fact hid a real contradiction

- **The problem.** The assumed facts of entry 6 are guesses. When they were
  taken as true, a wrong fact with 7 of 8 votes made the situation of a
  real contradiction "impossible", and the contradiction was not reported.
- **Example.** "An order cannot be both fulfilled and canceled" is a rule
  of a business, not the meaning of two names. On an order spec it won the
  vote in 17 of 30 runs.
- **What we did.** A fact may now only add findings. The solver searches
  twice: with the rules alone, and with the facts added. What the first
  search finds is never taken away. A finding that needs a fact says "if
  the assumed facts hold" and quotes the fact, so the reader can judge it.
- **The result.** In 240 runs no fact took a finding away, and wrong facts
  were kept in many of them (E2).

### 8. A rule uses a name that no other rule uses

- **The problem.** Then nothing can contradict it.
- **Example.** From the Kiro blog, a post about checking requirements:
  "remove the Property record from the Platform" and "retain Property
  records in the database for audit". The model wrote
  `property_record_removed` and `property_record_retained_in_db`: removed
  and retained at once is fine for the solver.
- **What we did.** The rule is translated again, and this time the model may
  only use the names of the other rules. 8 of 8 answers said "not retained
  in the database". That sentence, a *link*, is tested once more before it
  is used.
- **The result.** The blog's contradiction is found: in 8 of 8 runs when
  this was built (E5), and in 3 of the last 3 (T11).

### 9. Opposite outcomes that no fact connected

- **The problem.** The open question of entry 6 often leaves out the pair
  that matters.
- **Example.** "Take the price from the balance" became `payment_taken`,
  "refuse all payments" became `payment_refused`. No fact connected them,
  and the contradiction was missed in 3 of 3 runs.
- **What we did.** For every two rules that can apply together, the model is
  asked directly, 8 times: "can these two outcomes both be true?"
- **The result.** On a test set where every contradiction is said in other
  words: 34 of 36 found, 27 without the question (E18).
- **Closed later, in part.** The question also adds contradictions that
  nobody planted: 3 of 18 clean specs got one, none without it. Entry 30
  makes the question stricter, and entries 39 and 41 mark such findings as
  doubtful.

### 10. "Delete it" against "keep it for seven years"

- **The problem.** One rule is about a thing, the other became a number.
- **Example.** "Delete the listing" became `listing_deleted`. "Keep every
  listing for seven years" became `listing_retention_years = 7`. Nothing
  connects a yes/no fact about a listing with a number of years.
- **The result.** The question of entry 9 finds such a pair in 2 of the 5
  runs that had missed one, and in none of the 3 about this listing (T22).
- **Still open.** The stricter question of entry 30 loses one more: the
  model now says that a number of years and a deletion are two things.

---

## C. A finding is proven, but it is not real

### 11. Two things happen at the same moment

- **The problem.** For the solver a situation is one snapshot, and two
  events can be in it. Rules are written for one event at a time.
- **Example.** "A visitor signs up: send no email" and "a subscriber changes
  the address: send a confirmation". Both at the same instant: an email and
  no email.
- **What we did.** The model names the event each rule reacts to. A
  contradiction between rules that react to two different events is marked
  *doubtful*. It stays in the report.
- **The result.** On two test sets every doubtful contradiction was false
  (E8, E9).
- **Still open.** A state taken for an event ("WHEN a member is suspended")
  marks a real contradiction too (E10).

### 12. A situation that cannot happen

- **The problem.** The solver lets two conditions be true together that
  exclude each other by their meaning.
- **Example.** In a real spec: "WHEN agent reads tasks.md AND incomplete
  tasks are found THEN display warning" and "WHEN tasks.md does not exist
  THEN proceed without warning". The solver's situation: the file is read,
  and it does not exist.
- **What we did.** For two rules that contradict each other, the model is
  asked 8 times whether their two conditions can be true together. Here 6
  of 8 said no: "a file cannot be read if it does not exist". The finding
  is marked doubtful, with that sentence.
- **The result.** On specs of ours built for this: clean specs with a
  contradiction 0 of 18, against 11 without the question. On the real
  changes: 56 contradictions that nobody planted, against 63 (E28).
- **Still open.** It also doubts a real one. In the order spec of the Kiro
  blog, "an order is submitted and inventory is available: fulfill it"
  contradicts "an order is canceled and refunded: do not fulfill it". The
  model holds that a canceled order cannot be a submitted order.

### 13. A general rule against its own exception

- **The problem.** Real specs are written as "the general case" plus "the
  special case". The solver reports the pair as a contradiction.
- **Example.** "`createChange(...)` is called: create the directory" and
  "... and the directory already exists: throw an error".
- **What we did.** The solver proves that one rule applies only where the
  other does. The title then says so: "R2 is a special case of R1". It is a
  remark, not a doubt.
- **The result.** On the real changes the remark is on 22 of 56
  contradictions that nobody planted (T35).

### 14. A case that no rule covers, which is not a real gap

- **The problem.** Almost every spec has the gap "nothing happens at all".
  And two names for "free" and "taken" let a slot be neither.
- **Example.** A laundry spec has a rule for "the slot is free" and one for
  "the slot is taken". The model made two names; for the solver a slot can
  be neither, so a booking of such a slot is a gap.
- **What we did.** The gap in which no event happens is marked as such. A
  gap that the assumed facts exclude is marked doubtful.
- **The result.** 71 of 72 planted gaps found.
- **Still open.** A clean spec still gets a false gap: 13 of 54 clean runs
  had one, and the mark caught 2 of them (T20, E16).

---

## D. Checking a change against specs that exist

### 16. A change that contradicts an existing rule

- **The problem.** Neither the specs nor the change has a contradiction by
  itself.
- **Example.** The specs: "at 5 failed attempts the account is locked". The
  change adds: "an administrator's account is not locked".
- **What we did.** The tool applies the change to the specs, checks the
  whole, and shows only the findings that involve a rule of the change.
- **The result.** All 36 planted contradictions and all 36 planted gaps
  found (E17).

### 17. A change removes a rule, and a case is left open

- **Example.** A change drops the rule for "a visitor who is not on the
  patient's list".
- **What we did.** The removed rule stays in the document under a label of
  its own, so that it gets the same names. For each one the solver is asked
  whether its case is still covered.
- **The result.** The gap is reported as "opened by removing X1" in 18 of 18
  runs (E19).

---

## E. Real specs are harder than the ones we wrote

### 19. Half of the real rules were of no use to the checks

- **The problem.** A real rule demands two or three things. The list of
  names does not fit it.
- **Example.** On 16 of the real changes, 147 of 366 rules got no agreed
  translation, and 45 more were accepted with a translation that demands
  nothing. Both kinds are of no use to the checks. On our own specs that
  is about 3%.
- **What we did.** Entries 3 and 4, and a rule that demands nothing is now
  reported as "Not checked".
- **The result.** Now one real rule in six to one in four is of no use, the
  more the longer the document (E23 to E27).

### 20. A value that is not a word stopped the run

- **Example.** The status `timed out`, the status 201, the folder `.claude`.
- **What we did.** The code repairs such names (`timed_out`,
  `answer_status_201`). No prompt changed.
- **The result.** 48 of 48 runs finish, where only 7 did (E25).

### 22. On real specs, most contradictions that nobody planted are not real

- **The problem.** A real spec gets contradictions that nobody planted, and
  nobody knows the right answer.
- **What we did.** We read 20 of the 40 that 13 real specs got in one run.
- **The result.** None of the 20 is a real contradiction. 12 are made by
  the tool (8 of them in a situation that cannot happen: the example of
  entry 12 is one), 7 set a general rule against its exception (the
  example of entry 13 is one), 1 is a fair question to the author. The 20
  were read by an AI assistant, not by a person (T32).

---

## F. Specs about an agent that calls tools

The real project is an agent system,
[TestingTheAgents](https://github.com/unibuc-cs/TestingTheAgents): 33 spec
files, 472 scenarios (one scenario is one rule), four open changes. Its
authors say that three changes can be built and one cannot, for four
reasons: two contracts on one function that exclude each other; a page
taken down without an approval; a batch of 60 pages against the 40 steps
that a run may take; and a hand-over of work (a delegation) from one
specialist agent to another, where only the orchestrator may delegate.

A right report has these four on that change and nothing on the three
others. The counts on this project in two entries cannot be set side by
side: each is from another run, and two runs differ (entry 34). The
entries are in the order in which the project showed the problems; 31, 34,
38 and 40 hold for any large spec.

### 23. The rules are about a whole run, not about one moment

- **Example.** "WHEN a call of `ship_parcel` succeeds in a run with a plan
  THEN an earlier call of `request_signoff` in the run was approved" and
  "WHEN an express request is handled in a run THEN `request_signoff` is
  not called in the run". Two different events, both in one run.
- **The problem.** By entry 11 this real contradiction was marked doubtful,
  as two events at one moment: found in 12 of 12 runs, marked in all 12.
- **What we did.** An option, `--whole-run`, says that a situation is a
  whole run.
- **The result.** 12 of 12 found and not doubtful (E29).

### 24. Examples were read as rules

- **Example.** Three examples of one request: "the parcel was delivered",
  "the parcel is still in the warehouse", "the customer cancels". Read as
  rules for all cases, the second and third contradict each other for a
  parcel in the warehouse whose customer cancels. Neither example says
  that.
- **What we did.** An option, `--examples`, says which scenarios are
  examples. A contradiction with an example is marked doubtful unless the
  example's own case is the whole situation.
- **The result.** Changes that only add examples: a contradiction in 6 of
  12 runs before, 0 after. Then the real project showed a case we had not
  thought of, an example and a variant of it, reported in 21 of 32 parts
  (entry 26). After a second repair: 3 of 12 before, 0 of 12 after (E29,
  E30).

### 25. A setting named like another setting

- **Example.** `shipping.max_parcels` is 20. A change adds
  `shipping.max_batch_parcels` is 50. The model's link (entry 8) said that
  the first setting must be 50.
- **What we did.** A link that only moves a demand to another name is asked
  about once more, with both names in view.
- **The result.** A false contradiction in 11 of 12 runs before, 0 after
  (E29).

### 26. The project is too large to read at once

- **The problem.** The tool had been tried on documents of up to 100
  scenarios, and one answer of the model has room for about 140. The
  project has 472.
- **What we did.** A change is checked in parts. A part is one document:
  one spec file that the change does not touch, together with the files
  that it does touch. The change that cannot be built has 24 parts, one for
  each spec file of the application. The rules of a change are in every
  part, so a finding among them says in how many parts it was found, and a
  count of rules over all parts (entries 4 and 36) is larger than the
  project.
- **The result.** The two contracts on one function are "found in 16 of 24
  parts". Nothing else is found in more than 3 parts. That count separates
  the change that cannot be built from the three that can; the number of
  contradictions in a report does not (T38, T41).
- **Still open.** A contradiction that needs rules of three spec files is
  not found: no part holds all three. (Entry 27 is about three rules in
  one part.)

### 27. A contradiction that needs three rules

- **The problem.** No two of the rules contradict each other. One
  statement is missing between them, and nobody wrote it down.
- **Example.** "WHEN a check-in succeeds in a run with a plan THEN an
  earlier call of `ask_manager` was approved." "WHEN a call of `ask_manager`
  is made THEN the run is not a late-arrival run." A late arrival is
  checked in: the first rule demands an approval, the second forbids the
  call. But the second rule applies only when the call is made, and nothing
  says that an approved call is a call that was made.
- **What we did.** The model is asked: where the first rule applies and is
  obeyed, must the call have been made? 8 of 8 said yes. With that the
  solver proves the contradiction.
- **The result.** Found in 12 of 12 runs, and in 2 without the question. On
  the real project the takedown without an approval is now reported (E31,
  T40).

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
- **The result.** 0 of 8 say yes now. A false contradiction in 6 of 12 runs
  before, 0 of 12 after. On the real project that question now adds 2
  contradictions over four changes, where it added 7 (6 of them false)
  (T43, E32, T44).
- **The lesson.** Read the model's reasons before choosing the repair.

### 29. A rule about two calls stopped the run

- **Example.** "WHEN a call of `order_lenses` or `order_frame` is made THEN
  the run writes an audit entry." The model listed this rule twice, with
  the same words: once for each call.
- **The problem.** Our format has room for one event per rule, and this
  rule reacts to either of two. The tool tells the rules of a change from
  the others by their labels, and stopped at two rules with one label: 11
  of 36 runs.
- **What we did.** Such copies are now one rule. No prompt changed.
- **The result.** 36 of 36 runs finish, where 25 did. Planted
  contradictions found in 23 of 24 runs, where 14 (T45, E33).

### 30. The model guesses how the system works

- **The problem.** The question of entry 9, "can these two outcomes both be
  true?", is answered "no" too often on the real project.
- **Example.** One rule demands that a request is refused and that nothing
  is written to the audit log. The model: impossible, because "a refused
  request generates an audit event". Nobody wrote that. A second shape: a
  limit of 40 tool calls, and "no tool was called": the model says a run
  cannot have zero calls if the maximum is 40. These are two different
  things.
- **How large it is.** In the reports of the four changes, 9 of the 18
  contradictions that are not doubtful rest on such an answer (T46).
- **What we did.** The question now says what does not count: how a system
  usually works, and two statements that can be about two different
  things.
- **The result.** On the real project all 9 are gone, and the two real
  reasons that were found are still there. On 12 new examples of ours:
  the 4 real contradictions are found in 12 of 12 runs before and after;
  the 8 that only look like one are reported in 5 of 24 runs before, 3
  after (T47, E34).
- **What it cost.** On an older test set one planted contradiction is no
  longer found, of the kind of entry 10: "delete the payslips" against
  "keep every payslip for ten years". The condition set before the test,
  "nothing may be lost", was not met; we kept the change because it gains
  more than it loses.
- **Still open.** A link of entry 8 can be the same kind of guess: "every
  batch is listed as turned" became "if the cellar is closed, the turning
  tool must have been called".

### 31. The same question, asked twice, gives two answers

- **The problem.** Every question is asked 8 times and the majority
  decides. We had assumed that a second round of 8 gives the same majority.
- **Example.** The question of entry 27: "where this rule applies and is
  obeyed, must the call have been made?" The right answer is yes. Asked
  once: 8 of 8 yes. Asked again on the same run, with the same words: 3 of
  8.
- **Why.** The model's own reasons show it. The question says "take a
  situation in which the requirement applies". Some answers read that as
  "any run of a system that has this rule", also a run in which the rule's
  condition is not met, and then say no: "if the call does not succeed, the
  requirement imposes no constraints". One answer says in so many words:
  "This phrasing is ambiguous."
- **How large it is.** In one round, a real contradiction was not found in
  2 of 12 runs for that reason (T47).
- **What we did.** The question now says which situations count: those in
  which the WHEN part of the rule is true.
- **The result.** On 16 new examples the question was asked three times on
  every run. 39 of the 46 statements asked about get the same majority all
  three times, where 22. The planted contradictions are found 60 times of
  72, where 58; on three earlier sets 182 of 183, where 177. No false one
  added (T48, E35).
- **The lesson.** Ask a question twice before trusting its majority.

### 32. A right answer, written down in the wrong form

- **The problem.** The clearer question of entry 31 made the model answer
  one kind of case rightly for the first time, and our code then drew a
  wrong conclusion from the right answer.
- **Example.** A rule begins "WHEN an approval request is refused ...".
  Question: must a request have been made? The model, rightly: yes. Our
  code wrote that down as "where this rule is *obeyed*, a request was
  made". Another rule says "in an emergency run no approval request is
  made". An emergency run in which a request is refused simply breaks that
  second rule. But the fact was tied to the first rule being obeyed, so the
  solver could see that a request was made only through that rule, and
  reported the two rules as contradicting each other: 2 more false
  contradictions on the real project.
- **What we did.** The model now also says whether the statement follows
  from the rule's WHEN part alone or from what the rule demands, and the
  fact is written accordingly.
- **The result.** The 2 false contradictions are gone. The four reports of
  the real project have 9 contradictions in all, with the two real reasons
  among them (T48).
- **The lesson.** A better answer from the model can break code that relied
  on the worse one. Check the real project after every change to a
  question, not only the test sets.

### 33. In a spec about whole runs, a name is still described as a moment

- **The problem.** When the model lists the names, it describes each as a
  fact about one moment. For a spec about whole runs that is the wrong
  tense.
- **Example.** The name `ask_astronomer_made` got the description "a call
  to ask_astronomer is being made". Question: if an earlier call was
  approved, must this be true? The model: no, "a past approved call does
  not imply that a call is currently in progress". So the chain of entry 27
  is not found.
- **How large it is.** Common: 82 of 771 names in the runs of one test
  set, in 35 of 48 runs. And it decides the answer: with "has been made in
  the run" the same question gets 8 of 8 "yes" (T49).
- **Why.** The instruction for listing the names says that they "describe
  one snapshot of the system: what is the case or is happening". For specs
  about whole runs we had told the later questions that a situation is a
  run, but not this first stage.
- **What we did.** For such specs the instruction now says that every name
  is a fact about the run as a whole, one that stays true once it has
  happened: "a letter was sent in the run", not "a letter is being sent".
- **The result.** On 16 new examples: names described as a moment 0 of
  723, where 85 of 752. Contradictions that need three rules found in 12 of
  12 runs, where 3; all 9 misses had this one cause. Nothing else changed.
  And 11 of the 12 are now proven by the solver directly, without the
  extra question of entry 27 (E36).
- **The lesson.** When an option changes what a situation is, every stage
  of the tool must be told, the first one above all: all later stages read
  what it wrote.

### 34. Two runs on the same specs give two different reports

- **The problem.** The model does not pick the same names and formulas
  twice. On a large project that changes a good part of the report.
- **Example.** The real project was translated from scratch three times.
  With the same questions each time, its four reports show 14, 9 and 14
  contradictions in all. Only two findings are in all three: the two
  contracts on one function, and the takedown without an approval. They
  are the two real reasons that were found then.
- **What we did.** The count of parts of entry 26 answers it: the rules of
  a change are translated once for each part, so a finding that many
  parts have does not hang on one translation. The two contracts are
  found in 16, 16 and 14 of 24 parts in the three runs, and nothing else
  among the rules of a change in more than 2. The takedown needs a rule of
  another spec file, so only the part that holds that file can find it.
- **The lesson.** For a large spec, trust what comes back, not what shows
  up once. The count of parts is the tool's way of saying so (T51).

### 35. An example that seems to break a rule, and does not

- **The problem.** An example was set against a rule in a situation that
  the example does not describe.
- **Example.** A rule: "WHEN any call of the takedown tool is made THEN it
  never succeeds for a protected page." An example: an editor asks to take
  a page down, and the takedown is refused. The two agree. But the tool
  reported a contradiction between them "in a run in which a takedown
  succeeded". That run is not the example's: it comes from a third rule
  that starts with "WHEN a takedown succeeds".
- **Why.** The tool asked one thing about an example: does its case make
  the rule apply (entry 24)? Here it does, the takedown tool is called. It
  did not ask whether the example's case breaks the rule.
- **What we did.** A second question, answered by the solver alone: can
  the example's own case be true with the rule obeyed? If yes, the
  contradiction needs more than the example says and is marked doubtful.
- **The result.** On 20 new test changes, 60 runs: changes that should give
  no contradiction had one in 8 of 36 runs, now in 1. On the real project
  the four reports go from 14 to 12 contradictions (E37, T54). One change
  there had 6 contradictions with an example. They had three causes;
  entries 36 and 37 are the other two.
- **What it cost.** The condition set before the test was that no planted
  contradiction is lost. One was: 20 of 24 found, where 21. We kept the
  change: seven false contradictions fewer, for one that is now marked
  doubtful.

### 36. The model writes "false" when it has no word for what a rule demands

- **The problem.** A rule demands something that none of the names stands
  for. The model does not say so. It writes the demand as "false". Such a
  rule contradicts every rule that makes its condition true. And it hides
  contradictions: a situation that one rule alone forbids is never
  reported as a contradiction, so nothing is reported where such a rule
  applies. One rule "IF true THEN false" silenced a whole part.
- **Example.** "WHEN a takedown succeeds THEN the page was live at the start
  of the run." There was no name for "was live at the start", and 7 of 7
  translations said: IF a takedown succeeded THEN false. To the solver
  that reads "a takedown never succeeds", and every example in which a
  page is taken down contradicts it. A second form: one name for two
  things. "Page A exists and page B does not" became "the page exists and
  the page does not exist".
- **How large it is.** 27 to 42 of about 3,250 rules in each of the first
  three runs of the real project. 11 of 7,049 on the real changes. 2 of
  36,708 on the specs we wrote ourselves: our own test sets do not show it.
- **What we did.** Such a rule lacks a name, so it is read a second time
  as in entry 4: alone, and the model is told that a name is missing. The
  tool takes the new translation only if the eight new answers agree and
  the result can be obeyed. Otherwise the rule stays as it was, so a rule
  that was right as "... THEN false" loses nothing.
- **The result.** In a new run of the real project 66 such rules were read
  again, and 42 took a new translation. "Only live pages are taken down"
  now has a name for the state of the page at the start, in every part.
  The four reports have 10 contradictions, where the run before had 12. On
  a new test set 7 of 9 were repaired, and 35 of 36 planted contradictions
  were found, where 33 (E39, T57).
- **Still open.** For about a third of these rules the model offers no new
  name, among them the ones that are wrong because one name stands for two
  things ("the page" for page A and for page B).

### 37. A finding that depends on how one unclear rule is read

- **The problem.** The problem of entry 5, on the real project. When the
  translations of a rule disagree, the tool reports the rule as ambiguous
  and goes on with the reading that most of them chose. A contradiction
  found with that reading may not exist with the other one.
- **Example.** "It never succeeds for a protected page": 5 of 8
  translations dropped "for a protected page". With that reading an
  example in which a page is taken down contradicts the rule. With the
  other reading it does not.
- **The result.** The report says so under each such finding, and the
  summary of a project counts them apart: 3 of the 12 contradictions of
  one run of the real project, neither of the two real ones among them.

### 38. Questions that were silently left out

- **The problem.** Three of the questions to the model were asked for
  pairs of rules (two more came later, entries 39 and 41). Each stopped
  after 40 questions for a document. In a spec of six rules that never
  matters. In a large project it does, and nothing in the report said so.
- **Example.** One part of the real project has 26 rules, and 200 pairs of
  rules whose outcomes could exclude each other. 40 were asked about, the
  first ones in the document. For the question "does what this rule
  demands make that rule apply?", one question in three was never asked.
  Whether a contradiction of three rules is found then depends on where
  its rule stands.
- **What we did.** The limit is 200 now for every question about two
  rules except one: "can these two outcomes both be true" stays at 40. The
  report says how many questions a limit left out.
- **The result.** With today's code a limit of 200 finds 34 of 36 planted
  contradictions, where 32 with 40. A change that adds a whole workflow
  has more than 40 pairs with its own rules: the question that was needed
  was number 63 in one run and 104 in the other (T68). When the limit was
  raised, the condition set before the test was not met: 33 of 36 either
  way, and two more contradictions that nobody planted (E38, T55).
- **The lesson.** The questions about a change are asked first, so what a
  small change breaks is inside the first 40 already; a large change needs
  more. And more questions to the model mean more wrong answers as well as
  more right ones.

### 39. "The agent making it": one name for many calls

- **The problem.** In one run an agent makes many calls. A rule about
  one of them was written with a name that does not say which call.
- **Example.** "WHEN a call of fill_batch is made THEN the agent making it is
  the bottling agent" became: a call of fill_batch was made, so "the agent
  is the bottling agent". "WHEN a call of open_weekend_shift is made THEN
  the agent making it is the weekend agent" became: "the agent is the
  weekend agent". One agent cannot be both, so the solver proves a
  contradiction in every run with both calls. Nobody meant one.
- **How large it is.** In a test set where every spec file has such a rule:
  90 false contradictions in 45 runs, every change in every run. On the
  real project: the token of one call against the token of another, and one
  finding that looked like a real reason and was not.
- **What we did.** When two rules contradict each other and have each a
  condition of its own, the model is shown the words of both and asked:
  which thing is each demand about, and is it the same thing? If most of
  8 answers say "different", the finding is marked doubtful.
- **The result.** On 16 new test changes, 48 runs: changes that should give
  no contradiction had one in 13 of 24 runs, now in none. The planted ones
  are found as before, 14 of 24. On the real project the four reports go
  from 10 contradictions to 7, and the 3 on the change that cannot be built
  are exactly the two real reasons (E40, T62).
- **Still open.** 10 of the 24 planted ones are missed either way: "the call
  carries the token of the cashier" and "... of the night warden". Half of
  the model's answers say that a call can carry two tokens. The words do
  not say "only".

### 40. The solver had a choice, and nobody was making it

- **The problem.** When a contradiction has two explanations, the solver
  names one of them. Which one depends on what it was asked before. So a
  change that only makes the code faster can change a report.
- **Example.** A real spec has three rules about one command. R3: "show
  with no arguments: the interactive prompt is shown". R4: "show with no
  arguments, and the terminal is not interactive: no prompt, a hint". R14:
  "spec show with no id, and the terminal is not interactive: no prompt, an
  error". Where R3 and R14 both apply, R3 cannot be obeyed together with
  R14. R4 applies there too, and R3 cannot be obeyed together with R4
  either. Both pairs are a right answer. The code as it was got "R3 and R4"
  from the solver, which the report had already. A faster version of the
  same code got "R3 and R14": one contradiction more in the report, from
  the same formulas.
- **How large it is.** We made the search for contradictions 8 times
  faster. On 50 saved runs the findings were the same; on 287, 10 differed.
- **What we did.** The many quick questions of the faster search are now
  put to a solver of their own, so the solver that explains a
  contradiction is asked less.
- **The result.** The difference is smaller, and it is not gone. Of the
  8,954 different translations in our saved runs, 8,749 give the same
  findings to the letter with the old code and the new. In 191 the
  example shown or the assumed fact named as the reason is another one. In
  14 something that we count differs, in 3 of them by one contradiction.
  The four reports of the real project have the same counts (T63).
- **Still open.** The choice is still the solver's. It could be ours: name
  the rules that the situation was built from, where they are an
  explanation. That changes what some saved runs report, so it needs a
  test set of its own.

### 41. A formula that says more than the words of its rule

- **The problem.** The solver compares formulas. A formula can drop a
  condition of its rule and so demand more than the words do. Two rules
  then contradict each other as formulas and not as they were written.
  (Entry 37 is about a rule whose translations disagree; this holds for
  any rule.)
- **Example.** "WHEN any call of release_load is made THEN it never
  succeeds for a load that is marked for rewash" was written as "a call of
  release_load never succeeds". An example says that load l3 is released
  and load l7, which is marked, is not. The two then contradict each
  other: l3 is released, and no release succeeds. The words do not: l3 is
  not marked.
- **What we did.** For a contradiction of two rules that is found, the
  model gets the two rules as they were written and the situation. It
  first writes down what has to happen for each rule to be obeyed, and
  then says whether the two contradict each other. If most of 8 answers
  say they do not, the finding is marked doubtful. It stays in the report.
- **The result.** On saved runs with known answers: none of 362 planted
  contradictions is doubted, and 93 of 372 false ones are, among them 11
  of 13 on our sets about an agent that calls tools and 45 of 186 on the
  real changes. On a new test set: 57 of 60 planted ones found with and
  without the mark, so the check costs nothing there, and its one false
  contradiction is doubted. On the real project the two real reasons
  stay, and the false contradictions on the three changes that can be
  built go from 4 to 2 (T69, E42).
- **Still open.** A contradiction of three rules is not asked about. And
  where a contradiction rests on a guess about how a system works, the
  model makes the same guess when it reads the words.

### 42. Numbers that do not fit, and no rule says "no"

- **The problem.** A contradiction can sit in numbers. No rule says the
  opposite of another; added up, they ask for more than is allowed. The
  batch of 60 pages against 40 steps, one of the authors' four reasons on
  the real project, is of this kind, and the tool could not find it.
- **Example.** In a mint of ours: "the tool calls and hand-overs of a run
  do not exceed 40", and a new rule "for every batch of b blanks, b from 1
  up to 30, the press strikes b times and hands the work to the assayer b
  times". With 30 blanks that is 60. Each count alone fits; together they
  do not.
- **Why.** Two things. For the solver the total, the strikes and the
  hand-overs were three unrelated numbers. And the solver reports a
  contradiction only where rules cannot be obeyed at all; here they can,
  with 5 blanks.
- **What we did.** (1) Where a rule holds for a range of numbers, the
  solver also tries the largest and the smallest number of the range. (2)
  The model is asked, for every two numbers, whether everything that one
  counts is also counted by the other. "Every hand-over is one of the tool
  calls and hand-overs" becomes an assumed fact, which the report quotes.
- **The result.** On a new test set: planted contradictions of this kind
  found in 32 of 40 runs, where none before. Changes that should give
  nothing: none of 60 runs has a contradiction, before and after. On the
  real project, asked on its saved parts: the batch against the steps is
  found in 9 of 24 parts. So three of the authors' four reasons are found
  at this point. The three changes that can be built are as they were
  (E43, T70).
- **What it cost.** 12 more requests to the model for a change (58 where
  46). And 40 more doubtful contradictions in 120 runs, all marked.
- **Still open.** 8 of 40 were missed, 6 of them because the translation
  left "from 1 to 25" out of the condition: there was no range to try. And
  a range whose upper end is a setting ("up to the batch limit") is not
  followed.

---

## G. Somebody else runs it

### 47. Would a first run by somebody else show what we report?

- **The problem.** The result that we reported on the real project was
  made in pieces. One run translated the parts, and the questions of three
  later repairs were asked on its saved answers. Somebody who clones the
  repository does not work that way. They run one command, once, and look
  at what comes out.
- **Example.** For the change that cannot be built we reported 5
  contradictions, all of them reasons that its authors give, and 1, 1 and 0
  for the three changes that can be built. No single run had produced
  these four reports.
- **What we did.** We wrote one page for somebody who tries the tool
  (`QUICKSTART.md`), made a fresh clone, and ran every command of the page
  as it is written. The four changes of the real project were each checked
  from scratch, by one command, in 28 to 43 minutes on two GPUs.
- **The result.** 6 contradictions on the change that cannot be built, all
  of them the authors' reasons, the same three of four. The two contracts
  on one function come up in 18 of 24 parts (17 in what we had reported).
  On the three changes that can be built: 1, 2 and 0, where the right
  number is 0. So 6 of the 9 contradictions are real, against 5 of 7 in
  what we had reported. What we reported holds for a first run (T75).
- **Still open.** Each of these is one run, and two runs give two reports
  (entry 34).
- **Closed later.** Entry 61 makes this run again, with the check against
  the code.

### 48. A tester without a GPU

- **The problem.** The tool was built on one model on our own GPUs.
  Somebody who tries it may have none, and a hosted model does not take the
  request that our server takes.
- **Example.** The tool asks for eight answers to one request, at a
  temperature of 0.7, with a limit named `max_tokens`. OpenAI's newer
  models refuse each of the three, one model this and another that:
  "Unsupported parameter: 'max_tokens' is not supported with this model."
- **What we did.** The tool sends the request it always sent. When a server
  refuses a part of it and names the part, the tool leaves that part out
  from then on: the limit goes under its newer name, the temperature is
  left to the model, and eight answers are asked for by eight requests. A
  hosted model is also asked not to think, as our server is set.
- **The result.** With our own model behind a server that refuses the
  three parts as OpenAI does, the order spec of the Kiro blog (entry 12)
  gave the same two contradictions and the same gap as the local way
  (T76). Against OpenAI itself only the first 22 requests of that spec
  were made: the cheap model, `gpt-6-luna`, answered them as it should and
  refused one thing, the old name of the length limit.
- **What it cost.** A check of the four changes of the real project would
  take about 23,000 requests with 136,000 answers: 18 million tokens sent
  and 14 million written. With the cheap model that is about $9. With a
  model that thinks before each answer the thinking is billed for every
  one of the 136,000 answers: about $600 to $1,500 with `gpt-6.2-sol`.
- **Still open.** No spec has been checked to its end with a hosted model.
  And a result with another model tests that model too.

---

## H. A change against the code of the project

A change can ask for something that no spec forbids and that the code, as
it is, cannot do. With the option `--catalog` each rule of a change is held
against a catalog of the code: a file with the tools, agents and settings
that the code declares, who has which tool, and what the comments of the
code say. These last are the facts of the catalog; they are not the
assumed facts of entry 6. [GUIDE.md](GUIDE.md) 5.3 tells the mechanism.

The examples come from the real project (its own changes, and test
changes that we wrote for its code) and from two small projects of ours:
a herbarium with four assistants, and the office of a canal lock with four
roles (the keeper, the gates, the pumps and the ledger). An agent, an
assistant or a role may take a fixed number of steps for a piece of work
(the lock calls them moves): that number is its limit.

The entries are in the order in which the problems showed up: the check
itself (49 to 52); what it got wrong, and the repair of each (54, 55, 58,
60, 63 to 65); keeping the catalog (56); the choice of the model (59); the
run from a fresh clone (61).

### 49. The tool reads the specs and knows nothing of the code

- **The problem.** The tool read only the specs, so a demand that the
  code cannot meet passed.
- **Example.** The change of the real project that cannot be built says:
  "WHEN a call of `unpublish_page` succeeds in an emergency run THEN a
  successful delegation from publishing to translation follows it in the
  run". In the code only the orchestrator has the tool that delegates. This
  is the hand-over, the one of the authors' four reasons that the tool did
  not find (since entry 61 it does).
- **What we did** (T78). Before building anything we looked at the code
  and tried one fact by hand. The code of the real project declares 32
  tools, 11 agents and 13 settings as plain data, and 158 of the 275 rules
  that are checked for that change name one of them. How steps are
  counted, who may delegate, and that a guarded tool needs a token is each
  written in a comment of the code. With the one fact "the publishing
  agent cannot delegate", put in by hand, the solver says in 24 of 24
  parts that the rule cannot be obeyed.

### 50. Who writes down what the code says?

- **The problem.** The tool is to know what the comments of the code say:
  "only an agent whose definition lists `route_to_agent` may delegate". For
  the first version of the test set these facts were written by hand, 22
  of them. We did not want that: the model is to write them, and the
  developers correct the file later.
- **What we did** (E48). The model reads one file of the code at a time
  and writes a fact for each statement of a comment that is about how the
  system behaves, with the words of the comment. The tool keeps a fact
  only if those words are in the file.
- **The result.** Of the 14 comments that the test set needs, a draft has
  13 or 14, and of 112 facts read against the code none is wrong. There
  are many: about 590 for the real project, against the 22 written by
  hand.
- **Still open.** Nobody has read all 590. And 238 of them name no tool,
  agent or setting, so the check cannot reach them.

### 51. "No" for what is only not checked, and for what the change itself adds

- **The problem.** The model is asked whether the code allows what a rule
  demands. It says "no" too easily.
- **Example 1.** "THEN the token it was made with belongs to the
  approver". A comment says that the token's value "is never compared with
  any user's". The model: the code does not allow it. But the code only
  does not check it; a run in which the token is the approver's is
  possible.
- **Example 2.** A change adds a step to a skill, and a rule says that the
  step comes before another. The model: the skill has no such step. Of
  course not: the change brings it. On the three changes of the real
  project that can be built, 7 rules were reported in this way.
- **What we did** (E49). Two things, both about the form of the question.
  1. The answer is no longer "yes or no". It is one of seven, and "the
     code does not check it" and "the change brings it" are two of them.
     Given a place for these answers, the model uses it.
  2. What the change alters is asked once, before any rule, with the words
     of the change that say so. A demand that rests on an altered name is
     left out by our code, not by the model.
- **The result.** On the test set a planted demand is reported in 36 of 60
  runs, and changes that are fine have a false finding in 3 of 55. No
  finding on the four real changes (entry 52).
- **Closed later.** A change that names its new tool only in passing was
  not understood as giving the agent a tool: entry 54.

### 52. The problem we built the check for is announced by the change

- **The problem.** The check against the code was planned around the rule
  of entry 49, "a successful delegation from publishing to translation
  follows", which the trial by hand had found against the code.
- **The result.** The built check said nothing, and by the words of the
  change it was right. The text of that change (its proposal) says "After
  each takedown, publishing delegates the page to translation directly",
  and lists the file of the publishing agent among those it edits, "(the
  hand-over)". A change that gives an agent a new ability is not against
  the code for demanding that ability. That the check works showed
  elsewhere: with the lines that announce the hand-over taken out of the
  proposal, the rule is reported in 2 of 3 parts, and on the test set,
  where a change says "it changes no agent definition", such a demand is
  reported in 17 of 20 runs.
- **Why.** The same proposal says of "the rules of plans and delegation"
  that they "hold as they are", and those rules let only the orchestrator
  delegate. So the change contradicts its own text, and it contradicts a
  spec. But the spec says it in a sentence that is not a WHEN or THEN
  line, and the tool reads only those.
- **The lesson.** A trial by hand answers the question that the hand
  asked. Whether the change itself alters the code was not asked until the
  check had to work on changes that can be built.
- **Closed later.** Entry 58 asks what the publishing agent gets, and
  since entry 60 the words "(the hand-over)" do not count as giving the
  right to delegate: the rule is reported (entry 61).

### 54. A change that brings a tool, and says so only in passing

- **The problem.** A change adds a way to archive a draft. Its proposal
  says: "The tool `archive_page`, a write tool of the publishing agent,
  and the function behind it do not exist yet." Its rule: the publishing
  agent archives a draft. The check against the code reported the rule in
  5 runs of 5: the publishing agent has no such tool.
- **Why.** The model is asked first what the change says it alters. A
  sentence like "the definition of the publishing agent gets the tool" it
  understands. "Do not exist yet" it does not take as that, and lists
  nothing.
- **What we did** (E50). Our code looks at the names: every word that the
  change writes as code and that the catalog does not know is new with the
  change. The code has no tool `archive_page` at all, so there is nothing
  in the code that the rule could be against. The finding "somebody has no
  means for it" is dropped when the means, or the somebody, is such a new
  name. What must stay a finding: "The seo agent publishes the page", in a
  change that also brings a new tool. `publish_page` exists, and the seo
  agent does not have it.
- **The result.** On a new test set, nine changes bring a tool, an agent
  or a setting: said plainly, in passing, only in the list of files, or
  only in the rules that use it. They have a false finding in none of 45
  runs, where 26. A rule that needs a thing that the code has, and that
  somebody may not use, is still reported: in 25 of 30 runs (23 before).
- **Still open.** "The translation agent cannot call `count_words` before
  calling `create_translation_job`": the first tool is new, the second is
  the code's, and a false finding stays (2 runs of 5 of one change).

### 55. The model counts, our code compares

- **The problem.** "One call for each image, up to 20", where an agent may
  make 12 tool calls and hand-overs. Asked whether the code allows the rule, the model saw the
  limit in 1 run of 5. And where it wrote the limit down rightly, the
  solver found a situation with 5 images and said the rule can be obeyed.
  A second trap is whose count it is, and over what time. A campaign of
  nine pages: the orchestrator hands each page to the publishing agent,
  which makes three calls. That is 27 calls of the publishing agent, and
  an agent may make 12. But the 12 are for one time that the agent is
  given work, and the code's comments do not say so.
- **What we did** (E50). The model no longer compares. It writes
  what the limit counts as an expression, "1 call of audit_site, then n
  calls of fix_alt_text": `(+ 1 n)`. Our code holds that against the 12 of
  the catalog, and the solver also tries the rule with n at the largest
  value that its condition allows. For the second trap the model is asked
  for one of two words: is work passed to the agent "once" or "several
  times"? 45 answers of 46 said "several times" for the publishing agent.
  Our code then leaves that count out unless the code says that the limit
  is for all the times together.
- **The result.** On a new test set, a scenario that goes over a limit
  is reported in 24 of 35 runs (7 before), and one whose numbers fit in 1
  of 35 (4 before). In the lock, "a receipt for every boat" is three calls
  for each of 3 boats, and the ledger has 6 moves: reported in 5 runs of
  5, where 0.
- **The lesson.** A choice between words is answered the same way each
  time. And what the code does not say, the tool does not hold against a
  change.
- **Still open.** A sum over two agents: "one step and eight calls for
  each section, up to 5 sections", 47 steps of the 40 of a request, in 1
  run of 5. Half of the answers say nothing about that limit. And the
  count needs the number in the formula: where the translation made a
  flag of "n pages, for any n from 1 to 14", there is nothing to count
  with.

### 56. A file that a team keeps, and a model that reads it again

- **The problem.** The catalog of a project's code has about 590 facts,
  written by the model from the comments. The team is to keep the file:
  mark a fact as right, strike one that is wrong. But the command wrote
  all facts again at each call, so a mark did not survive the next call,
  and after a change of the code nobody could tell which facts were new.
- **What we did** (T83). The command now keeps a fact as long as the lines
  of its comment stand, with its id and its mark. It reads only the files
  that changed. A fact with a changed line is taken out and named. The
  model's judgement is asked once for each line: the catalog remembers
  every line that was read, and at the next call only what the model says
  of new lines counts.
- **The result.** 18 new facts between two commits of the real project,
  all 18 on lines that the commits had changed.
- **The lesson.** A model asked twice does not answer twice the same.
  Where a person is to maintain what the model wrote, the model must not
  be asked again about what has not changed.
- **Still open.** A fact is tied to the lines of its comment. If the
  comment stands and is no longer true, because the code under it
  changed, the fact stays.

### 58. What a change does, and what it changes in the code: asked once more, name by name

Before a rule of a change is held against the code, the model lists what
the change alters: a change that gives the seo agent a tool may demand
that the agent uses it. A rule about a listed name is never reported.
Three faults are repaired here (E51: 21 new changes, the same saved
translations before and after). Two local models were in use by now; the
counts here are those of the one that was kept (entry 59).

1. **The problem.** A name is put on the list for a sentence about what
   somebody does. **Example.** "The care assistant now looks the loan up
   itself and names it in the damage report", and then "Every assistant's
   list of tools is as it was". The care assistant does not have the tool
   that lists the loans. The model lists the care assistant as altered in
   5 runs of 5, and the rule is reported in 0. **What we did.** One more
   question, about each listed name alone: do the words of the change say
   that the code of this name changes, or what happens from now on, or
   that it stays as it is? The name stays on the list only if most of 8
   answers say that its code changes. The answers also name what it gets.
   **The result.** The planted problem is reported in 52 of 65 runs,
   where 8; in the example, in 5 runs of 5. A change that does change the
   code has a false finding in 6 of 40 runs, where 11. On the set where
   the problem was first seen, 29 of 30 demands are reported, where 10
   (T85).
2. **The problem.** An agent that gets one tool was excused for every
   tool. **Example.** A change gives the seo agent one tool
   ("`agents/seo.yaml` lists `list_versions` from now on") and a scenario
   has it call another, `rollback_page`. The agent is altered, rightly,
   and that set aside every demand about it: reported in 0 runs of 5.
   **What we did.** The same answer says what the agent gets, and its
   call of another tool is held against the code. **The result.** 5 runs
   of 5.
3. **The problem.** A change that raises a limit ("the cap of
   `call_engineer` goes from 2 to 3") was counted against the old number
   in every run: the counting of entry 55 did not look at what the change
   alters. **What we did.** A limit that the change alters is not counted
   against.

- **The result** on the real project. The hand-over of entry 52, which
  the tool did not report against the code in 5 runs of 5, is reported in
  4 runs of 5 with the new question. The way to it is half wrong: asked
  what publishing gets, the model names the new tool, which the change
  gives to translation. A right that a change gives without a name for it
  is not seen by the narrow question.
- **The lesson.** Asked one broad question about a whole text ("what
  does this change alter?"), a model answers generously. Asked a narrow
  question about one name, with three answers to choose from, the same
  model sorts 45 of 46 names as the change says. The broad question finds
  the candidates, the narrow one decides.
- **Closed later.** What was still wrong after this: the four faults of
  entry 60.

### 59. One model or two

- **The problem.** Two local models, and each looked better at one job:
  the older one (Qwen3.8) at finding rules that contradict each other,
  the newer one (Qwen4) at holding a rule against the code. A full check
  would then need two servers.
- **Example.** Before the question of entry 58, the newer model reported
  24 of 65 planted problems against the code, the older one 8.
- **What we did.** We had agreed before the last numbers were in: if the
  older model is the better one, it does everything; two models only with
  a reason. Three things were measured.
  1. With the question of entry 58 the older model reports more on both
     sets of the check against the code: 54 and 52 of 65 planted
     problems, against 44 and 36 for the newer one. It has 9 false
     findings in 120 runs, against 6.
  2. "One model" had a second one in it: every catalog of the code had
     been written by the newer model. So the older one wrote the three
     catalogs itself. They are shorter, one fact for a comment where the
     other writes one for each statement of it, and they hold all 28
     comments that the planted problems rest on. On the same saved
     translations the check finds as much with them: 54 of 65 with its own
     catalogs, 52 with the newer model's, and no more false findings.
  3. Two models together, counted from the saved runs, each run of one
     paired with each run of the other. If a finding of either counts:
     112 of 130, against 106 for the older model alone, and 11 false ones
     against 9. If only a finding of both counts: 74, and 4 false ones.
- **The result.** The older model does everything. A second model next
  to it adds 6 runs in 130 for a second server.
- **What it cost.** For the check against the code the older model needs
  about three times the GPU time of the newer one.
- **The lesson.** "This model is better at that job" was a property
  of one question of ours, not of the model: that question had been built
  with one model's answers, and one more question made the other model the
  better one. Before two models are run side by side, it pays to look
  for the question at which they differ. And "one model does everything"
  has to be checked for the inputs that another model wrote.
- **Still open.** The sets are ours, and there is one real project.
- **Closed later.** On the real project the older model had a false
  finding on a change that can be built in 3 runs of 16, where the newer
  one had none in its one run: fault 4 of entry 60.

### 60. What somebody does, a raised limit, a right without a name, a rule that names nobody

After entry 58 four things were still wrong in the check against the
code. Each repair had its condition set before the test (E52: 27 new
changes, the same saved translations before and after).

1. **The problem.** A change that says only what somebody does ("the
   ledger passes the work to the gates itself") was still taken as
   changing their code. **What we did.** The narrow question of entry 58
   also asks which part of the code the change says is edited. A name
   whose answers say "its code changes" but name no part of it is not
   taken as altered. **The result.** Such a change is reported in 25 of
   30 runs, where 9.
2. **The problem.** A change that raises a limit was counted wrongly: the
   raised limit was left out, and the count of the whole request went to
   another limit. **What we did.** The same answers give the new number
   of a limit, and our code counts with it: 12 raised to 14 does not hold
   the 17 steps of a scenario. **The result.** A limit raised not far
   enough is reported in 12 of 15 runs, where 1; raised far enough, no
   finding in 15 runs, as before.
3. **The problem.** A name that a change alters without saying what it
   gets ("`agents/seo.yaml` (the hand-over)") had every demand about it
   set aside. **What we did.** Where a name is altered and gets nothing
   by name, the model is asked about the one tool that a rule needs: does
   the change name this tool and give it? A yes counts only with the
   words that name it. **The result.** A tool that the change does not
   give is reported in 13 of 15 runs, where 8, and "(the hand-over)" in 5
   of 5, where 0.
4. **The problem.** On the real project a rule that says what happens,
   and not who does it, was held against one agent of the workflow.
   **What we did.** A lack is not held against somebody whom the rule
   does not name, if another one in the code has the means. **The
   result.** The test set did not show the fault. On the change where it
   was seen, with all four repairs: a false finding in 0 of 16 runs,
   where 3.

- **The result** for all four. Changes that should have no finding have
  one in 3 of 55 runs, where 1. One expected answer was changed after a
  trial: the test set first said that the words "(the hand-over)" give
  the right to delegate. The authors of the real project count that
  hand-over as a reason why their change cannot be built, so the answer
  became "not given". We had already seen how the new question answers on
  the real change, so this part is not a blind test: with the answer as
  first written, two of the four repairs would miss their condition.
- **The lesson.** Each fault was a question that had one answer for two
  different things: "is it altered?" for a name that the change talks
  about and for one whose code it edits; "is it altered?" for a limit
  with a new number and for one without. Splitting the answer, and
  asking only about the one tool at stake, did more than any wording of
  the broad question.
- **Closed later.** What these four left: entries 63 to 65. What is left
  after those: experiments.md 9.36 and 9.39.

### 61. The real project from a fresh clone, with the code: four reasons in one run, three in the next

- **The problem.** The result that a tester sees for the real project was
  made before the tool could look at the code. It found three of the
  authors' four reasons. The fourth, "publishing hands each page straight
  to translation", where only the orchestrator may delegate, is not in
  any WHEN or THEN line, so the specs alone cannot give it.
- **What we did.** A fresh clone of this repository and of the project,
  the catalog of the project's code brought up to date, and each of the
  four changes checked by one command with `--catalog`.
- **The result.** On the change that cannot be built, all four reasons:
  the two contracts on one function, the takedown without an approval,
  the batch of 60 pages against the limit of 40 steps (also against the
  code: four calls for each page), and the hand-over, against the code in
  every one of the 24 parts: "publishing cannot delegate the work to
  translation (no means for it): only the orchestrator has the tool
  `route_to_agent`". The three changes that can be built get no finding
  at all, where the run before had 3 false contradictions on them. Three
  of the nine findings on the change that cannot be built are false, two
  contradictions and one finding against the code, each in 1 or 2 parts
  ([experiments/TestingAgents/README.md](experiments/TestingAgents/README.md)
  says what each is).
- **The lesson.** The two halves of the tool cover for each other on a
  real case: what the specs cannot show (who may hand work to whom), the
  code shows, and the reasons that are arithmetic or a contradiction
  between rules come out of the specs.
- **Still open.** Two runs give two reports. A second run of the same
  command found three of the four: the rule "nothing goes live or down in
  a plan without an approval" got 8 translations that split 3, 3 and 2,
  so it has no agreed translation, and the takedown without an approval
  is not found. That rule gets one in about 6 runs of 10 (entry 66). The
  false finding against the code came back; the two false contradictions
  did not.

### 63. A list that says "only", words taken for code, a rule held against the one who is asked

After entry 60 three things were still wrong in the check against the
code. A new test set came first, 28 changes, with the condition set
before the test; then one small repair for each.

1. **The problem.** A change to the herbarium says that the care
   assistant hands a sheet to the catalogue assistant, and nothing about
   the code; in the code only the front assistant hands work over. The
   model was shown "hands work over to catalogue: only front" and still
   answered that the change brings the hand-over, or that the code does
   not check it. **What we did.** The question about the code also lists
   who passes no work on: "care hands work over to: none". **The
   result.** With this and the next repair a forbidden hand-over is
   reported in 50 runs of 50, where 36, and no run is lost; 13 of the 14
   runs gained come from the "none" line.
2. **The problem.** Words of a change were taken for the part of the code
   that it edits: "the insights agent now audits the section of the page
   in the same turn". **What we did.** A part of the code must look like
   code: a file, a word that the change writes as code, a definition, a
   list of tools, a table, a setting or a mark. **The result.** Checked
   alone, as it seemed to change nothing: a name is taken as altered in 1
   run of 95, where 5. In one of the 5, "the keeper writes the receipt
   itself, at the window" had made the receipt tool altered, and the
   keeper's missing tool was not reported.
3. **The problem.** "WHEN the keeper is asked to close the lock for the
   night [...] THEN the chamber is drained" was held against the keeper,
   who has no pump; the pumps drain it. **What we did.** What a rule
   demands is its text after THEN; a name in its condition is the one who
   is asked. **The result.** The new set did not show the fault. On the
   change where it was seen: a false finding in 2 runs of 15 before, none
   after.

- **The lesson.** A list that says who may do a thing, "only front",
  was read by the model as saying nothing about the others; written out
  for the others, "none", it was read. The model takes what is written,
  not what follows from it.
- **Closed later.** A scenario that goes over a limit which its words do
  not name, next to a raised one: entry 64.

### 64. Showing every limit: the calls are counted against the one who makes them

- **The problem.** The model is asked what a rule counts against the
  limits of the code, and it was shown only the limits among the names
  that the rule is about. A scenario names what it is about, not the
  limits of the one who does it: "4 boats go up in one locking, and the
  ledger makes 4 calls of each of three tools" names the boats and the
  ledger, and the ledger's 6 moves were never shown. The model counted the
  4 boats against the raised limit of 4 boats, and never the ledger's 12
  calls against its 6 moves.
- **What we did.** A new test set first, 24 changes, with the condition
  set before the test. In half of them somebody makes more calls than
  their limit allows; in the other half every count fits, or a number
  counts nothing of a limit (a page that loads in 4500 ms). Then one
  small change: the question about the counts shows every limit of the
  code, with its number, for every rule.
- **The result.** A scenario over a limit that its words do not name is
  reported in 52 runs of 60, where 10, and the 60 runs that should have no
  finding have none, before and after. On the real project the batch of
  up to 60 pages against the 40 steps of a run is reported in 6 runs of 8,
  where 4, and the three changes that can be built still have no finding.
- **The lesson.** The model counts against what it is shown. Showing
  everything cost nothing that we could measure: no new false finding,
  and a run takes as long.
- **Closed later.** A count that only about half of the 8 answers make
  is not kept: entry 65.
- **Still open.** "4 boats go through in one passage, in two lockings" is
  counted against the 3 boats that one locking takes in 4 runs of 10:
  right about the scenario, wrong about why.

### 65. Asking again where too few answers count

- **The problem.** What a rule counts against the limits of the code is
  asked 8 times, and a count is kept when more than half of the answers
  make it. Only about half count the calls against the moves of the one
  who makes them: for "WHEN the chamber is full and 6 boats wait below
  the lock THEN the keeper makes 6 successful calls of `set_light`", 3 of
  8 answers counted the 6 calls against the keeper's 5 moves. The count
  was not kept, so the scenario was found in 2 runs of 5.
- **What we did.** A new test set first, 24 changes of the two kinds of
  entry 64, with the condition set before the test. Then one more
  question: where a count that too few answers make would leave the rule
  impossible to obey, the question is asked once more, and the count is
  kept if more than half of the new answers make it. It is the first
  question again, every limit shown, with one sentence more: "Above all:
  does the requirement make anything happen that the keeper's moves
  count?"
- **The result.** On the new set such a scenario is found, resting on the
  right limit, in 58 runs of 60, where 49. Of the 60 runs that should have
  no finding, 4 have one now, where none. Three of the 4 are a toll: the
  change raises the toll to 12, three boats pay it, and asked "above all"
  about the toll, most answers counted the 36 against the 12. On the real
  project the batch of up to 60 pages against the steps is found in 8
  runs of 8, where 6, and the three changes that can be built still have
  no finding.
- **The lesson.** The vote of 8 answers can be helped where its
  minority would matter: one more question that names the limit makes
  most answers look at it. But the model finds something to count for any
  number that it is pointed at, also a price.
- **Still open.** A number that counts no calls, such as the toll, can
  draw a count once the question names it (experiments.md 9.39). The open
  point of entry 64 stands.

---

## I. What a check costs

### 66. Four answers instead of eight: what a check costs, and what it finds

- **The problem.** Whatever the tool decides by counting, it asks for 8
  times: a rule is translated 8 times, a fact is assumed when most of 8
  answers state it, and so on. Nobody had measured what the 8 cost, or
  whether 4 would do.
- **What we did.** One setting, `--samples`, now sets every such count.
  Then every test set was run twice with the same code, once with 8
  answers and once with 4: 1,056 runs each.
- **The result.** With 4 answers the model writes 46% fewer tokens (41
  million against 76), and the runs take 36% less time. Of 544 planted
  problems, 489 are
  found with 4 answers and 491 with 8. Of 314 runs that should find
  nothing, 12 find something with 4 answers and 8 with 8. Two runs with 8
  answers differ as much. Two things do change, counted over 8,740 rules:
  1. Fewer rules are without an agreed translation. Eight translations of
     a rule scatter further than four: 278 such rules with 4 answers, 356
     with 8. The rules that stay are mostly rules that the model writes
     differently each time: four translations of such a rule often look
     like two readings. So the real changes get 130 contradictions that
     nobody planted, against 110. On the real project the rule of entry
     61 had no agreed translation with 8 answers (they split 4, 2 and 2)
     and had one with 4 (3 and 1), so all four reasons were found,
     against three. That is chance: this rule gets an agreed translation
     in about 6 runs of 10 with either number.
  2. More clear rules are asked about. A rule is reported as ambiguous
     when its translation gets at most half of the answers about another
     reading, and 2 of 4 comes up more often than 4 of 8: 443 rules are
     reported as ambiguous with 4 answers, against 284 with 8.
     "WHEN the user resolves a conflict THEN the client deletes the
     version that was not chosen AND marks the file as synced" got 8 of 8
     answers for its translation, and 2 of 4.
- **The lesson.** The second four answers buy little in what is found.
  They buy a sharper test of whether a rule is translated the same way
  each time, and steadier questions to the author. 8 stays the default,
  since everything was measured with it; `--samples 4` is the cheaper way
  to run a check.
- **Still open.** Each number is from one run of each spec. Whether 4
  finds as much as 8 over five runs, and whether a rule without an agreed
  translation among 8 should be checked in its most frequent reading, was
  not tried. (E57)

---

## J. Not solved

What the tool still does not do is one list: section 9 of
[experiments.md](experiments.md), each limit with an example and its size.
The entries here that end in "Still open" tell the same limits at length.
