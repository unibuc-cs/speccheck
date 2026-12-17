# speccheck: what a new working session needs

Up to date on 2026-12-17, to start a new working session from. It holds
only what a session needs at its start; everything else has a file of its
own (section 2). The three hand-over notes are in `docs/handover/`; every
other file is named from the root of the repository.

## 1. State

- What the tool finds today is one table: README.md, "Where the project
  stands".
- The repository is `unibuc-cs/speccheck` on GitHub, branch `main`. The
  large files are there on a ref of their own, not on `main` (section 6).
- The tool checks a spec, an OpenSpec change against the specs that exist
  (`--change`), and a change against the code of its project, through a
  catalog of that code (`--catalog`, GUIDE.md 5.3). One model, Qwen3.8,
  does every step, also the facts of a catalog (experiments.md 8.16).
- The newest check of the real project is in `experiments/TestingAgents/`:
  its four changes, each by one command from a fresh clone, with
  `--catalog` (T87; section 3).
- `QUICKSTART.md` is the page for somebody outside the project who tries
  the tool. Each of its commands was run from a fresh clone (T75, T87).
- The tool can also reach a hosted model of OpenAI (`--base-url
  https://api.openai.com/v1 --model gpt-6-luna`, the key in `.env`, which
  git ignores; QUICKSTART.md, step 3; T76). On 2026-12-05 the account had
  no credits, and the user decided that no run on a hosted model is
  planned: do not start one unless they ask. After such a run,
  `usage.json` in its output folder says how many requests and tokens it
  took (commands.md, section 6): bring QUICKSTART.md, experiments.md 1.17
  and T76 up to date with it.
- 221 tests pass. Among them are the 13 saved examples that README
  quotes: today's checks on each saved formal model give its saved
  findings (`tests/test_cli.py`).

## 2. Read first

| File | For |
|---|---|
| `experiments.md` | **before you plan anything.** Everything that was tried: a row for each idea that stayed, with what came of it, and one line for each that did not. Its section 8 is the real project, its section 9 the list of what the tool does not do |
| `GUIDE.md` | how the tool works, from examples |
| `QUICKSTART.md` | the page that is given to somebody outside the project who tries the tool: from a clone to a report on their own specs. Keep its commands true: each was run from a fresh clone (T75; the command for the real project, with `--catalog`, again in T87) |
| `plan.md` | section 2: what is next, and how a step is made. Section 5: the exact rule behind each decision |
| `research_issues.md` | the story in plain words, one real example for each problem |
| `research_log.md` | the archive: the experiments and trials of what stayed, and the table of steps, which is its index |
| `experiments/TestingAgents/README.md` | the latest result on the real project, where its rules come from, and how the documents it is checked in hang together |
| the memory notes of this project | the GPU machines, the real project, the full list of working rules |

## 3. What it is, and the goal

`speccheck` is a small rebuild of Kiro's formal requirements check. A local
model (Qwen3.8-27B-FP8 on vLLM) writes each requirement as logic, Z3 proves
conflicts and gaps, and the model words the findings. It also checks an
OpenSpec change against the specs that exist.

The concrete goal is to make it useful on
[TestingTheAgents](https://github.com/unibuc-cs/TestingTheAgents),
`trace-eval/openspec`: 33 spec files, 472 scenarios, 4 open changes. Its
authors say that one change, `add-instant-bulk-takedown-workflow`, cannot
be built, for four reasons. The four, what is found of each today, and in
how many of the 24 documents that the project is checked in: the table at
the top of section 8 of `experiments.md`; the newest run is its row 8.21
(T87). Two runs on the same specs still give two reports (experiments.md
9.20).

## 4. What is next

1. **For the paper**: a second real project of an agent system, as a
   test nobody has seen. Ask before cloning one.
2. **Push, when asked.** Before every push: read README.md in full and
   bring it up to date, run the tests (the saved examples are among
   them), scan for secrets and personal details.

A new design needs a new test set. Every set up to `eval42` has been read.
The next new set is `eval43`.

## 5. Working rules

- Every LLM call of an experiment goes to the local model. A run on the
  hosted model of OpenAI (section 1) sends the text of a spec out and costs
  money: make one only when the user asks for it.
- A new set is committed before a design change, with the rule that decides
  whether the change stays. No example from a test set goes into a prompt.
- The protocol: the set, the frozen design, the run on the new set, the
  results. Each is a local commit, with no Claude attribution.
- One try for a fix. If the gains are larger than the losses the new
  version stays, and the loss is documented. A rule that is not met is said
  plainly.
- A step that fails its rule is taken out of the code, not kept as an
  option (the user, 2026-11-29). An attempt that did not stay keeps one
  line in `experiments.md` and nothing else, in the code or in the
  documents (the user, 2026-12-13).
- Look an idea up in `experiments.md` before proposing it: failed
  experiments must not be repeated, by a person or by an AI (the user,
  2026-12-02).
- Each document has one job, and a fact is told in one of them (the table
  at the top of `plan.md`; the user, 2026-12-02). A new result goes into
  `experiments.md` and `research_log.md`, and into `research_issues.md` if
  it is a new problem; not into README, GUIDE or plan.
- The texts of TestingTheAgents are in `experiments/TestingAgents/` and
  nowhere else in the repository. In the other documents its results are
  told in our own words and in numbers.
- `docs/management/` belongs to the user and is never edited.
- Commit or push only when asked.
- Reports in chat are in plain words, with one real example and counts, and
  no internal shorthand.
- GPUs: look at the queue and at the machine outside the queue before a
  run, say how long it will take, stop the server afterwards, and run from
  a copy of one commit (a git worktree), not from the folder being edited.

## 6. Where the data of the real project is, and what is not in git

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
- **The newest check of the four changes of the real project**:
  `experiments/TestingAgents/`. For each change: the rules (`merged.md`),
  the documents sent to the model and what came back (`parts/`), and the
  report. A new result replaces what is there; the earlier ones are told
  in `research_log.md` only.
- **The working folder `.scratch/`** is ignored by git, and is on the
  machine of the one who ran the experiments only. It holds the clone of
  the real project (`.scratch/tta/`) and the run of T87 from fresh clones
  of both repositories, with its logs (`.scratch/t87/`, and `.scratch/t87v/`
  for the command of QUICKSTART.md run once more as it is written). Nothing
  in the repository needs it: the reports of the real project are made
  again from the saved parts, without a model, by the command of
  commands.md, section 9.
- **A model server** is started as commands.md, section 3, says, with
  the scripts of `experiments/slurm/`.
