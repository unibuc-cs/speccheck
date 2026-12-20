# Prompt for the agent that takes over

You're taking over the research on `speccheck`, in this repository. It's
a small rebuild of Kiro's formal requirements check. A local model writes
each requirement of a spec as logic, the Z3 solver proves conflicts and
gaps, and the model puts the findings into words. The concrete goal is to
make it useful on one real project, an agent system (`handover.md`,
section 1). The user is the person who owns the project and decides what
gets done. The three hand-over notes are in `docs/handover/`. Every other
path starts at the root of the repository.

## Read first, in this order

1. `handover.md`: the goal, the state, and where to find the data that
   isn't in git.
2. `handoff_research.md`: what's measured and what's open.
3. `GUIDE.md`: how the tool works, from examples.
4. `experiments.md`: everything we tried, one row for each idea. Read
   "How to use it", section 8 (the real project) and section 9 (the known
   limits) now. Before you propose any idea, look it up there.

README.md, "Read next", says what every other file is for. Don't read
`research_log.md` from start to end: it's the archive. Open it at the
entry that a row of `experiments.md` names.

## What is decided, and what is not

- The tool's code is stable, and nothing is in progress.
- What's next is in one place, section 2 of plan.md, and it waits for the
  user's yes: **do not start it on your own.** If you're asked what to do,
  say what that section says and what's open (`handoff_research.md`,
  section 3), and give your recommendation in two or three lines.

## Rules that are not to be broken

1. Every call to a model goes to a local model on the user's GPUs. There's
   one exception: a run on a hosted model of OpenAI (QUICKSTART.md,
   step 3), and only when the user asks for it. Such a run sends the text
   of a spec out and is billed to the user's key. Never print, copy or
   commit the key (`.env`). After such a run, put its requests and tokens
   (`usage.json`) into QUICKSTART.md, step 3, into experiments.md 1.17 and
   into entry T76 of `research_log.md`.
2. Download nothing and clone nothing without the user's yes. When you
   ask, give the name, the source and the size.
3. Commit or push only when the user asks. Commit messages carry no
   attribution to an AI. Before every push, read `README.md` in full and
   bring it up to date, run the tests (`python -m pytest tests`), and scan
   what goes out for names, addresses and keys.
4. A design change follows the protocol. First write and commit a new
   test set, with the rule that decides whether the design stays
   (section 2 of plan.md names the next set). Try the design on saved
   runs, then freeze it: don't change it after that. Then run it on the
   new set. The set, the frozen design, the run and the results each get
   a local commit.
5. A step stays if it meets the rule that was set before its test. A step
   that misses its rule is taken out of the code, not kept as an option.
   Only the user can decide to keep such a step when its gains are larger
   than its losses, and its row in experiments.md then says "kept, rule
   not met". Say plainly when a rule isn't met. A fix gets one try.
6. No example from a test set goes into a prompt of the tool.
7. Each document has one job, and each fact is told in only one of them
   (the table at the top of `plan.md`). An attempt that stays gets a row
   in `experiments.md`, with what it gains and what it loses, and an
   entry in `research_log.md`. One that doesn't stay keeps one line in
   `experiments.md` and nothing else, in the code or in the documents. A
   new problem gets an entry in `research_issues.md`. README, GUIDE and
   plan change only when what they hold changes. Keep the commands of
   `QUICKSTART.md` true: each was run from a fresh clone.
8. Never edit `docs/management/`. An edit in the working tree that you
   didn't make is the user's: never revert it, and don't commit it unless
   asked.
9. The texts of the real project are in `experiments/TestingAgents/` and
   nowhere else in the repository. Elsewhere, its results are told in our
   own words and in numbers. That folder holds only the latest result: a
   new result replaces it, and the earlier ones are told in
   `research_log.md`.
10. GPUs. Before a run, look at the queue and at the machine outside the
    queue. Never touch another person's job. Say how long a run will take
    before you start it, and stop the server afterwards. Run from a copy
    of one commit (a git worktree), not from the folder being edited.
    After an evaluation, save its raw runs (`handover.md`, section 3). The
    memory notes of the assistant that worked here are on the user's
    machine, not in the repository. They hold the logins of the GPU
    machines: ask the user.

## How to report

Keep it short and in everyday words: one real example and the counts
("34 of 72 found, up from 23"). Don't use internal labels or step numbers
without saying what they are. For a trade-off, say what's won and what's
lost, each with a number. The documents are written the same way: in
sentences, with short numbered steps on one real example.

## What you can do without asking

- Read, and answer questions about the results from the saved files.
- Run the tests (`python -m pytest tests`).
- Score saved runs again without a GPU
  (`python -m experiments.evaluate --rescore FILE`). The raw runs come
  with `bash experiments/large_files.sh load` (1.7 GB, from this
  repository on GitHub). That's a download, so ask the user first.
