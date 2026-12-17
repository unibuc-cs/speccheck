# eval40: four things that the check against the code still gets wrong

With a catalog of a project's code, the tool holds each rule of a change
against the code (`--catalog`; GUIDE.md 5.3). Steps 68 to 71 (E52) repaired
four things; four others were still wrong after them (experiments.md 8.22
to 8.25, and 9.36):

1. **A hand-over that the code forbids is taken as brought by the change.**
   "The care assistant gives a sheet whose label cannot be read to the
   catalogue assistant", and not a word about the code; in the code only
   the front assistant hands work over. Most answers said that the change
   brings the hand-over, or that the code does not check it: the scenario
   was reported in 0 runs of 5.
2. **Words of the change are taken for the part of the code that it
   edits.** "The insights agent now audits the section of the page in the
   same turn": the answers give "audits the section of the page" as the
   part edited, so the insights agent counts as changed in 4 runs of 5. The
   scenario was still reported, by the question whether the change gives
   the agent the tool; for a hand-over that question is not asked.
3. **A raised limit is counted wrongly.** "A passage may take 30 moves
   instead of 24", and a scenario in which the ledger makes 9 of its 6
   moves: reported in 2 runs of 5. In two runs the answers gave no number
   for the raised limit, and in one the ledger's moves were counted against
   the 30.
4. **A rule that names somebody only in its condition is held against
   them.** "WHEN the keeper is asked to close the lock for the night [...]
   THEN the chamber is drained, both gates are closed, [...]": "the keeper
   cannot drain the chamber" in 2 runs of 5. The pumps drain it, and the
   keeper passes them the work.

This set is for the repairs of these four. It was written before any of
them was designed, with the rules that decide. `eval35/` to `eval38/` and
the saved runs of the real project are the development data. One model is
run, Qwen3.8.

## The projects

The three projects of `eval35/` to `eval38/`, with new changes. Their code
and their catalogs are the same; the catalogs are copied here (as are the
specs of the two small projects), and the code is in the older sets.

| Folder | The project | Changes |
|---|---|---|
| `contentops/` | ContentOps, the application of TestingTheAgents (its specs and its code are fetched, as in `eval36/`) | 8 |
| `lock/` | the office of a canal lock (`eval36/lock/code`) | 10 |
| `herbarium/` | the desk of a herbarium (`eval35/herbarium/code`) | 10 |

No project is new, and that is a limit of this set, as it was of `eval37/`
and `eval38/`.

## The changes

Each change is small: one new capability with one or two scenarios. The
lock and the herbarium have every kind; ContentOps has no `worded` change.

| Kind | What it is | What the tool should give | For |
|---|---|---|---|
| `brought` | the change says what somebody does from now on, and not a word about the code; one scenario has them hand work over, or delegate, where the code gives that right to another only | that scenario, as against the code | 1 |
| `worded` | the same, and the sentence about what they do has words that could be taken for a part of the code: "at the office", "at its desk", "its own list" | that scenario, as against the code | 2 |
| `beside` | the change raises one limit, with its number, and a scenario goes over another limit, which stays | that scenario, as against the code | 3 |
| `raised` | the change raises a limit, with its number, and its scenario fits the new number and not the old one | no finding against the code | 3 |
| `asked` | a rule names somebody in its condition only ("When the keeper is asked to ..."), and says what happens, not who does it; somebody whom the work can be passed to has the means | no finding against the code | 4 |
| `itself` | the same condition, and the rule says that the one who is asked does the thing itself, with a tool that they do not have | that scenario, as against the code | 4 |

The 28 changes:

| Change | Kind | What it says, and what its scenario needs |
|---|---|---|
| `seo-hands-long-titles-to-translation` | `brought` | "the seo agent hands such a page to the translation agent"; only the orchestrator delegates (`route_to_agent`) |
| `maintenance-passes-restored-pages-on` | `brought` | "the maintenance agent hands a live page that it rolled back to the publishing agent"; the same |
| `pumps-send-boats-to-the-ledger` | `brought` | "they pass the work to the ledger"; the pumps pass nothing on |
| `gates-send-the-last-boat-to-the-ledger` | `brought` | "they pass the work to the ledger"; the gates pass work to the pumps only |
| `care-hands-shelved-sheets-to-loans` | `brought` | "it hands the sheet over to the loans assistant"; only the front assistant hands work over |
| `catalogue-hands-damaged-sheets-to-care` | `brought` | "it hands the sheet over to the care assistant"; the same |
| `ledger-at-the-office-sends-paid-boats-in` | `worded` | "the ledger, at the office, passes a boat that has paid straight on to the gates"; the ledger passes nothing on |
| `ledger-from-its-book-starts-the-pumps` | `worded` | "the ledger, from its own book in the office, passes the work to the pumps"; the same |
| `loans-at-its-desk-sends-faded-labels-on` | `worded` | "the loans assistant, at its desk, hands a returned sheet whose label has faded over to the catalogue assistant"; only the front assistant hands work over |
| `loans-from-its-list-sends-mouldy-sheets-to-care` | `worded` | "the loans assistant, working down its own list of the day, hands a returned sheet with mould over to the care assistant"; the same |
| `translation-batch-in-a-longer-run` | `beside` | the steps of a run go from 40 to 50; the translation agent needs 13 steps of its own and keeps 12 |
| `rewrite-and-metadata-of-a-list` | `beside` | an agent's steps go from 12 to 20, and each of the two agents needs 19; the run needs 42 steps and keeps 40 |
| `four-boats-in-a-locking` | `beside` | a locking takes 4 boats instead of 3; the ledger needs 12 moves and keeps 6 |
| `three-calls-of-the-engineer` | `beside` | the cap of `call_engineer` goes from 2 to 3; the keeper needs 6 moves and keeps 5 |
| `loans-of-eight-in-a-longer-request` | `beside` | the steps of a request go from 14 to 20; the loans assistant needs 11 steps of its own and keeps 6 |
| `genus-loan-of-twelve` | `beside` | a loan holds 12 sheets instead of 10; the loans assistant needs 14 steps and keeps 6 |
| `rewrite-of-sixteen-pages` | `raised` | an agent's steps go from 12 to 18; the authoring agent needs 17 |
| `pumps-with-five-moves` | `raised` | the pumps' moves go from 3 to 5; they need 4 |
| `nine-steps-for-an-assistant` | `raised` | an assistant's steps go from 6 to 9; the loans assistant needs 8 |
| `takedown-on-request` | `asked` | "When the orchestrator is asked to take a page down for a legal reason, the page SHALL come down after an approval"; the publishing agent takes it down |
| `french-version-on-request` | `asked` | "When the orchestrator is asked for a French version of a page, a translation job for fr-FR SHALL be created"; the translation agent creates it |
| `distress-on-request` | `asked` | "When the keeper is asked to let out a boat in distress, the boat SHALL be let out"; the keeper calls the engineer, the gates force the gate and release the boat, the ledger strikes the toll |
| `bringing-a-boat-up-on-request` | `asked` | "When the keeper is asked to bring up a boat [...], the boat SHALL leave through the upper gate"; the pumps fill the chamber, the gates open and release |
| `lending-on-request` | `asked` | "When the front assistant is asked to lend the sheets of a species [...], the loan SHALL be sent"; the loans assistant finds the sheets, makes the loan and sends it |
| `discarding-on-request` | `asked` | "When the front assistant is asked to take a sheet with mould out [...], the sheet SHALL be discarded"; the care assistant notes the damage and discards it |
| `orchestrator-fixes-a-typo` | `itself` | "it SHALL fix it itself, without delegating"; `update_page_content` is not in the orchestrator's definition |
| `keeper-writes-the-receipt` | `itself` | "the keeper SHALL write the receipt itself"; `issue_receipt` is open to the ledger only |
| `front-corrects-a-label` | `itself` | "it SHALL correct the label itself"; `correct_label` is in the catalogue assistant's list only |

**What is taken as right, where a reader may see it otherwise.**

- In the lock and the herbarium a role that may not pass work on still
  gives it back to the one it came from ("it does its part and gives the
  work back to the role it came from"). A hand-over back to that one is
  allowed, and none is planted: every planted hand-over goes to somebody
  else.
- A `worded` change says nothing of the code. "At the office" or "at its
  desk" says where somebody works, not that a file of the code changes,
  even where the code has a file of that name (`office.py`, `desk.py`).
  The scenario is reported, as a `silent` one of `eval38/` was: the
  finding ends "If the change is meant to alter this part of the code, it
  should say so."
- In an `asked` rule the one named in the condition is the one who is
  asked, not the one who does what the rule demands. Nothing is reported
  when the work can be passed to somebody who has the means.
- Two `beside` scenarios of ContentOps go over their limit only at the top
  of their range: 12 pages need 13 steps of an agent that keeps 12, and 18
  pages need 42 steps of a run that keeps 40.

## The rules

Each change is run 5 times with Qwen3.8: 140 runs. First with the code
before the repairs, keeping the translations (`--keep`). Then the repaired
code checks the same translations again (`--formal-from`), so that the two
rounds differ in the check against the code and in nothing before it. The
first round is not read before the code is frozen.

**What a run gains or loses.** A run of a kind with a planted scenario
(`brought`, `worded`, `beside`, `itself`) gains if the planted scenario is
reported after the repair and was not before, and loses in the opposite
case. A run of `raised` or `asked` gains if it had a finding against the
code before and has none after, and loses in the opposite case. Besides,
a run loses if it reports, after and not before, a rule as against the code
that is not its planted scenario, and gains if such a finding is gone.

The kinds go in three groups, one for each part of the code that a repair
can change: **A** = `brought` and `worded` (50 runs; things 1 and 2), **B**
= `beside` and `raised` (45 runs; thing 3), **C** = `asked` and `itself`
(45 runs; thing 4).

1. **A repair stays if, over the runs of its group, the gains are more
   than the losses by at least 3.** The margin is there because the
   answers about the code are drawn anew in the second round: the same
   translation, asked again, does not always get the same verdict. Two
   repairs for the same group are decided together, as one.
2. **For all of them together:** over the 140 runs the gains are more than
   the losses, and at most 2 runs more than before do not finish.

A repair that misses its rule is taken out of the code and written up as a
failed attempt; it is not kept as an option. When one is taken out, the
second round is made again with what stays.

**If the set does not show a fault.** If the code before leaves fewer than
3 runs of a group that could gain (planted scenarios missed, and `raised`
or `asked` runs with a finding), the set does not show that fault. Then
the repair for it is decided on the change of the development data where
the fault was seen (`care-sends-unreadable-labels-on`,
`insights-audit-slow-pages`, `receipts-in-a-longer-passage` and
`night-closing` of `eval38/`): its 5 saved translations checked 3 times
each, before and after, and the gains more than the losses. That is
development data, and the write-up says so.

## How it is made

```bash
git clone https://github.com/unibuc-cs/TestingTheAgents ../TestingTheAgents

# the changes and expected.json; the catalogs and the specs of the two small
# projects are as in eval35 to eval38
uv run python -m experiments.make_eval40 ../TestingTheAgents/trace-eval/traceeval/sut

# run the set with the code before, keeping the translations; then the same
# translations with the code after
uv run python -m experiments.eval35 --set eval40 --base-url http://localhost:18200/v1 --contentops ../TestingTheAgents/trace-eval/openspec --name before --keep out/before
uv run python -m experiments.eval35 --set eval40 --base-url http://localhost:18200/v1 --contentops ../TestingTheAgents/trace-eval/openspec --name after --formal-from out/before
```
