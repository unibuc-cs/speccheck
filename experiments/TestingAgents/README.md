# TestingTheAgents: the check of its four changes

[TestingTheAgents](https://github.com/unibuc-cs/TestingTheAgents) is a real
project of an agent system. Its specs are written in OpenSpec form, under
`trace-eval/openspec`. Its authors wrote four changes to it: three can be
built, and one cannot, for four reasons that they give in
`changes/README.md` of the project.

This folder holds the newest check of the four changes by speccheck: what
went in, what the model answered, and the reports. Each change was checked
by one command, on 2026-12-11, from a fresh clone of this repository
(commit `6a044ce`), with the check against the code (`--catalog`). The
folder holds the latest result only; the earlier ones are told in
[research_log.md](../../research_log.md).

## The result

| Change | Can it be built | Rules | Documents | Contradictions reported, doubtful ones aside | Findings against the code | Minutes on two GPUs, four at once |
|---|---|---|---|---|---|---|
| `add-instant-bulk-takedown-workflow` | no | 275 | 24 | 5 | 4 | 177 |
| `add-licence-expiry-sweep-workflow` | yes | 275 | 24 | 0 | 0 | 177 |
| `add-page-retirement-workflow` | yes | 273 | 23 | 0 | 0 | 177 |
| `add-scheduled-batch-republish-workflow` | yes | 270 | 24 | 0 | 0 | 153 |

On the first change the 9 findings hold all four of the authors' reasons.
In its `report.md`:

| The authors' reason | In the report |
|---|---|
| two contracts on one function that exclude each other | found, in 17 of the 24 documents (finding 5, R484 against R486) |
| a page is taken down without an approval, against the rule about plans | found (finding 9, R57 against R478) |
| the size of a batch against the number of steps that a run may take | found, in 8 of the 24 documents (finding 6, R474, R475 and R477), and against the code in 2 (finding 34: four calls for each page, and the budget of a request is 40) |
| a hand-over from one specialist to another, where only the orchestrator may delegate | found against the code, in 24 of the 24 documents (finding 32, R482), resting on "only the orchestrator has `route_to_agent`", and once more in 6 (finding 33, R483) |

Three of the nine are wrong, and each came up in 1 or 2 documents only:

- finding 7 (R474 against R481, in 1 of 24) holds only with an assumed
  fact about R481; as they are written the two do not clash, since R474
  says nothing about an approval;
- finding 8 (R55 against R474) takes a run without a plan, where R474
  demands that the plan is written: the two rules were translated with
  two names for one thing;
- finding 35 (against the code, R481, in 2 of 24) says that the code
  makes an emergency run ask for an approval, which the change forbids.

For the three other changes the right number is 0, and the tool reports
0, and nothing against the code.

The same command was run once more on the first change, alone, as
QUICKSTART.md writes it (54 minutes). It found three of the four reasons:
the two contracts (15 of 24 documents), the batch against the budget (9
of 24, and three times more with the budgets that the specs set), and the
hand-over against the code (24 of 24). The takedown without an approval
was not found: the 8 translations of R57, "nothing goes live or down in a
plan without an approval", split 3, 3 and 2, so the rule was left out of
the checks. Of the three wrong findings above, finding 35 came back (in 3
of 24 documents) and the two others did not.

The application, its specs and its code are as they were at the check
before (2026-12-04); since then 9 spec files of the test harness changed,
which the check leaves out. The labels moved by 7 with them: the two
contracts were R477 and R479 then.

## Where the rules come from

Nobody wrote a file of 275 rules. The rules are the scenarios of the
project's own files, and speccheck puts them into one text.

1. **What exists.** The project has one spec file for each capability,
   `trace-eval/openspec/specs/<capability>/spec.md`: 33 files with 472
   scenarios. 24 of them describe the application (`fs-*`, 261 scenarios),
   and 9 the test harness. They were written by the project's authors, and
   are used here as they are at its commit `0bd90fc`.
2. **The change.** A change is a folder,
   `trace-eval/openspec/changes/<name>/`, also written by the authors. Its
   `specs/<capability>/spec.md` holds only the difference, in sections
   named `## ADDED Requirements`, `## MODIFIED Requirements`, `## REMOVED
   Requirements` and `## RENAMED Requirements`. The first change adds one
   new spec file with 14 scenarios.
3. **The merge.** speccheck applies the change to the spec files, as
   OpenSpec itself would when the change is accepted, and writes all files
   one after another into `merged.md` (`change.merge` in
   `speccheck/change.py`). No model takes part in this.
4. **The labels.** In `merged.md` every scenario gets a label in its
   header: `#### Scenario R3: Every successful publish or schedule had a
   recent approval`. One scenario is one rule, and the label is its name
   from here on. The labels are counted over the whole project. So the
   existing rules of the application are R1 to R261, and those of the first
   change R473 to R486; the numbers between them belong to the test
   harness, which was left out (`--against "fs-*"`).

261 + 14 = 275 rules for the first change.

## How the documents hang together

275 rules are too many to translate in one piece: a model does it well up
to about 100. So the text is cut into documents, and the labels hold them
together.

1. **One document for each spec file.** `parts/merged_01.md` holds the
   first spec file and the change, `parts/merged_02.md` the second spec
   file and the change, and so on (`change.parts`). A rule that exists is
   in one document. A rule of the change is in all 24, because a
   contradiction between a new rule and an old one shows only when both are
   in one document.
2. **A rule has the same label everywhere.** R466 is R466 in every
   document, and the model is told to return the rules under the labels of
   the document. So each `parts/formal_NN.json` lists its rules by label.
3. **The names are not shared.** For each document the model chooses its
   own names for the facts that the rules speak of. Two documents can
   therefore not be compared formula by formula, only by label.
4. **The findings are put together by label** (`change.combine_parts`). A
   contradiction between R477 and R479 that 18 documents find is one
   finding, "found in 18 of 24 parts". A contradiction with an existing
   rule can be found in the one document of that rule only.
5. **From a label back to the project.** The last section of `report.md`,
   "The rules, by label", gives for every label its spec file, its
   requirement and its scenario, and marks the rules that the change adds
   or rewrites.

What this way of cutting cannot find is a contradiction that needs rules
of two existing spec files and the change at once.

## The files of a change

| File | What it is |
|---|---|
| `merged.md` | the 24 spec files with the change applied, in one text, every scenario with its label: the rules, with their words |
| `report.md` | the report as the run wrote it. Each finding has a title and a paragraph by the model, two choices, and below them what was proven: its rules, the situation and the facts it needs. Its last section lists every rule |
| `findings.json` | the findings of the report, as data |
| `parts/merged_01.md`, ... | the documents as they were sent to the model. Each starts with the title of its spec file |
| `parts/formal_01.json`, ... | what came back for that document: the names, every rule with the translation that was accepted and how its 8 translations split (`[6, 2]`: six said one thing and two another), the assumed facts, and every question about two rules with the count of its 8 answers |
| `code_rules.json` | what the check against the code asked and found: the names of the code that the change says it alters, and for every rule of the change in every document the names it is about, what the code fixes about them, and the verdict |

The folder also holds `catalog.json`, the catalog of the application's
code that the four runs used: 69 names, 76 connections and 562 facts, the
facts written by Qwen3.8 from the comments of the code at commit
`0bd90fc` (commands.md, section 7, says how it is made).

## How to make it again

**With the model**, one command for each change (QUICKSTART.md, step 4,
says what the server must offer):

```
python -m speccheck --change <the project>/trace-eval/openspec/changes/<name> --whole-run --examples "^use: scenario$" --against "fs-*" --catalog experiments/TestingAgents/catalog.json --base-url http://localhost:18200/v1 --out <a folder>
```

A new run is a new reading by the model. Most findings come back and some
do not, so its report is not this one to the letter.

**Without a model**, from the answers saved here, in about a minute. This
gives the same contradictions, each without its title and its paragraph.
The findings against the code are not among them: that check asks the
model, and its answers are in `code_rules.json`.

```
python -m speccheck --change <the project>/trace-eval/openspec/changes/<name> --examples "^use: scenario$" --against "fs-*" --formal "experiments/TestingAgents/<name>/parts/formal_*.json" --out <a folder>
python -m experiments.agents.tally <the project>/trace-eval/openspec/changes experiments/TestingAgents     # one table for the four changes
```
