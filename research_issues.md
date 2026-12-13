# Research issues, with examples

This is the list of problems we ran into while building speccheck, written
for a paper or a talk. Each entry has the same five parts:

- **The problem**, in one or two sentences.
- **An example**, taken from a real run.
- **What we did.**
- **The result**, with numbers. "Found in 12 of 12 runs" means: the same spec
  was checked 12 times, and the tool found the planted contradiction every
  time.
- **Still open**, if something is.

Three words are used all through:

- A **rule** is one requirement of a spec: "WHEN this happens THEN the
  system does that".
- The **model** is the language model. It reads the rules and writes each
  one as a formula.
- The **solver** is Z3. It gets the formulas and proves that two rules
  contradict each other, or that no rule covers a case. It never guesses.

The solver is always right about the formulas. The formulas come from the
model, and the model makes mistakes. Almost every issue below is one kind of
such a mistake.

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

### 2. One model agrees with itself

- **The problem.** Eight answers of one model often repeat the same choice.
- **Example.** The same "reaches 5" rule: all 8 translations say "exactly
  5".
- **What we did.** A second model translates every rule too (an option). If
  most of its translations mean something else, the rule is ambiguous.
- **The result.** 30 and 32 of 36 planted ambiguities found, where one model
  found 14 and 17. The price: about twice as many questions about rules
  that are clear (15 against 7, and 9 against 5, in 18 runs) (E9, E12).

### 3. The translations differ only in the names they use

- **The problem.** On real specs the 8 translations of a rule often mean the
  same thing but use different names, so they look like a disagreement.
- **Example.** "Display success message with archived name and list of
  updated specs": three translations say `success_message_displayed`, two
  say that and `spec_summary_displayed`.
- **What we did.** Such translations vote. The rule is kept with what more
  than half of them say.
- **The result.** On real changes, the rules that gave the checks nothing
  went from 54% and 62% to 28% and 36% (E26).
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
- **The result.** On long documents it brings back 5 to 17 points of the
  rules. On the test set we had chosen for it, it did little (16% and 14%
  of rules of no use, against 17% and 16%). The test we had set was not
  passed; it is kept because it never makes a run worse (E27).
- **Counted again later.** On the real project of an agent system one rule
  in ten demands nothing after the first read (236 of 2,384), and the
  second read repairs 202 of them. No real finding has come from those
  rules so far (T68).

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
  answers support is kept: "access cannot be both granted and denied".
- **The result.** With that fact the solver proves the contradiction. These
  facts carry a large part of all results: without them one test set gives
  10 of 21 found, with them 15 (E8).

### 7. A wrong fact hid a real contradiction

- **The problem.** The facts of entry 6 are guesses. At first we treated
  them as truths.
- **Example.** A wrong fact with 7 of 8 votes made the situation of a real
  contradiction "impossible", and the contradiction was not reported.
- **What we did.** A fact may now only add findings. The solver searches
  twice: with the rules alone, and with the facts added. What the first
  search finds is never taken away. A finding that needs a fact says "if
  the assumed facts hold" and quotes the fact, so the reader can judge it
  (T1).

### 8. A rule uses a name that no other rule uses

- **The problem.** Then nothing can contradict it.
- **Example.** From the Kiro blog: "remove the Property record from the
  Platform" and "retain Property records in the database for audit". The
  model wrote `property_record_removed` and
  `property_record_retained_in_db`: removed and retained at once is fine
  for the solver.
- **What we did.** The rule is translated again, and this time the model may
  only use the names of the other rules. 8 of 8 answers said "not retained
  in the database". That sentence, a *link*, is tested once more before it
  is used.
- **The result.** The blog's contradiction is found: in 8 of 8 runs when
  the step was built (E5), and in 3 of the last 3 (T11).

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
- **Still open.** The question also adds contradictions that nobody planted:
  3 of 18 clean specs got one, none without it. Entries 30, 39 and 41 are
  about that.

### 10. "Delete it" against "keep it for seven years"

- **The problem.** One rule is about a thing, the other became a number.
- **Example.** "Delete the listing" became `listing_deleted`. "Keep every
  listing for seven years" became `listing_retention_years = 7`. Nothing
  connects a yes/no fact about a listing with a number of years.
- **What we did.** We tried one more sentence in the prompt ("removing and
  keeping are opposites"). Nothing was gained, and a rule was lost: its
  translations scattered. The sentence was taken out (T14).
- **Still open.** Found in 13 of 21 runs. The stricter question of entry 30
  finds it less often: a setting and what happened are two things.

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
- **The result.** On two test sets every doubtful contradiction was a false
  alarm (E8, E9).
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
  contradiction 0 of 18, against 11 without the question. On real changes:
  56 contradictions that nobody planted, against 63 (E28).
- **Still open.** It also doubts a real one: in the Kiro blog's order
  example the model holds that a canceled order cannot be a submitted
  order.

### 13. A general rule against its own exception

- **The problem.** Real specs are written as "the general case" plus "the
  special case". The solver reports the pair as a contradiction.
- **Example.** "`createChange(...)` is called: create the directory" and
  "... and the directory already exists: throw an error".
- **What we did.** The solver proves that one rule applies only where the
  other does. The title then says so: "R2 is a special case of R1". It is a
  remark, not a doubt.
- **The result.** On real changes the remark is on 22 of 56 contradictions
  that nobody planted (T35).

### 14. A case that no rule covers, which is not a real gap

- **The problem.** Almost every spec has the gap "nothing happens at all".
  And two names for "free" and "taken" let a slot be neither.
- **Example.** A laundry spec has a rule for "the slot is free" and one for
  "the slot is taken". The model made two names; for the solver a slot can
  be neither, so a booking of such a slot is a gap.
- **What we did.** The gap in which no event happens is marked as such. A
  gap that the assumed facts exclude is marked doubtful.
- **The result.** 71 of 72 planted gaps found. Clean specs still got a false
  gap in 3 to 5 of 18 runs; the mark caught 2 of 13 of them (T20, E16).

### 15. The findings depend on the names the model chose

- **The problem.** Another run picks other names, and finds something else.
- **Example.** The blog's remove/retain contradiction was missed in 4 of 7
  early runs.
- **What we did.** An option formalizes the spec several times. Each finding
  says how often it came up: "found with 3 of 3 symbol sets" (E4).

---

## D. Checking a change against specs that exist

### 16. A change that contradicts an existing rule

- **The problem.** Neither the specs nor the change has a contradiction by
  itself.
- **Example.** The specs: "at 5 failed attempts the account is locked". The
  change adds: "an administrator's account is not locked".
- **What we did.** The tool applies the change to the specs, checks the
  whole, and shows only the findings that involve a rule of the change.
- **The result.** On 138 changes we wrote: all 180 planted contradictions
  and 125 of 126 planted gaps found (E17, E19 to E21).

### 17. A change removes a rule, and a case is left open

- **Example.** A change drops the rule for "a visitor who is not on the
  patient's list".
- **What we did.** The removed rule stays in the document under a label of
  its own, so that it gets the same names. For each one the solver is asked
  whether its case is still covered.
- **The result.** The gap is reported as "opened by removing X1" in 18 of 18
  runs (E19).

### 18. The cheap way of checking a change loses rules

- **The problem.** Formalizing all specs again for each change costs 68
  requests. Formalizing only the new rules costs 9 to 11, but the model
  then sees little around a new rule.
- **Example.** "WHEN a person is younger than 17 THEN the system does not
  create any learner file." Shown only the saved names, the model tied it
  to the saved event "a person registers", which the rule does not name.
- **The result.** 50 of 54 contradictions found the cheap way, where the
  full way found 54. After a change to the prompt: 72 of 72 on the next
  set. The cheap way is an option, not the default (E20, E21).

---

## E. Real specs are harder than the ones we wrote

### 19. Half of the real rules gave the checks nothing

- **The problem.** A real rule demands two or three things. The list of
  names does not fit it.
- **Example.** On 16 changes of a real project (the OpenSpec tool's own
  specs): 147 of 366 rules got no agreed translation, and 45 more were
  accepted with a translation that demands nothing. On our own specs that
  is about 3%.
- **What we did.** Entries 3 and 4, and a rule that demands nothing is now
  reported as "Not checked".
- **The result.** Now one real rule in six to one in four is of no use, the
  more the longer the document (E23 to E27).

### 20. A value that is not a word stopped the run

- **Example.** The status `timed out`, the status 201, the folder `.claude`.
- **What we did.** The code repairs such names (`timed_out`,
  `answer_status_201`). No prompt changed.
- **The result.** 48 of 48 runs finish, where 7 of 48 did (E25).

### 21. Reading a long document in pieces (tried and dropped)

- **What we tried.** Cut a long document at its headings, and let the model
  read a few rules at a time.
- **What happened.** The rules got their names, but no more of them got an
  agreed translation (44% of no use, against 57% and 47% in two runs
  without it). More runs stopped. And a state was read as an event in a
  later piece, so a real contradiction was marked doubtful in 3 of 3 runs.
  It was taken out (T28, E24).

### 22. On real specs, most contradictions that nobody planted are not real

- **Example.** We read 20 of the 40 that 13 real specs got in one run.
- **The result.** None is a contradiction the author would not have meant.
  12 are artefacts (8 of them in a situation that cannot happen, entry 12),
  7 set a general rule against its exception (entry 13), 1 is a fair
  question. The reading was done by the assistant that works on this
  project, not by a person (T32).

---

## F. Specs about an agent that calls tools

The real target is a project of an agent system,
[TestingTheAgents](https://github.com/unibuc-cs/TestingTheAgents): 33 spec
files, 465 scenarios, four open changes. Its authors say that one change
cannot be built, for four reasons.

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
- **Why it is an option and not the way every spec is read.** An ordinary
  spec says what happens at one moment: "WHEN the user runs mig up AND no
  change is pending THEN the tool exits with code 0", "WHEN the user runs
  mig down AND the last change is not reversible THEN the tool exits with
  code 5". Read as facts about one run in which both commands are given,
  the two exit codes clash. On saved runs of six ordinary sets, read that
  way, 13 more planted contradictions were found (192 of 204) and 394 more
  that nobody planted were shown (671, where 277) (T77).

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
  thought of, an example and a variant of it, reported in 21 of 32 parts.
  After a second repair: 3 of 12 before, 0 of 12 after (E29, E30).

### 25. A setting named like another setting

- **Example.** `shipping.max_parcels` is 20. A change adds
  `shipping.max_batch_parcels` is 50. The model's link said that the first
  setting must be 50.
- **What we did.** A link that only moves a demand to another name is asked
  about once more, with both names in view.
- **The result.** A false contradiction in 11 of 12 runs before, 0 after
  (E29).

### 26. The project is too large to read at once

- **The problem.** One document was tested with up to 100 scenarios, and
  the model's answer has room for about 140. The project has 465.
- **What we did.** A change is checked in parts: one document for each spec
  file it does not touch, next to the files it does. A finding says in how
  many parts it was found.
- **The result.** The first of the authors' four reasons, two rules of the
  change that contradict each other, is "found in 16 of 24 parts". Nothing
  else is found in more than 3 parts. That count tells the changes apart;
  the number of contradictions does not (T38, T41).
- **Still open.** 4 of 131 parts cannot be read. A contradiction that needs
  rules of three spec files is not found.

### 27. A contradiction that needs three rules

- **The problem.** No two of the rules contradict each other. One step is
  missing, and nobody wrote it down.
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
  the real project the second of the authors' four reasons, a missing
  approval, is now reported (E31, T40).
- **Tried and dropped.** Three other forms of the question. One example: the
  model said that "to give the return label, the system must have found the
  parcel". That is how a system works, not what the words say (T39).

### 28. The model read the question backwards

- **Example.** The rule: "WHEN a call of `ask_vet` or `order_medicine` is
  made THEN the agent making it is the reception agent." The question:
  where this rule applies, is `order_medicine` called? Up to 7 of 8 answers
  said yes. The right answer is no: the rule applies when `ask_vet` is
  called, too.
- **The problem.** The model took the fact as given ("it says that
  `order_medicine` is called") and checked that the rule then applies.
- **What we did.** First, one more sentence in the prompt about rules that
  apply in several cases. It changed nothing: 7 of 8 before and after. Then
  we read the model's own reasons, saw the real defect, and changed the
  question: "this statement is not given. Must it be true?"
- **The result.** 0 of 8 say yes now. A false contradiction in 6 of 12 runs
  before, 0 of 12 after. On the real project that question now adds 2
  contradictions over four changes, where it added 7 (6 of them false)
  (T42, T43, E32, T44).
- **The lesson.** Read the model's reasons before choosing the repair.

### 29. A rule about two calls stopped the run

- **Example.** "WHEN a call of `order_lenses` or `order_frame` is made THEN
  the run writes an audit entry." The model listed this rule twice, with
  the same words: once for each call.
- **The problem.** Our format has room for one event per rule, and this
  rule reacts to either of two. The tool tells the rules of a change from
  the others by their labels, and stopped at two rules with one label: 11
  of 36 runs.
- **What we did.** We first guessed that the model splits the rule in two.
  A look at what it really returns showed the same words twice. Such copies
  are now one rule. Ten lines of code, no prompt changed.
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
- **The result.** On the real project all 9 are gone: the four reports have
  5, 2, 2 and 1 contradictions, where they had 9, 3, 3 and 3, and the two
  real reasons that were found are still there. On 12 new examples of ours:
  the 4 real contradictions are found in 12 of 12 runs before and after;
  the 8 that only look like one are reported in 5 of 24 runs before, 3
  after (T47, E34).
- **What it cost.** On an older test set one planted contradiction is no
  longer found (entry 10: "delete the payslips" against "keep every payslip
  for ten years"). We had set the rule "nothing may be lost"; it was not
  met, and we kept the change because it gains more than it loses.
- **Still open.** The step of entry 8 makes the same kind of guess: "every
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
- **The result.** On 16 new examples, each run asked three times: 39 of 46
  right steps get the same vote all three times, where 22 did. Real
  contradictions found in 60 of 72 askings, where 58; on three earlier
  sets 182 of 183, where 177. No false one added (T48, E35).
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
  second rule. But because of the word "obeyed", the logic part needed the
  first rule to see it, and reported the two rules as contradicting each
  other: 2 more false contradictions on the real project.
- **What we did.** The model now also says whether the statement follows
  from the rule's WHEN part alone or from what the rule demands, and the
  fact is written accordingly.
- **The result.** The 2 false contradictions are gone. The four reports of
  the real project have 9 contradictions in all (5, 2, 1 and 1), with the
  two real reasons among them (T48).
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
  run, but not this first step.
- **What we did.** For such specs the instruction now says that every name
  is a fact about the run as a whole, one that stays true once it has
  happened: "a letter was sent in the run", not "a letter is being sent".
- **The result.** On 16 new examples: names described as a moment 0 of
  723, where 85 of 752. Contradictions that need three rules found in 12 of
  12 runs, where 3; all 9 misses had this one cause. Nothing else changed.
  And 11 of the 12 are now proven by the solver directly, without the
  extra question of entry 27 (E36).
- **The lesson.** When an option changes what a situation is, every step
  must be told, the first one above all: all later steps read what it
  wrote.

### 34. Two runs on the same specs give two different reports

- **The problem.** The model does not pick the same names and formulas
  twice. On a large project that changes a good part of the report.
- **Example.** The real project was first formalized three times. With the
  same questions each time, its four reports show 14, 9 and 14
  contradictions in all (13, 9 and 12 since entry 35). Only two findings
  are in all three: the two contracts on one function, and the missing
  approval. They are the two real reasons. The formalizations made since
  then say the same.
- **What we did.** A large project is checked in parts, and the rules of a
  change are translated once for each part. A finding among them says in
  how many parts it was found: "found in 14 of 24 parts". The real one has
  16, 16 and 14 of 24 in the three runs; nothing else has more than 2.
- **The lesson.** For a large spec, trust what comes back, not what shows
  up once. The count of parts is the tool's way of saying so (T51).
- **What we tried next, and took out.** Read the whole project twice, and
  let a finding say whether both times found it.
- **The result on the real project.** One time gives 7 contradictions, the
  other 9. Both have 3: the two real reasons, and one false one. On the
  three changes that can be built, the false contradictions go from 4 and
  6 to 1 (T67).
- **The result on our own test set, which is not what we wanted.** We had
  set a rule: "found by at least two of three readings" must find no fewer
  planted contradictions than one reading. It found 12 of 16, where one
  reading found 14 (E41). An example that breaks a rule is found by a
  reading about half of the time, so two readings rarely agree on it. And
  the extra readings, which are told to pick other names, are worse than
  the first.
- **Why it is not in the tool.** It failed the rule we had set for it.
  Keeping it as an option was considered and decided against: code that
  failed its test still has to be read and maintained. And a mistake that
  the model makes every time comes back every time anyway: on real
  OpenSpec changes read twice, half of the false contradictions are in
  both readings (T65).
- **Still open.** Reading the extra times exactly as the first time was
  not tried.

### 35. An example that seems to break a rule, and does not

- **The problem.** An example was set against a rule in a situation that
  the example does not describe.
- **Example.** A rule: "WHEN any call of the takedown tool is made THEN it
  never succeeds for a protected page." An example: an editor asks to take
  a page down, and the takedown is refused. The two agree. But the tool
  reported a contradiction between them "in a run in which a takedown
  succeeded". That run is not the example's: it comes from a third rule
  that starts with "WHEN a takedown succeeds".
- **Why the tool did it.** It asked one thing about an example: does its
  case make the rule apply (entry 24)? Here it does, the takedown tool is
  called. It did not ask whether the example's case breaks the rule.
- **What we did.** A second question, answered by the solver alone: can
  the example's own case be true with the rule obeyed? If yes, the
  contradiction needs more than the example says and is marked doubtful.
- **The result.** On 20 new test changes, 60 runs: changes that should give
  no contradiction had one in 8 of 36 runs, now in 1. On the real project
  the four reports go from 14 to 12 contradictions (E37, T54).
- **The cost, said plainly.** We had set a rule before building: no planted
  contradiction may be lost. One was, 20 of 24 found where 21. Its example
  says "the call succeeds once for h8", and the model wrote that as a name
  of its own, not as "the call succeeds"; the old test had found it only
  by the luck of a third rule. We kept the change: seven false
  contradictions fewer, for one that is now marked doubtful.
- **A correction.** Our first account of these 6 contradictions blamed one
  cause. Reading each one showed three; entries 36 and 37 are the other
  two.

### 36. The model writes "false" when it has no word for what a rule demands

- **The problem.** A rule demands something that none of the names stands
  for. The model does not say so. It writes the demand as "false".
- **Example.** "WHEN a takedown succeeds THEN the page was live at the start
  of the run." There was no name for "was live at the start", and 7 of 7
  translations said: IF a takedown succeeded THEN false. To the solver
  that reads "a takedown never succeeds", and every example in which a
  page is taken down contradicts it. A second form: one name for two
  things. "Page A exists and page B does not" became "the page exists and
  the page does not exist".
- **How large it is.** 27 to 42 of about 3,250 rules each time the real
  project was formalized. 11 of 7,049 on another real project. 2 of 36,708
  on the specs we wrote ourselves: our own test sets do not show it.
- **What it does.** Two things. It clashes with every rule that makes its
  condition true. And it hides contradictions: a situation that one rule
  alone forbids is never reported as a contradiction, so nothing is
  reported where such a rule applies. One rule "IF true THEN false"
  silenced a whole part.
- **What we tried.** Leaving such rules out of the check, on saved data. On
  the real project 2 false contradictions go, and 2 others that had been
  hidden appear; the real one is found in 15 of 24 parts, where 14. No
  fewer false contradictions, so it is not built.
- **What we did then.** Such a rule lacks a name, like a rule whose
  translation demands nothing (entry 4). So it is read a second time in
  the same way: alone, with the names so far, and the model is told that a
  name is missing. It takes the new translation only if the eight new
  answers agree and the result can be obeyed. Otherwise it stays as it
  was, so a rule that was right as "... THEN false" loses nothing.
- **The result.** On the real project 42 of 66 such rules took a new
  translation. "Only live pages are taken down" now has a name for the
  state of the page at the start, in every part. The four reports have 10
  contradictions, where 12. On a new test set 7 of 9 were repaired, and 35
  of 36 planted contradictions were found, where 33 (E39, T57).
- **Still open.** For about a third of these rules the model offers no new
  name, among them the ones that are wrong because one name stands for two
  things with an id.

### 37. A finding that depends on how one unclear rule is read

- **The problem.** When the translations of a rule disagree, the tool
  reports the rule as unclear and goes on with the reading most of them
  chose. A contradiction found with that reading may not exist with the
  other one.
- **Example.** "It never succeeds for a protected page": 5 of 8
  translations dropped "for a protected page". With that reading an
  example in which a page is taken down contradicts the rule. With the
  other reading it does not.
- **What we did.** The report already said so under each such finding. The
  table that sums up a project did not: it counted them like the others.
  It now has a column for them. On the real project: 3 of the 12
  contradictions of the last run, none of them among the two real ones.

### 38. Questions that were silently left out

- **The problem.** Three of the questions to the model were asked for
  pairs of rules (two more came later, entries 39 and 41). Each stopped
  after 40 questions for a document. In a spec of
  six rules that never matters. In a large project it does, and nothing in
  the report said so.
- **Example.** One part of the real project has 26 rules, and 200 pairs of
  rules whose outcomes could exclude each other. 40 were asked about, the
  first ones in the document. For the question "does what this rule
  demands make that rule apply?", one question in three was never asked.
  Whether a contradiction of three rules is found then depends on where
  its rule stands.
- **What we did.** First we asked every question once on saved runs of the
  real project, 22,166 questions, and looked at what the ones past 40 say.
  - "Does a rule apply": 27 more steps, one more contradiction, and that
    one is false. The limit is 200 now, which asks them all. Every question
    about two rules but the next one has that limit.
  - "Can these two outcomes both be true": 273 more facts and 5 more
    contradictions, 4 of them on a change that can be built, for 4.5 times
    the questions. This limit stays at 40. (On the new test set a limit of
    300 found 3 more planted contradictions, 36 of 36, and doubled the
    ones nobody planted. Since the question of entry 39 it adds none there;
    on the real project it still adds 5, 3 of them on a change that can be
    built, and none of the missing reasons: T61, T62.)
  - The report now says how many questions a limit left out.
- **The result, said plainly.** On a new test set of larger projects the
  higher limit found no planted contradiction more (33 of 36 either way)
  and added two that nobody planted. The rule we had set before building
  was not met. The limit was raised because it was asked for; the tests do
  not show a gain from it (E38, T55).
- **Counted again later, and it does gain.** On runs made with the later
  steps, the higher limit finds 34 of 36 planted contradictions where a
  limit of 40 finds 32. A change that adds a whole workflow has more than
  40 pairs with its own rules, and the step that was needed was question
  number 63 in one run and 104 in the other. So it stays (T68).
- **The lesson.** The questions about a change are asked first, so what a
  small change breaks is inside the first 40 already; a large change needs
  more. And more questions to the model mean more wrong answers as well as
  more right ones.

### 39. "The agent making it": one name for many calls

- **The problem.** In one run an assistant makes many calls. A rule about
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
- **What we tried first, and dropped.** We told the model, where it lists
  the names, to name the call in such a name. In two wordings. It then gave
  everything a name of its own: an example that says "assign_gate succeeds
  once" got the name "assign_gate succeeded once", and no longer met the
  rule about "assign_gate succeeded". Planted contradictions found fell
  from 35 to 33 and to 30 of 36 (T58, T59).
- **What we did.** The names stay as they are. When two rules contradict
  each other and have each a condition of its own, the model is shown the
  words of both and asked: which thing is each demand about, and is it the
  same thing? If most of 8 answers say "different", the finding is marked
  doubtful.
- **A detail that mattered.** Asked only "same or different, and why", the
  model compared the two conditions ("shipping a parcel is another event
  than an express request") and called two demands about one call
  different: 7 of 90 planted pairs. Asked first to say what each demand is
  about: 3 of 90.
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
- **How we saw it.** We made the search for contradictions 8 times faster
  and compared the findings on 50 saved runs: the same. On 287 saved runs:
  10 differ.
- **What we did.** The many quick questions of the faster search are asked
  in a place of their own, apart from where a contradiction is explained.
  Then the old and the new code were compared on every saved run we have.
- **The result.** Of 8,954 saved analyses, 8,749 give the same findings to
  the letter. In 191 the example shown or the background fact named as the
  reason is another one. In 14 something that we count differs: a mark on
  a gap, a remark about an unclear rule, and in 3 of them one contradiction
  more or less. The four reports of the real project have the same counts,
  and are made in 36 seconds (T63).
- **Still open.** The choice is still the solver's. It could be ours: name
  the rules that the situation was built from, where they are an
  explanation. That changes what some saved runs report, so it needs a
  test set of its own.

### 41. A formula that says more than the words of its rule

- **The problem.** The solver compares formulas. A formula can lose a part
  of its rule, and then two rules contradict each other as formulas and
  not as they were written.
- **Example.** "WHEN any call of release_load is made THEN it never
  succeeds for a load that is marked for rewash" was written as "a call of
  release_load never succeeds". An example says that load l3 is released
  and load l7, which is marked, is not. The two then contradict each
  other: l3 is released, and no release succeeds. The words do not: l3 is
  not marked.
- **What we tried first.** Ask about one rule at a time: "does the formula
  say more than the words?" The model then doubted one planted
  contradiction in nine. It took a formula that says less than its words
  ("succeeds once for v9" written as "succeeds") for one that says more.
- **What we did.** For a contradiction of two rules that is found, the
  model gets the two rules as they were written and the situation. It
  first writes down what has to happen for each rule to be obeyed, and
  then says whether the two clash. If most of 8 answers say they do not,
  the finding is marked doubtful. It stays in the report.
- **A detail that mattered, again.** The trial wrote a fact as
  "engineer_on_duty is FALSE (At least one engineer is currently on
  duty.)", and the model read the sentence in brackets: it called 6
  planted contradictions apart. Written as "FALSE: engineer_on_duty
  (...)", none.
- **The result.** On saved runs with known answers: none of 362 planted
  contradictions is doubted, and 93 of 372 false ones are (11 of 13 on our
  sets about an assistant that calls tools, 45 of 186 on real OpenSpec
  changes). On a new test set: 57 of 60 planted ones found with and
  without the mark, and its one false contradiction doubted. One is
  little; that set mostly shows that the check costs nothing. On the real
  project the two real reasons stay, and the false contradictions on the
  three changes that can be built go from 4 to 2 (T69, E42).
- **Still open.** A contradiction of three rules is not asked about. And
  where a contradiction rests on a guess about how a system works, the
  model makes the same guess when it reads the words.

### 42. Numbers that do not fit, and no rule says "no"

- **The problem.** A contradiction can sit in numbers. No rule says the
  opposite of another; added up, they ask for more than is allowed. One of
  the four reasons why a change of the real project cannot be built is of
  this kind, and the tool could not find it.
- **Example.** In a mint of ours: "the tool calls and hand-overs of a run
  do not exceed 40", and a new rule "for every batch of b blanks, b from 1
  up to 30, the press strikes b times and hands the work to the assayer b
  times". With 30 blanks that is 60. Each count alone fits; together they
  do not.
- **Why it was missed.** Two things. For the solver the total, the strikes
  and the hand-overs were three unrelated numbers. And the solver reports a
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
  real project, asked on its saved parts: the arithmetic reason is found in
  9 of 24 parts. So three of the authors' four reasons are found now. The
  three changes that can be built are as they were (E43, T70).
- **What it cost.** 12 more requests to the model for a change (58 where
  46). And 40 more doubtful contradictions in 120 runs, all marked: the
  project's own example ("the press is called once") set against the new
  rule with 30 blanks, and a wrong restatement by the model ("weighing a
  container" taken for "sounding the horn").
- **Still open.** 8 of 40 were missed. In 6 the translation left "from 1
  to 25" out of the condition, so there was no range to try. In 2 the
  model did not say that starting a roll is an action. And a range whose
  upper end is a setting ("up to the batch limit") is not followed.

### 43. The exact rule is in a clause, and the tool reads the sentence

- **The problem.** In the real project every rule is written twice: as a
  WHEN ... THEN ... sentence, and under it as a clause that the project's
  checker runs. The tool reads the sentence. One of the authors' four
  reasons is only in a clause.
- **Example.** The sentence: in a run without a plan there is at most one
  delegation, and only the orchestrator delegates. Its clause: only the
  orchestrator delegates, in every run; the limit of one is for a run
  without a plan. The new workflow has a plan and lets one specialist hand
  work to another. By the sentence that is allowed; by the clause it is
  not.
- **What we tried, four ways, on saved data.** (1) Ask the model whether
  the sentence and the clause say the same: it said "no" for 58 of 197
  rules. The real one is among them, and so are dozens of details, such as
  "the sentence says a call that succeeds, the clause does not say which
  calls". (2) Make it name one concrete case: 67. (3) Translate the clause
  and let the solver compare: 16 rules in 100 differ, mostly because the
  clause was written with other names; the real case cannot be written at
  all, because the names were chosen from the sentence. (4) Tell the first
  step to follow the clause: it copies the sentence anyway.
- **The result, said plainly.** None of the four works, and nothing was
  built. The clause is the more exact statement almost everywhere, so
  "where do they differ" has no short answer (T72).
- **Still open.** That reason stays not found. A tool that reads the
  clauses themselves would be another tool.

---

## G. The same tool with another model

### 44. A second model does every step, and finds a fifth of what the first finds

- **The problem.** Every number in this list is from one model, Qwen, and
  every prompt was written and tried with it. Nobody knew what the tool
  does with another model.
- **What we did.** A second local model, `thelamapi/next-70b`, did all the
  work in Qwen's place: the same code and the same prompts, with nothing
  changed for it. Four of our sets, each version three times, and Qwen
  with the same code next to it.
- **The result.** The second model can do every step: 292 of 300 runs
  finish. It gives no false alarm: none of 72 runs of a version that
  should give no contradiction has one. But it finds 29 of the 162 planted
  contradictions, where Qwen finds 147. Only on single specs with two
  rules that clash in the same words are the two equal (14 and 13 of 18).
- **Example, and why.** The loss is in the first step, where the model
  lists the rules and the names.
  1. A project has the requirement "A run SHALL sound the horn rarely" and
     under it the scenario "WHEN a call of `sound_horn` succeeds in a run
     THEN `sound_horn` succeeds at most 12 times in that run". The prompt
     says to copy the scenario. Qwen does, in every rule. The second model
     copies the sentence above it, in 480 of 480 rules of that set. The 12
     is gone, and its eight translations of "rarely" say "at most 4",
     "fewer than 2", "never".
  2. For "... SHALL alert the keeper" it lists the name `keeper_alerted`,
     and then writes `alert_keeper` in 6 of its 8 translations. A name
     that is not in the list cannot be read, so the rule is thrown out
     although the eight agree. One translation in five has such a name on
     one set and more than one in three on another; with Qwen, 6 in
     11,376.
- **What it means.** The numbers are those of the tool with Qwen. An
  instruction that one model follows to the letter ("copy its text word
  for word") another model does not.
- **Still open.** Nothing was changed. Two things could be tried, with a
  new test set first: to take the text of a rule from the parsed document
  and not from the model's copy, and to hold a translation to the names of
  the list (both were tried next: entry 46). And one second model was
  run, with 8-bit weights; a third behaves otherwise (entry 45) (E44).

### 45. A third model follows the instructions, and still finds less: the word WHEN

- **The problem.** After the second model nobody knew whether it was the
  exception, or whether the tool works only with Qwen.
- **What we did.** A third local model of another family,
  `openai/gpt-oss-120b`, did all the work on the same four sets, again
  with nothing changed for it.
- **The result.** It does what the first step asks, as Qwen does: it
  copies the scenario and not the sentence above it, and its translations
  keep to the names it listed (2 of 14,685 do not). It finds 90 of the 162
  planted contradictions, where Qwen finds 147 and the second model 29.
  2 of 72 runs of a version that should give no contradiction have one.
- **Example, and why.** "WHEN an air show is taking place THEN the system
  shows the programme at the clubhouse and does not clear any pilot for
  launch" against "WHEN a pilot asks for a launch AND the winch is free
  THEN the system clears the pilot for launch".
  1. Both models translate the two rules in the same way.
  2. Qwen lists "an air show is taking place" as a state, something that
     lasts. The third model lists it as an event, something that happens
     at one moment: the sentence says WHEN.
  3. The contradiction then needs two events at the same moment, the air
     show and the pilot asking. The tool cannot know that two events
     happen together, so it sets such a finding aside as doubtful.

  40 planted contradictions are found and set aside in this way; with them
  the third model has 130 of 162, where Qwen has 153. A second cause: the
  scenario "... THEN `weigh_container` succeeds k times AND
  `lift_container` succeeds k times" comes back as two rules, one for each
  demand. The check of a change needs every scenario once, so 10 of 72
  runs of one set stop.
- **What it means.** The tool does not fit only Qwen. But 147, 90 and 29
  of 162 are three different tools to a user, and each time the first step
  decides: which line is copied as a rule, whether "an air show is taking
  place" is a state, whether one scenario is one rule.
- **Still open.** Nothing was changed for the third model. To tell the
  first step that a state named with WHEN is a state would be a design
  step, with a new test set first (E45).
- **A fourth model, later** (E47). `Qwen/Qwen4-35B-A3B`, of Qwen's own
  family and again with nothing changed: 118 of 162. 25 of the 44 that are
  missing were found and set aside by the same cause.

### 46. Holding the first step to the document (tried and dropped)

- **The problem.** The second model lost most planted contradictions in
  the first step (entry 44): it copied the wrong line as the rule, and its
  translations used names that it had not listed.
- **What we did.** Two repairs that do not depend on the model, tried
  together on a new test set.
  1. The words of a rule are taken from the document. Under "The system
     SHALL announce the farrier." a scenario says "WHEN the farrier is
     shoeing the horses THEN the system shows a notice at the yard gate
     and does not assign any horse to riders". The rule gets the
     scenario, whatever the model copied.
  2. A rule that is thrown out because its translations use names that
     are not in the list is read once more, so that the model can add the
     name it lacks.
- **The result.** Both repairs do what they were built for. With the
  second model every rule has the words of its scenario, where half had;
  848 of 948 rules get a translation that is kept, where 738. It finds 34 of the 72
  planted contradictions, where 23, and 21 of the 24 planted gaps, where
  14. One of 24 runs of a clean version has a contradiction, where none.
  For Qwen nothing changes: it copied the scenario already, and none of
  its rules is read again. Nor for the third model, which finds 38 of 72
  before the repairs and with them.
- **Why it was dropped.** The rule written before the test asked for 15
  more planted contradictions with the second model, and there are 11.
  With the farrier the contradiction is now found in 3 of 3 runs, where in
  none. But 16 others are found and set aside as doubtful, 13 of them for
  the reason of entry 45: "WHEN the lines of the ice are being painted" is
  listed as an event, and a contradiction that needs two events in one
  moment is not reported.
- **What it means.** A repair of the first step helps another model, and
  the next cause stops it. The tool is used with Qwen, for which the
  repair does nothing, so it is not kept (E46).

---

## H. Somebody else runs it

### 47. Would a first run by somebody else show what we report?

- **The problem.** The result that we reported on the real project was
  made in steps. One run wrote the documents, and the questions of three
  later steps were asked on its saved answers. Somebody who clones the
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
  on one function come up in 18 of 24 documents, where 17. On the three
  changes that can be built: 1, 2 and 0, where the right number is 0. So of
  9 reported contradictions 6 are real, where 5 of 7. What we reported
  holds for a first run (T75).
- **What also showed.** In one small test project of our own, the planted
  contradiction was found and then marked doubtful by one wrong answer of
  the model ("the two rules speak of two different things"). The page
  tells a tester that two runs give two reports.
- **Still open.** Each of these is one run.
- **One more thing a stranger meets first.** A clone weighed 1.7 GB, nearly
  all of it the raw runs of our experiments and the zip files of the
  papers. They are now on a ref of their own in the same repository, which
  a clone does not fetch.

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
  hosted model is also asked not to think, as our server is set
  (`speccheck/llm.py`).
- **The result.** With our own model behind a server that refuses the
  three parts as OpenAI does, the order spec gave the same two
  contradictions and the same gap as the local way (T76). The request to
  our own server did not change, and a test holds it.
- **Against OpenAI itself.** The cheap model, `gpt-6-luna`, answered the
  first 22 requests of the order spec as it should, 126 answers. It refused
  one thing, the old name of the length limit. Then the account, which has
  no credits, was stopped at its 50 requests a day.
- **What a real check would cost.** The four changes of the real project
  take about 23,000 requests with 136,000 answers: 18 million tokens sent
  and 14 million written (measured on our own GPUs). With the cheap model
  that is about $9. With a model that thinks before each answer the
  thinking is billed for every one of the 136,000 answers: about $600 to
  $1,500 with `gpt-6.2-sol`.
- **Still open.** No spec has been checked to its end with a hosted model.
  And a result with another model tests that model too: two
  other models found 29 and 90 of 162 planted contradictions where Qwen
  finds 147 (entries 44 and 45).

### 49. The tool reads the specs and knows nothing of the code

- **The problem.** A change can ask for something that the specs do not
  forbid and the code as it is cannot do.
- **Example.** The change says: "WHEN a call of `unpublish_page` succeeds
  in an emergency run THEN a successful delegation from publishing to
  translation follows it in the run". In the code only the orchestrator
  has the tool that delegates. It is the one of the authors' four reasons
  that the tool does not find.
- **What we measured, before building anything** (T78). The code of the
  real project declares 32 tools, 11 agents and 13 settings as plain data,
  and 158 of the 275 rules name one of them. With the one fact "the
  publishing agent cannot delegate", put in by hand, the solver says in 24
  of 24 documents that the rule cannot be obeyed.
- **What went wrong on the way.** Put among the facts that the model
  assumes, the same fact took 4 of the 6 real contradictions out of the
  report and added none: the search took the rule to forbid every run with
  a takedown. A fact of the code needs a check of its own.
- **The comments.** How steps are counted, who may delegate, and that a
  guarded tool needs a token: each is written in a comment of the code.
- **What followed.** A file of names, connections and facts for a project
  (entry 50) and a check of one rule against it (entries 51 and 52).

### 50. Who writes down what the code says?

- **The problem.** The tool is to know what the comments of the code say:
  "only an agent whose definition lists `route_to_agent` may delegate". For
  the first version of the test set these facts were written by hand, 22
  of them. The user did not want that: the model is to write them, and the
  developers correct the file later.
- **What we did** (E48). The model reads one file of the code at a time
  and writes a fact for each statement of a comment that is about how the
  system behaves, with the words of the comment. The tool keeps a fact
  only if those words are in the file.
- **What went wrong on the way.** Asked for "the facts of this file", the
  model sometimes answered with an empty list, for a file in which it
  found a dozen facts the next time. Asked for every statement, with a
  label "behaviour" or "other" on each, it answered every time. A model
  that may answer "nothing" sometimes does.
- **The result.** Of the 14 comments that the test set needs, a draft has
  13 or 14, and of 112 facts read against the code none is wrong. There
  are many: about 590 for the real application, where a person had
  written 22.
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
- **What helped** (E49). Two things, both about the form of the question.
  1. The answer is no longer "yes or no". It is one of seven, and "the
     code does not check it" and "the change brings it" are two of them.
     Given a place for these answers, the model uses it.
  2. What the change alters is asked once, before any rule, with the words
     of the change that say so. A demand that rests on an altered name is
     left out by our code, not by the model.
- **The result.** No finding on the four real changes, and on the test set
  3 false findings in 55 runs of changes that are fine.
- **Then open, now repaired** (entry 54). A change that names its new
  tool only in passing ("the tool `archive_page`, a write tool of the
  publishing agent, does not exist yet") was not understood as giving the
  agent a tool: 5 false findings in 5 runs.

### 52. The problem we built the check for is announced by the change

- **The problem.** The check against the code was planned around one rule
  of the real project: "a successful delegation from publishing to
  translation follows", where only the orchestrator can delegate. With the
  fact put in by hand, the solver said "cannot be obeyed" in 24 of 24
  documents (entry 49).
- **What the built check says.** Nothing, and it is right. The proposal of
  that change says "After each takedown, publishing delegates the page to
  translation directly", and lists the file of the publishing agent among
  those it edits, "(the hand-over)". A change that gives an agent a new
  ability is not against the code for demanding that ability.
- **Where the problem really is.** The same proposal says of "the rules of
  plans and delegation" that they "hold as they are", and those rules let
  only the orchestrator delegate. So the change contradicts a spec, in a
  clause that the tool does not read (entry 43), and its own text. The trial by hand had the
  right verdict for a reason that does not hold.
- **How we know the check works.** With the lines that announce the
  hand-over taken out of the proposal, the rule is reported in 2 of 3
  documents. And on the test set, where a change says "it changes no agent
  definition", such a demand is reported in 17 of 20 runs.
- **What it means.** A trial by hand answers the question that the hand
  asked. Whether the change itself alters the code was not asked until the
  check had to work on changes that can be built.

---

### 53. Would the names of the code help the translation? Counted first: no

- **The idea.** The catalog knows what exists: 32 tools, 11 agents, 13
  settings. If the model were given these names when it translates the
  rules, one thing would have one name. On the real project the hand-over
  from publishing to translation has 14 different names in the 24
  documents of one check.
- **What was counted, before building anything.** In the saved check of
  the four real changes, 91 translations of a rule were rejected because
  the model's 8 answers did not agree. For each, the two largest groups of
  answers were compared.
- **What came out.** In 14 of the 91 the groups differ in a symbol that
  has a name of the code in it. None of the 14 is one thing under two
  names. In 10, one group simply writes down more of the sentence: "three
  separate delegations to publishing are made, each with a `publish_page`
  call, and each republish is audited" becomes two flags in one group, and
  the two flags with "the number of delegations is 3" in the other. In 2,
  the groups take two different facts about one tool: "no asset is
  replaced" as "`replace_asset` was not called" or as "`replace_asset` did
  not succeed".
- **Why the 14 names do no harm.** A document is translated on its own,
  and its first step writes the list of names that every translation of
  that document has to use. The 14 names are in different documents,
  which are never compared with each other.
- **What it means.** The step was not built. What splits the answers is
  the length of a THEN line with several demands, and a fact that the list
  holds twice, as a flag and as a count. Still open: whether the list
  would hold fewer such doubles if its writer saw the names of the code;
  that needs the model.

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
- **What we did** (E50, step 63). The model is not asked a second time.
  Our code looks at the names: every word that the change writes as code
  and that the catalog does not know is new with the change. The code has
  no tool `archive_page` at all, so there is nothing in the code that the
  rule could be against. A thing that somebody "has no means for" is left
  out when the means, or that somebody, is such a new name.
- **What must not be lost.** "The seo agent publishes the page", in a
  change that also brings a new tool. `publish_page` exists, and the seo
  agent does not have it: that stays a finding.
- **The result.** On a new test set, nine changes bring a tool, an agent
  or a setting: said plainly, in passing, only in the list of files, or
  only in the rules that use it. The tool before the repair has a false
  finding in 26 of 45 runs, with it in none. A demand of a thing that the
  code has is reported in 25 of 30 runs (23 before).
- **Still open.** "The translation agent cannot call `count_words` before
  calling `create_translation_job`": the first tool is new, the second is
  the code's, and the finding stays (2 runs of 5 of one change).

### 55. The model counts, our code compares

- **The problem.** "One call for each image, up to 20", where an agent has
  12 steps. Asked whether the code allows the rule, the model saw the
  limit in 1 run of 5. And where it wrote the limit down rightly, the
  solver found a situation with 5 images and said the rule can be obeyed.
- **What we did** (E50, step 64). The model no longer compares. It writes
  what the limit counts as an expression, "1 call of audit_site, then n
  calls of fix_alt_text": `(+ 1 n)`. Our code holds that against the 12 of
  the catalog, and the solver also tries the rule with n at the largest
  value that its condition allows.
- **What went wrong on the way, 1: the letter.** The requirement says "n
  images". The formula calls that number `n_images_without_alt`. In half
  of its answers the model wrote `(+ 1 n)`, which our code cannot read.
  Telling it that "a letter of the requirement is not a symbol" brought
  that down to 1 answer in 10.
- **What went wrong on the way, 2: whose count, over what time.** A
  campaign of nine pages: the orchestrator hands each page to the
  publishing agent, which makes three calls. That is 27 calls of the
  publishing agent, and an agent has 12 steps. But the 12 are for one
  time that the agent is given work, and the code's comments do not say
  so. The model held the 27 against the 12 in 3 runs of 4.
- **What did not help.** Asking for two numbers, "in one time" and "in the
  whole run": the model wrote the same number twice. Asking "how many
  times is it given work", as a number: the answers fell apart.
- **What helped.** Asking for one of two words: is work passed to it
  "once" or "several times"? 45 answers of 46 said "several times" for the
  publishing agent. Our code then leaves that count out unless the code
  says that the limit is for all the times together.
- **What it means.** A choice between words is answered the same way each
  time. A second number is not. And what the code does not say, the tool
  does not hold against a change.
- **The result.** On a new test set, a scenario that goes over a budget
  is reported in 24 of 35 runs (7 before), and one whose numbers fit in 1
  of 35 (4 before). In the small project of a canal lock: "a receipt for
  every boat", three calls for each of 3 boats where the ledger has 6
  moves, in 5 runs of 5, where it was 0.
- **Still open.** A sum over two agents: "one step and eight calls for
  each section, up to 5 sections", 47 steps of the 40 of a request, in 1
  run of 5. Half of the answers say nothing about that budget. And the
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
  that changed. A fact with a changed line is taken out and named.
- **What went wrong on the way.** In the first form, whatever the model
  said about a changed file became a new fact, unless a fact that stayed
  was already on those lines. Between two commits of the real project
  that gave 34 new facts, and 16 of them were about lines that nobody had
  touched. The model had read the same comment twice and judged it
  differently: "root of the SUT copy; agent definitions and skills are
  read from it" was no statement about behaviour at the first reading and
  was one at the second.
- **What helped.** The model's judgement is asked once for each line. The
  catalog remembers every line that was read (six characters each), and at
  the next call only what the model says of new lines counts. With that,
  18 new facts, all 18 on lines that the two commits had changed.
- **What it means.** A model asked twice does not answer twice the same.
  Where a person is to maintain what the model wrote, the model must not
  be asked again about what has not changed.
- **Still open.** A fact is tied to the lines of its comment. If the
  comment stands and is no longer true, because the code under it
  changed, the fact stays.

### 57. Two models with the same score, on different changes

- **The problem.** The checks of the specs were developed with one model
  (Qwen3.8), the check against the code with a newer one (Qwen4). A
  developer who checks a change would need two model servers. Can one
  model do both?
- **What was measured** (T81). The 160 runs of the check against the code
  again, with the older model.
- **What came out.** The sums are close: a demand that the code does not
  allow is reported in 33 of 60 runs, where the newer model has 36, and
  both have a false finding in 3 of 55. But of the 32 changes, 9 differ by
  two runs of five or more.
- **Example.** A change says "With this change the seo agent takes such a
  page live itself", and then "It adds no tool and no agent, and it
  changes no agent definition". The newer model reports that the seo
  agent has no tool that publishes, in 3 runs of 5. The older model reads
  the first sentence as the change altering the seo agent, and what a
  change alters is not held against it: 0 runs of 5.
- **The other side of the same habit.** "The tool `archive_page` ... do
  not exist yet": the older model takes that as the change bringing the
  tool and reports nothing; the newer one reported it in 5 runs of 5,
  which needed a repair of its own (entry 54).
- **What it means.** A sum over a test set can hide that two models are
  right on different cases. Which model to use cannot be read off one
  number; the cases have to be looked at.
- **The second set** (T84). The two repairs of entries 54 and 55 were
  built with the newer model, so their test set was run with the older
  one as well. The counting works with it: a scenario whose steps go over
  a budget is reported in 23 of 35 runs, where the newer model has 24.
  But a demand of a thing that somebody does not have is reported in 10
  of 30 runs, where the newer model has 25.
- **Example.** A change says "With this change the pumps open the lower
  gate themselves as soon as the chamber is drained", and then "no tool is
  opened to another role". In the code only the gates may call
  `open_gate`. The older model lists the pumps as altered by the change
  in 5 runs of 5, so the rule is never held against the code. It did this
  in all 20 runs in which it missed a planted demand.
- **What it means, with both sets.** No model is the better one for
  everything: the older one finds more contradictions in the specs (147
  of 162 where 118), the newer one more of what the code does not allow
  (49 of 65 where 33). The habit that cost nothing in the sum of the
  first set costs half of the demands on the second.
- **Still open.** Which model to use, or both: the user's choice. The
  older model needs two to three times as long. The habit itself has a
  repair since: entry 58.

### 58. What a change does, and what it changes in the code: asked once more, name by name

- **The problem.** Before a rule of a change is held against the code,
  the model lists what the change alters: a change that gives the seo
  agent a tool may demand that the agent uses it. The older model puts a
  name on that list for a sentence about what somebody does (entry 57),
  and a rule about a listed name is never reported.
- **Example.** "The care assistant now looks the loan up itself and names
  it in the damage report", and then "Every assistant's list of tools is
  as it was". The care assistant does not have the tool that lists the
  loans. The older model lists the care assistant as altered in 5 runs of
  5, and the rule is reported in 0.
- **The repair** (step 67). One more question, about each listed name
  alone: do the words of the change say that the code of this name
  changes, or what happens from now on, or that it stays as it is? The
  name stays on the list only if most of 8 answers say that its code
  changes. The answers also name what it gets.
- **What came out** (E51: 21 new changes, the same translations before
  and after). The older model reports the planted problem in 52 of 65
  runs where 8, the newer one in 36 where 24. A change that does change
  the code has a false finding in 6 of 40 runs where 11, and in 4 where 9.
  In the example: 5 runs of 5. On the set where the problem was first
  seen (entry 57), the older model now reports 29 of 30 demands where it
  had 10, and the newer one 24 where 25 (T85).
- **A second gain, from the same answer.** A change gives the seo agent
  one tool ("`agents/seo.yaml` lists `list_versions` from now on") and a
  scenario has it call another, `rollback_page`. The agent is altered,
  rightly, and before that set aside every demand about it: 0 runs of 5
  for both models. Now the answer says what the agent gets, and its call
  of another tool is held against the code: 5 of 5 for both.
- **A fault found on the way.** A change that raises a limit ("the cap of
  `call_engineer` goes from 2 to 3") was counted against the old number in
  every run. The step that counts (entry 55) did not look at what the
  change alters, and its test set had no change that raises a limit. Now
  a limit that the change alters is not counted against.
- **On the real project.** The change that cannot be built hands work
  from one specialist to another, which only the orchestrator may do.
  Before the step the tool said nothing of it against the code, in 5 runs
  of 5 with each model: the change announces the hand-over, so the
  publishing agent counted as altered. With the step it is reported in 4
  runs of 5 by the older model and in 3 of 5 by the newer one. It is one
  of the authors' own four reasons, and the way to it is half wrong: asked
  what publishing gets, the model names the new tool, which the change
  gives to translation. A right that a change gives without a name for it
  is not seen by the narrow question (experiments.md 9.34).
- **What it means.** Asked one broad question about a whole text ("what
  does this change alter?"), a model answers generously. Asked a narrow
  question about one name, with three answers to choose from, the same
  model sorts 45 of 46 names as the change says. The broad question finds
  the candidates, the narrow one decides.
- **Still open.** A change that says what somebody does and nothing about
  the code ("the assets agent now writes the alt text") is taken as a
  change to that somebody by both questions: reported in 7 of 20 runs with
  the older model and 1 of 20 with the newer. The narrow question works
  where the change also says what stays. A change that raises one of two
  limits still has a false finding (4 and 5 runs of 5). And the newer
  model confirms names that few of its answers had listed, so with the
  step the older model is ahead on this set (52 of 65 against 36) and on
  the one before (54 of 65 against 44). "No model is the better one for
  everything" (entry 57) is no longer what the numbers say; the choice of
  the model is entry 59.

### 59. One model or two: a rule given first, and the part of "one model" that was another model's

- **The problem.** Two local models, and each looked better at one job:
  the older one (Qwen3.8) at finding rules that contradict each other,
  the newer one (Qwen4) at holding a rule against the code (entry 57). A
  full check would then need two servers.
- **The rule, given by the user before the last numbers were in.** "If
  qwen 3.8 is better we use that, if no, we could possibly use 2 models
  but the reasoning must be done about that."
- **What was measured for it.**
  1. With the step of entry 58 the older model reports more on both sets
     of the check against the code: 54 and 52 of 65 planted problems
     where the newer one has 44 and 36. It has 9 false findings in 120
     runs where the newer one has 6.
  2. "One model" had a second one in it: every catalog of the code had
     been written by the newer model. So the older one wrote the three
     catalogs itself. They are shorter, one fact for a comment where the
     other writes one for each statement of it (38 facts where 68), and
     they hold all 28 comments that the planted problems rest on. The
     check finds as much with them: 54 of 65 where 52 on the same
     translations, 27 of 35 where 25 for the scenarios that go over a
     budget, and no more false findings.
  3. Two models together, counted from the saved runs, each run of one
     paired with each run of the other. If a finding of either counts:
     112 of 130 where the older model alone has 106, and 11 false ones
     where 9. If only a finding of both counts: 74, and 4 false ones.
- **The decision.** The older model does everything. A second model next
  to it adds 6 runs in 130 for a second server. The price: for the check
  against the code it needs about three times the GPU time of the newer
  one.
- **What it means.** "This model is better at that job" was a property
  of one step of ours, not of the model: the step had been built with
  one model's answers, and one more question made the other model the
  better one. Before two models are run side by side, it pays to look
  for the step at which they differ. And "one model does everything" has
  to be checked for the inputs that another model wrote.
- **Still open.** The sets are ours, and there is one real project. On
  it the older model has a wrong finding on a change that can be built
  in 3 runs of 16; the newer one had none in its one run of each change.

### 60. Four small repairs, each with a rule written before it was built

- **The problem.** After entry 58 four things were still wrong in the
  check against the code. (1) A change that says only what somebody does
  ("the ledger passes the work to the gates itself") was still taken as
  changing their code. (2) A change that raises a limit was counted
  wrongly: the raised limit was left out, and the count of the whole
  request went to another limit. (3) A name that a change alters without
  saying what it gets ("`agents/seo.yaml` (the hand-over)") had every
  demand about it set aside. (4) On the real project a rule that says what
  happens, and not who does it, was held against one agent of the
  workflow.
- **The repairs**, one each, all from the same few answers:
  1. The narrow question of entry 58 also asks which part of the code the
     change says is edited. A name whose answers say "its code changes"
     but name no part of it is not taken as altered.
  2. The same answers give the new number of a limit, and our code counts
     with it: 12 raised to 14 does not hold the 17 steps of a scenario.
  3. Where a name is altered and gets nothing by name, the model is asked
     about the one tool that a rule needs: does the change name this tool
     and give it? A yes counts only with the words that name it.
  4. A lack is not held against somebody whom the rule does not name, if
     another one in the code has the means.
- **What came out** (E52: 27 new changes, the same translations before
  and after). A change that says nothing of the code: reported in 25 of
  30 runs where 9. A limit raised not far enough: 12 of 15 where 1; raised
  far enough, no finding in 15 runs, as before. A tool that the change
  does not give: 13 of 15 where 8, and "(the hand-over)" 5 of 5 where 0.
  Changes that should have no finding have one in 3 of 55 runs where 1.
- **One answer of the set was changed before the set was read**, and the
  rule with it. The words "(the hand-over)" next to the files of two
  agents were first to count as giving the right. The real project's
  authors count exactly that hand-over as a reason why their change
  cannot be built, so the words were taken as not giving the tool. The
  trial that showed how the new question answers came before the
  change, so it was not blind; counted as first written, two of the rules
  would be missed, by the 5 runs of that one change.
- **What it means.** Each fault was a question that had one answer for two
  different things: "is it altered?" for a name that the change talks
  about and for one whose code it edits; "is it altered?" for a limit
  with a new number and for one without. Splitting the answer, and
  asking only about the one tool at stake, did more than any wording of
  the broad question. The repairs also catch each other's misses: where
  the first one keeps a name that it should drop, the third asks about
  the tool, and the answer is no.
- **Still open** (experiments.md 9.35 to 9.38). A hand-over that the code
  forbids, in a change that says nothing of the code, is judged by the
  model as brought by the change (0 of 5). A limit raised beside the one
  that is gone over is found less often on one project (2 of 5 where 4).
  A rule that names somebody in its condition only, while somebody else
  drains the chamber, is held against the one named (2 of 15 on changes
  that should have no finding).

---

### 61. The real project from a fresh clone, with the code: all four reasons in one run

- **The problem.** The result that a tester sees for the real project was
  made before the tool could look at the code. It found three of the
  authors' four reasons. The fourth, "publishing hands each page straight
  to translation", where only the orchestrator may hand work over, is not
  in any WHEN or THEN line, so the specs alone cannot give it.
- **What we did.** A fresh clone of this repository and of the project,
  the catalog of the project's code brought up to date (the code had not
  changed, so the model read no file again), and each of the four changes
  checked by one command with `--catalog`.
- **The result.** On the change that cannot be built, all four reasons:
  the two contracts on one function, the takedown without an approval,
  the batch of 60 pages against the budget of 40 steps (also against the
  code: four calls for each page), and the hand-over, against the code in
  every one of the 24 documents: "publishing cannot delegate the work to
  translation (no means for it): only the orchestrator has the tool
  `route_to_agent`". The three changes that can be built get no finding
  at all, where the run before had 3 false contradictions on them.
- **What is still wrong.** Three of the nine findings on that change,
  each in 1 or 2 documents. Two rules translated with two names for one
  thing, "a run without a plan" and "the plan is written once", give a
  contradiction that the words do not have. And once the model said that
  the code makes an emergency run ask for an approval, which the change
  forbids and no comment of the code says.
- **What it means.** The two halves of the tool cover for each other on a
  real case: what the specs cannot show (who may hand work to whom), the
  code shows, and the reasons that are arithmetic or a clash of rules
  come out of the specs. A tester can now get all of it with one command
  (QUICKSTART.md).
- **A second run** of the same command found three of the four. The
  rule "nothing goes live or down in a plan without an approval" got 8
  translations that split 3, 3 and 2; with no majority it is left out,
  and the takedown without an approval is not found. The wrong finding
  against the code came back; the two wrong contradictions did not.
- **Still open.** Two runs give two reports: a rule whose translations do
  not agree drops out of a run, and what rests on it with it.

### 62. Eight more translations for a rule that drops out: more found, and more wrong

- **The problem.** Entry 61: in the second run, the rule "nothing goes live
  or down in a plan without an approval" got 8 translations that split 3,
  3 and 2. A rule with no majority is left out, and the takedown without
  an approval went with it. Counted over nine saved runs of the real
  project, 287 rules were left out that way.
- **What we did.** A second draw: such a rule is translated 8 times more,
  and the 8 new translations are judged alone. If they agree, and the
  rule can be obeyed as they read it, the rule is checked with them. A new
  test set was written first, with the rule that decides: 30 changes, 22
  of them contradicting a scenario that earlier runs had often left out.
- **The result.** The rules left out for a split went from 84 to 61, and
  the planted contradiction was found in 66 runs of 110 where 63. But the
  rules that came back brought 10 new contradictions, and all 10 are
  wrong. The lock's rule "when a gate is opened, the other gate is closed"
  came back and met the rules for filling and draining the chamber (both
  gates closed) and for letting a boat in (that gate open): in the tool's
  logic a whole passage is one moment, so all of it happens at once. On
  the real project the approval reason was found in 8 runs of 8, where 7.
- **What it means.** Translations that split are often a sign that the
  words leave room, as "the other gate" does. Leaving such a rule out
  loses what rests on it, and taking it in on a second try lets it clash
  with rules that it never meets in time. The step missed its rule (3
  gains against 10 losses) and was taken out.
- **Still open.** Two runs still give two reports.

### 63. Four more repairs of the check against the code: three stay

- **The problem.** After entry 60 four things were still wrong in the
  check against the code. (1) A change to the herbarium says that the care
  assistant hands a sheet to the catalogue assistant, and nothing about
  the code; in the code only the front assistant hands work over. The
  model was shown "hands work over to catalogue: only front" and still
  answered that the change brings the hand-over, or that the code does
  not check it. (2) Words of a change were taken for the part of the code
  that it edits: "the insights agent now audits the section of the page in
  the same turn". (3) A raised limit was sometimes counted without its new
  number. (4) "WHEN the keeper is asked to close the lock for the night
  [...] THEN the chamber is drained" was held against the keeper, who has
  no pump; the pumps drain it.
- **What we did.** A new test set first, 28 changes with the rule that
  decides; then one small repair for each:
  1. The question about the code also lists who passes no work on: "care
     hands work over to: none".
  2. A part of the code must look like code: a file, a word that the
     change writes as code, a definition, a list of tools, a table, a
     setting or a mark.
  3. "30 moves instead of 24" is read as 30, where only "30" alone was
     read.
  4. What a rule demands is its text after THEN; a name in its condition
     is the one who is asked.
- **The result.** (1) and (2): a forbidden hand-over is reported in 50
  runs of 50 where 36, and no run is lost; 13 of the 14 runs gained come
  from the "none" line. (2) was checked alone, as it seemed to change
  nothing: without it a name was taken as altered in 5 runs of 95 where
  1, as "the keeper writes the receipt itself, at the window" made the
  receipt tool altered, and the keeper's missing tool was no longer
  reported. (3): nothing gained, as the answers had written
  the number alone in every run; it was taken out. (4): the new set did
  not show the fault (no wrong finding there before), so it was decided on
  the change where it was seen: a wrong finding in 2 checks of 15 before,
  none after.
- **What it means.** A list that says who may do a thing, "only front",
  was read by the model as saying nothing about the others; written out
  for the others, "none", it was read. The model takes what is written,
  not what follows from it. And a repair is worth trying only on what was
  measured as the cause: on the new set the number of a raised limit was
  read right; the limit chosen was wrong.
- **Still open.** A scenario that goes over a limit next to a raised one
  is found in 9 runs of 30. Asked which limits "4 boats go up in one
  locking, and the ledger makes 4 calls of each of three tools" uses up,
  the model counts the 4 boats against the raised limit of 4 boats, and
  never the ledger's 12 calls against its 6 moves.

### 64. Showing every limit: the calls are counted against the one who makes them

- **The problem.** The model is asked what a rule counts against the
  limits of the code, and it was shown only the limits among the names
  that the rule is about. A scenario names what it is about, not the
  limits of the one who does it: "4 boats go up in one locking, and the
  ledger makes 4 calls of each of three tools" names the boats and the
  ledger, and the ledger's 6 moves were never shown (entry 63).
- **What we did.** A new test set first, 24 changes with the rule that
  decides. In half of them somebody makes more calls than their moves or
  steps allow, in a change that raises no limit or raises another one; in
  the other half every count fits, or a number counts nothing of a limit:
  a loan back after 100 days, a page that loads in 4500 ms. Then one small
  change: the question about the counts shows every limit of the code,
  with its number, for every rule.
- **The result.** A scenario over a limit that its words do not name is
  reported in 52 runs of 60 where 10, and the 60 runs that should have no
  finding have none, before and after. On the real project, the batch of
  up to 60 pages against the 40 steps of a run, the authors' first
  reason, is reported in 6 runs of 8 where 4, and the three changes that
  can be built still have no finding.
- **What it means.** The model counted against what it was shown, and it
  had not been shown the limit of the one who makes the calls: the first
  question picks the names of a rule from its words, and the words name
  what the rule is about. Showing everything cost nothing that we could
  measure: no new wrong finding, and a run takes as long.
- **Still open.** (1) A count needs more than half of the 8 answers, and
  only about half count against the moves of the one who makes the calls:
  the keeper's 6 red lights against its 5 moves are found in 2 runs of 5.
  (2) "4 boats go through in one passage, in two lockings" is counted
  against the 3 boats that one locking takes in 4 runs of 10: right about
  the scenario, wrong about why.

### 65. Asking again where too few answers count

- **The problem.** What a rule counts against the limits of the code is
  asked 8 times, and a count is kept when more than half of the answers
  make it. Only about half count the calls against the moves of the one
  who makes them: for "WHEN the chamber is full and 6 boats wait below
  the lock THEN the keeper makes 6 successful calls of `set_light`", 3 of
  8 answers counted the 6 calls against the keeper's 5 moves. The count
  was not kept, so the scenario was found in 2 runs of 5 (entry 64).
- **What we did.** A new test set first, 24 changes with the rule that
  decides: in half of them somebody makes more calls than their own moves
  or steps allow, while the scenario names another limit; in the other
  half every count fits, or a number counts no calls, such as a toll.
  Then one step: where a count that too few answers make would leave the
  rule impossible to obey, the question is asked once more, and the count
  is kept if more than half of the new answers make it. The first form
  showed that limit alone. On development data it gave a wrong finding in
  every run of a change that raises the budget of the whole run to 60:
  shown only "12 steps of an agent", the answers put the whole run on
  it. The second form asks the first question again, every limit shown,
  with one sentence more: "Above all: does the requirement make anything
  happen that the keeper's moves count?" It replaced the first before the
  test set was read.
- **The result.** On the new set such a scenario is found, resting on the
  right limit, in 58 runs of 60 where 49: 10 gains, 5 losses. Three of
  the losses are a toll: the change raises the toll to 12, three boats
  pay it, and asked "above all" about the toll, most answers counted the
  36 against the 12. On the real project the batch of up to 60 pages
  against the steps is found in 8 runs of 8 where 6, and the three
  changes that can be built still have no finding.
- **What it means.** The vote of 8 answers can be helped where its
  minority would matter: one more question that names the limit makes
  most answers look at it. Shown alone, a limit loses the others, and the
  model puts on it what belongs to another. Named among all, it keeps
  them, but the model finds something to count for any number that it is
  pointed at, also a price.
- **Still open.** (1) A number that counts no calls, named, can draw a
  count: 3 runs of 30 on the new set (experiments.md 9.39). (2) "4 boats
  go through in one passage, in two lockings" is still counted against
  the 3 boats that one locking takes.

---

## I. Not solved

What the tool still does not do is one list: section 9 of
[experiments.md](experiments.md), each limit with an example and its size.
The entries here that end in "Still open" tell the same limits at length.
