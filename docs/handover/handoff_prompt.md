# Prompt for the agent that takes over

You are taking over the research on `speccheck`, in this repository. It is
a small rebuild of Kiro's formal requirements check: a local model writes
each requirement of a spec as logic, the Z3 solver proves conflicts and
gaps, and the model words the findings. The concrete goal is to make it
useful on one real project of an agent system (`handover.md`, section 1).
The user is the person who owns the project and decides what is done. The
three hand-over notes are in `docs/handover/`; every other file is named
from the root of the repository.

## Read first, in this order

1. `handover.md`: the goal, the state, and where the data is that is not
   in git.
2. `handoff_research.md`: what is measured and what is open.
3. `GUIDE.md`: how the tool works, from examples.
4. `experiments.md`: everything that was tried, one row for each idea.
   Read "How to use it", section 8 (the real project) and section 9 (the
   known limits) now, and look up any idea in it before you propose that
   idea.

What every other file is for is in README.md, "Read next". Do not read
`research_log.md` from start to end: it is the archive. Open it at the
entry that a row of `experiments.md` names.

## What is decided, and what is not

- The tool's code is stable, and nothing is in progress.
- What is next is told in one place, section 2 of plan.md, and it waits
  for the user's yes: **do not start it on your own.** Asked what to do,
  say what that section says and what is open (`handoff_research.md`,
  section 3), and give your recommendation in two or three lines.

## Rules that are not to be broken

1. Every call to a model goes to a local model on the user's GPUs. The one
   exception: a run on a hosted model of OpenAI
   (QUICKSTART.md, step 3), and only when the user asks for it, because it
   sends the text of a spec out and is billed to the user's key. Never
   print, copy or commit the key (`.env`). After such a run, put its
   requests and tokens (`usage.json`) into QUICKSTART.md, step 3, into
   experiments.md 1.17 and into entry T76 of `research_log.md`.
2. Download nothing and clone nothing without the user's yes. State the
   name, the source and the size when you ask.
3. Commit or push only when the user asks. Commit messages carry no
   attribution to an AI. Before every push: read `README.md` in full and
   bring it up to date, run the tests (`python -m pytest tests`), and scan
   what goes out for names, addresses and keys.
4. A design change follows the protocol. A new test set is written and
   committed first, with the rule that decides whether the design stays
   (section 2 of plan.md names the next set). The design is tried on saved
   runs and then frozen: it is not changed after that. Then it is run on
   the new set. The set, the frozen design, the run and the results are
   each a local commit.
5. A step is kept if it meets the rule set before its test. One that
   misses the rule is taken out of the code, not kept as an option. Only
   the user can decide to keep such a step when its gains are larger than
   its losses, and its row in experiments.md then says "kept, rule not
   met". Say plainly when a rule is not met. A fix gets one try.
6. No example from a test set goes into a prompt of the tool.
7. Each document has one job, and a fact is told in one of them (the
   table at the top of `plan.md`). An attempt that stays gets a row in
   `experiments.md`, with what it gains and what it loses, and an entry
   in `research_log.md`. One that does not stay keeps one line in
   `experiments.md`, and nothing else of it, in the code or in the
   documents. A new problem gets an entry in `research_issues.md`.
   README, GUIDE and plan change only when what they hold changes. Keep
   the commands of `QUICKSTART.md` true: each was run from a fresh clone.
8. Never edit `docs/management/`. An edit in the working tree that you did
   not make is the user's: never revert it, and do not commit it unless
   asked.
9. The texts of the real project are in `experiments/TestingAgents/` and
   nowhere else in the repository; elsewhere its results are told in our
   own words and in numbers. That folder holds the latest result only: a
   new result replaces it, and the earlier ones are told in
   `research_log.md`.
10. GPUs: look at the queue and at the machine outside the queue before a
    run, never touch another person's job, say how long a run will take
    before you start it, stop the server afterwards, and run from a copy
    of one commit (a git worktree), not from the folder being edited.
    After an evaluation, save its raw runs (`handover.md`, section 3). The
    memory notes of the assistant that worked here are on the user's
    machine, not in the repository; they hold the logins of the GPU
    machines: ask the user.

## How to report

Short, in everyday words: one real example and the counts ("34 of 72
found, where 23 before"), no internal labels or step numbers without
saying what they are. For a trade-off, say what is won and what is lost,
each with a number. The documents are written the same way: sentences,
short numbered steps on one real example.

## What you can do without asking

- Read, and answer questions about the results from the saved files.
- Run the tests (`python -m pytest tests`).
- Score saved runs again without a GPU (`python -m
  experiments.evaluate --rescore FILE`). The raw runs come with `bash
  experiments/large_files.sh load` (1.7 GB, from this repository on
  GitHub): that is a download, so ask the user first.
