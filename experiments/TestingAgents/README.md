# TestingTheAgents: the check of its four changes

[TestingTheAgents](https://github.com/unibuc-cs/TestingTheAgents) is a real
project of an agent system. Its specs are written in OpenSpec form, under
`trace-eval/openspec`. Its authors wrote four changes to it: three can be
built, and one cannot, for four reasons that they give in
`changes/README.md` of the project.

This folder holds the newest check of the four changes by speccheck: what
went in, what the model answered, and the reports. Each change was checked
by one command, on 2026-12-04, from a fresh clone of this repository
(commit `d021f69`). The folder holds the latest result only; the earlier
ones are told in [research_log.md](../../research_log.md).

## The result

| Change | Can it be built | Rules | Documents | Contradictions reported, doubtful ones aside | Minutes on two GPUs |
|---|---|---|---|---|---|
| `add-instant-bulk-takedown-workflow` | no | 275 | 24 | 6 | 43 |
| `add-licence-expiry-sweep-workflow` | yes | 275 | 24 | 1 | 33 |
| `add-page-retirement-workflow` | yes | 273 | 23 | 2 | 38 |
| `add-scheduled-batch-republish-workflow` | yes | 270 | 24 | 0 | 28 |

The 6 on the first change are three of the authors' four reasons. In its
`report.md` they are the findings 8 to 13:

| The authors' reason | In the report |
|---|---|
| two contracts on one function that exclude each other | found, in 18 of the 24 documents (R477 against R479), and once more in 1 |
| a page is taken down without an approval, against the rule about plans | found (R57 against R471) |
| the size of a batch against the number of steps that a run may take | found, in 11 of the 24 documents (R467, R468 and R470), and twice more with the budget that the specs set for a request (R176) |
| a hand-over from one specialist to another, where only the orchestrator may delegate | not found: it stands in the clause under a scenario, which the tool does not read. The check against the code (`--catalog`, not part of this run) reports it in 8 runs of 8 (research_log.md, E52) |

For the three other changes the right number is 0. The tool reports 1, 2
and 0. Two of the three are found in one document only, and the third
holds for one reading of a rule that the report calls ambiguous.

## Where the rules come from

Nobody wrote a file of 275 rules. The rules are the scenarios of the
project's own files, and speccheck puts them into one text.

1. **What exists.** The project has one spec file for each capability,
   `trace-eval/openspec/specs/<capability>/spec.md`: 33 files with 465
   scenarios. 24 of them describe the application (`fs-*`, 261 scenarios),
   and 9 the test harness. They were written by the project's authors, and
   are used here as they are at its commit `f6cb12b`.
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
   change R466 to R479; the numbers between them belong to the test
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

## How to make it again

**With the model**, one command for each change (QUICKSTART.md, step 4,
says what the server must offer):

```
python -m speccheck --change <the project>/trace-eval/openspec/changes/<name> --whole-run --examples "^use: scenario$" --against "fs-*" --base-url http://localhost:18200/v1 --out <a folder>
```

A new run is a new reading by the model. Most findings come back and some
do not, so its report is not this one to the letter.

**Without a model**, from the answers saved here, in about a minute. This
gives the same findings, each without its title and its paragraph:

```
python -m speccheck --change <the project>/trace-eval/openspec/changes/<name> --examples "^use: scenario$" --against "fs-*" --formal "experiments/TestingAgents/<name>/parts/formal_*.json" --out <a folder>
python -m experiments.agents.tally <the project>/trace-eval/openspec/changes experiments/TestingAgents     # one table for the four changes
```
