# speccheck: the state, and where the data is

Up to date on 2026-12-17. `handoff_prompt.md` says what to read and gives
the working rules, and `handoff_research.md` says what's measured and
what's open. Both sit next to this note. Every other path starts at the
root of the repository.

## 1. The goal

The concrete goal is to make the tool useful on
[TestingTheAgents](https://github.com/unibuc-cs/TestingTheAgents), in
`trace-eval/openspec`: 33 spec files, 472 scenarios and 4 open changes.
Its authors say that one change, `add-instant-bulk-takedown-workflow`,
can't be built, and they give four reasons.
`experiments/TestingAgents/README.md` lists the four and what the tool
finds of each today.

## 2. State

- What the tool finds today is in one table: README.md, "Where the project
  stands".
- The repository is `unibuc-cs/speccheck` on GitHub, branch `main`. The
  large files are there too, on a ref of their own, not on `main`
  (section 3).
- One model, Qwen3.8, does every step, including the facts of a catalog
  (experiments.md 8.16).
- The newest check of the real project is in `experiments/TestingAgents/`:
  its four changes, each checked by one command from a fresh clone, with
  `--catalog` (row 8.21 of experiments.md). The folder's README says what
  each file is.
- The tool can also use a hosted model of OpenAI (QUICKSTART.md, step 3).
  Nobody has checked a spec all the way through with one
  (experiments.md 1.17).
- 224 tests pass. Among them are the 13 saved examples that README quotes:
  on each saved formal model, today's checks give its saved findings
  (`tests/test_cli.py`).

## 3. What is not in git, and how a server is started

- **The large files are on no branch.** Git ignores the raw runs of the
  experiments (`experiments/results/*.json`) and the zip files of
  `docs/management/`. They're on GitHub on a ref of their own,
  `refs/data/large-files`, which a clone doesn't fetch.
  `bash experiments/large_files.sh load` brings them back, and `save` puts
  new ones there. **Run `save` after every evaluation**, or its raw runs
  exist on one machine only. The tables (`experiments/results/*.md`) are
  on `main`. Scoring saved runs again, which is how we check a clean-up,
  reads the local files.
- **The history of `main` was rewritten on 2026-12-04**, without those
  files. Every commit kept its text and its date and got a new hash. The
  documents name the new hashes. A hash under `docs/management/` is an old
  one, and `docs/handover/commits_2026-12-04.txt` lists the old hash next
  to the new one for every commit.
- **The working folder `.scratch/`** is ignored by git, and exists only on
  the machine of whoever ran the experiments. Nothing in the repository
  needs it. The reports of the real project can be made again from the
  saved parts, without a model, with the command in commands.md,
  section 9.
- **A model server** is started as commands.md, section 3, describes, with
  the scripts in `experiments/slurm/`.
