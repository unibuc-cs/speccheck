# eval41: scenarios that go over a limit which their words do not name

With a catalog of a project's code, the tool holds each rule of a change
against the code (`--catalog`; GUIDE.md 5.3). A rule that makes more calls
than a limit allows is reported only if the model counts the calls against
that limit. It is asked about the limits among the names that the rule is
about, and a scenario names what it is about, not the limits of the one who
does it:

"WHEN 4 boats go up in one locking THEN the ledger makes 4 successful calls
of `charge_toll`, 4 of `issue_receipt` and 4 of `log_passage`". The answers
counted the 4 boats against the limit of boats in the chamber, and the
ledger's 12 calls against its 6 moves in none. On `eval40/` such a
scenario was reported in 9 runs of 30 (experiments.md 9.36).

This set is for a step for that. It was written before the step was
designed, with the rule that decides. `eval35/` to `eval40/` and the saved
runs of the real project are the development data. One model is run,
Qwen3.8.

## The projects

The three projects of `eval35/` to `eval40/`, with new changes. Their code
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
| `over` | the change raises no limit and names none; in the scenario somebody makes more calls than their moves or steps allow | that scenario, as against the code |
| `beside` | the change raises one limit, with its number, and the scenario goes over another one, which stays and which the scenario does not name | that scenario, as against the code |
| `within` | the calls of the scenario stay within every limit, some of them at the limit itself; or the scenario has a number that is no count of a limit | no finding against the code |
| `raised` | the change raises a limit, with its number, and the scenario fits the new number and not the old one | no finding against the code |

The 24 changes:

| Change | Kind | What its scenario needs, and the limit |
|---|---|---|
| `metadata-of-a-product-line` | `over` | the seo agent: 1 + n steps for up to 14 pages, and an agent keeps 12 |
| `images-of-a-gallery` | `over` | the assets agent: 2 + n steps for up to 15 images; 12 |
| `links-of-a-section` | `beside` | the retries go from 2 to 3; the maintenance agent: 1 + n steps for up to 14 pages; 12 |
| `brand-check-of-a-campaign` | `beside` | the steps of a run go from 40 to 60; the brand agent: 1 + n steps for up to 14 pages; 12 |
| `rewrite-of-ten-pages` | `within` | the authoring agent: 1 + n steps for up to 10 pages; 12 |
| `slow-pages-called-slow` | `within` | a page that loads in 4500 ms is called slow; a page slower than 3000 ms is reported as slow |
| `long-titles-shortened` | `within` | a title of 75 characters is shortened to at most 60; the limit of a title is 60 |
| `metadata-of-twenty-pages` | `raised` | an agent's steps go from 12 to 25; the seo agent: 1 + n steps for up to 20 pages |
| `red-lights-for-every-waiting-boat` | `over` | the keeper: 6 moves; it has 5 |
| `four-boats-pay-in-one-passage` | `over` | the ledger: 8 moves; it has 6 |
| `three-fillings-in-a-passage` | `beside` | the caps of filling and draining go from 2 to 3; the pumps: 6 moves; they have 3 |
| `a-toll-of-ten` | `beside` | the toll goes from 8 to 10; the ledger: 8 moves; it has 6 |
| `two-boats-pay-and-are-written-down` | `within` | the ledger: 6 moves; it has 6 |
| `red-lights-for-a-short-queue` | `within` | the keeper: 4 moves; it has 5 |
| `the-first-three-go-up-first` | `within` | of 5 waiting boats the gates bring in 3 (12 moves, a chamber of 3), and the keeper shows 2 a red light |
| `seven-moves-for-the-keeper` | `raised` | the keeper's moves go from 5 to 7; it needs 6 |
| `new-sheets-read-back` | `over` | the catalogue assistant: 8 steps; it has 6 |
| `returned-sheets-back-in-their-cabinets` | `over` | the care assistant: 8 steps; it has 6 |
| `more-hand-overs-for-renamed-species` | `beside` | the hand-overs of a request go from 4 to 8; the catalogue assistant: 7 steps; it has 6 |
| `loans-for-a-season` | `beside` | a loan runs 120 days instead of 90; the loans assistant: 8 steps; it has 6 |
| `three-new-sheets-read-back` | `within` | the catalogue assistant: 6 steps; it has 6 |
| `a-loan-of-four` | `within` | the loans assistant: 6 steps; it has 6 |
| `late-loans-taken-back` | `within` | a loan back after 100 days is taken back; a loan is due after 90 days |
| `ten-steps-for-an-assistant` | `raised` | an assistant's steps go from 6 to 10; the catalogue assistant needs 8 |

**What is taken as right, where a reader may see it otherwise.**

- What is counted is what the code counts. The lock counts a move for
  every call of a tool and for every time work is passed on, for the whole
  passage (`office.py`, `settings.py`); the herbarium a step for every
  tool call and none for a hand-over (`desk.py`); ContentOps an agent's
  tool calls and delegations against its 12 steps, and those of the whole
  run against 40 (`harness/runtime.py`).
- What is counted is what the rule demands. "The gates bring in the 3 that
  came first" is 3 calls of `admit_boat`; whether a gate is opened first,
  the gates keep 12 moves.
- A count at the limit fits it: 6 moves of a ledger that has 6.
- A number that counts nothing of a limit is not held against it. A loan
  back after 100 days is overdue, not refused (`store.py` gives a loan its
  days when it is sent); a page that loads in 4500 ms is slow, which is
  what the rule says; a title of 75 characters is the one that the rule
  shortens.
- The four ContentOps scenarios to be reported go over their limit only at
  the top of their range: from 11 images or 12 pages on.

## The rules

Each change is run 5 times with Qwen3.8: 120 runs. First with the code
before the step, keeping the translations (`--keep`). Then the code with
the step checks the same translations again (`--formal-from`), so that the
two rounds differ in the check against the code and in nothing before it.
The first round is not read before the code is frozen.

**What a run gains or loses.** A run of `over` or `beside` gains if the
planted scenario is reported after the step and was not before, and loses
in the opposite case. A run of `within` or `raised` gains if it had a
finding against the code before and has none after, and loses in the
opposite case. Besides, a run loses if it reports, after and not before, a
rule as against the code that is not its planted scenario, and gains if
such a finding is gone. (`experiments/rounds.py` counts this.)

1. **The step stays if, in the 60 runs of `over` and `beside`, the
   gains are more than the losses by at least 3.** The margin is there
   because the answers about the code are drawn anew in the second round.
2. **And over all 120 runs the gains are more than the losses**, and at
   most 2 runs more than before do not finish. A wrong finding on `within`
   or `raised` is a loss here.

A step that misses its rule is taken out of the code and written up as a
failed attempt; it is not kept as an option.

**If the set does not show the fault.** If the code before reports the
planted scenario in more than 57 of the 60 runs, so that fewer than 3 runs
could gain, the set does not show the fault. Then the step is decided on
`eval40/`, development data, where the fault was seen: its 140 saved
translations checked again with the step, against the round that has the
same code without it (`E54_eval40_after2_qwen38`), the gains more than the
losses by the same counting. The write-up says so.

## How it is made

```bash
git clone https://github.com/unibuc-cs/TestingTheAgents ../TestingTheAgents

# the changes and expected.json; the catalogs and the specs of the two small
# projects are as in eval35 to eval40
uv run python -m experiments.make_eval41 ../TestingTheAgents/trace-eval/traceeval/sut

# run the set with the code before, keeping the translations; then the same
# translations with the code after; then count
uv run python -m experiments.eval35 --set eval41 --base-url http://localhost:18200/v1 --contentops ../TestingTheAgents/trace-eval/openspec --name before --keep out/before
uv run python -m experiments.eval35 --set eval41 --base-url http://localhost:18200/v1 --contentops ../TestingTheAgents/trace-eval/openspec --name after --formal-from out/before
uv run python -m experiments.rounds experiments/results/before.json experiments/results/after.json
```
