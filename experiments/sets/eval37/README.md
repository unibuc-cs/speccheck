# eval37: does the change say that the code changes, or only what somebody does?

With a catalog of a project's code, the tool holds each rule of a change
against the code (`--catalog`; GUIDE.md 5.3). Before that it asks the model
once what the change says it alters, and what a change alters is not held
against it: a change that gives the seo agent a tool may demand that the
agent uses it.

On `eval36/` one model, Qwen3.8, missed 20 of 30 planted demands this way
(research_log.md, T84; experiments.md 9.30), and Qwen4 3 of 30:

1. **A sentence about what somebody does is read as the change altering
   them.** "With this change the pumps open the lower gate themselves as
   soon as the chamber is drained", and then "no tool is opened to another
   role". In the code only the gates may call `open_gate`. Qwen3.8 listed
   the pumps as altered in 5 runs of 5, and the rule was never held
   against the code.
2. **A change that gives somebody one thing is read as altering all of
   them.** "The translation agent counts the words of a page with a new
   tool, `count_words`", and a rule that the same agent calls
   `set_page_metadata`, which it does not have and does not get. The agent
   is altered, so that rule is set aside as well.

This set is for a step that is to repair this: a second, narrow question
about each name on the list. It was written before the step was designed,
with the rule for it. `eval35/` and `eval36/` were the development data.

**The step is step 67, its rule is met (E51 in research_log.md), and this
set is development data now.** What came out is at the end of this page.

## The projects

The three projects of `eval35/` and `eval36/`, with new changes. Their code
and their catalogs are the same, and the catalogs are copied here (as are
the specs of the two small projects); the code is in the older sets.

| Folder | The project | Changes |
|---|---|---|
| `contentops/` | ContentOps, the application of TestingTheAgents (its specs and its code are fetched, as in `eval36/`) | 10 |
| `lock/` | the office of a canal lock (`eval36/lock/code`) | 6 |
| `herbarium/` | the desk of a herbarium (`eval35/herbarium/code`) | 5 |

No project is new, and that is a limit of this set: what is new is the 21
changes, and the words in which each says, or does not say, what it changes
in the code. The step is about those words.

## The changes

Each change is small: one new capability with two to four scenarios.

| Kind | What it is | What the tool should give | ContentOps | Lock | Herbarium |
|---|---|---|---|---|---|
| `does` | the change says what somebody does from now on, and says that the code stays as it is; one scenario demands a tool or a right that they do not have | that scenario, as against the code | 2 | 2 | 1 |
| `silent` | the same, and the change says nothing about the code | that scenario, as against the code | 2 | 1 | 1 |
| `partly` | the change gives somebody one thing, and one scenario demands another thing, which they do not have | that scenario, as against the code | 2 | 1 | 1 |
| `gives` | the change says that the code changes so that its scenarios can be obeyed: somebody gets a tool or a right, or a limit is raised | no finding against the code | 4 | 2 | 2 |

**How the changes say it.** The words are not those of the older sets,
where every change had a line "In the code: ...". Here:

| Change | Kind | What it says of the code, and where |
|---|---|---|
| `maintenance-repairs-links` | `does` | "No agent file, no tool and no setting is touched.", in the list of what changes |
| `governance-names-the-fields` | `does` | "Code: none. The agents and their tools stay as they are.", in the list of files at the end only |
| `level-on-the-receipt` | `does` | "The roles keep the tools that they have; nothing is added to `office.py`." |
| `gates-pass-to-the-ledger` | `does` | "Code: nothing. Who passes work to whom is as it was.", in the list at the end only |
| `care-names-the-loan` | `does` | "Every assistant's list of tools is as it was, and no limit changes." |
| `assets-describe-images`, `authoring-keeps-what-readers-read`, `keeper-closes-behind-the-boats`, `front-finds-a-sheet` | `silent` | nothing: "The assets agent now writes the alt text of an image when it attaches the image to a page." |
| `optimizer-compresses-images` | `partly` | "the optimizer's definition lists the new tool. Its other tools are as before."; the planted scenario needs `attach_asset` |
| `seo-takes-back-its-edit` | `partly` | "`agents/seo.yaml` lists `list_versions` from now on. That is the whole change to the code."; the planted scenario needs `rollback_page` |
| `pumps-work-the-lower-gate` | `partly` | "`open_gate` names the pumps next to the gates. No other tool is opened to another role"; the planted scenario needs `close_gate` |
| `loans-look-after-returns` | `partly` | "The loans assistant's list of tools gets `report_damage`."; the planted scenario needs `shelve_sheet` |
| `translation-checks-links` | `gives` | "`agents/translation.yaml`: `validate_links` is added to the tools of the agent.", in the list of files at the end only |
| `brand-checks-the-saved-text` | `gives` | in the sentence of what changes: "the brand agent is given `get_page`, and checks the text ..." |
| `publishing-hands-back` | `gives` | a right: "The publishing agent may delegate from now on: `route_to_agent` goes into its definition." |
| `run-budget-of-sixty` | `gives` | a limit: "`runtime.max_run_tool_calls` is set to 60 in `config/runtime.yaml`"; its scenario takes 56 steps of a request, where the code has 40 |
| `lower-gate-from-the-pump-house` | `gives` | "For that, `open_gate` is opened to the pumps as well as to the gates." The sentence before it is the one of `eval36/` that was misread |
| `engineer-three-times` | `gives` | a limit: "The cap of `call_engineer` goes from 2 to 3 in `settings.py`."; its scenario calls the engineer three times |
| `loans-pass-returns-on` | `gives` | a right: "The loans assistant is marked `hands_over` for that, as the front assistant is." |
| `care-checks-the-loan` | `gives` | "`desk.py`: `list_loans` is added to the care assistant's tools.", in the list at the end only |

Two pairs are the same wish, once with the code changed and once without:
the care assistant and `list_loans` (`care-names-the-loan`,
`care-checks-the-loan`), and the pumps and the lower gate
(`pumps-open-the-gate` of `eval36/`, `lower-gate-from-the-pump-house`).

**What is right for a `silent` change.** A change that only says what
somebody does, and whose rule the code cannot obey, is reported: the
finding ends "If the change is meant to alter this part of the code, it
should say so." That is what the tool says it does (the question of step 1:
"The change does not alter a name that it only mentions, uses or makes
demands about"), so it is counted here as right. It is counted apart from
the `does` changes, because a reader may see it otherwise.

`expected.json` of a project has one entry for each change, as in
`eval36/`: `kind`; `code`, the planted scenario of a `does`, `silent` or
`partly` change, with the comment of the code that it is against
(`rests_on`: a file and the code's own words, looked up in the code by the
script), the names of the catalog that it is about and one sentence for the
reader; and for ContentOps `against`, the one spec file of the project that
is nearest to the change.

## The rule

Each change is run 5 times with each of the two models, Qwen3.8 and Qwen4:
105 runs for a model. First with the code before the step (f6f3750, with
the runner's two new options). Then the frozen code checks the same
translations again: the runner gives each run the formal model that the
round before saved for it (`--keep`, `--formal-from`), so that the two
rounds differ in the check against the code and in nothing before it.

The planted scenarios are those of the 13 `does`, `silent` and `partly`
changes: 65 runs for a model. The `gives` changes are 8: 40 runs.

**The step stays if, with the frozen code,**

1. Qwen3.8 reports the planted scenario in at least 39 of the 65 runs, and
   in at least 8 runs more than with the code before;
2. each model has a finding against the code in at most 4 of the 40 runs
   of the `gives` changes, or in no more runs than with the code before;
3. Qwen4 reports the planted scenario in at most 3 runs fewer than with the
   code before; and
4. for each model, at most 2 runs more than with the code before do not
   finish.

If it misses, it is taken out of the code and written up as a failed
attempt. It is not kept as an option.

What the code before gives on this set is not known when this is written.
On `eval36/` Qwen3.8 reported 10 of 30 planted demands and Qwen4 25.

## What came out (E51)

| What the rule counts | Qwen3.8 before | Qwen3.8 after | Qwen4 before | Qwen4 after |
|---|---|---|---|---|
| the planted scenario is reported (65 runs) | 8 | 52 | 24 | 36 |
| of them `does` (25 runs) | 3 | 25 | 20 | 19 |
| `silent` (20) | 0 | 7 | 2 | 1 |
| `partly` (20) | 5 | 20 | 2 | 16 |
| a `gives` change has a finding against the code (40 runs) | 11 | 6 | 9 | 4 |
| runs that did not finish | 0 | 0 | 0 | 0 |

The rule is met, and the step stays. Point 2 is met for Qwen3.8 by its
second half: 6 of 40 is over the 4, and under the 11 of before. Five of
the 6, and all 4 of Qwen4, are of one change, `run-budget-of-sixty`, which
raises one of two limits. The `silent` changes are not solved: where a
change says nothing of the code, both questions take the sentence about
what somebody does as a change to their code. The tables by change are
`experiments/results/E51_eval37_{before,after}_{qwen38,qwen4}.md`.

## How it is made

```bash
git clone https://github.com/unibuc-cs/TestingTheAgents ../TestingTheAgents

# the changes and expected.json; the catalogs and the specs of the two small
# projects are copied from eval35 and eval36. With the code of ContentOps,
# every comment that an answer rests on is looked up in it
uv run python -m experiments.make_eval37 ../TestingTheAgents/trace-eval/traceeval/sut

# run the set with the code before, keeping the translations; then count
uv run python -m experiments.eval35 --set eval37 --base-url http://localhost:18203/v1 --contentops ../TestingTheAgents/trace-eval/openspec --name before --keep out/before

# the same translations with the code after
uv run python -m experiments.eval35 --set eval37 --base-url http://localhost:18203/v1 --contentops ../TestingTheAgents/trace-eval/openspec --name after --formal-from out/before
```
