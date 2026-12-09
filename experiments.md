# What was tried: the register

One row for every idea that was tried in this project, whether it stayed or
not. It is here so that nobody, a person or an AI assistant, tries a failed
idea a second time without knowing that it failed, and why.

The other documents tell the story (GUIDE.md), the problems
(research_issues.md) and the experiments in the order they happened
(research_log.md). This one is for looking things up.

## How to use it

1. **Before you try something, look for it here.** The sections follow the
   steps of the tool, so go to the step you want to change; or search the
   file for a word ("temperature", "limit", "clause").
2. **A row marked "dropped" or "taken out" is closed.** Open it again only
   if you can say what is different this time. The column "Before trying
   again" says what would have to be different.
3. **After every attempt, add its row, also when it failed.** A failed
   attempt needs: what was tried, on what data, the numbers, why it failed,
   and its entry in research_log.md. A failure that is not written down
   will be repeated.
4. **Numbers are counts of runs** unless a row says otherwise: "12 of 12"
   means that the same spec was checked 12 times and the planted
   contradiction was found every time. "Where 3" is the number before the
   change.

What the verdicts mean:

| Verdict | Meaning |
|---|---|
| **kept** | in the tool; it met the rule that was set before it was built, or was measured to gain |
| **kept, rule not met** | in the tool by a decision that is written down, although the test set before the build was not met in full |
| **kept, weak** | in the tool, does no harm, helps little |
| **option** | in the tool, off unless asked for |
| **dropped** | tried on saved runs or in a short trial, and never built into the tool |
| **taken out** | built, failed its test, removed from the code again |
| **measured** | a count that settled a question; nothing was built |
| **limit** | a known weakness that is written down; nothing was tried, or the one try failed |

Where a row names an entry: "T39" and "E31" are entries of research_log.md
(T: a trial on data that had been seen; E: a test on a set written before
the step). "Step 46" is in the list of steps at the end of that file, and
from step 44 on the plan of each step, with the rule that was set before it
was built, is there as well.

## Eight lessons that hold across the rows

Read these first. Each one cost several failed attempts.

1. **A sentence added to the first prompt moves something else.** The first
   step lists the rules and picks the names that everything after it uses.
   Sentences added there were dropped again and again: each changed nothing
   for its case (1.2, 1.4, 1.13, one of 1.3) or moved something else (the
   other of 1.3, 1.10). Those that stayed say what a name stands for, and
   were tested on a set written for them (1.5, 1.9).
2. **Repair late, and test on saved runs.** What worked was nearly always a
   question about a finding that was already there, asked at the end. It can
   be tried on thousands of saved runs in minutes, with no new run of the
   whole tool (sections 4 and 6).
3. **A question works when the model first writes down what each side says,
   and only then answers.** Asked for a reason and an answer, it compares
   the wrong things (4.12 against 4.13; 4.14).
4. **Ask about the two things together, not about one.** A question about
   one rule at a time doubted planted contradictions (4.15; the form that
   stayed is 4.14).
5. **Tell the model what is no reason.** Left alone it argues from how a
   system usually works ("a request that is refused leaves a log entry").
   Every question that stayed says what does not count (4.3, 4.5, 4.7,
   4.10).
6. **More questions bring more wrong answers with the right ones.** Raising
   a limit was free on one set of ours and not on the real project (4.4,
   4.11).
7. **Running twice does not vote a finding in or out.** It removes what the
   model gets wrong once, not what it gets wrong every time, and it loses
   planted contradictions that one run of three finds (7.6, 7.7).
8. **What is not in the sentence that the tool reads cannot be found.** The
   names come from the WHEN and THEN lines. A fact that is only in another
   notation under the lines stays out of reach (8.2).

And one rule of work, not a lesson: a new test set is written and committed
before a design is changed, with the rule that decides whether the change
stays. Since 2026-11-29 a step that misses its rule is taken out, not kept
as an option (7.6). Four earlier steps that missed theirs in whole or in
half stay by a written decision (2.10, 4.3, 4.11, 6.5); two of them were
counted again later, and gain (2.10, 4.11).

## The register

### 1. The first step: reading the document and choosing the names

| # | What was tried | For what problem | What came of it | Verdict | Before trying again | Where |
|---|---|---|---|---|---|---|
| 1.1 | The model's "thinking" mode for choosing the names | better names | one call spent 109 seconds and all its tokens on reasoning, and never answered | dropped | a server on which the thinking has a limit of its own | T2 |
| 1.2 | Telling the model to read each requirement literally | names that guess more than the words say | the descriptions of the names did not change on the spec it was for | dropped | it was two wordings and four runs on one spec: an indication, not a rate | T3 |
| 1.3 | Sentences about events and states in the prompt, two of them | a state read as an event, and the other way round | "a failure is a happening" gave the event in 2 of 12 runs and got the Kiro blog's contradiction marked doubtful in 8 of 8 (T10); a sentence about a state after WHEN changed nothing (T12) | dropped | a run of every development set, not of the one case | T10, T12 |
| 1.4 | A sentence: "remove" and "keep" are opposites | "delete the listing" against "keep every listing for seven years" | nothing more found (0 of 3 on two specs, 3 of 3 on the third, as before): the period became a stored state with an age, and the 8 translations of that rule then scattered and were rejected in 6 of 6 runs | dropped | the misses have three causes (9.1); the sentence moved the problem and did not remove it | T14 |
| 1.5 | A happening that is counted gets a name for the happening and one for the count; each rule gets the event it reacts to | "the doors fail to close for the third time" written as a count alone | counted failures get their event in 72 of 72 runs, and their false contradictions are all marked. A first wording of the sentence lost a planted contradiction and was narrowed to counts (T8) | kept | | steps 17, 20; T8, E9, E10 |
| 1.6 | More room for the answer of the first step (8,192 to 24,576 tokens) | a document of 100 requirements | 6 of 6 contradictions, the gap 3 of 3; room for about 140 requirements | kept | | step 27; E14 |
| 1.7 | Reading a long document in pieces, each with the names so far | half of the rules of real specs gave the checks nothing | the real rules got their names, but no more of them got a translation that 8 answers agree on; more runs stopped; our own long documents got contradictions that nobody planted | taken out | a way to keep the names of the pieces from overlapping; the vote of 2.9 did more | step 38; T28, E24 |
| 1.8 | The list of names is repaired where a name is not a word, is given twice, or a list of values has one value | 6 to 19% of runs stopped (`.claude`, `timed out`, 201) | 48 of 48 runs finish, where 7 | kept | | step 39; T29, E25 |
| 1.9 | In a spec about whole runs, the step is told that a name is a fact about the run | a name described as a moment ("a call is being made"), so that a call approved earlier "is not being made now" | names described as a moment: 0 of 723, where 85 of 752; a contradiction of three rules found in 12 of 12, where 3 | kept | | step 52; T49, T50, E36 |
| 1.10 | Telling the step to name the call in a name ("the agent making the call of X") | "the agent making it" became one fact about the run, so two rules about two calls clash | tried in two wordings; planted contradictions found fell from 35 of 36 to 33 and to 30, because the facts of an example then got names of their own | dropped | nothing at this step; the remedy is the question of 4.12 | T58, T59 |
| 1.11 | A scenario that the model lists once for each of two events is one rule | 11 of 36 runs stopped for "WHEN a call of this tool or of that tool is made" | 36 of 36 runs finish, where 25; planted contradictions found 23 of 24, where 14 | kept | | step 49; T45, E33 |
| 1.12 | For a change checked on a saved model: one more paragraph, to read a new rule by its own words | a new rule tied to a saved event that it does not name | cured the case it was written on (54 of 54 on that set, where 50); on its own test 72 of 72, where 71, and a new rule is tied to a saved event as often as before (6 of 18 both ways) | kept, weak | showing the model the scenarios that exist, next to their names (not tried) | step 35; T25, E21 |
| 1.13 | Telling the step to write a rule as its clause has it, where the clause differs from the lines | 8.2 | no rule text changed, in 3 of 3 runs: the step copies the lines, as its prompt asks first | dropped | see 8.2 | T72 |
| 1.14 | Another model does every step, with nothing changed for it (`thelamapi/next-70b`, 70B) | every number is from one model | it can do every step (292 of 300 runs finish) and gives no false alarm (0 of 72 runs of a version that should give no conflict), but it finds 29 of 162 planted conflicts, where Qwen finds 147. The cause is here, in the first step: it copies the sentence of a requirement and not the scenario under it ("A run SHALL sound the horn rarely" for "at most 12 times"); its translations use names that it did not list (20% and 37% of them on two sets; Qwen: 6 in 11,376); it lists a state said with WHEN as an event | measured | the first two were tried and dropped (1.16, 2.14); the third is the "next" of 1.15 | E44 |
| 1.15 | A third model does every step, with nothing changed for it (`openai/gpt-oss-120b`) | 1.14: is the second model the exception, or does the tool fit only Qwen | it follows this step as Qwen does (it copies the scenario in 848 of 864 rules of one set; 2 of its 14,685 translations have a name it did not list) and finds 90 of 162 planted conflicts, where Qwen finds 147 and the second model 29; 2 of 72 runs of a version that should give no conflict have one. 40 planted conflicts are found and set aside as doubtful: it lists a state said with WHEN ("WHEN an air show is taking place") as an event. 10 of 72 runs of one set stop: a scenario with two demands comes back as two rules, R5.1 and R5.2 | measured | to tell this step that a state named with WHEN is a state, as a design step with a new set first | E45 |
| 1.16 | The words of a rule that carries the label of a scenario are taken from the document, not from the model's copy | 1.14: the second model copies the sentence above a scenario ("The system SHALL announce the farrier." for "... does not assign any horse to riders") | tried with 2.14, as step 60. With the second model all 576 labelled rules of the test are the scenario, where 288; it finds 34 of 72 planted conflicts, where 23, and the rule set before asked for 15 more. For Qwen nothing changes: its copy is the scenario already (in 30,307 of the 30,362 rules of its saved runs). Nor for the third model: 38 of 72 either way | dropped | the conflicts that are still lost are found and set aside: they need two events in one moment, because a state said with WHEN is listed as an event (1.15). Not the same step in another form | step 60; T73, E46 |
| 1.17 | A hosted model of OpenAI in the place of the local server (`--base-url https://api.openai.com/v1 --model gpt-6-luna`, the key in `.env`) | somebody who tries the tool may have no GPU | the request is the same. What a hosted model refuses in it (`max_tokens`, a temperature of our choice, `n`) is left out from then on, and the model is asked not to think. With our own model behind a stand-in that refuses the three as OpenAI does, the order spec gives the same two contradictions and the same gap as the local way, in 164 requests of one answer each. Against OpenAI itself: `gpt-6-luna` answered the first 22 requests of the order spec as it should (126 answers, it refused only the name `max_tokens`), then the account, which has no credits, was stopped at 50 requests a day. **No spec has been checked to its end with a hosted model.** `--reasoning low` lets the model think; not tried. All four changes of the real project would take about 18 million tokens sent and 14 million written: about $9 with `gpt-6-luna` without thinking, about $600 to $1,500 with `gpt-6.2-sol`, which always thinks | kept, as a second way to connect. Nothing is measured with a hosted model | such a run is billed and sends the text of the spec out: only when the user asks. A result with it tests that model as well (1.14, 1.15) | T76 |
| 1.18 | A fourth model, `Qwen/Qwen4-35B-A3B`, which the user asked for | the runs of the steps on knowledge of the code are to be made with it | it is served on both logins, from an environment of its own with a nightly build of vLLM and the FP8 weights (T80); it thinks before it answers unless the server switches that off. Nothing tuned: 118 of the 162 planted contradictions, where Qwen3.8 finds 147, `gpt-oss-120b` 90 and `next-70b` 29. 25 of the 44 that are missing were found and set aside as doubtful, by the cause of 1.15 (a state listed as an event); of the conflicts that need a sum it finds 5 of 12, where 10. Every run finishes, no conflict where none was planted, every gap found | measured. It is the model of steps 61 and 62; the default model stays Qwen3.8 | a step for the state listed as an event (1.15) would help this model too | T79, T80, E47 |

### 2. Translating one rule

| # | What was tried | For what problem | What came of it | Verdict | Before trying again | Where |
|---|---|---|---|---|---|---|
| 2.1 | Each rule translated 8 times; the translations grouped by meaning with the solver | one translation can be wrong or one of two readings | finds unclear rules, not contradictions | kept | | step 3; E1 |
| 2.2 | A lower temperature for every sample: translations, facts, links, answers (0.3, 0.5, where 0.7) | fewer scattered translations | nothing changed for contradictions, gaps or false alarms; at 0.3 the planted unclear rules with "only" fell from 8 of 9 found to 3 | dropped | nothing: two runs at 0.7 differ more than the temperatures do | step 28; T17 |
| 2.3 | Asking "could a developer take the words the other way?" | unclear rules that all 8 translations read the same way | 12 flags in 12 runs of clean specs and 32 other flags, where the form that stayed has 0 and 4; it found 9 of 18 planted unclear rules, where 5 | dropped | the question that stayed shows two readings and one concrete situation (2.4) | T7 |
| 2.4 | A question about one concrete situation: which of two readings do the words mean? | the same | about half as many flags on clear rules (6 where 11; 7 where 12), and fewer planted unclear rules found than with the 8 translations alone (14 of 36 where 17; 14 where 19): a dial, not a fix | kept | | steps 14, 16; T6, T7, E7 to E9 |
| 2.4a | The first forms of that question and of 3.5 | the same | "list other readings, or an empty list": almost always empty. For a link, "is the rule broken in this situation?": every link confirmed, the wrong ones too. Readings that borrow a condition from another rule: false flags. A draft that silently replaced the translation | dropped | | T6, T7 |
| 2.4b | A translation must get 7 of 8 answers to stand, where more than half | fewer wrong translations kept | 27 of 36 on the data it was tuned on; on its own test 16 of 36, with more flags | dropped | a threshold tuned on seen data did not hold once | T8, E9 |
| 2.5 | A second model translates every rule; where it reads otherwise, the rule is unclear | one model finds half of the unclear rules | 30 and 32 of 36 found. Price: flags on clear rules of clean specs, 15 and 9 in 18 runs, where 7 and 5; 9 where 2 on a spec of 100 requirements | option | | steps 18, 24; T9, T13, T26, E9, E12 |
| 2.6 | Other thresholds for the second model | fewer questions on clear rules | they only trade questions for finds | dropped | nothing new to learn here | T9, T13 |
| 2.7 | A finding says when it holds with only one reading of an unclear rule | a contradiction that rests on a reading nobody chose | each finding of that kind says so, and each unclear rule says what its other reading changes | kept | | step 25; T15 |
| 2.8 | A rule whose translation demands nothing is left out and reported as "not checked" | a rule that looked checked and was not | such rules are named in the report | kept | | step 38; E24 |
| 2.9 | Translations that differ only in the names they use vote | on real specs half of the rules had no translation that 8 answers agree on | rules of no use to the checks: 28% and 36%, where 54% and 62%; 2 of 33 planted unclear rules are no longer flagged. Without its condition (the strongest translation that more than half entail) the vote would accept 30 of 72 planted unclear rules, with it 5 | kept | | step 40; T27, T30, E26 |
| 2.10 | A rule with no name for what it demands is read a second time, alone | the first step lists no name for some demands | on its own test one point, which is what two runs differ by, and 22 of 26 planted contradictions where 24. Counted later on the real project: 202 of 236 such rules get a translation. In its first form every added name stayed, and 24 of 167 were used by no translation | kept, rule not met | | step 41; T31, E27, T68 |
| 2.11 | A rule whose translation can never be obeyed ("... THEN false") is read a second time | such a rule clashes with every rule that makes its condition true | 7 of 9 repaired; planted contradictions found 35 of 36, where 33; 42 of 66 on the real project | kept | | step 55; T56, T57, E39 |
| 2.12 | Leaving such rules out of the checks | the same | no fewer false contradictions: 2 go, and 2 that the rule had hidden appear | dropped | nothing: 2.11 is the remedy | T52 |
| 2.13 | The clause under a scenario translated as a second reading and compared by the solver | 8.2 | not confirmed for 16 rules in 100, mostly because the clause was written with other names; the one real case cannot be written with names that were chosen from the lines | dropped | see 8.2 | T72 |
| 2.14 | A rule that is not accepted, and of whose translations half or more use a name that is not in the list, is read a second time | 1.14: for "... SHALL alert the keeper" the second model lists `keeper_alerted` and writes `alert_keeper` | on saved runs 301 of 418 such rules are accepted after it (telling the model which names are not in the list: 58). On its test, with 1.16: 848 of 948 rules accepted, where 738; planted gaps found 21 of 24, where 14; planted conflicts 34 of 72, where 23, below the 15 more that the rule asked for; 1 of 24 runs of a clean version with a conflict, where none. No rule of Qwen is read again for it | dropped | see 1.16 | step 60; T73, E46 |

### 3. Assumed facts and links

A fact is something the model says is true by the meaning of the words
("access cannot be both granted and denied"). A link says what one rule
demands in the names of the other rules.

| # | What was tried | For what problem | What came of it | Verdict | Before trying again | Where |
|---|---|---|---|---|---|---|
| 3.1 | Facts used as plain truths | two names for opposite things | a wrong fact with 7 of 8 votes hid a real contradiction | dropped | never: a fact may add a finding or make one doubtful, and nothing else (3.2) | T1 |
| 3.2 | Two searches: the rules alone, then with the facts; a finding says which facts it needs | the same | a fact cannot remove a finding; the report quotes it | kept | | step 6; E2 |
| 3.3 | Keeping facts that only a few of 8 answers state | more contradictions found | wrong contradictions in up to 10 of 30 runs | dropped | nothing: a fact needs more than half | E3 |
| 3.4 | Links: a rule said again without its own name | "remove the record" against "retain the record" | the Kiro blog's second example found in 8 of 8; planted contradictions found 92%, where 73% | kept | | step 11; T5, E5 |
| 3.5 | A link is tested by a question about the rule's own words | a link can be wrong | a link stays only if most answers say the words demand it | kept | | step 15; T6 |
| 3.6 | A fact that makes a rule impossible to obey is put to the model with the rule's words | a wrong fact hid the blog's example again | such a fact is dropped when most answers say it contradicts the rule | kept | | step 19; T10 |
| 3.7 | Setting wrong facts aside in other ways | the same | at most 1 of 7 runs recovered, with 9 to 12 more unexpected contradictions | dropped | 3.6 is the remedy | T10 |
| 3.8 | Missing outer parentheses of a fact are added | 5.4% of the proposed facts were lost to a slip in the formula | one planted contradiction recovered on saved runs; changes no finding on its own test | kept | | step 29; T19, E15 |
| 3.9 | The facts prompt names "one of two things is always the case"; a gap that the facts rule out is doubtful | "the slot is free" and "the slot is taken" as two names give a false gap | on its own test none of 5 false gaps marked; with the development runs 2 of 13: the model rarely states such a fact | kept, weak | a question about the two names, as 4.5 asks about two conditions (not tried) | step 30; T20, E16 |
| 3.10 | A link that only swaps one name for another is asked about with both names | two settings taken for one ("max parcels", "max parcels in a batch") | changes that should give nothing, with a contradiction: 0 of 12, where 11 | kept | | step 44; T37, E29 |

### 4. Questions to the model about two rules

Each question is asked 8 times, and more than half of the answers decide.

| # | What was tried | For what problem | What came of it | Verdict | Before trying again | Where |
|---|---|---|---|---|---|---|
| 4.1 | Can what two rules demand both be the case? | "take the price" against "refuse all payments": two names, no clash for the solver | contradictions said in other words: 34 of 36, where 27. Price: 3 of 18 runs of clean specs (the three runs of one spec) got a contradiction that nobody planted, where none | kept | | step 32; T22, E18 |
| 4.2 | The same question when a situation is a whole run | it is then asked about two unrelated happenings too | 1,530 pairs where 74 on one set; on the real project 9 of 18 contradictions with a rule of another spec file rested on a wrong answer to it | measured | 4.3 is the remedy | E29, T46 |
| 4.3 | That question says what does not count: how a system works, and two statements about two things | 4.2 | changes that should give nothing, with a contradiction: 3 of 24, where 5; 9 such contradictions gone on the real project; one planted one of an older set lost, so the second half of its rule was not met | kept, rule not met | | step 50; T46, T47, E34 |
| 4.4 | That question asked of up to 300 pairs for a document, where 40 | in a large project 40 leaves out four pairs in five | 4.5 times the questions. On the real project 5 more contradictions, 4 of them on a change that can be built; with 4.12 still 5, 3 of them on such a change, and none of the missing reasons. On one set of ours, with 4.12, it is free: 35 of 36 planted found, where 33, and no more that nobody planted. Left at 40 until the user decides otherwise | dropped | a way to choose which pairs to ask (the pairs with a rule of the change are asked first already, 4.20); asking more of them is measured | T55, T61, T62 |
| 4.5 | Can the conditions of two rules that clash both hold? | a file that is read and does not exist: a situation that cannot happen | contradictions that nobody planted: 19, where 97; on real changes 56, where 63. It also doubts one real contradiction of the Kiro blog | kept | | step 42; T33, E28 |
| 4.6 | That question asked with the prompt of 4.1 | the same | it called impossible what a system merely prevents ("a machine out of service cannot accept a container") | dropped | the question has a prompt of its own | T33 |
| 4.7 | Does what one rule demands make another rule apply? | a contradiction that is a chain of three rules, no two of which clash | a chain found in 12 of 12, where 2; an example that breaks a rule 12 of 12, where 0 | kept | | step 46; T39, E31 |
| 4.8 | Three other forms of 4.7 | the same | with the question of 4.1: a contradiction on a change that should give nothing; with the names of the demand: nothing gained; with the rule and a whole situation: the model judged the other facts too, 17 to 29 yes on three real changes where the final form says 2 to 15 | dropped | the final form shows the words of one rule and one fact | T39 |
| 4.9 | One more sentence in 4.7, about rules that apply in several cases | a wrong step for "a call of this tool or of that tool" | the wrong step it was written for stayed, 7 of 8 yes before and after, and the right step fell from 8 to 6 of 8. The model took the fact as given | dropped | 4.10 is the remedy | step 47; T42 |
| 4.10 | In 4.7 the fact is a statement to judge, and the prompt says which situations count | 4.9, and an answer that changed when asked twice | a wrong contradiction in 0 of 12, where 6; the same vote in three askings for 39 of 46 right steps, where 22. A first round without "is it the condition or the demand that gives it?" added 2 contradictions on the real change that cannot be built | kept | | steps 48, 51; T43, T48, E32, E35 |
| 4.11 | 4.5 and 4.7 asked up to 200 times for a document, where 40 | on the real project one question in three was left out, by the place of a rule in the document | nothing on its own test, and two contradictions that nobody planted; counted again with the later steps: 34 of 36 planted found, where a limit of 40 finds 32 | kept, rule not met | | step 54; T55, E38, T68 |
| 4.12 | Do two rules that clash speak of the same thing? The model first names what each demand is about | 1.10 | changes that should give nothing, with a contradiction: 0 of 24, where 13; nothing planted lost. It doubts 3 of 90 planted pairs on saved runs | kept | | step 56; T60, E40 |
| 4.13 | 4.12 asked for a reason and an answer only | the same | the model compared the two conditions and called two demands about one call "different": 7 of 90 planted pairs | dropped | the model names the two things first (lesson 3) | T60 |
| 4.14 | Do two rules that clash say so as they are written? | a formula that lost part of its rule ("for a load that is marked") | none of 362 planted contradictions doubted; 93 of 372 that nobody planted doubted | kept | | step 58; T69, E42 |
| 4.15 | 4.14 asked about one rule at a time: "does the formula say more than the words?" | the same | 31 of 271 planted contradictions doubted: a formula that says less was taken for one that says more | dropped | ask about the two rules together (lesson 4) | T69 |
| 4.16 | In 4.14 the situation written as "name is FALSE (description)" | the same | the model missed the FALSE; 6 planted contradictions called no clash | dropped | write a situation as the other prompts do, "FALSE: name (description)" | T69 |
| 4.17 | Is one count a part of another? ("every hand-over is a step") | 5.6 | 48 facts on saved runs, 1 doubtful, no false contradiction; a setting is called a part of no count in 8 of 8 | kept | | step 59; T70, E43 |
| 4.18 | 4.17 asked only of pairs with a number of the change | 57 questions for a part of the real change | saves 45 of 1,361 questions: the rules of a change use most numbers | dropped | a first question for each number, "does it count anything?", then pairs of those that do (not tried) | counted by hand on the data of T70; no entry in the log |
| 4.20 | When a change is checked, the pairs with one of its rules are asked about first | the rules of a change come last in the document, and a limit left them out | the pairs of a change are within the limit | kept | | step 44 |
| 4.19 | Does the clause under a scenario say what its lines say? Two wordings | 8.2 | "differs" for 58 and for 67 of 197 scenarios; nearly all are details, and the one real case is among them | dropped | see 8.2 | T72 |

### 5. The solver: the search for contradictions and gaps

| # | What was tried | For what problem | What came of it | Verdict | Before trying again | Where |
|---|---|---|---|---|---|---|
| 5.1 | Rules are forced to apply, alone, in pairs and in threes; the smallest set that clashes is named | "can all rules hold?" is always yes when no rule applies | finds what the Kiro blog reports for its example | kept | | steps 1, 10 |
| 5.2 | A gap is looked for once for each event | one gap for the whole spec said nothing | planted gaps found 18 of 18, where 0 | kept | | step 26; E13 |
| 5.3 | Rules that share no name are not tried together | a document made of unrelated parts | no finding changes; most of the work is saved there | kept | | step 26; E13 |
| 5.4 | Two solvers made once answer for every group of rules | most of a minute for a document of about 40 rules | 8 times faster on such documents. Of 8,954 saved analyses 8,749 are the same to the letter, 191 show another example or name another fact, 14 change something that is counted | kept | | T63 |
| 5.5 | Two earlier forms of 5.4 | the same | the first was the same on 50 runs and not on 287; the second was hardly faster | dropped | the questions must be asked in a solver context of their own: where a contradiction has two explanations the solver names one, by what it was asked before | T63 |
| 5.6 | A number that a condition leaves open ("for any n from 1 to 30") is tried at its largest and smallest value | numbers that do not fit: with n = 5 the rules can be obeyed, so nothing was found | a range past a cap: 18 of 20, where 0; with 4.17, two counts that do not fit together: 14 of 20, where 0. No change that should give nothing has a contradiction, in 60 runs. Price: 40 doubtful contradictions more in 120 runs | kept | | step 59; T70, E43 |
| 5.7 | The first version of 5.6 asked for the largest value in the context in which contradictions are explained | the same | 44 of 10,067 saved analyses showed another example or named another fact | dropped | 5.5 | T70 |
| 5.8 | Scenarios: situations that the rules allow or rule out, of which a judge picks the surprising ones | what Kiro's formal part also reports | a yes-or-no judge kept 5 of 5 candidates; a score from 0 to 3 is used, and at most 3 are shown | kept | | step 10 |
| 5.9 | The wording of a finding: the model first says the proven situation again, then explains it; a finding that rests on one reading gets a paragraph that says so | explanations that contradicted the proof | 5 of 5 reports right for the paragraph | kept | lesson 3 in another place | step 35; L4, L5, L9 |

### 6. Marks of doubt on a contradiction

A marked contradiction stays in the report, with the reason. It is set aside
when findings are counted.

| # | What was tried | For what problem | What came of it | Verdict | Before trying again | Where |
|---|---|---|---|---|---|---|
| 6.1 | Doubtful: it needs two events at the same moment | one snapshot lets any two events coincide | all 48 and 28 marked contradictions on two sets were false alarms, and no planted one was marked there. On the next set it marked one planted contradiction in 3 of 3 runs: a state read as an event (9.8). A first form of the test with the event of each rule marked the Kiro blog's contradiction again | kept | | steps 16, 20; T10, T11, E8, E9, E10 |
| 6.2 | Doubtful: the assumed facts say that its situation cannot happen | "at least 24 hours" and "less than 24 hours" both true | 12 marks, all on false alarms; on one set it also marked 2 planted ones, which is why a mark does not delete | kept | | step 15; E6, E8 |
| 6.3 | Doubtful: the situation says more than an example does. One example that describes it was enough | a scenario that is one concrete case, read as a rule | changes that should give nothing, with a contradiction: 0 of 12, where 6. Made stricter twice (6.4, 6.5). A first form, in which only a contradiction between two examples was doubtful, left 73 contradictions where the final form leaves 51 | kept | | step 44; T37, E29 |
| 6.4 | Every example of the contradiction must describe the situation | an example and a variant of it clashed | a variant, with a contradiction: 0 of 12, where 3 | kept | | step 45; E30 |
| 6.5 | An example counts only where its own case cannot be with the other rules obeyed | "the takedown is refused" set against a rule in a run in which a takedown succeeded | changes that should give nothing, with a contradiction: 1 of 36, where 8; one planted contradiction of 24 lost | kept, rule not met | | step 53; T52, T53, E37 |
| 6.6 | A remark, not a doubt: one rule is a special case of the other | real specs state a rule and its exceptions | on 22 of 56 and 26 of 148 contradictions that nobody planted in real specs, on none in our sets | kept | | step 43; T35 |
| 6.7 | "Found with k of K": the spec is translated K times, each time with other names | a finding that depends on the names | findings with most sets were never wrong; a low count does not mean wrong | option | it is not a filter (7.6) | step 9; E4, E5 |
| 6.8 | A situation can be a whole run (`--whole-run`): two rules that react to two calls of one run are not marked for two events | the rules of an agent system are about a run in which several things happen | a contradiction between two such rules: 12 of 12, where all 12 had been doubtful | option | | step 44; T36, E29 |
| 6.9 | Every spec read as whole runs, so that the option need not be given | one option less, and a real contradiction between two states written with WHEN is not marked for two events (9.8) | scored on the saved runs of six sets about one moment, the mark alone: 192 of 204 planted contradictions found, where 179; 671 contradictions that nobody planted, where 277; runs with none planted that show one: 107 of 276, where 69. "WHEN the user runs mig up ... exits with code 0" against "WHEN the user runs mig down ... exits with code 5" becomes a real contradiction. The questions that the option adds are not counted | dropped | the tool telling by itself whether a spec is about runs (not tried): a new step, with a set of its own | T77 |

### 7. Checking a change, and large projects

| # | What was tried | For what problem | What came of it | Verdict | Before trying again | Where |
|---|---|---|---|---|---|---|
| 7.1 | A change is merged into the specs, and only findings with one of its rules are shown | OpenSpec projects change by small deltas | 36 of 36 planted contradictions, 36 of 36 planted gaps, nothing else reported | kept | | step 31; T21, E17 |
| 7.2 | What a change removes stays in the document, apart; the solver is asked whether its situation is still covered | a removal can open a gap | the gap of a removal reported in 18 of 18; the specs' old contradiction blamed on the change in 0 of 108. Asked for each event alone, the first form missed the gap in 3 of 3 runs of one case (15 of 18) | kept | | step 33; T23, E19 |
| 7.3 | The specs translated once and saved; a change's new rules added on top | every change was a full run | 9 requests for a change where 68; 50 of 54 planted contradictions where the full run finds 54. After 1.12, 72 of 72 both ways on the next set; whether it becomes the default was not decided again | option | to be the default it must find as much as the full run on more than one set | step 34; T24, E20, E21 |
| 7.4 | A project too large for one document is checked in parts: the change next to one other spec file at a time | 465 scenarios do not fit one read | a finding says in how many parts it was found; that count tells real from false better than the number of findings | kept | | steps 44, 45; T38 |
| 7.5 | A change next to two spec files at once | a reason of the real project for which its authors name three files | tried by hand, 3 runs: the three known reasons in 3 of 3, this one in 0. By the lines it is no contradiction (8.2). The document is also over the model's window | dropped | a case that really needs rules of three files; none is known | T71 |
| 7.6 | A large project translated two or three times; a finding counts if most find it | two runs give two reports | "most of three" finds 12 of 16 planted contradictions, where the first translation alone finds 14 (the other two 11 each). On the real project two translations share 3 contradictions, the authors' first two reasons and 1 other, where they have 7 and 9 | taken out | extra translations made as the first is, at temperature 0 (not tried). An example that breaks a rule is found by a run half of the time, so two rarely agree | step 57; T64 to T67, E41 |
| 7.7 | Counting what comes back when a change is checked again | the same | on our sets 66 of 75 planted contradictions are in at least two of three runs; on real changes 70 of 142 that nobody planted are in both of two runs | measured | repeating removes what is made once, a third of the false findings on real OpenSpec changes and most on the real project, not a mistake that is made every time; and it loses planted ones (7.6) | T64, T65, T67 |
| 7.8 | `--against PATTERN`: a change is checked only against the spec files whose name matches | the 9 spec files about the project's own test harness only add false findings | the reports of the real project are made against its 24 application files | option | | T38 |

### 8. The real project of an agent system (TestingTheAgents)

Its authors give four reasons why one of its four changes cannot be built.
This is where each stands:

| Reason, in our words | Found? | By what |
|---|---|---|
| two contracts on one function that exclude each other | yes, in 18 of 24 parts | 5.1 |
| a step that needs an approval, in a run that asks nobody | yes | 4.7 |
| a batch that needs more steps than a run may take | yes, in 11 of 24 parts, and twice more with the budget that the specs set for a request | 5.6 with 4.17 |
| a hand-over from one specialist to another, where only the orchestrator may delegate | no. What forbids it is a clause, which the tool does not read (8.2). The check against the code does not report it either: the change says that it edits the publishing agent for the hand-over (8.7) | 8.2, 8.5, 8.7 |

| # | What was tried | For what problem | What came of it | Verdict | Before trying again | Where |
|---|---|---|---|---|---|---|
| 8.1 | The tool on the four changes, each against the 24 spec files of the application | the concrete goal of the project | 9 contradictions that are not doubtful: 6 on the change that cannot be built, all of them the authors' reasons, and 1, 2 and 0 on the three that can be built. This is one run from scratch, by one command for each change (T75); the result made in steps before it had 5 and 1, 1, 0 | kept | | T38 to T70, T75 |
| 8.2 | Using the clause that stands under every scenario, in four forms (1.13, 2.13, 4.19) | the fourth reason rests on a clause (the lines say it of "a run without a plan", the clause of every run) and on the procedure of a skill, which is stated as a rule about a text, not about a run | none works. The clause is the more exact statement almost everywhere, so "where do the two differ" has no short answer; and the names come from the lines | dropped | a tool that reads the clauses as its input, not the lines. A fifth form of the same idea is not that | T72 |
| 8.4 | A fact of the code added to the facts that the model assumed: "the publishing agent cannot delegate" (only the orchestrator's definition lists `route_to_agent`) | the fourth reason: the change demands a hand-over from publishing to translation | no finding names the rule, and 4 of the 6 contradictions that are not doubtful are gone. The search reads one rule that cannot be obeyed with the facts as "the spec forbids this situation", so the fact hides every contradiction in a run with a takedown | dropped | a fact of the code is not an assumed fact: it needs a check of its own (8.5) | T78 |
| 8.5 | One rule against a fact of the code, as a check of its own: does the rule apply in a situation that the code allows, and can it be obeyed there? Tried by hand | the same | "applies, and cannot be obeyed" in 24 of 24 parts. The hand-over has 14 different names in the 24 parts, so the fact was put on the right name by hand. The code declares 32 tools, 11 agents and 13 settings as plain data; 158 of 275 rules name one of them; the three things about how the system behaves that the authors' reasons need are each written in a comment | measured | built since, as 8.6 and 8.7. Not to expect: fewer false contradictions (0 of 3 would go), or corrected guesses (of 45 assumed facts read, 3 are decided by the code and all 3 are right) | T78 |
| 8.6 | The model writes the facts of a catalog (step 61). It goes through the comments of every file of the code, copies each statement, says whether it is about how the system behaves, and writes one sentence for those that are. A fact is kept only if its copied words are in the file | the facts of a catalog were written by hand at first, and the user did not want that | the rule is met. Three drafts for each project of `eval35/`: of the 10 comments of ContentOps that the planted scenarios rest on, 10, 10 and 9 are found, and 4 of the herbarium's 4 each time; of 112 facts read against the code, none says what the code does not do. A draft of ContentOps has about 590 facts, and 238 of them name no name of the catalog. Asked for "the facts of this file", the model gave an empty list in 1 answer of 3 for a file with a dozen | kept | not every fact was read: 60 of the 593, drawn at random, and all 52 of the herbarium | E48 |
| 8.7 | One rule of a change against the code, with the catalog, as an option (`--catalog`, step 62). The model lists what the change says it alters, names what a rule is about, and says of each thing the rule needs what the code says of it; the solver decides whether the rule applies and can be obeyed | 8.5 | the rule is met on `eval35/`. The planted scenario is reported in 36 of 60 runs: 17 of 20 where somebody has not the tool or may not delegate, 16 of 20 where a tool refuses, 3 of 15 where steps add up to more than a budget, 0 of 5 where the code holds a mark that the catalog does not show. A finding on a change that is fine: 3 of 55 runs, the limit of the rule. On a change that says what it alters: 5 of 30, all of one change. Four forms of the question were dropped before the freeze: "list what the code fixes" (an empty list in 7 answers of 8), symbol by symbol ("the code fixes nothing"), a list of formulas (names of the model's own), and "allowed: yes or no" (7 rules reported for what the change itself adds). On the real project nothing is reported, in 3 parts of each change: the change that cannot be built announces its hand-over | kept, as an option | two of its limits were repaired by 8.9 and 8.10; what is left is 9.26 to 9.29. Not to try again: the four forms of the question | E49 |
| 8.8 | Measured before anything was built (step 66): would the names of the catalog, given to the model when it translates the rules, give more rules an agreed translation? Counted on the saved check of the four changes: 95 formal models, no model asked | of 1,141 translations of the changes' rules, 91 are rejected (the answers do not agree); and two real contradictions are found in 19 and in 11 parts of 24 | by the symbols alone, the two largest groups of answers differ in a symbol with a name of the catalog in 14 of the 91. Read one by one, none is one thing under two names: in 10 one group writes down more of the sentence ("three separate delegations ... each with a `publish_page` call" with or without `(= publishing_delegation_count 3)`), in 2 the groups take two facts about one tool (`replace_asset_called` against `replace_asset_succeeded`), 2 are about other things. In no part that misses one of the two contradictions is a name the cause. Inside a part the names are fixed by the list of symbols that its first step writes | not built. The bar was 1 rule in 10; the count by the symbols alone is over it (14 of 91), the reading is 0 to 2 of 91, and the reading was taken | a measurement with the model: does the list of symbols of a part hold fewer doubles (a flag and a count for one fact) when the first step is given the names of the catalog? | T82 |
| 8.9 | What a change brings with it (step 63). Our code lists the names that are new with a change: every word that its text writes as code (between backticks, or with an underscore) and that the catalog has no name for. A thing that somebody "has no means for" is left out if the means, or that somebody, is such a name. The model is not asked anything more | 9.28: "The tool `archive_page`, a write tool of the publishing agent, and the function behind it do not exist yet" is not taken as giving the agent a tool, and the rule that uses it is reported | the rule is met on `eval36/`. A change that brings a tool, an agent or a setting has a finding against the code in 0 of 45 runs, where the code before has 26; also where the new tool is named only in the rules that use it, or in the list of files. A demand of a thing that the code has is reported in 25 of 30 runs (23 before), also in a change that brings a new tool as well | kept | not a second question to the model about what a change alters: the names are enough. What is left is 9.28 | E50 |
| 8.10 | Our code does the counting (step 64). For a rule about a limit with a number in the catalog, the model gets a second question: what does the limit count in a run in which the rule is obeyed, as an expression (`(+ 1 n_images_without_alt)`), and is work passed to the one counted once or several times? Our code makes the fact "that number is at most the limit", and the solver tries the rule also with its number at the two ends of the range that its condition leaves | 9.26: the model does not compare numbers, and where it writes the limit down rightly the solver finds a situation with a small number | the rule is met on `eval36/`. A scenario whose steps go over a budget is reported in 24 of 35 runs, where the code before has 7; one whose numbers fit in 1 of 35, where it has 4. By what is counted: the moves of a role and the cap of a tool 10 of 10, the steps of one agent in a turn 7 of 10, the boats in a chamber 3 of 5, the orchestrator's own steps 3 of 5, a sum over two agents against the budget of a request 1 of 5 | kept | four forms of the question, tried on six changes of `eval35/` before the freeze: one number alone (the calls of an agent over all the times it is given work are held against its budget for one time: a false finding in 3 runs of 4); two numbers, "in one time" and "in the whole run" (the same number twice); "how many times is it given work" as a number (the answers fall apart); and any form without the sentence "a letter of the requirement is not a symbol" (half of the numbers cannot be read). What is missed is 9.26 | E50 |
| 8.11 | The catalog is kept, and not written anew (step 65). The catalog holds six characters for every line of the code that was read. A second call of `python -m speccheck.catalog` reads only the files that changed, keeps a fact while the lines of its comment stand (with its id and with what a developer marked on it, "confirmed" or "struck"), names the facts that it takes out, and takes as new only what the model says of new lines. The check leaves out a struck fact | the user: a file that "the team of developers can maintain over time with AI help". Each call wrote all facts again, and a mark was lost | between two commits of the real project (3 of its 58 files changed, in 78 lines): 3 files read, 575 of 582 facts kept, the 12 marked ones all with their mark, 7 taken out and named, 18 new, all 18 on lines that git shows as changed. There is no test set, because no judgement of a model is added; four tests | kept | not the first form, in which every statement about a changed file was new unless a kept fact held its lines: 34 new facts, 16 of them on lines that nobody had touched (the model judges a comment differently at a second reading). A fact is kept by its lines, also when what it says is no longer true | T83 |
| 8.3 | An LLM review of the text before the formal check (what Kiro calls refinement) | Kiro has one | finds the blog's second example in 40 of 40 runs, and misses two contradictions that the solver finds. It is a judgement, not a proof. Two more forms of its prompt: answering in steps lost the contradictions (0 of 10), comparing every pair changed nothing | option | it stays off by default: this project is the formal check | step 7; T4, E3 |

### 9. Known limits: nothing more was tried, or one try failed

This is the one list of what the tool does not do. An entry of
research_issues.md tells most of them in plain words.

| # | Limit | Example, and how large it is | Where |
|---|---|---|---|
| 9.1 | "Delete" against "keep for N years" | "keep every listing for seven years" becomes a number of years, and nothing ties it to "the listing is deleted": found in about half of the runs. One sentence was tried (1.4) | T14, E10 to E13 |
| 9.2 | Two names for one yes-or-no question give a false gap | "the slot is free", "the slot is taken": 3 to 5 of 18 clean runs for a set (3.9) | E13, E15, E16 |
| 9.3 | One model finds about half of the unclear rules | it is sure where a person would stop and ask. The second model finds most of them (2.5) | E4 to E9 |
| 9.4 | A fact or a link can be wrong although most answers state it | which is why the report quotes every one that a finding needs | T10 |
| 9.5 | A translation chosen by vote can say less than its rule | "display the success message with the archived name and the list of updated specs" kept as "the success message is displayed" (2.9) | T30, E26 |
| 9.6 | On real OpenSpec specs one rule in five or six is of no use to the checks | the names of the first step do not fit rules that demand two or three things | T31, E27 |
| 9.7 | On real OpenSpec specs the contradictions that nobody planted are not contradictions | of 20 that were read, none: 12 are artefacts, 7 set a general rule against its own exception. 4.5, 4.14 and 6.6 set part of them apart | T32 |
| 9.8 | A state taken for an event marks a real contradiction as doubtful | a contradiction planted under a condition of its own in a real spec is found in 10 of 16 runs, and 4 of the 10 are doubtful | E10, E28 |
| 9.9 | What an example says gets a name of its own | "succeeds once for h8" is not "succeeds" to the solver: 8 of 12 planted contradictions of that kind found, and 2 of the 12 are lost for this reason (one missed, one found only as doubtful) | E37 |
| 9.10 | Two examples of one case with opposite outcomes | "called once" and "never called" become two names that can hold together: found in 5 of 12 | E30 |
| 9.11 | Can one call carry two tokens? | half of the answers say yes, so the planted contradiction is found in 2 of 12 | E40 |
| 9.12 | The step that restates a rule guesses how a system works, and so does the model when it reads two rules | "every batch is listed as turned" became "the turning tool must have been called" | E34, T69 |
| 9.13 | The question whether a rule applies still takes a wrong step now and then | one refusal taken for another, a statement marked FALSE called true: 3 of 30 on the real project; "yes" to a rule about two calls in 6 of 540 askings | T44, T48, E35 |
| 9.13a | A right step from one rule to another can still give a false contradiction | "a call that is refused was made" is right; the contradiction it gave has a call that succeeds in its situation, which the example excludes in words and the formulas do not | T40 |
| 9.14 | What one rule demands can make the condition of another false | a rule for a run without a plan, against a rule that asks for 60 delegations and for a plan | T71 |
| 9.15 | A range that the translation leaves out is not tried at its ends; nor one whose end is a setting of another rule | "for any n from 1 to 25" missing from the condition in 6 of 40 runs | E43 |
| 9.16 | The search at the ends of a range shows what a wrong link about numbers does | "weighing a container" restated as "sounding the horn": 11 doubtful contradictions in 120 runs. All were marked; a contradiction of three rules would not be (9.17) | E43 |
| 9.17 | The question whether two rules clash as written is not asked about a contradiction of three rules | one of the 2 false contradictions that are left on the real project | T69 |
| 9.18 | About a third of the rules translated as "... THEN false" are not repaired by the second read | the model offers no name for what they demand (2.11) | T57, E39 |
| 9.19 | Where a contradiction has two explanations, the solver names one | by what it was asked before. Not tried: to name the rules whose conditions were forced | T63 |
| 9.20 | Two runs give two reports | on the real project only the first two reasons came back every time (7.6, 7.7); the third, about numbers, is found since step 59 and came back in the one run made from scratch since (8.1) | T51, T57, T67, T75 |
| 9.21 | A project in parts sets a change against one other spec file at a time | a contradiction that needs rules of three files is not found (no case is known, 7.5); 4 to 7 of 131 parts cannot be read; scenarios are not looked for | T38, T51 |
| 9.22 | A change checked on a saved model must fit one read | about 140 scenarios (7.3) | E20 |
| 9.23 | There is no time in the logic | "then", "after", "until" are not modelled: a situation is one snapshot, or one whole run | plan.md, section 2 |
| 9.24 | The numbers are those of the tool with Qwen, and of one real project of each kind | the prompts were written and tried with Qwen only: two other models, with nothing changed for them, find 29 and 90 of 162 planted conflicts where Qwen finds 147 (1.14, 1.15); holding the first step to the document gave the second model 11 more of 72 and was dropped (1.16, 2.14). A second real project of an agent system is what a paper still needs | E44, E45, E46; plan.md, section 2 |
| 9.25 | Not tried at all | to repair the parentheses of a translation as those of a fact (3.8); to read again a rule that has no usable translation at all (2.10); a first question "does this number count anything?" (4.18); to show the saved scenarios to the cheaper change check (1.12) | |
| 9.26 | The check against the code counts (8.10), and misses a count in three ways | (a) a sum over two agents against the budget of a request: "one step and eight calls for each section, up to 5 sections", 47 steps of 40, is reported in 1 run of 5. Half of the 8 answers give no entry for that budget, and the others disagree. (b) The count needs the number in the formula of the rule: where the translation made a flag of "n pages, for any n from 1 to 14", nothing is counted, or there is no end of a range to try (2 runs of 5 of one change). (c) The model counts calls that a skill describes and the scenario does not demand: a false finding in 1 of 35 runs, and in 1 of 3 of one change of `eval35/`. In all, a scenario over a budget is reported in 24 of 35 runs | E50 |
| 9.27 | What the code holds as a mark on one thing reaches the check only if the script of the project writes it as a connection | in the herbarium only the front assistant is marked as handing work over. As a word on that name the mark was not seen: a hand-over by another assistant was reported in 0 of 5 runs. Written as connections ("front hands work over to: catalogue, loans, care"), it is reported in 3 of 5, and the front assistant's own hand-over, which is allowed, in 0 of 5 where it was 2. The price: "the front assistant hands the work over to the catalogue assistant and then to the loans assistant" is read as a hand-over by the catalogue assistant, in 2 runs of 5 where it was 0 | E49, T83 |
| 9.28 | A new tool that is named next to one of the code is still held against the change | "the translation agent cannot call `count_words` for the same page before calling `create_translation_job`": `count_words` comes with the change, and the thing is kept because it also names a tool that the code has. 2 runs of 5 of one change (3 before 8.9). The change that names its new tool only in passing is no longer reported | E50 |
| 9.29 | A demand that the code refuses is not reported when the translation put the rule's condition behind THEN | "WHEN a call of `score_tone` gives a page a score under 50 THEN a successful delegation from the brand agent to the authoring agent follows" became `IF score_tone_succeeded THEN (=> (< tone_score 50) delegation_succeeded)`. The model says rightly that the brand agent cannot delegate, and the solver finds that the rule can be obeyed all the same, with a score of 50 or more. Reported in 1 run of 5 | E50 |

### 10. Running the experiments

| # | What was tried | What came of it | Verdict | Where |
|---|---|---|---|---|
| 10.1 | The server writes 64, 128 or 256 answers at once | 2.8, 3.1 and 1.9 requests a second on two GPUs: 128 is best, 256 is slower | 128 kept | T63 |
| 10.2 | A second job on the queue, for four GPUs | it waits: the queue gives the account two | not possible | T63 |
| 10.5 | The first step asked again at a higher temperature when its answer is unusable | never needed: the first answer was usable for all 204 specs | kept, unused | T18 |
| 10.6 | The answer of one translation gets 1,024 tokens, where 4,096 | the second model then fits a spec of 100 requirements | kept | T26 |
| 10.3 | An evaluation run from the folder in which the code is being changed | a run would mix two versions of the code; every run is made from a copy of one commit (a git worktree), as the code before a step always was | rule of work | not in the log |
| 10.4 | A check that a clean-up changed nothing, on 50 saved runs | it looked the same on 50 and was not on 287 (5.5); every saved run is analysed again: 8,954 in 20 minutes on 9 processes, 10,067 later | rule of work | T63, T70 |
