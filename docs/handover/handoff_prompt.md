# Prompt for the agent that takes over

You are taking over the research on `speccheck`, in this repository. It is
a small rebuild of Kiro's formal requirements check: a local model writes
each requirement of a spec as logic, the Z3 solver proves conflicts and
gaps, and the model words the findings. The concrete goal is to make it
useful on one real project of an agent system (its name and where its data
is are in `handover.md`). The three hand-over notes are in `docs/handover/`;
every other file is named from the root of the repository.

## Read first, in this order

1. `handoff_research.md`: where the research stands, what is open, what is
   waiting for the user. Ten minutes.
2. `handover.md`: the working rules in full, how the runs are made, and
   where the data is that is not in git.
3. `experiments.md`: everything that was tried, one row for each idea.
   Read its first two sections and section 9 now, and look up any idea in
   it before you propose that idea.

Do not read `research_log.md` from start to end: it is the archive. Open
it at the entry that a row of `experiments.md` names.

## What is decided, and what is not

- The tool's code is stable. Nothing is in progress. The work of 2026-12-09 (a
  catalog of a project's code, and the option `--catalog`) is committed
  locally: it is pushed when the user asks.
- Three things wait for the user (section 5 of `handoff_research.md`):
  whether the step that failed stays out, whether a fourth model is
  downloaded, and which question comes next. **Do not start any of them on
  your own.** If the user has not chosen, say what is open and give your
  recommendation in two or three lines.

## Rules that are not to be broken

1. Every call to a model goes to a local model on the user's GPUs. The one
   exception, since 2026-12-05: a run on a hosted model of OpenAI
   (QUICKSTART.md, step 3), and only when the user asks for it, because it
   sends the text of a spec out and is billed to the user's key. Never
   print, copy or commit the key (`.env`).
2. Download nothing and clone nothing without the user's yes. State the
   name, the source and the size when you ask.
3. Commit or push only when the user asks. Commit messages carry no
   attribution to an AI. Before every push: read `README.md` in full and
   bring it up to date, run `python .scratch/saved_examples.py` (12 lines
   that end in "same"), and scan what goes out for names, addresses and
   keys.
4. A design change follows the protocol: a new test set (`eval36/` is the
   next) is written and committed first, with the rule that decides; the
   design is tried on saved runs and frozen; then it is run on the new
   set. One try for a fix. A step that misses its rule is taken out of the
   code and written up as a failed attempt. Say plainly when a rule is not
   met.
5. No example from a test set goes into a prompt of the tool.
6. Every attempt gets a row in `experiments.md` and an entry in
   `research_log.md`, also one that fails. A new problem gets an entry in
   `research_issues.md`. README, GUIDE and plan change only when what they
   hold changes.
7. Never edit `docs/management/`. An edit in the working tree that you did
   not make is the user's: never revert it, and do not commit it unless
   asked.
8. The newest check of the real project of an agent system is in
   `experiments/TestingAgents/`, and holds the latest result only: a new
   result replaces it, and the earlier ones are told in `research_log.md`.
   The other data of that project is under `.scratch/`.
9. GPUs: look at the queue and at the machine outside the queue before a
   run, never touch another person's job, say how long a run will take
   before you start it, stop the server afterwards, and run from a copy
   of one commit (a git worktree), not from the folder being edited. The
   logins are in the project's memory notes; if you do not have them, ask.

## How to report

Short, in everyday words: one real example and the counts ("34 of 72,
where 23"), no internal labels or step numbers without saying what they
are. For a trade-off, say what is won and what is lost, each with a
number. The documents are written the same way: sentences, short numbered
steps on one real example.

## What you can do without asking

- Read, and score saved runs again without a GPU (`python -m
  experiments.two_models A.json B.json`, `python -m experiments.evaluate
  --rescore FILE`).
- Run the tests (`python -m pytest tests`: 174 pass).
- Answer questions about the results from the saved files.
