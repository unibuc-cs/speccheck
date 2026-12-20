# TestingTheAgents: the check of its four changes

[TestingTheAgents](https://github.com/unibuc-cs/TestingTheAgents) is a real
project, an agent system. Its specs are in OpenSpec form, under
`trace-eval/openspec`. Its authors wrote four changes to it. Three can be
built. One can't, for four reasons that they give in the project's
`changes/README.md`. QUICKSTART.md, step 4, says what the system does and
what that change is.

This folder holds speccheck's newest check of the four changes: what went
in, what the model answered, and the reports. We checked each change with
one command on 2026-12-11, from a fresh clone of this repository (commit
`6a044ce`), with the check against the code (`--catalog`). The folder
holds only the latest result. The earlier ones are in
[research_log.md](../../research_log.md).

## The result

| Change | Can it be built | Rules | Documents | Contradictions reported, not counting doubtful ones | Findings against the code | Minutes, all four running together on two GPUs |
|---|---|---|---|---|---|---|
| `add-instant-bulk-takedown-workflow` | no | 275 | 24 | 5 | 4 | 177 |
| `add-licence-expiry-sweep-workflow` | yes | 275 | 24 | 0 | 0 | 177 |
| `add-page-retirement-workflow` | yes | 273 | 23 | 0 | 0 | 177 |
| `add-scheduled-batch-republish-workflow` | yes | 270 | 24 | 0 | 0 | 153 |

The report on the first change numbers 35 findings. Findings 1 to 4 are
questions about unclear rules, 5 to 9 are the 5 contradictions, and 32 to
35 are the 4 against the code. The 22 in between (10 to 31) are doubtful,
and this page leaves them aside
([what the mark means](../../README.md#how-sure-is-a-finding)). The 9
that count cover all four of the authors' reasons:

| The authors' reason | In the report |
|---|---|
| two contracts on one function that exclude each other | found in 17 of the 24 documents (finding 5, R484 against R486) |
| a page is taken down without an approval, against the rule about plans | found (finding 9, R57 against R478) |
| the size of a batch against the number of steps that a run may take | found in 8 of the 24 documents (finding 6, R474, R475 and R477), and against the code in 2 (finding 34: four calls per page, and a request's budget is 40) |
| a hand-over from one specialist to another, where only the orchestrator may delegate | found against the code in 24 of the 24 documents (finding 32, R482), based on "only the orchestrator has `route_to_agent`", and once more in 6 (finding 33, R483) |

Three of the nine are wrong, and each came up in only 1 or 2 documents:

- Finding 7 (R474 against R481, in 1 of 24) holds only with an assumed
  fact about R481. As written, the two don't clash, since R474 says
  nothing about an approval.
- Finding 8 (R55 against R474) takes a run without a plan, where R474
  demands that the plan is written. The two translations use two names
  for one thing.
- Finding 35 (against the code, R481, in 2 of 24) says that the code
  makes an emergency run ask for an approval. No fact in the catalog says
  that.

For the three other changes the right number is 0, and the tool reports
0, with nothing against the code. Their reports do list doubtful
contradictions and questions, and two of them list rules that weren't
checked.

We ran the same command once more on the first change alone, as
QUICKSTART.md gives it (54 minutes). It found three of the four reasons:

- the two contracts (15 of 24 documents)
- the batch against the budget (9 of 24, plus three more contradictions
  with the budgets that the specs set)
- the hand-over against the code (24 of 24)

It missed the takedown without an approval. The 8 translations of R57,
"nothing goes live or down in a plan without an approval", split 3, 3 and
2, so the tool left the rule out of the checks. Of the three wrong
findings above, finding 35 came back (in 3 of 24 documents) and the other
two didn't.

## Where the rules come from

Nobody wrote a file of 275 rules. The rules are the scenarios in the
project's own files, and speccheck puts them into one text.

1. **What exists.** The project has one spec file for each capability,
   `trace-eval/openspec/specs/<capability>/spec.md`: 33 files with 472
   scenarios. 24 of them describe the application (`fs-*`, 261 scenarios),
   and 9 describe the test harness. The project's authors wrote them, and
   we use them as they are at the project's commit `0bd90fc`.
2. **The change.** A change is a folder,
   `trace-eval/openspec/changes/<name>/`, which the authors also wrote. Its
   `specs/<capability>/spec.md` holds only the difference, in sections
   named `## ADDED Requirements`, `## MODIFIED Requirements`,
   `## REMOVED Requirements` and `## RENAMED Requirements`. The first
   change adds one new spec file with 14 scenarios.
3. **The merge.** speccheck applies the change to the spec files, as
   OpenSpec itself would when the change is accepted. Then it writes all
   the files, one after another, into `merged.md` (`change.merge` in
   `speccheck/change.py`). No model takes part in this.
4. **The labels.** In `merged.md` every scenario gets a label in its
   header:
   `#### Scenario R3: Every successful publish or schedule had a recent approval`.
   One scenario is one rule, and from here on the label is its name. The
   labels are numbered across the whole project. So the application's
   existing rules are R1 to R261, and those of the first change are R473
   to R486. The numbers in between belong to the test harness, which we
   left out (`--against "fs-*"`).

That makes 261 + 14 = 275 rules for the first change. The other three
changes add 14, 12 and 9 scenarios.

## How the documents hang together

275 rules are too many to translate in one piece. A model does it well up
to about 100. So speccheck cuts the text into documents, and the labels
hold them together.

1. **One document for each spec file that the change doesn't touch.** The
   reports and the folder `parts/` call a document a part.
   `parts/merged_01.md` holds the first spec file and the change,
   `parts/merged_02.md` the second spec file and the change, and so on
   (`change.parts`). The third change adds a scenario to an existing spec
   file, so it has 23 documents. An existing rule is in one document. A
   rule of the change is in all 24, because a contradiction between a new
   rule and an old one shows only when both are in the same document.
2. **A rule has the same label everywhere.** R484 is R484 in every
   document, and we tell the model to return the rules under the
   document's labels. So each `parts/formal_NN.json` lists its rules by
   label.
3. **The names aren't shared.** For each document the model picks its own
   names for the facts that the rules speak of. So you can't compare two
   documents formula by formula, only by label.
4. **The findings are put together by label** (`change.combine_parts`). A
   contradiction between R484 and R486 that 17 documents find is one
   finding, "found in 17 of 24 parts". A contradiction with an existing
   rule can only be found in the one document that holds that rule.
5. **From a label back to the project.** The last section of `report.md`,
   "The rules, by label", gives each label's spec file, requirement and
   scenario. It also marks the rules that the change adds or rewrites.

This way of cutting can't find a contradiction that needs rules from two
existing spec files and the change at once.

## The files of a change

| File | What it is |
|---|---|
| `merged.md` | the 24 spec files with the change applied, as one text, each scenario with its label. These are the rules, in their own words |
| `report.md` | the report as the run wrote it. Each finding has a title, a paragraph by the model and two choices. Below them comes what was proven: its rules, the situation and the facts it needs. The last section lists every rule |
| `findings.json` | the findings of the report, as data |
| `parts/merged_01.md`, ... | the documents as sent to the model. Each starts with the title of its spec file |
| `parts/formal_01.json`, ... | what came back for that document: the names, every rule with its accepted translation and how its 8 translations split (`[6, 2]` means six said one thing and two another), the assumed facts, and every question about two rules with the count of its 8 answers |
| `code_rules.json` | what the check against the code asked and found: the names in the code that the change says it alters, and, for each rule of the change in each document, the names it's about, what the code fixes about them, and the verdict |

The folder also holds `catalog.json`, the catalog of the application's
code that the four runs used. It has 69 names, 76 connections and 562
facts. Qwen3.8 wrote the facts from the code's comments at commit
`0bd90fc`. Section 7 of commands.md says how to make one.

## How to make it again

The commands are in commands.md, section 9. There's one for each change
with the model, and one that runs without a model, from the answers saved
here (about a minute). QUICKSTART.md says what the server must offer
(step 3) and what the options mean (step 4).

A new run with the model is a new reading. Most findings come back and
some don't, so its report won't match this one to the letter.
