# speccheck: the state, and where the data is

Up to date on 2026-12-17. What to read and the working rules are in
`handoff_prompt.md`, what is measured and what is open in
`handoff_research.md`, both next to this note. Every other file is named
from the root of the repository.

## 1. The goal

The concrete goal is to make the tool useful on
[TestingTheAgents](https://github.com/unibuc-cs/TestingTheAgents),
`trace-eval/openspec`: 33 spec files, 472 scenarios, 4 open changes. Its
authors say that one change, `add-instant-bulk-takedown-workflow`, cannot
be built, for four reasons. The four, and what is found of each today, are
in `experiments/TestingAgents/README.md`.

## 2. State

- What the tool finds today is one table: README.md, "Where the project
  stands".
- The repository is `unibuc-cs/speccheck` on GitHub, branch `main`. The
  large files are there on a ref of their own, not on `main` (section 3).
- One model, Qwen3.8, does every step, also the facts of a catalog
  (experiments.md 8.16).
- The newest check of the real project is in `experiments/TestingAgents/`:
  its four changes, each by one command from a fresh clone, with
  `--catalog` (row 8.21 of experiments.md). Its README says what each file
  of the folder is.
- The tool can also reach a hosted model of OpenAI (QUICKSTART.md, step 3).
  No spec has been checked to its end with one (experiments.md 1.17).
- 221 tests pass. Among them are the 13 saved examples that README
  quotes: today's checks on each saved formal model give its saved
  findings (`tests/test_cli.py`).

## 3. What is not in git, and how a server is started

- **The large files are on no branch.** The raw runs of the experiments
  (`experiments/results/*.json`) and the zip files of `docs/management/`
  are ignored by git. They are on GitHub on a ref of their own,
  `refs/data/large-files`, which a clone does not fetch.
  `bash experiments/large_files.sh load` brings them back, and `save` puts
  new ones there: **run `save` after every evaluation**, or its raw runs
  exist on one machine only. The tables (`experiments/results/*.md`) are
  on `main`. Scoring saved runs again, which is how a clean-up is checked,
  reads the local files.
- **The history of `main` was written again on 2026-12-04**, without those
  files. Every commit kept its text and its date and got a new hash. The
  documents name the new hashes; a hash under `docs/management/` is an old
  one, and `docs/handover/commits_2026-12-04.txt` lists the old one next
  to the new one for every commit.
- **The working folder `.scratch/`** is ignored by git, and is on the
  machine of the one who ran the experiments only. Nothing in the
  repository needs it: the reports of the real project are made again from
  the saved parts, without a model, by the command of commands.md,
  section 9.
- **A model server** is started as commands.md, section 3, says, with
  the scripts of `experiments/slurm/`.
