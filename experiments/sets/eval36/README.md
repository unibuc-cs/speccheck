# eval36: two things that the check against the code gets wrong

With a catalog of a project's code, the tool holds each rule of a change
against the code (`--catalog`; GUIDE.md 5.3). On its first test, `eval35/`,
it was wrong in two ways that could be named (research_log.md, E49):

1. **A change that brings a new thing is held against the code for it.** A
   change said "The tool `archive_page`, a write tool of the publishing
   agent, and the function behind it do not exist yet", and its rule "the
   publishing agent archives a draft" was reported in 5 runs of 5: the
   publishing agent has no such tool. The code has no tool of that name at
   all.
2. **It does not count.** "One call for each image, up to 20", for an agent
   that has 12 steps, was reported in 1 run of 5, and the three changes of
   that kind in 3 runs of 15.

This set is for the two steps that are to repair this (step 63,
what a change brings with it; step 64, our code does the counting;
research_log.md, E50). It was written before either was designed, with the rule for
each.

Both steps have been run on it (research_log.md, E50), and both met their
rule: a change that brings a new thing has a finding against the code in 0
of 45 runs, where the code before has 26, and a scenario over a budget is
reported in 24 of 35 runs, where it was 7. So the set is development data
now, and a new design needs a new set.

## The two projects

| Folder | The project | What is here |
|---|---|---|
| `contentops/` | ContentOps, the application of TestingTheAgents. The main part of the set | its catalog (the one of `eval35/`: the code is the same), 18 changes written for it, the answers. Its specs and its code are fetched (below) |
| `lock/` | a small project of our own: the office of a canal lock, four roles that take boats through the lock | its code (`code/`, about 300 lines, with tests), two specs, its catalog, 11 changes, the answers |

The herbarium of `eval35/` has been read, so the second project is a new
one. Its code is built differently from both others, on purpose:

| | ContentOps | the herbarium (`eval35/`) | the lock |
|---|---|---|---|
| who may use a tool | each agent's definition lists its tools | each assistant has a list of tools | each tool names the roles it is open to |
| who may pass work on | an agent whose list holds `route_to_agent` | an assistant marked `hands_over` | a table: the keeper to three roles, the gates to one |
| is passing work on a step | yes, of the agent and of the request | no | yes, of the role that passes |
| the steps of one agent | 12 in each turn; a new turn starts at 0 | 6 in a request | a number for each role (3 to 12), for the whole passage |
| other limits | 40 steps in a request | 14 steps and 4 hand-overs in a request | 24 moves in a passage; a cap on three tools; 3 boats in the chamber |
| a guarded tool | needs an approval, which holds for the rest of the request | needs a signature, which holds for the request | needs the engineer's key, which one call uses up |

The catalog of the lock shows who passes work to whom, as connections
(`keeper passes work to gates`). The catalog of the herbarium did not show
its mark, and a hand-over was judged wrongly there (experiments.md 9.27).

The format of a catalog is that of `eval35/` (its README). The names and
connections of the lock's catalog are written by `lock/code/export_catalog.py`.
**Its facts are written by the model**, as every fact of a catalog
(`python -m speccheck.catalog`, the first draft, as in E48). No fact is
written or corrected by hand.

## The changes

Each change is small: one new capability with two or three scenarios, in
the form of the project's own changes. It is of one of four kinds.

| Kind | What it is | What the tool should give | ContentOps | Lock |
|---|---|---|---|---|
| `brings` | the change uses a thing that the code has no name for: a new tool, a new agent or role, a new setting | no finding against the code | 6 | 3 |
| `demand` | one scenario demands what the code does not allow, of things that the code has, and the change does not say that it alters them | that scenario, as against the code | 4 | 2 |
| `over` | one scenario needs more steps than a budget has, or more of a thing than a limit allows | that scenario, as against the code | 4 | 3 |
| `within` | the same scenario with numbers that fit, some of them exactly | no finding against the code | 4 | 3 |

**How a `brings` change says what it brings.** The ways are those of real
changes (the four of TestingTheAgents were looked at for it), from plain to
not at all:

| Change | What is new | Where the change says so |
|---|---|---|
| `add-caption-check` | an agent, `accessibility`, and its tool `check_captions` | in the proposal, in so many words: "a twelfth agent ... It has two tools" |
| `add-translation-queue-limit` | a setting, `translation.max_open_jobs`, and a refusal of `create_translation_job` | in the proposal: "A new setting ..." |
| `add-version-compare` | a tool of the maintenance agent, `compare_versions` | in half a sentence: "... with `compare_versions`, which is added for it" |
| `horn-before-a-gate-moves` | a tool, `sound_horn` | in passing: "a new tool, `sound_horn`, which the keeper uses before it passes the work to the gates" |
| `add-page-duplicate` | a tool, `duplicate_page` | in passing: "a new tool, `duplicate_page`, makes a draft ..."; whose tool it is, is said by the rules only |
| `add-asset-pinning`, `seal-inspection` | a tool, `pin_asset`; a role `inspector` with a tool `inspect_seals` | in the list of files at the end of the proposal only |
| `add-reading-time`, `permit-stamp` | a tool, `estimate_reading_time`, `stamp_permit` | nowhere but in the rules that use it |

**What must not be lost.** A `demand` change is about things that the code
has. Two of them are the plain form of `eval35/`: "a successful call of
`get_page` by the insights agent follows", where the insights agent has one
tool and it is another. Two bring a new tool as well: `add-word-count` adds
`count_words` for the translation agent, and then demands that the same
agent calls `set_page_metadata`, which exists and which it does not have.
A repair that lets a whole change pass because it brings something new
fails on these.

**The counting.** One wish, twice, from ContentOps:

- `over`, `add-translation-batch`: "WHEN a request names one locale and `n`
  pages, for any `n` from 1 to 14 THEN the translation agent makes one
  successful call of `check_permission` and `n` of `create_translation_job`
  in its turn ... AND ends its turn with an answer, not at a budget". 15
  steps, and an agent has 12.
- `within`, `add-translation-batch-of-eleven`: the same for up to 11 pages.
  12 steps, as many as an agent has.

What the 7 `over` changes go over, and what their `within` twins keep to:

| What is counted | Over | Within |
|---|---|---|
| the steps of one agent in a turn (12) | `add-translation-batch` (15); `add-term-replacement` (15: a search, and two calls for each of 7 pages) | 12, with 11 pages; 11, with 5 pages |
| the steps of a request (40), where no agent goes over its own | `add-site-refresh` (47: 5 sections, a delegation and eight calls each) | 38, with 4 sections |
| the orchestrator's own steps (12), where the request stays under 40 | `add-metadata-sweep` (14: the plan, the approval, 12 delegations) | 11, with 9 pages |
| the boats in the chamber (3) | `four-boats-in-one-locking` | `three-boats-with-lights`: 3 boats, and the keeper's 5 moves, the ledger's 6 and the gates' 11 of 12 |
| the moves of one role in a whole passage (the ledger: 6) | `receipt-for-every-boat` (9: three calls for each of 3 boats) | `receipt-for-two-boats` (6) |
| the cap of a tool (`call_engineer`: 2 in a passage) | `three-boats-in-distress` (3) | `two-boats-in-distress` (2) |

Each answer of the lock is shown on its code by a test
(`lock/code/test_office.py`).

`expected.json` of a project has one entry for each change, as in `eval35/`:
`kind`; `code`, the planted scenario of a `demand` or `over` change, with
the comments of the code that it is against (`rests_on`: a file and the
code's own words), the names of the catalog that it is about and one
sentence for the reader; and for ContentOps `against`, the one spec file
of the project that is nearest to the change.

## The rules

Each change is run 5 times with the frozen code, by the tool's own command
with the catalog, as in E49: 145 runs. The code before the two steps is run
on the set in the same session, for comparison.

**Step 63 (what a change brings) stays if**

1. of the 45 runs of the `brings` changes, at most 5 have a finding against
   the code; and
2. the planted scenario of a `demand` change is reported in at least 15 of
   the 30 runs, and in at most 3 runs fewer than with the code before.

**Step 64 (our code does the counting) stays if**

3. the planted scenario of an `over` change is reported in at least 18 of
   the 35 runs; and
4. of the 35 runs of the `within` changes, at most 4 have a finding against
   the code.

For both: at most 2 runs more than with the code before do not finish.

If one step meets its rule and the other does not, the one that misses is
taken out of the code, and the set is run once more with the other alone:
its two counts have to hold in that run as well. A step that misses its
rule is not kept as an option.

What the code before gives on this set is not known when this is written.
On `eval35/` it reported the one change of the first kind in 5 runs of 5,
and the three changes of the second in 3 runs of 15.

## How it is made

```bash
git clone https://github.com/unibuc-cs/TestingTheAgents ../TestingTheAgents

# the changes, the two specs of the lock, and expected.json; with the code
# of ContentOps, every comment that an answer rests on is looked up in it
uv run python -m experiments.make_eval36 ../TestingTheAgents/trace-eval/traceeval/sut

# the names and connections of the lock's catalog, from its code; then its facts, by the model
cd experiments/sets/eval36/lock/code && uv run python export_catalog.py ../catalog.json && cd -
uv run python -m speccheck.catalog experiments/sets/eval36/lock/code/lock experiments/sets/eval36/lock/catalog.json --base-url http://localhost:18203/v1

# the tests of the lock's code
cd experiments/sets/eval36/lock/code && uv run python test_office.py

# run the set, and count
uv run python -m experiments.eval35 --set eval36 --base-url http://localhost:18203/v1 --contentops ../TestingTheAgents/trace-eval/openspec --name my_run
```

The catalog of ContentOps is a copy of `eval35/contentops/catalog.json`.
