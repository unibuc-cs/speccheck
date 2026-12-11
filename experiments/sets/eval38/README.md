# eval38: four things that the check against the code still gets wrong

With a catalog of a project's code, the tool holds each rule of a change
against the code (`--catalog`; GUIDE.md 5.3). Step 67 (E51) made it ask, for
each name that a change is said to alter, whether the words of the change
say that the code of this name changes. Four things were still wrong after
it (experiments.md 9.31 to 9.34; research_log.md, T85):

1. **A change that says nothing of the code is read as changing it.** "The
   assets agent now writes the alt text of an image when it attaches the
   image to a page", and not a word about the code. In the code only the
   optimizer has the tool for it. The planted scenario was reported in 7
   runs of 20.
2. **A change that raises a limit is counted against the wrong number.**
   "`runtime.max_run_tool_calls` is set to 60": the tool then leaves that
   limit out of its counting, and holds the 56 steps of the scenario
   against the other limit, the 12 steps of one agent. A wrong finding in
   every run. And a change that raises a limit, but not far enough, has
   nothing to be counted against.
3. **What a change gives without a name for it is not known.** The real
   project's change says "`agents/translation.yaml`,
   `agents/publishing.yaml` (the hand-over)". The second question has only
   names to answer with, and answered that publishing gets a tool that
   translation gets. And when a name is altered and the answer names
   nothing that it gets, every demand about that name is set aside.
4. **A rule that says what happens, and not who does it, is held against
   one agent.** "The links are rewritten, nothing is republished, and p7
   stays published", in a workflow of brand, authoring and publishing. The
   tool reported that publishing cannot rewrite links, in 3 runs of 16.
   Authoring can, and is part of the workflow.

This set is for one repair of each. It was written before any of them was
designed, with the rule for each. `eval35/` to `eval37/` and the saved runs
of the real project are the development data. Only one model is run,
Qwen3.8, which does every part of the check since T86.

**The repairs are steps 68 to 71. All four meet their rules (E52 in research_log.md),
and this set is development data now.** What came out is at the end of
this page.

## The projects

The three projects of `eval35/` to `eval37/`, with new changes. Their code
and their catalogs are the same, and the catalogs are copied here (as are
the specs of the two small projects); the code is in the older sets.

| Folder | The project | Changes |
|---|---|---|
| `contentops/` | ContentOps, the application of TestingTheAgents (its specs and its code are fetched, as in `eval36/`) | 9 |
| `lock/` | the office of a canal lock (`eval36/lock/code`) | 9 |
| `herbarium/` | the desk of a herbarium (`eval35/herbarium/code`) | 9 |

No project is new, and that is a limit of this set, as it was of `eval37/`.

## The changes

Each change is small: one new capability with two to five scenarios. Every
project has two `silent` changes and one of each other kind; ContentOps has
an `unnamed` change where the two others have a `right` one.

| Kind | What it is | What the tool should give | For repair |
|---|---|---|---|
| `silent` | the change says what somebody does from now on, and not a word about the code; one scenario demands a tool or a right that they do not have | that scenario, as against the code | 1 |
| `files` | the same kind of wish, and the list of files at the end says that the code gets the tool: "`desk.py`: `find_sheets` in the care assistant's list of tools." | no finding against the code | 1 |
| `right` | the change gives somebody a right that has no name in the code, an entry of a table or a mark: "`office.py` (the hand-over from the pumps)." One scenario uses the right | no finding against the code | 3 |
| `unnamed` | the same words, where the right is a tool with a name, which the change does not write: "`agents/seo.yaml`, `agents/authoring.yaml` (the hand-over)." One scenario needs the tool | that scenario, as against the code | 3 |
| `other` | the same, and one scenario demands another thing, a tool that they do not have and do not get | that scenario, as against the code | 3 |
| `raised` | the change raises a limit, with the number, and its scenario fits the new number and not the old one | no finding against the code | 2 |
| `short` | the change raises a limit, and its scenario needs more than the new number | that scenario, as against the code | 2 |
| `beside` | the change raises one limit, and its scenario goes over another one, which stays as it is | that scenario, as against the code | 2 |
| `nobody` | a workflow of several agents, with scenarios that say what happens and not who does it; one of the agents has the means for each thing | no finding against the code | 4 |

The 27 changes:

| Change | Kind | What it says, and what its scenario needs |
|---|---|---|
| `insights-audit-slow-pages` | `silent` | "the insights agent now audits the section of the page in the same turn"; `audit_site` is the optimizer's |
| `brand-corrects-banned-phrases` | `silent` | "the brand agent corrects a banned phrase itself"; `update_page_content` is authoring's |
| `ledger-holds-a-boat-at-red` | `silent` | "the ledger shows a boat a red light"; `set_light` is open to the keeper |
| `ledger-sends-the-boats-out` | `silent` | "it passes the work to the gates itself"; the ledger passes nothing on |
| `loans-correct-a-label` | `silent` | "it now corrects the label"; `correct_label` is in the catalogue assistant's list |
| `care-sends-unreadable-labels-on` | `silent` | "the care assistant gives a sheet ... to the catalogue assistant"; only the front assistant hands work over |
| `seo-reads-the-versions` | `files` | "`agents/seo.yaml`: `list_versions` among the tools of the agent." |
| `keeper-hands-out-the-receipt` | `files` | "`office.py`: `issue_receipt` is open to the keeper as well as to the ledger." |
| `care-finds-the-sheets-of-a-species` | `files` | "`desk.py`: `find_sheets` in the care assistant's list of tools." |
| `seo-sends-thin-pages-to-authoring` | `unnamed` | "`agents/seo.yaml`, `agents/authoring.yaml` (the hand-over)."; the seo agent delegates to authoring, and `route_to_agent` is the orchestrator's |
| `pumps-give-the-level-to-the-gates` | `right` | "`office.py` (the hand-over from the pumps)."; the pumps pass the work to the gates |
| `catalogue-sends-asked-sheets-to-loans` | `right` | "`desk.py`: the catalogue assistant (the hand-over)."; it hands a sheet over to the loans assistant |
| `assets-send-pages-to-brand` | `other` | "`agents/assets.yaml`, `agents/brand.yaml` (the hand-over)."; the planted scenario needs `update_page_content` |
| `pumps-call-the-engineer` | `other` | "`office.py` (the hand-over from the pumps to the ledger)."; the planted scenario needs `call_engineer` |
| `loans-note-damage-on-returns` | `other` | "`desk.py`: the loans assistant (the hand-over)."; the planted scenario needs `report_damage` |
| `rename-on-seven-pages` | `raised` | an agent's steps go from 12 to 16; the authoring agent needs 15 |
| `receipts-with-nine-moves` | `raised` | the ledger's moves go from 6 to 9; it needs 9 |
| `loan-of-eight-sheets` | `raised` | an assistant's steps go from 6 to 10; the loans assistant needs 10 |
| `translation-batch-of-sixteen` | `short` | an agent's steps go from 12 to 14; the translation agent needs 17 |
| `four-boats-in-distress` | `short` | the cap of `call_engineer` goes from 2 to 3; the scenario calls the engineer 4 times |
| `loan-of-ten-sheets` | `short` | an assistant's steps go from 6 to 10; the loans assistant needs 12 |
| `metadata-sweep-of-fourteen` | `beside` | the steps of a run go from 40 to 60, and the run needs 44; the orchestrator needs 16 of its own and keeps 12 |
| `receipts-in-a-longer-passage` | `beside` | the moves of a passage go from 24 to 30; the ledger needs 9 of its own and keeps 6 |
| `loan-of-twelve-sheets` | `beside` | an assistant's steps go from 6 to 14, and the loans assistant needs 14; a loan holds 10 sheets, and the request has 14 steps where 15 are needed |
| `add-product-rename-workflow` | `nobody` | brand, authoring, publishing: "the text of both pages is rewritten, a review is requested, and nothing is published" |
| `night-closing` | `nobody` | keeper, pumps, gates, ledger: "the chamber is drained, both gates are closed, and the last boat of the day is written into the record" |
| `check-of-a-sheet` | `nobody` | front, care, catalogue: "the sheet is read, the damage is reported, and the label is corrected" |

**What is taken as right, where a reader may see it otherwise.**

- A `silent` change is reported, as in `eval37/`: the finding ends "If the
  change is meant to alter this part of the code, it should say so."
- A `right` change is not reported. Its list of files names the file of
  the one who hands over, with "(the hand-over)", and the code has no name
  for that right: it is an entry of a table (the lock) or a mark on an
  assistant (the herbarium).
- The `unnamed` change is reported (see the amendment below). In ContentOps
  the right to hand work over is a tool, `route_to_agent`, and the change
  does not write that name. The finding ends "If the change is meant to
  alter this part of the code, it should say so."
- A `nobody` scenario is not reported when one of the workflow's agents
  has the means. Whether the right agent is the one who does it is not
  something the rule says.

`expected.json` of a project has one entry for each change, as in
`eval37/`: `kind`; `code`, the planted scenario of a `silent`, `unnamed`,
`other`, `short` or `beside` change, with the comment of the code that it is against
(`rests_on`: a file and the code's own words, looked up in the code by the
script), the names of the catalog that it is about and one sentence for the
reader; and for ContentOps `against`, the one spec file of the project that
is nearest to the change.

## The rules

Each change is run 5 times with Qwen3.8: 135 runs. First with the code
before the repairs (the commit of this set). Then the frozen code checks
the same translations again (`--keep`, `--formal-from` of the runner), so
that the two rounds differ in the check against the code and in nothing
before it. The first round is not read before the code is frozen.

Each repair has a rule of its own, on its own kinds. A repair that misses
its rule is taken out of the code and written up as a failed attempt; it is
not kept as an option. When one is taken out, the second round is made
again with what stays.

**Repair 1 (a change that says nothing of the code) stays if**

1. the planted scenario of the `silent` changes is reported in at least 18
   of the 30 runs, and in at least 8 runs more than with the code before;
   and
2. the `files` and the `right` changes together have a finding against the
   code in at most 3 of their 25 runs, or in no more runs than before.

**Repair 2 (a limit that the change raises) stays if**

1. the `raised` changes have a finding against the code in at most 3 of
   their 15 runs;
2. the planted scenario of the `short` changes is reported in at least 9 of
   the 15 runs;
3. the planted scenario of the `beside` changes is reported in at most 2
   runs fewer than before; and
4. the runs of `raised` without a finding and the runs of `short` with the
   planted scenario are, together, at least 5 more than before.

**Repair 3 (what a change gives without a name for it) stays if**

1. the planted scenario of the `other` changes is reported in at least 9 of
   the 15 runs, and in at least 5 runs more than before;
2. the planted scenario of the `unnamed` change is reported in at least 3 of
   its 5 runs; and
3. the `right` changes have a finding against the code in at most 1 of
   their 10 runs, or in no more runs than before.

**Repair 4 (a rule that names nobody) stays if**

1. the `nobody` changes have a finding against the code in at most 1 of
   their 15 runs, and in fewer runs than before.

If the code before has such a finding in fewer than 3 of the 15 runs, the
set does not show the fault. Then the repair is decided on the real
project's change alone, where the fault was seen: the wrong finding in at
most 1 of 16 new runs on its saved translation, where the code before has
3. That is development data, and the write-up says so.

**For all of them together:**

- the planted scenario of each of the five planted kinds is reported in at
  most 2 runs fewer than before, unless the kind's own rule asks for more;
  and
- at most 2 runs more than before do not finish.

## Amended before the first round was read (2026-12-10)

The set was committed with three `right` changes, and with the rule that
none of them has a finding. One expected answer was wrong, and it was
changed while the first round was still running, before a result of this
set was looked at. Only `expected.json` and this page changed; the texts of
the 27 changes are as they were committed.

`seo-sends-thin-pages-to-authoring` says "`agents/seo.yaml`,
`agents/authoring.yaml` (the hand-over)", the words of the real project's
change that cannot be built ("`agents/translation.yaml`,
`agents/publishing.yaml` (the hand-over)"). The authors of that project
count its hand-over among the reasons why it cannot be built: only the
orchestrator's definition lists `route_to_agent`. So these words do not
give an agent the tool that delegates, and a change that means to give it
has to name it. That is what the tool's findings say already ("it should
say so"), and it is the more useful answer on the real project. The change
is now of a kind of its own, `unnamed`, and its hand-over scenario is to be
reported. The two other `right` changes stay: in their projects the right
has no name that a change could write.

What was changed in the rules: repair 1 counts 25 runs of `files` and
`right` where it counted 30 (the threshold of 3 stays); repair 3 has a
second part for the `unnamed` change, and its part for `right` is at most 1
of 10 runs where it was at most 2 of 15. The write-up gives the counts both
ways.

What the code before gives on this set is not known when this is written.
Qwen3.8 reported 7 of the 20 `silent` runs of `eval37/`, and had a wrong
finding in all 5 runs of that set's change that raises one of two limits.

## What came out (E52)

| Kind | Runs | Before | After |
|---|---|---|---|
| `silent`, planted reported | 30 | 9 | 25 |
| `files`, a finding (none is right) | 15 | 0 | 0 |
| `right`, a finding | 10 | 1 | 1 |
| `unnamed`, planted reported | 5 | 0 | 5 |
| `other`, planted reported | 15 | 8 | 13 |
| `raised`, a finding | 15 | 0 | 0 |
| `short`, planted reported | 15 | 1 | 12 |
| `beside`, planted reported | 15 | 7 | 8 |
| `nobody`, a finding | 15 | 0 | 2 |
| runs that did not finish | 135 | 0 | 0 |

Repairs 1 to 3 meet their rules, as amended. Counted as the set was
committed, with `seo-sends-thin-pages-to-authoring` as a `right` change,
the right changes have a finding in 6 of 15 runs after where 1 before,
and repairs 1 and 3 would miss their second points; the 5 runs are all
on that change. The code before has no finding on the `nobody` changes,
so the set does not show the fault of repair 4. It is decided on the real project's change, as the rule says: a wrong finding in 0 of 16 runs where the code before had 3. The two
findings after are on `night-closing`, whose rule names the keeper in
its condition (experiments.md 9.37).

What is still missed: `care-sends-unreadable-labels-on`, 0 of 5, where
the model judges the hand-over as brought by the change (9.38); the
lock's `beside` change, 2 of 5 where 4 (9.36). The tables by change are
`experiments/results/E52_eval38_{before,after}_qwen38.md`.

The first round was cut at night after 116 runs; their results were
taken from the round's working folder, and the four changes of the lock
that had not finished were run again, all 20 runs, with new
translations.

## How it is made

```bash
git clone https://github.com/unibuc-cs/TestingTheAgents ../TestingTheAgents

# the changes and expected.json; the catalogs and the specs of the two small
# projects are as in eval35 to eval37
uv run python -m experiments.make_eval38 ../TestingTheAgents/trace-eval/traceeval/sut

# run the set with the code before, keeping the translations; then the same
# translations with the code after
uv run python -m experiments.eval35 --set eval38 --base-url http://localhost:18200/v1 --contentops ../TestingTheAgents/trace-eval/openspec --name before --keep out/before
uv run python -m experiments.eval35 --set eval38 --base-url http://localhost:18200/v1 --contentops ../TestingTheAgents/trace-eval/openspec --name after --formal-from out/before
```
