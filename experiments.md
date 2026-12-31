# What was tried: the register

Every idea that stayed in the tool has a row here, with the numbers that
earned it its place. Every idea we tried that didn't stay has one line in
the list after the register, so nobody tries it again without knowing why
it failed.

The other documents tell the story (GUIDE.md), the problems
(research_issues.md), the test sets (research.md) and the experiments in
the order they happened (research_log.md). They tell only what stayed.

## How to use it

1. **Before you try something, look for it here.** The sections follow the
   tool's pipeline, and the list of what didn't stay uses the same numbers.
   You can also search the file for a word ("temperature", "limit", "clause").
2. **A line of what didn't stay is closed.** Open it again only if you can
   say what's different this time.
3. **After every attempt, add a row or a line.** A step that stays gets a
   row, with its numbers and its entry in research_log.md. A step that
   doesn't stay gets one line in that list, and nothing in any other
   document.
4. **Numbers count runs** unless a row says otherwise. "12 of 12" is, for
   example, 4 planted versions run 3 times each, found every time
   (research.md, section 1; why that matters: its section 3, point 5).
   "Up from 3" and "down from 3" give the number before the change. Where
   a row compares with something else, it says what.
5. **Before you design a step, read the eight lessons** at the end of this
   file. They're what the rows teach when you read them together.
6. **The words** are those of the glossary at the end of GUIDE.md, except
   three: what the glossary calls a conflict is a contradiction here, an
   ambiguity is an unclear rule, and a symbol is a name.
   "The real project" is TestingTheAgents (section 8). The second one,
   mas-pipeline, is always called by its name (8.29).

What the verdicts mean:

| Verdict | Meaning |
|---|---|
| **kept** | in the tool; it met the rule we set before building it, or we measured a gain |
| **kept, rule not met** | in the tool by a written decision, though it didn't fully meet the rule set before the build |
| **kept, weak** | in the tool; does no harm, helps little |
| **option** | in the tool, off unless you ask for it |
| **rule of work** | how we run the experiments; nothing in the tool |

When a row names an entry, "T39", "E31" and "L4" are entries of
research_log.md. T is a trial on data we'd already seen, E a test on a set
written before the step, and L a bug that changed results. "Step 46" is a
design change, listed in the table of steps at the start of that file.

## The register: what is in the tool

### 1. The first step: reading the document and choosing the names; and other models

| # | What was tried | For what problem | What came of it | Verdict | Where |
|---|---|---|---|---|---|
| 1.5 | A counted happening gets two names, one for the happening and one for the count; each rule gets the event it reacts to | "the doors fail to close for the third time" written as a count alone | counted failures get their event in 72 of 72 runs, and all their false contradictions are marked | kept | steps 17, 20; T8, E9, E10 |
| 1.6 | More room for the first step's answer (8,192 to 24,576 tokens) | a document of 100 requirements | 6 of 6 contradictions, the gap 3 of 3; room for about 140 requirements | kept | step 27; E14 |
| 1.8 | Our code repairs the list of names where a name isn't a word or comes twice, or a list of values has one value | 6 to 19% of runs stopped (`.claude`, `timed out`, 201) | on a set written with such names, 48 of 48 runs finish, up from 7 | kept | step 39; T29, E25 |
| 1.9 | With `--whole-run` (6.8), we tell the step that a name is a fact about the run | a name described as a moment ("a call is being made"), so a call approved earlier "is not being made now" | names described as a moment: 0 of 723, down from 85 of 752. A contradiction of three rules found in 12 of 12, up from 3 | kept | step 52; T49, T50, E36 |
| 1.11 | A scenario that the model lists once for each of two events counts as one rule | 11 of 36 runs stopped on "WHEN a call of this tool or of that tool is made" | 36 of 36 runs finish, up from 25; planted contradictions found: 23 of 24, up from 14 | kept | step 49; T45, E33 |
| 1.17 | A hosted OpenAI model instead of the local server (`--base-url https://api.openai.com/v1 --model gpt-6-luna`, key in `.env`) | someone trying the tool may have no GPU | the same request, minus what a hosted model refuses (`max_tokens`, our temperature, `n`). Our model, behind a stand-in that refuses these, gives the same findings on the order spec. `gpt-6-luna` answered 22 requests, then the account was stopped: **no spec has been checked to its end with a hosted model**. It's billed and sends the spec out: only when asked for. A result also tests that model (1.14, 1.15) | kept | T76 |
| 1.19 | With `--whole-run`, an order of two things in a run is a fact with a name of its own ("the bisque was fired before the pot was glazed"), and the question for assumed facts is told the typical facts about order (step 80) | "WHEN a pot is glazed THEN the bisque was fired before it" became "... THEN the bisque was fired", so a change that fires once, after the glazing, agreed with it. A colleague met it on a spec of their own: a page published, and checked only after that | `eval43`: right runs 99 of 120, up from 84; the earlier call made once, after the other: 17 of 20, up from 6; nothing on the 60 runs that should give nothing. The older sets about runs, once each: 210 planted things found where E57 found 206, and 3 runs with a finding that should give none, where 4. One older rule now has two readings, with its order in the condition or in the demand (`eval38`). On `eval44`, held out, in other words and trades: 89 of 120, the same as without it (9.41) | kept | step 80; E58, E59 |
| 1.20 | Where two spellings in one list of values come out as one word, each keeps a value of its own, named with its marks spelled out ("add-auth" is `add_hyphen_auth`, "add auth" is `add_space_auth`), and every value of that list shows how it's written (step 82) | the repair of 1.8 made "add-auth" (a valid change name) and "add auth", "add_auth", "add-auth!", "-add-auth" and "add-auth-" (invalid ones) one value. A colleague met it on the OpenSpec spec of change names: doubtful conflicts, and rules left out | on that spec's three copies (`real1`, twice in `real4`), 5 runs each: a conflict between two of its 14 rules about a change name in 0 runs of 15, down from 9; rules left out because the translations split 9 of 210, down from 42; left out or put to the author 43, down from 75; the planted conflict 5 of 5, as before. The rule asked for at most one left out or put to the author in every run: 6 runs of 15 have that. Most of the rest is "a name like X" (9.42), and two runs whose first step listed no name for "a name is validated". In 1,139 reads of every saved spec, two spellings merged in this spec alone | kept, rule not met | step 82; E60 |

### 2. Translating one rule

| # | What was tried | For what problem | What came of it | Verdict | Where |
|---|---|---|---|---|---|
| 2.1 | Each rule translated 8 times; the solver groups the translations by meaning | one translation can be wrong, or one of two readings | finds unclear rules, not contradictions | kept | step 3; E1 |
| 2.4 | A question about one concrete situation: which of two readings do the words mean? | the same | flags on clear rules about halved (from 11 to 6, and from 12 to 7), but fewer planted unclear rules found than with the 8 translations alone (from 17 to 14 of 36, and from 19 to 14). A dial, not a fix | kept | steps 14, 16; T6, T7, E7 to E9 |
| 2.7 | A finding says when it holds under only one reading of an unclear rule | a contradiction that rests on a reading nobody chose | each such finding says so, and each unclear rule says what its other reading changes | kept | step 25; T15 |
| 2.8 | A rule whose translation demands nothing is left out and reported as "not checked" | a rule that looked checked and wasn't | the report names such rules | kept | step 38; E24 |
| 2.9 | Where a rule's translations differ only in the names they use, they vote | on real specs, half of the rules had no translation that the 8 answers agreed on | rules of no use to the checks: 28% and 36%, down from 54% and 62%. 2 of 33 planted unclear rules are no longer flagged. Its condition: no two translations with the same names differ in meaning. Without it, the vote would take 30 of 72 planted unclear rules for clear; with it, 5 | kept | step 40; T27, T30, E26 |
| 2.10 | A rule with no name for what it demands gets a second read, alone | the first step lists no name for some demands | on its own test, the share of rules of no use moves by one point, as much as two runs differ. Planted contradictions found: 22 of 26, down from 24. Counted later on the real project, 202 of 236 such rules get a translation | kept, rule not met | step 41; T31, E27, T68 |
| 2.11 | A rule whose translation can never be obeyed ("... THEN false") gets a second read | such a rule clashes with every rule that makes its condition true | 7 of 9 repaired; planted contradictions found: 35 of 36, up from 33. On the real project, 42 of 66 | kept | step 55; T56, T57, E39 |

### 3. Assumed facts and links

| # | What was tried | For what problem | What came of it | Verdict | Where |
|---|---|---|---|---|---|
| 3.2 | Two searches: the rules alone, then with the facts; a finding says which facts it needs | a wrong fact hid a real contradiction (3.1) | a fact can't remove a finding; the report quotes it | kept | step 6; E2 |
| 3.4 | Links: a rule said again without its own name | "remove the record" against "retain the record" | finds the Kiro blog's second example in 8 of 8 runs, and 92% of the planted contradictions, up from 73%. Today the tool finds that example without a link, by 4.1 or a voted fact, in 5 of 5 runs | kept | step 11; T5, E5, T88 |
| 3.5 | A link is tested by a question about the rule's own words | a link can be wrong | a link stays only if most answers say the words demand it | kept | step 15; T6 |
| 3.6 | A fact that makes a rule impossible to obey goes to the model with the rule's words | a wrong fact hid the blog's example again | such a fact is dropped when most answers say it contradicts the rule | kept | step 19; T10 |
| 3.8 | Our code adds a fact's missing outer parentheses | 5.4% of the proposed facts were lost to a slip in the formula | one saved run of about 1,800 now finds its 3 planted contradictions; no finding changes on its own test | kept | step 29; T19, E15 |
| 3.9 | The facts prompt names "one of two things is always the case"; a gap that the facts rule out is doubtful | "the slot is free" and "the slot is taken" as two names give a false gap | none of 5 false gaps marked on its own test, and 2 of 13 with the development runs: the model rarely states such a fact. Not tried: a question about the two names, as 4.5 asks about two conditions | kept, weak | step 30; T20, E16 |
| 3.10 | A link that only swaps one name for another is asked about with both names | two settings taken for one ("max parcels", "max parcels in a batch") | changes that add a setting with a similar name, and should give nothing, get a contradiction in 0 of 12, down from 11 | kept | step 44; T37, E29 |

### 4. Questions to the model about two rules

We ask each question 8 times, and more than half of the answers decide.
An answer to 4.1, 4.7 or 4.17 can add an assumed fact, with which the
solver finds a contradiction. An answer to 4.5, 4.12 or 4.14 can make a
contradiction that was already found doubtful (section 6).

| # | What was tried | For what problem | What came of it | Verdict | Where |
|---|---|---|---|---|---|
| 4.1 | Can what two rules demand both be the case? | "take the price" against "refuse all payments": two names, no clash for the solver | contradictions said in other words: 34 of 36, up from 27. The price: 3 of 18 runs of clean specs (the three runs of one spec) got a contradiction that nobody planted, up from none | kept | step 32; T22, E18 |
| 4.3 | That question says what doesn't count: how a system works, and two statements about two things | with `--whole-run` (6.8), the question of 4.1 also went to two unrelated happenings: 1,530 pairs on one set instead of 74. On the real project, 9 of 18 contradictions with a rule of another spec file rested on a wrong answer to it | changes that should give nothing, with a contradiction: 3 of 24, down from 5. 9 such contradictions gone on the real project. One planted contradiction of an older set was lost, so the step missed the second half of its rule | kept, rule not met | step 50; E29, T46, T47, E34 |
| 4.5 | Can the conditions of two rules that clash both hold? | a file that is read and doesn't exist: a situation that can't happen | contradictions that nobody planted: 19, down from 97; on real changes 56, down from 63. It also doubts one real contradiction of the Kiro blog | kept | step 42; T33, E28 |
| 4.7 | Does what one rule demands make another rule apply? | a contradiction that is a chain of three rules, no two of which clash | a chain found in 12 of 12, up from 2. A planted example that breaks a rule found in 12 of 12; before, all 12 were doubtful | kept | step 46; T39, E31 |
| 4.10 | In 4.7, the other rule's condition is a statement to judge, not a given, and the prompt says which situations count | the model went from "a call of `ask_vet` or `order_medicine` is made" to "`order_medicine` is called" (4.9), and an answer changed when asked twice | a wrong contradiction in 0 of 12, down from 6. The same vote in three askings for 39 of the 46 questions between the rules of a planted contradiction, up from 22 | kept | steps 48, 51; T43, T48, E32, E35 |
| 4.11 | 4.5 and 4.7 asked about up to 200 pairs of rules in a document, up from 40 | on the real project, one question in three was left out because of where a rule stood in the document | nothing on its own test, and two contradictions that nobody planted. Counted again with the later steps: 34 of 36 planted found, against 32 with a limit of 40 | kept, rule not met | step 54; T55, E38, T68 |
| 4.12 | Do two rules that clash speak of the same thing? The model first names what each demand is about | two rules about two calls clash: "the agent making the call" became one fact about the run | changes that should give nothing, with a contradiction: 0 of 24, down from 13; nothing planted lost. It doubts 3 of 90 planted pairs on saved runs | kept | step 56; T60, E40, T61, T62 |
| 4.14 | Do two rules that clash say so as they're written? | a formula that lost part of its rule ("for a load that is marked") | on saved runs, none of 362 planted contradictions doubted, and 93 of 372 that nobody planted. On its own test the gain is one case | kept | step 58; T69, E42 |
| 4.17 | Is one count a part of another? ("every hand-over is a step") | two counts that don't fit together (5.6) | 48 facts on saved runs, 1 doubtful, no false contradiction. In 8 of 8 answers, a setting is a part of no count | kept | step 59; T70, E43 |
| 4.20 | When we check a change, we ask about the pairs with one of its rules first | a change's rules come last in the document, and a limit left them out | the pairs of a change are within the limit | kept | step 44 |

### 5. The solver: the search for contradictions and gaps

| # | What was tried | For what problem | What came of it | Verdict | Where |
|---|---|---|---|---|---|
| 5.1 | The solver forces rules to apply, alone, in pairs and in threes, and names the smallest set that clashes | "can all rules hold?" is always yes when no rule applies | finds what the Kiro blog reports for its example | kept | steps 1, 10 |
| 5.2 | The solver looks for a gap once for each event | one gap for the whole spec said nothing | planted gaps found 18 of 18, up from 0 | kept | step 26; E13 |
| 5.3 | Rules that share no name aren't tried together | a document made of unrelated parts | no finding changes; on such a document most of the work is saved | kept | step 26; E13 |
| 5.4 | We build two solvers once for a search, not one for every rule asked about | most of a minute for a document of about 40 rules | 8 times faster on such documents. Of 8,954 saved analyses, 8,749 are identical and 191 show another situation or name another fact. 14 change something we count: 3 gaps lose their mark of doubt, and 11 say something else about the other reading of an unclear rule | kept | T63 |
| 5.6 | The solver tries a number that a condition leaves open ("for any n from 1 to 30") at its largest and smallest value | numbers that don't fit: with n = 5 the rules can be obeyed, so nothing was found | a range past a cap: 18 of 20, up from 0. With 4.17, two counts that don't fit together: 14 of 20, up from 0. In 60 runs, no change that should give nothing has a contradiction. The price: 40 more doubtful contradictions in 120 runs | kept | step 59; T70, E43 |
| 5.8 | Scenarios: situations that the rules allow or rule out; a judge picks the surprising ones | Kiro's formal part reports them too | the judge scores each candidate from 0 to 3, and the report shows at most 3 | kept | step 10 |
| 5.9 | The wording of a finding: the model first restates the proven situation, then explains it. A finding that rests on one reading gets a paragraph saying so | explanations that contradicted the proof | 5 of 5 reports right for the paragraph. It's lesson 3 again | kept | step 35; L4, L5, L9 |

### 6. Marks of doubt on a contradiction

A marked contradiction stays in the report, with the reason. We set it
aside when we count findings.

| # | What was tried | For what problem | What came of it | Verdict | Where |
|---|---|---|---|---|---|
| 6.1 | Doubtful: it needs two events at the same moment | one snapshot lets any two events coincide | on two sets, all the marked contradictions (48 and 28) were false alarms, and no planted one was marked. On the next set it marked one planted contradiction in 3 of 3 runs: a state read as an event (9.8) | kept | steps 16, 20; T10, T11, E8, E9, E10 |
| 6.2 | Doubtful: the assumed facts say that its situation can't happen | "at least 24 hours" and "less than 24 hours" both true | 12 marks, all on false alarms. On one set it also marked 2 planted ones, which is why a mark doesn't delete | kept | step 15; E6, E8 |
| 6.3 | `--examples PATTERN` names the scenarios that are one concrete case. Doubtful: the situation says more than the example does | an example read as a rule for all cases | changes that add examples and should give nothing, with a contradiction: 0 of 12, down from 6. Made stricter twice (6.4, 6.5) | kept | step 44; T37, E29 |
| 6.4 | Every example of the contradiction must describe the situation | an example and a variant of it clashed | a variant with a contradiction: 0 of 12, down from 3 | kept | step 45; E30 |
| 6.5 | Also doubtful if the example's own case can happen with the other rules obeyed | "the takedown is refused" set against a rule, in a run where a takedown succeeded | changes that should give nothing, with a contradiction: 1 of 36, down from 8. One planted contradiction of 24 lost | kept, rule not met | step 53; T52, T53, E37 |
| 6.6 | A remark, not a doubt: one rule is a special case of the other | real specs state a rule and its exceptions | on 22 of 56 and 26 of 148 contradictions that nobody planted in real specs, and on none in our sets | kept | step 43; T35 |
| 6.8 | A situation can be a whole run (`--whole-run`), so two rules that react to two calls of one run aren't marked for two events | the rules of an agent system are about a run in which several things happen | a contradiction between two such rules: 12 of 12; before, all 12 were doubtful | option | step 44; T36, E29 |

### 7. Checking a change, and large projects

| # | What was tried | For what problem | What came of it | Verdict | Where |
|---|---|---|---|---|---|
| 7.1 | We merge a change into the specs and show only findings with one of its rules | OpenSpec projects change by small deltas | 36 of 36 planted contradictions and 36 of 36 planted gaps, nothing else reported | kept | step 31; T21, E17 |
| 7.2 | What a change removes stays in the document, set apart, and the solver checks whether its situation is still covered | a removal can open a gap | the gap of a removal reported in 18 of 18; the specs' old contradiction blamed on the change in 0 of 108 | kept | step 33; T23, E19 |
| 7.4 | A project too large for one document is checked in parts: the change next to one other spec file at a time | 465 scenarios don't fit one read | a finding says in how many parts it was found. That count tells real from false better than the number of findings does | kept | steps 44, 45; T38 |
| 7.8 | `--against PATTERN` checks a change only against the spec files whose names match | the 9 spec files about the project's own test harness only add false findings | we make the real project's reports against its 24 application files | option | T38 |
| 7.9 | The solver takes the parts of a large project side by side, `--jobs` of them at a time (4 unless you give a number) | a full check solved its parts one after the other: on mas-pipeline, 58 parts of about 104 scenarios each took 17 hours there | each part was already checked by itself, so no finding changes: each of the 21 saved full checks of mas-pipeline, solved again from its saved parts with 48 at a time, gives its saved findings, 7,126 in all. The 17 hours become 73 minutes. A check now waits for its slowest part (9.43) | kept | step 83; T89 |

### 8. The real project (TestingTheAgents), the review, and the check against the code

The real project is TestingTheAgents, and ContentOps is its application.
Its authors give four reasons why one of its four changes can't be built.
Here's where each stands in the newest run (8.21):

| The authors' reason | Found? | By what |
|---|---|---|
| two contracts on one function that exclude each other | yes, in 17 of 24 parts | 5.1 |
| a page is taken down without an approval, against the rule about plans | yes; missed in a second run (9.20) | 4.7 |
| the size of a batch against the number of steps that a run may take | yes, in 8 of 24 parts, and against the code in 2 | 5.6 with 4.17, 8.10 |
| a hand-over from one specialist to another, where only the orchestrator may delegate | yes, against the code (`--catalog`), in 24 of 24 parts. The check of the specs misses it, because a clause forbids it (8.2) | 8.7, 8.19 |

A clause is the YAML block that this project writes under the WHEN and
THEN lines of a scenario. The tool doesn't read it. The herbarium and the
lock in the rows below are two small projects of ours, in the test sets of
the check against the code (research.md, section 1).

| # | What was tried | For what problem | What came of it | Verdict | Note | Where |
|---|---|---|---|---|---|---|
| 8.1 | The tool on the four changes, each against the application's 24 spec files | the project's concrete goal | one command for each change; the newest run's counts are in 8.21 | kept | | T38, T75 |
| 8.3 | `--review`: an LLM review of the text before the formal check (what Kiro calls refinement) | Kiro has one | finds the blog's second example in 40 of 40 runs, and misses two contradictions that the solver finds. It's a judgement, not a proof | option | this project is the formal check | step 7; T4, E3 |
| 8.6 | The model writes a catalog's facts. It copies each statement from the code's comments, and writes one sentence for those about how the system behaves. A fact stays only if its copied words are in the file | facts written by hand, which we didn't want | three drafts find 10, 10 and 9 of the 10 ContentOps comments that the planted scenarios rest on, and the herbarium's 4 each time. Of 112 facts read against the code, none says what the code doesn't do | kept | the facts read: 60 of the 593, drawn at random, and all 52 of the herbarium | step 61; E48 |
| 8.7 | `--catalog`: one rule of a change against the code. The model says what the change alters, what a rule is about, and what the code says about each thing the rule needs. The solver decides whether the rule applies and can be obeyed | the real project's fourth reason is a fact of the code, not of a spec | on `eval35/`, the planted scenario is reported in 36 of 60 runs, and a change that's fine has a finding in 3 of 55. With the rows after it: 8.28 | option | what's left: 9.26 to 9.29 | step 62; T78, E49 |
| 8.9 | What a change brings with it isn't held against it: our code lists the words that the change writes as code and that the catalog has no name for | "The tool `archive_page`, a write tool of the publishing agent, and the function behind it do not exist yet" wasn't taken as giving the agent a tool | a change that brings a tool, an agent or a setting has a finding in 0 of 45 runs, down from 26. A planted scenario that demands a thing of the code from somebody who may not use it is still reported, in 25 of 30, up from 23 | kept | what's left: 9.28 | step 63; E50 |
| 8.10 | Our code does the counting. The model says what a rule counts against a limit of the catalog, as an expression (`(+ 1 n_images_without_alt)`), and the solver also tries the rule at both ends of the range its condition leaves | the model doesn't compare numbers | a scenario whose steps go over a budget is reported in 24 of 35 runs, up from 7; one whose numbers fit, in 1 of 35, down from 4 | kept | what's missed: 9.26 | step 64; E50 |
| 8.11 | The catalog is kept, not written anew. A second call reads only the files that changed, and keeps a fact, with any mark a developer put on it ("confirmed" or "struck"), while the lines of its comment stand | developers are to keep the catalog over time, with AI help, but each call wrote all facts again, and a mark was lost | between two commits of the real project: 3 files read, 575 of 582 facts kept, all 12 marked ones with their mark, and 18 new, all on lines that git shows as changed | kept | no test set: it adds no model judgement. A fact is kept by its lines, even when it's no longer true | step 65; T83 |
| 8.14 | A name that the change is said to alter is asked about again, alone: do the change's words say that its code changes, or only what happens from now on? | "With this change the pumps open the lower gate themselves as soon as the chamber is drained" was read as altering the pumps, so their call of `open_gate`, which only the gates may call, wasn't reported | the planted scenario is reported in 52 of 65 runs, up from 8. A change that says its code changes has a finding in 6 of 40, down from 11 | kept | 8.17 to 8.19 repair what it left | step 67; E51 |
| 8.16 | One model for every step: Qwen3.8 also does the check against the code and writes a catalog's facts | we'd built the check against the code with Qwen4 (1.18), so a full check needed two model servers | Qwen3.8 is ahead on the specs (1.18). Since 8.14 it's also ahead on the two sets of the check against the code that ran with both (8.14, 8.15); before, it was behind (8.12, 8.13). Two models together would add 6 reported runs in 130, and 2 false findings in 120 | kept | for the check against the code, it needs about three times Qwen4's GPU time | T86 |
| 8.17 | A name stays altered only if the change says what it does to its code: a thing the name gets, a new number, or the part that's edited | "The assets agent now writes the alt text of an image when it attaches the image to a page", with not a word about the code, was read as altering the assets agent | the planted scenario of a change that says nothing of the code is reported in 25 of 30 runs, up from 9. A change that says its code changes has a finding in 1 of 40, down from 6 | kept | | step 68; E52 |
| 8.18 | A limit that the change raises is counted with its new number, shown as "value 16 with the change (12 before it)" | a change raised the budget of a request and said "an agent keeps its 12 steps"; every run put the count of the whole request on the 12 | a limit raised not far enough is reported in 12 of 15 runs, up from 1; one raised far enough has a finding in 0 of 15 | kept | what's left: 9.36 | step 69; E52 |
| 8.19 | Where a change alters a name (an agent) but gives it no tool by name, the model is asked about each tool that a rule needs from it, one at a time: does the change give it? A yes counts only with words of the change that name the tool | the real change's list of files had "`agents/publishing.yaml` (the hand-over)", which was taken as giving publishing a tool | a scenario that needs a tool the change doesn't give is reported in 13 of 15 runs, up from 8. On the real project the hand-over rests on the right fact | kept | a right that a change gives in words, without a tool's name, isn't taken as given | step 70; E52 |
| 8.20 | A rule that doesn't say who acts isn't held against one agent of its workflow when another agent there has the means | "the links are rewritten, nothing is republished, and p7 stays published" was held against publishing, though authoring can rewrite links | decided on the real change, which is development data: a wrong finding in 0 of 16 runs, down from 3. `eval38/` doesn't show the fault | kept | | step 71; E52 |
| 8.21 | The four changes once more, each by one command from a fresh clone, now with `--catalog` | 8.1 ran without the check that finds the fourth reason | all four reasons in one run. The change that can't be built gets 5 contradictions that aren't doubtful and 4 findings against the code; 3 of the 9 are wrong, each in 1 or 2 of the 24 parts. Nothing on the three that can be built. A second run found three of the four (9.20) | kept | the result is in `experiments/TestingAgents/`. 54 minutes for one change | T87 |
| 8.22 | The part of the code that a change is said to edit must look like code: a file, a word that the change writes as code, a definition, a list of tools, a table, a setting or a mark | "the insights agent now audits the section of the page in the same turn" kept the insights agent altered, because those words were taken for the part edited | decided with 8.25. Alone, on the same translations: a name is taken as altered in 1 of the 95 runs whose change says nothing of the code, down from 5 | kept | | step 73; E54 |
| 8.24 | We look for who acts only in a rule's text after THEN: "WHEN the keeper is asked to ..." doesn't make the keeper the one who does it | "the keeper cannot drain the chamber" in 2 runs of 5 of `night-closing`, a change of the lock in `eval38/`, though the pumps drain it | decided on that change, which is development data: a wrong finding in 0 checks of 15, down from 2. `eval40/` doesn't show the fault | kept | | step 75; E54 |
| 8.25 | Someone who passes no work on is shown that way in the question about the code: "care hands work over to: none" | the question showed "hands work over to catalogue: only front", and still most answers said the code lets the care assistant hand the sheet over | with 8.22: a hand-over that the code gives only to another, in a change that says nothing of the code, is reported in 50 of 50 runs, up from 36: 14 gains and no loss | kept | only where a hand-over is no tool: the lock and the herbarium | step 76; E54 |
| 8.26 | The question about what a rule counts shows every limit of the catalog, with its number. Before, it showed only the limits among the names the rule is about | "WHEN 4 boats go up in one locking THEN the ledger makes 4 successful calls of `charge_toll`, 4 of `issue_receipt` and 4 of `log_passage`" names the boats, and the ledger's 6 moves were never asked about | a scenario over a limit that its words don't name is reported in 52 runs of 60, up from 10. The 60 runs that stay within every limit have no finding | kept | what's left: 9.36 | step 77; E55 |
| 8.28 | A count that fewer than half of the 8 answers make, and that makes the rule impossible to obey, is asked about again with that limit named: "Above all: does the requirement make anything happen that `moves.keeper` counts?" | "the keeper makes 6 successful calls of `set_light`": 3 of 8 answers counted the 6 calls against the keeper's 5 moves | a scenario over the limit of the one who makes the calls is reported on that limit in 58 runs of 60, up from 49. Over the five newest sets: a planted scenario reported in 348 of 360 runs, a wrong finding in 9 of 260 | kept | its price: 9.39 | step 78; E56 |
| 8.29 | The tool as it stood, on a second real agent system that we hadn't read: mas-pipeline, 72 spec files with 1,154 scenarios, and 50 archived changes. We froze the tool, listed the real contradictions by reading (25 pairs of scenarios in 13 changes), planted one of ours in each of 41 changes and checked each twice against the spec file it clashes with, ran the plain command on 24 chosen changes, of which 23 gave a report, 2 of them only once the solver took the parts side by side (7.9), and held 11 changes against the code of their time | every real change we had, we'd read while we built the tool | Planted: reported as a plain contradiction in 51 of 82 runs (19 changes in both runs, 13 in one, 9 in neither). Each one that isn't falls under a limit we knew (9.5, 9.6, 9.8, 9.10, 9.18, 9.19, 9.23). Real: the full checks with a report hold 23 of the 25: 4 are reported as a plain conflict, 1 is inside a larger conflict, 3 are reported but marked doubtful, 12 are put to the author as an unclear rule, and 3 are missed. One that is reported: the change adds "WHEN a client connects without `X-API-Key` THEN the endpoint SHALL return HTTP 401", and an older spec says "WHEN `settings.api_keys` is an empty list THEN all requests SHALL pass authentication regardless of header". The other 287 contradictions of all these runs that aren't marked doubtful were each read, and none is real (9.7). Against the code: 2 findings in 11 changes, both wrong: each blames the change for what the change itself brings (9.28) | kept | a measurement with the tool frozen: no number decided about a step. 1 of the 24 full checks, with 2 of the 25 listed contradictions, has no report: one of its parts would take about 13 days in the solver. And one of the 23 reports came after 37.5 hours, past the 36 we'd set (9.43) | E62, E63 |

### 9. Known limits

The one list of what the tool doesn't do. research_issues.md tells most
of them in plain words.

| # | Limit | Example, and how large it is | Where |
|---|---|---|---|
| 9.1 | "Delete" against "keep for N years" | "keep every listing for seven years" becomes a number of years, and nothing ties it to "the listing is deleted". Found in about half of the runs. We tried one sentence (1.4) | E10 to E13 |
| 9.2 | Two names for one yes-or-no question give a false gap | "the slot is free", "the slot is taken": 3 to 5 of 18 clean runs per set (3.9) | E13, E15, E16 |
| 9.3 | One model finds about half of the unclear rules | it's sure where a person would stop and ask | E4 to E9 |
| 9.4 | A fact or a link can be wrong even when most answers state it | which is why the report quotes every one that a finding needs | T10 |
| 9.5 | A translation chosen by vote can say less than its rule | "display the success message with the archived name and the list of updated specs" kept as "the success message is displayed" (2.9) | T30, E26 |
| 9.6 | On real OpenSpec specs, one rule in five or six is of no use to the checks | the first step's names don't fit rules that demand two or three things | T31, E27 |
| 9.7 | On real specs, the contradictions that nobody planted or listed aren't contradictions | On OpenSpec specs we read 20, and none is: 12 are artefacts, 7 set a general rule against its own exception, and 1 has two failures at once with no order between them. 4.5, 4.14 and 6.6 set some of them apart. On mas-pipeline (8.29) we read all 287 that weren't marked doubtful, and none is. 155 set a normal case against its own failure or special case: "PUT `/api/notify/preferences` upserts the row" against "a channel name that isn't configured gets HTTP 400, and no row is written". 40 have two failures at once. 89 are wrong reports, and in at least 6 of those a scenario says "the tool" or "`call()`" and only its requirement's sentence says which tool: "the tool SHALL still succeed", about one tool, against "the tool SHALL return `success=False`", about another. 2 are a listed contradiction again, through a neighbouring scenario; and 1 is a side effect of our planted scenario. | T32, E62, E63 |
| 9.8 | A state taken for an event marks a real contradiction as doubtful | a contradiction planted under a condition of its own in a real spec is found in 10 of 16 runs, and 4 of the 10 are doubtful | E10, E28 |
| 9.9 | What an example says gets a name of its own | "succeeds once for h8" isn't "succeeds" to the solver. 8 of 12 planted contradictions of that kind found; 2 of the 12 are lost for this reason (one missed, one found only as doubtful) | E37 |
| 9.10 | Two examples of one case with opposite outcomes | "called once" and "never called" become two names that can hold together: found in 5 of 12 | E30 |
| 9.11 | Can one call carry two tokens? | half of the answers say yes, so the planted contradiction is found in 2 of 12 | E40 |
| 9.12 | A link (3.4) guesses how a system works, and so does the model when it reads two rules | "every batch is listed as turned" became "the turning tool must have been called" | E34, T69 |
| 9.13 | The question whether a rule applies (4.7) still gets a wrong yes now and then | one refusal taken for another, or a statement marked FALSE called true: 3 of 30 on the real project. And "yes" to a rule about two calls in 6 of 540 askings | T44, T48, E35 |
| 9.13a | A right yes to that question can still give a false contradiction | "a call that is refused was made" is right, but the contradiction it gave has a call that succeeds in its situation. The example excludes that in words; the formulas don't | T40 |
| 9.14 | What one rule demands can make the condition of another false | a rule for a run without a plan, against a rule that asks for 60 delegations and for a plan | seen in the trial by hand of 7.5 |
| 9.15 | A range that the translation leaves out isn't tried at its ends, and neither is one whose end is a setting of another rule | "for any n from 1 to 25" missing from the condition in 6 of 40 runs | E43 |
| 9.16 | The search at the ends of a range shows what a wrong link about numbers does | "weighing a container" restated as "sounding the horn": 11 doubtful contradictions in 120 runs. All were marked; a contradiction of three rules wouldn't be (9.17) | E43 |
| 9.17 | The question whether two rules clash as written isn't asked about a contradiction of three rules | a false contradiction of three rules on the real project was never asked about | T69 |
| 9.18 | The second read doesn't repair about a third of the rules translated as "... THEN false" | the model offers no name for what they demand (2.11) | T57, E39 |
| 9.19 | Where a contradiction has two explanations, the solver names one | which one depends on what it was asked before. Not tried: naming the rules whose conditions were forced | T63 |
| 9.20 | Two runs give two reports | on the real project, one run of three missed the second reason: the 8 translations of its rule split 3, 3 and 2 (2.15 tried 8 more). The third reason came back each time, in 11, 8 and 9 parts of 24. Running twice is no remedy (7.7) | T75, T87 |
| 9.21 | A project in parts sets a change against one other spec file at a time | a contradiction that needs rules of three files isn't found (we know of no case, 7.5). 4 to 7 of 131 parts couldn't be read, all spec files of the test harness, which `--against "fs-*"` leaves out. Scenarios aren't looked for | T38, T51 |
| 9.23 | There's little time in the logic | a situation is one snapshot, or one whole run in which the order of two things is a fact of its own (1.19). "Until", "within", "for 5 minutes" aren't modelled | plan.md, section 2 |
| 9.24 | The numbers are those of the tool with Qwen, and of three real projects | other models find fewer (1.14, 1.15, 1.18). The real projects are the OpenSpec tool's own repository and two agent systems. We built the tool on one of the two; for the other (8.29) the answer is our own reading, not its authors'. What this means: research.md, section 3, points 1 and 3 | plan.md, section 2 |
| 9.25 | Not tried at all | repairing a translation's parentheses as a fact's (3.8); a second read, as in 2.10, for a rule with no usable translation at all (2.15 asked for more translations); a first question for each number, "does it count anything?", before the question of 4.17 (4.18 saved questions another way) | |
| 9.26 | The count against a limit of the code (8.10) fails in three ways | A sum over two agents against a request's budget, 47 steps of 40, is reported in 1 run of 5. A translation that made a flag of "n pages, for any n from 1 to 14" leaves no number to count. And the model counts calls that a skill describes but the scenario doesn't demand: a false finding in 1 of 35 runs | E50 |
| 9.27 | A mark that the code holds on one thing reaches the check only if the project's script writes it as a connection | in the herbarium only the front assistant is marked as handing work over. As a word on that name, the mark went unseen (0 of 5 runs). As connections, "front hands work over to: catalogue, loans, care", it's seen. The price: "the front assistant hands the work over to the catalogue assistant and then to the loans assistant" is read as a hand-over by the catalogue assistant, in 2 runs of 5 | E49, T83 |
| 9.28 | A new tool named next to one that the code has is still held against the change | "the translation agent cannot call `count_words` for the same page before calling `create_translation_job`": `count_words` comes with the change, but the thing is kept because it also names a tool the code has. 2 runs of 5 of one change (3 before 8.9) | E50 |
| 9.29 | A demand that the code refuses isn't reported when the translation put the rule's condition behind THEN | "WHEN a call of `score_tone` gives a page a score under 50 THEN a successful delegation from the brand agent to the authoring agent follows" became `IF score_tone_succeeded THEN (=> (< tone_score 50) delegation_succeeded)`. The model rightly says the brand agent can't delegate, but the rule can still be obeyed, with a score of 50 or more. Reported in 1 run of 5 | E50 |
| 9.36 | A count against a limit still goes wrong in two ways | A limit that the change alters is left out when the answers agree on no number for it: "A passage may take 30 moves instead of 24", with a scenario in which the ledger makes 9 of its 6 moves, is reported in 2 runs of 5 (8.23 didn't help). And a finding can be right for the wrong reason: "4 boats go through in one passage, in two lockings" is counted against the 3 that one locking takes, in 4 and 7 runs of 10 | E52, E56 |
| 9.39 | A number that counts no calls draws a count when the question names it (8.28) | "With this change a passage costs a boat 12 instead of 8": asked "does the requirement make anything happen that `toll` counts?", 5 or 6 of 8 answers count the three tolls, 36, against the toll of 12. A wrong finding in 3 runs of 5 of that change. The catalog doesn't say which numbers count calls and which count money or days | E56 |
| 9.40 | A change that ends a run with a call that another call must follow | the model writes the clash in 19 of 20 runs (1.19), but 17 of them are marked doubtful: asked what each demand is about (4.12), 8 of 8 answers say one call for one rule, and the order of two others for the other. A sentence for that question cost planted contradictions elsewhere (4.21) | E58 |
| 9.41 | An order of two things in a run is lost when it's said in other words (1.19, 5.10) | "WHEN a call of `grind_edge` succeeds in a run THEN `temper_blade` must already have succeeded in the run": the first step lists `temper_blade_before_grind_edge`, but the translation is `grind_edge_succeeded => temper_blade_succeeded`, so a change that tempers once, after the grinding, agrees with it, in 5 runs of 5. Two solutions were measured, each on a set of 24 changes written before it: `eval43`, and `eval44` with the orders in other words. The order as a fact of its own (1.19), which the tool uses: right runs 99 of 120 where 84 on `eval43`, but 89 where 89 on `eval44`; the earlier call made once, after the other, 17 and 10 of 20, where 6 and 6. Numbered moments in a run (5.10), which isn't in the tool and was shaped on `eval43`: 105 of 120 on `eval44`, and that case 18 of 20, but on the older sets about runs 9 fewer planted things found, as the 8 translations of a rule agree less often | E58, E59 |
| 9.42 | A rule about "a name like X" can be read as any name of that form | "WHEN a change name like `add-user-auth` is validated THEN validation returns valid": the other reading is every name made of words and hyphens, and the tool can only list names, so it guesses a list and the answers split. 17 of the 210 rules about a change name in E60 were put to the author for this reason (1.20). One solution was measured on `eval45`, written before it: don't ask about a reading that agrees with the translation whenever the value is the rule's own example (2.16). Where each example has an outcome of its own ("a file like `setup.exe` is rejected"), the rules put to the author fell from 89 to 17 in 40 runs, with every planted conflict still found. But "such as" can mean the whole kind: in "WHEN a room such as a double room is cancelled late THEN the hotel charges a cancellation fee", next to free late cancellation of family rooms, the question "the room type doesn't matter" got 7 or 8 answers of 8 in three runs, and without it the case was missed: caught in 5 runs of 20 where 8. The words alone don't tell the two apart, so the question stays | E60 |
| 9.43 | A long document: the server as we document it refuses it, and with a wider window the first step and the solver give way | The first request of a check asks for the rules of the whole document and leaves room for an answer of 24,576 tokens. So with the window of 32,768 (QUICKSTART.md), a document of more than about 7,500 tokens, some 95 scenarios, is refused. On mas-pipeline (8.29) that's 11 of the 41 changes checked against one spec file, and 378 of the 1,019 parts of the 24 chosen full checks. The spec files that a change touches are in every part, so for 7 of the 13 changes with a listed contradiction it's every part. Tried four things, the first three with the tool untouched. (1) Servers started with `--max-model-len 65536`. The 11 are then read, and the planted contradiction is reported in 11 of their 22 runs, where the shorter documents have 40 of 60. But from about 160 rules in one document on, the first step gives way: one change (236 rules) got about 110 names where a first try had 285, so 160 of its rules had no agreed translation, and another (161 rules) ended without a report in 5 of 8 starts, after 36 to 49 minutes each (the error text wasn't kept; the time fits three answers of the first step that couldn't be used). In the full checks, 8 of the 74 parts of more than 17,000 tokens got no list of names that could be used, in three tries each. (2) The tool on the GPU machine, for the memory: one part of a late change takes about 2 GB in the solver, and a full check runs 32 parts at once. (3) A server that takes 48 requests at once on each GPU, where it took 128. With 128 and three checks at a time, a long answer got about 8 tokens a second, and one check lost 11 of its 17 parts to the tool's limit of 30 minutes for a request; with 48 it lost none. (4) The solver takes the parts of a full check side by side, where it took one after the other (7.9): 58 parts of about 104 scenarios each then take 73 minutes where 17 hours, and 58 parts of about 126 take 186 minutes where 23 hours. What's left is the slowest part of a check, which more processors don't shorten, and a part's length doesn't tell its time. The solver searches every group of up to 3 rules of a part, and again for each rule with a second reading. One such round takes 11 seconds for a part of 138 rules and 143 minutes for one of 137. By a timing of one round for 97 parts of 161 to 235 scenarios, 74 need less than 6 hours and 6 more than a day. We ran the three checks without a report once more (E63). The one with 61 parts of about 140 scenarios, which had no report after 36 hours with one part after the other, has it after 10 hours. The one with parts of 161 to 198 scenarios has it after 37.5 hours, past the 36 we'd set, and 11 of its 58 parts weren't read. The one with parts of 188 to 235 was stopped at 36 hours: one part has a round of about 16 hours and 19 rules with a second reading, which is about 13 days, and the check's reading had waited for that round with the model idle. 42% of that check's rules got no agreed translation, where the other two have 17% and 19%. And for one document alone: a document of 188 rules was read in about 100 minutes and then stayed in the solver for 10 and 11 hours in its two runs, one of them at 3 GB of memory, until we stopped them. Not tried: a step that splits a long spec file, or a limit on the time of one part | E62, E63 |

### 10. Running the experiments

| # | What was tried | What came of it | Verdict | Where |
|---|---|---|---|---|
| 10.1 | The server writes 64, 128 or 256 answers at once | 2.8, 3.1 and 1.9 requests a second on two GPUs: 128 is best and stays; 256 is slower | kept | T63 |
| 10.3 | An evaluation run from the folder where the code is being changed | a run would mix two versions of the code. Every run starts from a copy of one commit (a git worktree) | rule of work | not in the log |
| 10.4 | A check, on 50 saved runs, that a clean-up changed nothing | it looked the same on 50 and wasn't on 287 (5.5). So we analyse every saved run again: 8,954 in 20 minutes on 9 processes, 10,067 later | rule of work | T63, T70 |
| 10.5 | The first step is asked again at a higher temperature when its answer is unusable | never needed: the first answer was usable for all 204 specs | kept, weak | T18 |
| 10.6 | One translation's answer gets 1,024 tokens, down from 4,096 | the longest of the 99,452 saved answers has 652 characters, about 200 tokens: the room was never used | kept | formalize.py |
| 10.7 | `--samples` sets every count of answers, and a check writes what it asked of the model (`usage.json`). We ran every set once with 8 answers and once with 4 | with 4: 46% fewer tokens written, 36% less time, and 489 of 544 planted things found, down from 491. But a rule that the model translates differently each time passes more often. The real changes have 130 contradictions that nobody planted, up from 110, and 443 rules are reported as unclear, up from 284. 8 stays the default | option | step 79; E57 |

## What did not stay: one line each

Each line says what we tried, what came of it, and what we did with it.
**Dropped** means tried on saved runs or in a short trial, and never built.
**Taken out** means built, failed its test, and removed from the code.
**Measured** means a count that settled a question. A line has the number
it would have as a row; one with a letter (1.5a) is a form of that row
that didn't stay. A number that's in neither place isn't used.

### 1. The first step

- **1.1** The model's "thinking" mode for choosing the names: one call spent 109 seconds and all its tokens on reasoning, and never answered. Dropped.
- **1.2** Telling the model to read each requirement literally: the descriptions of the names didn't change. Dropped.
- **1.3** Two sentences about events and states in the first prompt: "a failure is a happening" got the Kiro blog's contradiction marked doubtful in 8 runs of 8, and a sentence about a state after WHEN changed nothing. Dropped.
- **1.4** A sentence saying that "remove" and "keep" are opposites (step 23): nothing more found. The period became a stored age, and that rule's translations scattered (rejected in 6 runs of 6). Dropped.
- **1.5a** A first wording of 1.5's sentence lost a planted contradiction, so we narrowed it to counts.
- **1.7** Reading a long document in pieces, each with the names so far (half of step 38; the other half is 2.8): no more rules got an agreed translation, more runs stopped, and our own documents got contradictions that nobody planted. Taken out.
- **1.10** Telling the first step to name the call in a name ("the agent making the call of X"): planted contradictions found fell from 35 of 36 to 33 and 30. Dropped.
- **1.12** For a change checked on a saved model (`--incremental`, 7.3), a paragraph telling the model to read a new rule by its own words: 72 of 72, up from 71, and a new rule tied to a saved event as often as before. We removed the option; the paragraph stays in the prompt of the second read (2.10), which was measured with it.
- **1.13** Telling the first step to write a rule as its clause has it: no rule text changed in 3 runs of 3. Dropped.
- **1.14** Another model for every step, with nothing changed for it (`thelamapi/next-70b`): 29 of 162 planted contradictions, against 147 for Qwen3.8. It copies a requirement's sentence, not the scenario under it. Measured.
- **1.15** A third model (`openai/gpt-oss-120b`): 90 of 162. It lists a state said with WHEN as an event, and 10 of 72 runs of one set stopped. Measured.
- **1.16** With **2.14** (step 60): a labelled rule's words taken from the document, and a second read for a rule whose translations use names outside the list. The second model found 34 of 72 planted contradictions, up from 23, short of the 15 more that the rule asked for. For Qwen3.8 nothing changed. Taken out.
- **1.18** `Qwen/Qwen4-35B-A3B` for every step: 118 of 162, against 147 for Qwen3.8. It wrote the catalogs' facts until 8.16. Measured.
- **1.20a** The first form of 1.20 numbered the values (`add_auth`, `add_auth_2`): the model read a number as part of the spelling (`add_auth_2` as "add-auth-2") and the plain `add_auth` as "add-auth". 44 rules left out or put to the author, where the second form has 43, but a spelling taken for another in 12, where 3. Replaced.

### 2. Translating one rule

- **2.2** A lower temperature for every sample (0.3 or 0.5 instead of 0.7; step 28): nothing changed for contradictions or gaps. At 0.3, the planted unclear rules with "only" fell from 8 of 9 found to 3. Dropped.
- **2.3** Asking "could a developer take the words the other way?": 12 flags in 12 runs of clean specs, against 0 for the question of 2.4. Dropped.
- **2.4a** First forms of the question of 2.4 and of the link test of 3.5: "list other readings" came back empty, and "is the rule broken in this situation?" confirmed every link, the wrong ones too. Dropped.
- **2.4b** A translation needs 7 of 8 answers to stand: 27 of 36 on the data it was tuned on, 16 of 36 on its own test. Dropped.
- **2.5** With **2.6**: a second model translates every rule, and a rule that it reads otherwise is unclear (`--second-base-url`, steps 18 and 24). 30 and 32 of 36 planted unclear rules found, but about twice the flags on clear rules; other thresholds only traded flags for finds. An option at first, then removed.
- **2.10a** In the first form of 2.10, every added name stayed, though no translation used 24 of the 167 names.
- **2.12** Leaving a rule that can never be obeyed out of the checks: 2 false contradictions go, and 2 that the rule had hidden appear. Dropped; 2.11 is the remedy.
- **2.13** The clause under a scenario translated as a second reading: not confirmed for 16 rules in 100, mostly because the clause uses other names. Dropped.
- **2.15** A rule left out because its translations split gets 8 more translations (step 72): the planted pair in 66 runs of 110, up from 63, and 10 new contradictions, all wrong. Taken out.
- **2.16** A reading proposed for a rule whose translations agreed isn't asked about when it agrees with the translation for the value the rule gives as an example ("like X", "such as X", "e.g. X"; E61, code in 2520a19): on `eval45` the needless questions about examples fell from 89 to 17, but planted cases where "such as" means the whole kind were caught in 5 runs of 20 where 8, and 4 rules of the saved E57 runs changed status, one a fair question on a real spec (9.42). Taken out.

### 3. Assumed facts and links

- **3.1** Facts used as plain truths: a wrong fact with 7 of 8 votes hid a real contradiction. Dropped; a fact may only add a finding or cast doubt on one (3.2).
- **3.3** Keeping facts that only a few of 8 answers state: wrong contradictions in up to 10 of 30 runs. Dropped.
- **3.7** Setting wrong facts aside in other ways than 3.6: at most 1 of 7 runs recovered, with 9 to 12 more unexpected contradictions. Dropped.

### 4. Questions about two rules

- **4.4** The question of 4.1 asked of up to 300 pairs instead of 40: 4.5 times the questions. On the real project, 5 more contradictions, 3 of them on a change that can be built, and none of the missing reasons. Dropped.
- **4.6** The question of 4.5 asked with the prompt of 4.1: it called impossible what a system merely prevents. Dropped.
- **4.8** Three other forms of 4.7. With the question of 4.1: a contradiction on a change that should give none. With the names of the demand: nothing gained. With a whole situation: the model judged the other facts too. Dropped.
- **4.9** One more sentence in 4.7, about rules that apply in several cases (step 47): the wrong yes stayed, and the right one fell from 8 to 6 of 8. Dropped; 4.10 is the remedy.
- **4.10a** A first round of 4.10 without "is it the condition or the demand that gives it?": 2 more contradictions on the real change that can't be built.
- **4.13** The question of 4.12 asked for a reason and an answer only: 7 of 90 planted pairs called two different things. Dropped.
- **4.15** The question of 4.14 asked about one rule at a time: 31 of 271 planted contradictions doubted. Dropped.
- **4.16** In 4.14 a situation written as "name is FALSE (description)": the model missed the FALSE, and 6 planted contradictions were called no clash. Dropped.
- **4.18** The question of 4.17 asked only of pairs with a number of the change: it saves 45 of 1,361 questions. Dropped.
- **4.19** Does the clause under a scenario say what its lines say? Two wordings: "differs" for 58 and 67 of 197 scenarios, nearly all details. Dropped.
- **4.21** With 1.19, one more sentence in the question of 4.12: two demands about the order of one call (it comes before or after another, or last in the run) are about the same thing. On `order_dev` a run that ends with a call that must be followed (9.40) was found in 5 of 9, against 3 with the question unchanged. But asked again on E57's 227 runs of `eval20` to `eval33`, it found 108 of 120 planted contradictions, against 111 with the question unchanged, asked again the same way; we had allowed at most 1 fewer. Dropped.

### 5. The solver

- **5.5** Two earlier forms of 5.4: the first differed from the old search on 287 runs, the second was hardly faster. Dropped; each question needs a solver context of its own.
- **5.7** The first form of 5.6 asked for the largest value in the context that explains contradictions: 44 of 10,067 saved analyses then showed another situation. Dropped.
- **5.8a** A yes-or-no judge for scenarios: it kept 5 of 5 candidates.
- **5.10** Numbered moments in a run (step 81): with `--whole-run`, words for before, after, last and how many times, over moments that Z3 numbers for a run of any length. On `eval44`, 105 right runs of 120, where 89 without it and 89 with 1.19. But on the older sets about runs it found 9 fewer planted things than E57 (130 of 155, where 139), and the rule of `eval44` allowed 4 fewer. `eval36`, `eval37` and `eval40` to `eval42` weren't run: E57 found 67 of their 69, so they couldn't make up the difference. Where nothing may be found it reported nothing, where E57 reported something 3 times. The words give a rule more ways to be written, and Z3 tells them apart, so the 8 translations split and the rule is left out: the 8 of "THEN an earlier call of `ask_officer` in the run was approved" put first the approval, or the call, or the call before its own approval, and fell into four meanings of 4, 2, 1 and 1. Taken out.

### 6. Marks of doubt

- **6.1a** A first form of the mark of 6.1, with the event of each rule: it marked the Kiro blog's contradiction again.
- **6.3a** A first form of 6.3, in which only a contradiction between two examples was doubtful: 73 contradictions on the real change that can't be built, up from 51 before it. The final form leaves 39.
- **6.7** "Found with k of K": the spec translated K times with other names (`--symbol-sets`, step 9). Findings with most sets were never wrong, but a low count didn't mean wrong, so it was no filter (7.6). An option at first, then removed.
- **6.9** Every spec read as whole runs, without `--whole-run`: 192 of 204 planted contradictions, up from 179, but also 671 that nobody planted, up from 277. Dropped.

### 7. Checking a change, and large projects

- **7.2a** A first form of 7.2 that asked for each event alone: it missed the gap in 3 runs of 3 of one case.
- **7.3** The specs translated once and saved, and a change's new rules added on top (`--incremental`, step 34 and half of step 35; the other half is 5.9): 9 requests for a change instead of 68, but 50 of 54 planted contradictions, against 54 for the full run. An option at first, then removed.
- **7.5** A change next to two spec files at once: it was meant to find a reason of the real project, but that reason is a clause, not a clash of the lines (0 of 3 runs). Dropped.
- **7.6** A large project translated two or three times, with a finding kept if most translations find it (step 57): 12 of 16 planted contradictions, against 14 for the first translation alone. Taken out.
- **7.7** Counting what comes back when a change is checked again: repeating removes what the model gets wrong once, not what it gets wrong every time, and loses planted contradictions. Measured.

### 8. The real project, and the check against the code

- **8.2** The clause under every scenario, in four forms (1.13, 2.13, 4.19, and by hand): none works. The clause is the more exact statement almost everywhere, and the names come from the lines. Dropped.
- **8.3a** Two more forms of the review prompt of 8.3: answering in steps lost the contradictions (0 of 10), and comparing every pair changed nothing. Dropped.
- **8.4** A fact of the code added to the assumed facts ("the publishing agent cannot delegate"): it hid 4 of the 6 contradictions that weren't doubtful then. Dropped; a check of its own replaced it (8.7).
- **8.6a** Asking the model for "the facts of this file": an empty list in 1 answer of 3 for a file with a dozen.
- **8.7a** Four forms of the question of 8.7, dropped before the freeze: "list what the code fixes" (an empty list in 7 answers of 8), name by name ("the code fixes nothing"), a list of formulas (names of the model's own), and "allowed: yes or no" (7 rules reported for what the change itself adds).
- **8.8** The names of the catalog given to the translation (step 66), measured before building: by reading, 0 to 2 of 91 rejected translations would gain. Dropped.
- **8.10a** Four forms of the question of 8.10, dropped before the freeze: one number alone (a false finding in 3 runs of 4), "in one time" and "in the whole run" (the same number twice), "how many times is it given work" (the answers fall apart), and any form without "a letter of the requirement is not a symbol" (half of the numbers unreadable).
- **8.11a** A first form of 8.11, in which a statement about a changed file was new unless a kept fact held its lines: 34 new facts, 16 of them on lines that nobody had touched.
- **8.12** The check against the code with Qwen3.8 in Qwen4's place, on `eval35/`: 33 of 60 planted scenarios, against 36 for Qwen4, in about three times the time. Measured; see 8.16.
- **8.13** Steps 63 and 64 with Qwen3.8, on `eval36/`: the counting holds, but the planted scenario of 8.9 is reported in 10 of 30, against 25 for Qwen4, which led to 8.14. Measured.
- **8.14a** A check that the words quoted from a change are in its text: Qwen3.8 copies loosely, and 4 of 8 right answers about one name were lost. Dropped.
- **8.15** `eval36/` once more with 8.14 and both models: Qwen3.8 ahead on both sets of the check against the code. Measured; see 8.16.
- **8.19a** A first form of 8.19, "also where they do not write its name": yes for a tool named nowhere (8 of 8), no for a right said in words.
- **8.23** The new number of a limit read as the change writes it, "30 moves instead of 24" (step 74): no number was read that wasn't read before (2 gains, 2 losses on `eval40/`). Taken out.
- **8.27** The count of 8.28 asked again with that limit alone (step 78 as first frozen): a wrong finding in 5 runs of 5 of `run-budget-of-sixty`, which raises the budget of the whole run. Replaced by 8.28 before `eval42/` was read.

### 10. Running the experiments

- **10.2** A second job on the queue, for four GPUs: the queue gives the account two. Not possible.

## Eight lessons that hold across the rows

Each one cost several failed attempts.

1. **A sentence added to the first prompt moves something else.** The first
   step lists the rules and picks the names that everything after it uses.
   Each sentence we added there either changed nothing for its case (1.2,
   1.4, 1.13, one of 1.3) or moved something else (the other of 1.3, 1.10).
   The ones that stayed say what a name stands for, and we tested them on a
   set written for them (1.5, 1.9).
2. **Repair late, and test on saved runs.** What worked was nearly always a
   question about a finding that was already there, asked at the end. You
   can try such a question on thousands of saved runs in minutes (sections
   4 and 6).
3. **A question works when the model first writes down what each side says,
   and only then answers.** Asked only for a reason and an answer, it
   compares the wrong things (4.12 against 4.13; 4.14).
4. **Ask about the two things together, not about one.** A question about
   one rule at a time doubted planted contradictions (4.15; the form that
   stayed is 4.14).
5. **Tell the model what isn't a reason.** Left alone, it argues from how a
   system usually works ("a request that is refused leaves a log entry").
   Every question that stayed says what doesn't count (4.3, 4.5, 4.7,
   4.10).
6. **More questions bring more wrong answers with the right ones.** Raising
   a limit cost nothing on one set of ours, but it did on the real project
   (4.4, 4.11).
7. **Running twice doesn't vote a finding in or out** (7.6, 7.7).
8. **What isn't in the sentence the tool reads can't be found.** The names
   come from the WHEN and THEN lines. A fact that's only in the clause under
   the lines stays out of reach (8.2).

How we make a step, and what happens to one that misses its rule, is a
rule of work: plan.md, section 2. Four steps that missed their rule, in
whole or in half, stay by a written decision (2.10, 4.3, 4.11, 6.5). We
counted two of them again later, and they gain (2.10, 4.11).
