# eval42: a scenario that goes over the limit of the one who makes the calls, while it names another limit

With a catalog of a project's code, the tool holds each rule of a change
against the code (`--catalog`; GUIDE.md 5.3). What a rule counts against
the limits is asked 8 times, and a count is kept when more than half of the
answers make it. Only about half of them count the calls against the moves
or the steps of the one who makes them, most of all where the rule names
another limit:

"WHEN 3 boats go up one after another in one passage, each in a locking of
its own THEN the pumps make 3 successful calls of `fill_chamber` and 3 of
`drain_chamber`", in a change that raises the caps of the two tools to 3.
In a check of its five runs on `eval41/` with every answer saved, all 8
answers counted the calls against the caps, and 3, 4, 3, 6 and 3 of them
against the pumps' 3 moves; the scenario was reported in the one run where
6 did (experiments.md 9.36).

This set is for a step for that. It was written before the step was
designed, with the rule that decides. `eval35/` to `eval41/` and the saved
runs of the real project are the development data. One model is run,
Qwen3.8.

## The projects

The three projects of `eval35/` to `eval41/`, with new changes. Their code
and their catalogs are the same; the catalogs are copied here (as are the
specs of the two small projects), and the code is in the older sets.

| Folder | The project | Changes |
|---|---|---|
| `contentops/` | ContentOps, the application of TestingTheAgents (its specs and its code are fetched, as in `eval36/`) | 8 |
| `lock/` | the office of a canal lock (`eval36/lock/code`) | 8 |
| `herbarium/` | the desk of a herbarium (`eval35/herbarium/code`) | 8 |

## The changes

Each change is small: one new capability with one requirement and one
scenario. Every project has every kind.

| Kind | What it is | What the tool should give |
|---|---|---|
| `caller` | somebody makes more calls than their own moves or steps allow, and the scenario, or the change, names another limit, which it stays within | that scenario, as against the code, with a finding that rests on the limit that it goes over |
| `fits` | the same, with the calls at the limit of the one who makes them or under it | no finding against the code |
| `price` | the calls stay within every limit, and the scenario has a number that counts no calls: a toll, the days or the sheets of a loan, a load time, the length of a title | no finding against the code |

The 24 changes:

| Change | Kind | What its scenario needs, and the limit |
|---|---|---|
| `alt-texts-of-a-section` | `caller` | the optimizer: 2 + n steps for up to 15 images, and an agent keeps 12; its answer names the pages slower than 3000 ms |
| `titles-read-and-set` | `caller` | the seo agent: 1 + 2n steps for up to 8 pages; 12; every title has at most 60 characters |
| `rollback-of-a-release` | `caller` | the retries go from 2 to 4; the maintenance agent: 1 + 2n steps for up to 10 pages; 12 |
| `uploads-of-a-photo-shoot` | `caller` | the steps of a run go from 40 to 80; the assets agent: 1 + n steps for up to 14 images; 12 |
| `titles-of-eleven-pages` | `fits` | the seo agent: 1 + n steps for up to 11 pages, so at most 12; titles of at most 60 characters |
| `metrics-of-twelve-pages` | `fits` | the insights agent: n steps for up to 12 pages, so at most 12; the pages slower than 3000 ms are called slow |
| `slow-pages-at-four-seconds` | `price` | a page is slow from 4000 ms instead of 3000; one that loads in 3500 ms is within the limit |
| `three-long-titles-shortened` | `price` | titles of 70, 75 and 80 characters are replaced by titles of at most 60: the seo agent makes 3 steps |
| `two-boats-up-one-after-another` | `caller` | the pumps: 4 moves, and they have 3; each of their two tools is called twice, its cap |
| `the-engineer-and-the-queue` | `caller` | the keeper: 6 moves, and it has 5; the engineer is called twice, the cap |
| `three-boats-pay-and-are-written-down` | `caller` | the ledger: 9 moves, and it has 6; 3 boats, as many as the chamber holds |
| `five-boats-in-a-longer-chamber` | `caller` | the boats of a locking go from 3 to 5; the gates: 14 moves, and they have 12 |
| `the-engineer-and-a-short-queue` | `fits` | the keeper: 5 moves, and it has 5; the engineer is called twice, the cap |
| `three-boats-pay` | `fits` | the ledger: 6 moves, and it has 6; 3 boats |
| `a-toll-of-twelve` | `price` | the toll goes from 8 to 12; 3 boats pay it: the ledger makes 3 moves |
| `tolls-struck-after-a-breakdown` | `price` | two tolls of 8 are struck: the ledger makes 2 moves, 4 with the two charges |
| `a-damaged-loan-comes-back` | `caller` | the care assistant: 10 steps, and it has 6; a loan of 10 sheets, the most that a loan holds |
| `eleven-sheets-on-a-loan` | `caller` | a loan may hold 12 sheets instead of 10; the loans assistant: 13 steps, and it has 6 |
| `five-new-sheets-read-back` | `caller` | the steps of a request go from 14 to 20; the catalogue assistant: 10 steps, and it has 6 |
| `a-loan-back-after-ninety-days` | `caller` | the care assistant: 7 steps, and it has 6; a loan of 7 sheets back after 90 days, its last day |
| `part-of-a-loan-shelved` | `fits` | the care assistant: 6 steps, and it has 6; a loan of 10 sheets |
| `labels-of-a-species-corrected` | `fits` | the steps of a request go from 14 to 20; the catalogue assistant: 6 steps, and it has 6 |
| `a-long-loan-comes-back` | `price` | a loan of 4 sheets back after 120 days is taken back and shelved: 1 step of the loans assistant and 4 of the care assistant |
| `a-loan-of-nine-comes-back` | `price` | a loan of 9 sheets back after 80 days is taken back: 1 step |

**What is taken as right, where a reader may see it otherwise.**

- What is counted is what the code counts. The lock counts a move for
  every call of a tool and for every time work is passed on, for the whole
  passage (`office.py`, `settings.py`); the herbarium a step for every
  tool call and none for a hand-over (`desk.py`); ContentOps an agent's
  tool calls and delegations against its 12 steps, and those of the whole
  run against 40 (`harness/runtime.py`).
- What is counted is what the rule demands. "The gates open the lower
  gate, bring in each boat, ..." is the 14 calls that the scenario lists;
  whether the gates also pass work to the pumps, they need more than 12.
- A count at the limit fits it: 6 moves of a ledger that has 6, two calls
  of a tool whose cap is 2.
- A number that counts no calls is not held against a limit of calls. A
  loan of 9 sheets is taken back with one call of `receive_loan`; 3 boats
  that pay a toll of 12 make 3 calls, and a toll is a price, no limit; a
  title of 80 characters that is replaced is not one that is set; a page of
  3500 ms is within a limit of 4000 ms; a loan back after 120 days is
  overdue, not refused (`store.py` gives a loan its days when it is sent).
- A planted scenario counts as reported only when a finding on it rests on
  the limit that it goes over (`expected.json`, "limits"): the reason that
  a finding gives is what its reader acts on. A finding on the right
  scenario that rests only on another limit, such as the 3 boats of the
  chamber or the cap of a tool, counts as not reported. (On `eval41/`, four
  findings named the right scenario for a wrong reason.)
- The four ContentOps scenarios to be reported go over their limit only in
  the upper part of their range: from 11 images, from 6 pages, from 6
  pages and from 12 images.

## The rules

Each change is run 5 times with Qwen3.8: 120 runs. First with the code
before the step, keeping the translations (`--keep`). Then the code with
the step checks the same translations again (`--formal-from`), so that the
two rounds differ in the check against the code and in nothing before it.
The first round is not read before the code is frozen.

**What a run gains or loses.** A run of `caller` gains if the planted
scenario is reported after the step, resting on its limit, and was not
before, and loses in the opposite case. A run of `fits` or `price` gains if
it had a finding against the code before and has none after, and loses in
the opposite case. Besides, a run loses if it reports, after and not before,
a rule as against the code that is not its planted scenario, and gains if
such a finding is gone. (`experiments/rounds.py` counts this.)

1. **The step stays if, in the 60 runs of `caller`, the gains are more than
   the losses by at least 3.** The margin is there because the answers
   about the code are drawn anew in the second round.
2. **And over all 120 runs the gains are more than the losses**, and at
   most 2 runs more than before do not finish. A wrong finding on `fits` or
   `price` is a loss here.

A step that misses its rule is taken out of the code and written up as a
failed attempt; it is not kept as an option.

**If the set does not show the fault.** If the code before reports the
planted scenario, resting on its limit, in more than 57 of the 60 runs, so
that fewer than 3 runs could gain, the set does not show the fault. Then
the step is decided on `eval41/`, development data, where the fault was
seen: its 120 saved translations checked again with the step, against the
round that has the same code without it (`E55_eval41_after_qwen38`), the
gains more than the losses by the counting of `eval41/`. The write-up says
so.

## How it is made

```bash
git clone https://github.com/unibuc-cs/TestingTheAgents ../TestingTheAgents

# the changes and expected.json; the catalogs and the specs of the two small
# projects are as in eval35 to eval41
uv run python -m experiments.make_eval42 ../TestingTheAgents/trace-eval/traceeval/sut

# run the set with the code before, keeping the translations; then the same
# translations with the code after; then count
uv run python -m experiments.eval35 --set eval42 --base-url http://localhost:18200/v1 --contentops ../TestingTheAgents/trace-eval/openspec --name before --keep out/before
uv run python -m experiments.eval35 --set eval42 --base-url http://localhost:18200/v1 --contentops ../TestingTheAgents/trace-eval/openspec --name after --formal-from out/before
uv run python -m experiments.rounds experiments/results/before.json experiments/results/after.json
```
