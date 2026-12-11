# speccheck: where we are and what is next

Written on 2026-12-03 and brought up to date on 2026-12-04, to start a new
working session from. It holds only what a session needs at its start;
everything else has a file of its own (section 2). The three hand-over
notes are in `docs/handover/`; every other file is named from the root of
the repository.

## 1. State

- GitHub (`unibuc-cs/speccheck`; named `spelcheck` until 2026-12-06, and
  the old address still leads there) has everything.
  The large files are there on a ref of their own, not on `main`
  (section 6).
- New on 2026-12-04: the newest check of the real project is in the
  repository, in `experiments/TestingAgents/` (T74). Until then its texts
  were kept out; the user asked for them to be in.
- Also on 2026-12-04: `QUICKSTART.md`, the page for somebody outside the
  project who tries the tool. Every command of it was run from a fresh
  clone, and the four changes of the real project were checked from
  scratch by its command; that run is what the folder holds now (T75).
- The same day, on the user's word: the repository got the MIT licence
  (`LICENSE`), these notes moved to `docs/handover/`, and the large files
  went out of the history of `main`, which was written again for it. So
  every commit has a new hash (section 6).
- The twelve commits before that (`3390bc8` to `821b977`): two other main
  models (E44, E45) and one design step that was tried and taken out
  (step 60: T73, E46). The tool does what it did at `40f4cf6`: since then
  the code under `speccheck/` has changed in its comments and in the name
  of one function only (section 7).
- **E44, a second model** (`thelamapi/next-70b`), with nothing changed for
  it: 29 of 162 planted conflicts found, where Qwen finds 147. Its first
  step copies the sentence of a requirement where the prompt asks for the
  scenario, and its translations use names that it did not list
  (`experiments.md` 1.14).
- **E45, a third model** (`openai/gpt-oss-120b`), with nothing changed for
  it: 90 of 162. It follows the first step as Qwen does. It loses 40
  planted conflicts to one thing: a state that is said with WHEN ("WHEN an
  air show is taking place") is listed as an event, and a conflict that
  needs two events in one moment is set aside as doubtful
  (`experiments.md` 1.15).
- **Step 60, the first step holds to the document** (the words of a
  labelled rule taken from the document; a rule whose translations use
  names that are not listed read again). On its test set `eval34/` the
  second model finds 34 of 72 planted conflicts with it, where 23. The
  rule written before asked for 15 more, so the step is out of the code
  (its code is in commit `3b76024`; `experiments.md` 1.16 and 2.14;
  `research_log.md`, E46). For Qwen it changed nothing, and for the third
  model neither (38 of 72 before the step and with it).
- New on 2026-12-05: the tool can also run on a hosted model of OpenAI
  (`--base-url https://api.openai.com/v1 --model gpt-6-luna`, the key in
  `.env`, which git ignores; QUICKSTART.md, step 3; `research_log.md`,
  T76). `--reasoning low` lets the model think. It was tried with our own
  model behind a stand-in that refuses requests as OpenAI does
  (`.scratch/like_openai.py`). Against OpenAI itself `gpt-6-luna`
  answered the first 22 requests of the order spec; then the account was
  stopped, because **it has no credits** (50 requests a day for that
  model, none for `gpt-6.2-sol`). When it has: `PYTHONPATH=. uv run
  --env-file .env python .scratch/with_cost.py specs/order/requirements.md
  --base-url https://api.openai.com/v1 --model gpt-6-luna --out
  out/order_openai` also prints what the run was billed for, and
  `.scratch/probe_model.py gpt-6.2-sol low 8` how much that model thinks
  for one answer. Then bring QUICKSTART.md, experiments.md 1.17 and T76 up
  to date. What the real project would cost is in T76: about $9 with
  `gpt-6-luna`, $600 to $1,500 with `gpt-6.2-sol`. The user decided on
  2026-12-05 to leave it at this: the way to OpenAI is there and written
  down, and no run on a hosted model is planned. Do not start one unless
  they ask.
- New on 2026-12-09: **knowledge of the code** (section 4). A fourth
  model, `Qwen/Qwen4-35B-A3B`, is installed on both logins and measured
  (118 of 162, E47). It wrote the facts of a catalog of a project's code
  (`python -m speccheck.catalog`, E48), and the tool has an option
  `--catalog` that holds a change against such a catalog (E49). Both steps
  met the rule set before them.
- 174 tests pass, and the 12 saved examples give the same findings offline
  (`python .scratch/saved_examples.py`).
- Nothing is left uncommitted. The commits of 2026-12-09 are local: they
  are pushed when the user asks.

## 2. Read first

| File | For |
|---|---|
| `experiments.md` | **before you plan anything.** Everything that was tried, one row for each idea: what came of it, whether it stayed, what would have to be different before trying it again. Its section 8 is the real project, its section 9 the list of what the tool does not do |
| `GUIDE.md` | how the tool works, from examples |
| `QUICKSTART.md` | the page that is given to somebody outside the project who tries the tool: from a clone to a report on their own specs. Keep its commands true: each was run from a fresh clone (T75; the command for the real project, with `--catalog`, again in T87) |
| `plan.md` | section 2: what is next, and how a step is made. Section 5: the exact rule behind each decision |
| `research_issues.md` | the story in plain words, one real example for each problem (47 entries) |
| `research_log.md` | the archive: every experiment and trial (up to E49 and T80), the list of steps, the plan of each step from 44 on |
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
| 3. a hand-over between two specialists, against the rule about who delegates | **yes, against the code** (`--catalog`): in 24 of 24 parts (T87), resting on "only the orchestrator has `route_to_agent`". It is not in the WHEN and THEN lines that the tool reads, only in the checker's clause under a scenario, so the specs alone do not give it (T71, T72: tried and closed) |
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

**Done on 2026-12-09: knowledge of the code** (plan.md, section 2, item 2;
GUIDE.md 5.3). A project gets a catalog, one JSON file with the names that
its code declares, their connections, and facts from its comments. The
model writes the facts, never a person (the user's word). With `--catalog`
the tool reports a rule of a change that demands what the code as it is
does not allow, unless the change says that it alters that part. On the
test set `eval35` a planted demand is reported in 36 of 60 runs, with a
false finding in 3 of 55 runs of changes that are fine. On the real project
it reports nothing: the change that cannot be built announces its
hand-over, so that is not against the code. What is open there is in
plan.md, under "What is open here"; none of it is agreed.

1. **For the user to decide, after E45 and E46.** None is agreed:
   - a step for the state that is listed as an event. It is what both
     other models lose most to, and what stopped step 60. It would be
     about the list of symbols or about the mark "two events in one
     moment", and needs a new set first. Qwen loses little to it (4 of 72
     on `eval34/`), so the gain would be for other models;
   - another model. `google/gemma-4-31B-it` was named as the strongest
     one that fits the GPUs; it is not in the cluster's cache (about 62 GB
     from Hugging Face). **Ask before downloading**. The model measured
     since, Qwen4, loses to the same thing (E47);
   - leave the other models as a measured limit and go on to item 2.
2. **For the paper**: a second real project of an agent system, as a
   test nobody has seen. Ask before cloning one.
3. **Push, when asked.** Before every push: read README.md in full and
   bring it up to date, run the saved examples offline, scan for secrets
   and personal details.

A new design needs a new test set. Every set up to `eval35` has been read.
The next new set is `eval36`.

## 5. Working rules

- Every LLM call of an experiment goes to the local model. Since 2026-12-05
  the tool can also reach a hosted model of OpenAI (QUICKSTART.md, step 3;
  the user's key is in `.env`, which git ignores). Such a run sends the text
  of a spec out and costs money: make one only when the user asks for it.
- A new set is committed before a design change, with the rule that decides
  whether the change stays. No example from a test set goes into a prompt.
- The protocol: the set, the frozen design, the run on the new set, the
  results. Each is a local commit, with no Claude attribution.
- One try for a fix. If the gains are larger than the losses the new
  version stays, and the loss is documented. A rule that is not met is said
  plainly.
- A step that fails its rule is taken out of the code, not kept as an
  option (the user, 2026-11-29). It is written up as a failed attempt.
- Every attempt gets a row in `experiments.md`, also one that fails (the
  user, 2026-12-02: failed experiments must not be repeated, by a person or
  by an AI). Look an idea up there before proposing it.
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

- **On no branch since 2026-12-04: the large files.** The raw runs of the
  experiments (`experiments/results/*.json`, 245 files, 1.3 GB) and the 7
  zip files of `docs/management/` (324 MB) made a clone 1.7 GB. Git ignores
  them now. They are on GitHub on a ref of their own,
  `refs/data/large-files`, which a clone does not fetch.
  `bash experiments/large_files.sh load` brings them back, and `save` puts
  new ones there: **run `save` after every evaluation**, or its raw runs
  exist on one machine only. The tables (`experiments/results/*.md`) are
  on `main`. Scoring saved runs again, which is how a clean-up is checked,
  reads the local files.
- **The history of `main` was written again on 2026-12-04**, without those
  files, and pushed over the old one. Every commit kept its text and its
  date and got a new hash. The documents name the new hashes;
  `docs/handover/commits_2026-12-04.txt` lists the old one next to the new
  one for every commit. The files under `docs/management/` were not
  edited, so a hash named there is an old one. A clone made before that
  day must be made again.
- **In git since 2026-12-04, the newest check of the four changes of the
  real project**: `experiments/TestingAgents/`. For each change: the rules
  (`merged.md`), the documents sent to the model and what came back
  (`parts/`), and the newest report. It is a copy of `t75`, named below. A
  new result on the project replaces what is there; the earlier ones are
  told in `research_log.md` only.
- **The clone of the real project and the earlier runs on it**:
  `.scratch/tta/`.
  - `../t87/`: the newest run (T87), from fresh clones of both
    repositories, with its logs; `../t87v/`: the command of QUICKSTART.md
    run once more as it is written; `../t87/offline/`: the reports made
    again without a model.
  - `t75`: the four changes from scratch by one command each, with the
    logs of the run (T75). `t75_offline`: its reports made again without a
    model. `.scratch/session4.sh` and `.scratch/logs65/` ran it, from a
    fresh clone.
  - `fresh55`: the run from scratch before it, parts and reports.
  - `out56`, `out58`, `out59`: the same parts with the questions of steps
    56, 58 and 59 added; `t70_final` holds the reports made from them (7
    contradictions), which the folder held until T75.
  - `second58`, `t69_second`: a second reading of the project.
  - `three/`: the change next to two spec files (T71).
    `clause_read/`: the first step told to follow the clause (T72).
  - Reports are made again from saved parts, without a model:
    `.scratch/tta/offline_reports.sh PARTS OUT`.
- **The data of the last trials**: `.scratch/parts_trial1.json` (T70),
  `.scratch/clause_trial1.json`, `clause_trial2.json`,
  `clause_reading1.json` (T72). They hold texts of the real project, which
  is why they have no file in `experiments/results/`.
- **The logs of the model sessions**: `.scratch/logs59/`, `logs60/`,
  `logs61/` (E44, with the plans of its runs), `logs62/` (E45), `logs63/`
  (T73), `logs64/` (E46).
- **`.scratch/session3.sh`** starts a model server on one of the two
  machines, runs a plan and stops the server. For the second model as the
  main one: `SERVE=serve_second.sbatch PORT=18201
  EXPORT=ALL,MAX_MODEL_LEN=16384`, from a copy of the code in which
  `READ_MAX_TOKENS` is 8192 (`commands.md`, section 7). For the third
  model outside the queue: `WSMODEL=openai/gpt-oss-120b WSMEM=0.92
  WSGPUS=0,1` with `ws` in place of `cluster`.
- **The scripts behind the numbers of E45, T73 and E46**:
  `.scratch/e45_table.py`, `.scratch/by_hand.py`, `.scratch/try60.py`,
  `.scratch/e46_table.py`, `.scratch/e46_copy.py`. The copies of the code
  that the runs were made from are git worktrees under `.scratch/wt_*`
  (`wt_60` is the code with step 60).
- **`.scratch/saved_examples.py`** runs the saved examples that README
  quotes, offline.

## 7. The user's own edits in the code (commit `b004150`)

They were made outside the working sessions, and were committed by the
user on 2026-12-04:

- `speccheck/formalize.py`: docstrings and comments rewritten; the function
  `_vote` renamed to `_try_symbol_vote`, with a line in `tests/test_vote.py`
  and two in `research_log.md` that follow the rename. The tests pass with
  it.
- That commit also carried one stray space after a backslash in the
  translation prompt, which put a backslash and a line break into the
  prompt. It was taken out the same day. Every prompt of the file is again,
  word for word, that of commit `821b977`, which the experiments ran with
  (`python .scratch/prompts_same.py 821b977 speccheck/formalize.py`).
