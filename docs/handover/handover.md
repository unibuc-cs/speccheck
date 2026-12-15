# speccheck: where we are and what is next

Up to date on 2026-12-14, to start a new working session from. It holds
only what a session needs at its start; everything else has a file of its
own (section 2). The three hand-over notes are in `docs/handover/`; every
other file is named from the root of the repository.

## 1. State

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
  planned: do not start one unless they ask. For such a run, `PYTHONPATH=.
  uv run --env-file .env python .scratch/with_cost.py
  specs/order/requirements.md --base-url https://api.openai.com/v1 --model
  gpt-6-luna --out out/order_openai` also prints what it was billed for.
  Then bring QUICKSTART.md, experiments.md 1.17 and T76 up to date.
- 192 tests pass, and the saved examples give the same findings offline
  (`python .scratch/saved_examples.py`).

## 2. Read first

| File | For |
|---|---|
| `experiments.md` | **before you plan anything.** Everything that was tried: a row for each idea that stayed, with what came of it, and one line for each that did not. Its section 8 is the real project, its section 9 the list of what the tool does not do |
| `GUIDE.md` | how the tool works, from examples |
| `QUICKSTART.md` | the page that is given to somebody outside the project who tries the tool: from a clone to a report on their own specs. Keep its commands true: each was run from a fresh clone (T75; the command for the real project, with `--catalog`, again in T87) |
| `plan.md` | section 2: what is next, and how a step is made. Section 5: the exact rule behind each decision |
| `research_issues.md` | the story in plain words, one real example for each problem |
| `research_log.md` | the archive: the experiments and trials of what stayed, and the list of steps |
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
be built, for four reasons:

| The authors' reason | Found? |
|---|---|
| 1. the batch size against the step budgets (arithmetic) | yes, since step 59: in 8 of 24 parts in the newest run, and against the code in 2 |
| 2. no approval, against the rule about plans | yes |
| 3. a hand-over between two specialists, against the rule about who delegates | **yes, against the code** (`--catalog`): in 24 of 24 parts (T87), resting on "only the orchestrator has `route_to_agent`". It is not in the WHEN and THEN lines that the tool reads, only in the checker's clause under a scenario, so the specs alone do not give it |
| 4. two contracts on one function | yes, in 17 of 24 parts |

The newest reports, one run from scratch with the check against the code
(T87): 5 contradictions that are not doubtful on that change and 4
findings against the code, which hold the four reasons; three of the nine
are wrong, each in 1 or 2 parts. On the three changes that can be built:
nothing. Two runs on the same specs still give two reports: only reason 4
came back in every reading of the project. Reason 2 was missed once, in a
second run of T87 (the 8 translations of its rule R57 split 3, 3 and 2).
Reason 1 is found since step 59, and came back in the three runs made from
scratch since.

## 4. What is next

1. **For the paper**: a second real project of an agent system, as a
   test nobody has seen. Ask before cloning one.
2. **Push, when asked.** Before every push: read README.md in full and
   bring it up to date, run the saved examples offline, scan for secrets
   and personal details.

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
- **The clone of the real project**: `.scratch/tta/`. The run of T87, from
  fresh clones of both repositories, with its logs: `.scratch/t87/`; its
  reports made again without a model: `.scratch/t87/offline/`; the command
  of QUICKSTART.md run once more as it is written: `.scratch/t87v/`.
  Reports are made again from saved parts, without a model:
  `.scratch/tta/offline_reports.sh PARTS OUT`.
- **`.scratch/session3.sh`** starts a model server on one of the two
  machines, runs a plan and stops the server.
- **`.scratch/saved_examples.py`** runs the saved examples that README
  quotes, offline.
