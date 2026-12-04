# TestingTheAgents: the saved check of its four changes

The project is [TestingTheAgents](https://github.com/unibuc-cs/TestingTheAgents),
`trace-eval/openspec`. Each of its four open changes was checked against the
24 spec files of the application (`fs-*`), without the 9 spec files about
the test harness. This folder holds what went in and what came out.

## The four changes

| Folder | Can it be built, by its authors | Rules | Documents | Contradictions in the report, doubtful ones aside |
|---|---|---|---|---|
| `add-instant-bulk-takedown-workflow` | no | 275 | 24 | 5 |
| `add-licence-expiry-sweep-workflow` | yes | 275 | 24 | 1 |
| `add-page-retirement-workflow` | yes | 273 | 23 | 1 |
| `add-scheduled-batch-republish-workflow` | yes | 270 | 24 | 0 |

A rule is one scenario, "WHEN ... THEN ...". A document is one spec file
together with the change: the project is too large to be translated in one
piece, so every spec file is put next to the change by itself.

## The files of a change

| File | What it is |
|---|---|
| `merged.md` | the 24 spec files with the change applied, in one text. Every scenario carries its label (`#### Scenario R1: ...`): these are the rules, with their words |
| `report.md` | the report. Its last section, "The rules, by label", lists every rule with its spec file and requirement, and marks the ones that the change adds |
| `findings.json` | the findings of the report, as data |
| `parts/merged_01.md`, ... | the documents as they were sent to the model. Each starts with the title of its spec file |
| `parts/formal_01.json`, ... | what came back for that document: the names, every rule with the translation that was accepted and how its 8 translations split (`[6, 2]`: six said one thing and two another), the assumed facts, and every question about two rules with the count of its 8 answers |

## How they were made

1. The documents and the translations are from one run from scratch on
   2026-11-29, with Qwen3.8-27B-FP8 on two GPUs (41 minutes for the first
   change).
2. Three kinds of question were added later and asked on the same saved
   documents, on 2026-11-29 and 2026-12-01.
3. The reports were made on 2026-12-01 from the saved answers, without a
   model. The same command gives the same report today, to the letter:

```
python -m speccheck --change <the project>/trace-eval/openspec/changes/<name> \
    --examples "^use: scenario$" --against "fs-*" \
    --formal "experiments/TestingAgents/<name>/parts/formal_*.json" --out <a folder>
```

The files hold the text of the project's specs.
