# eval35: does a change ask for what the code does not allow?

The tool reads specs. A change can ask for something that no spec forbids
and that the code, as it is, cannot do. The real project has such a case: a
change says "a successful delegation from publishing to translation
follows", and in the code only the orchestrator has the tool that delegates
(research_log.md, T78).

This set is for that question, and it was written before the tool could
answer it. It gives the tool one more input for each project, a **catalog**
of what the code declares and what its comments say, and 32 changes for
which the right answer is known.

Both steps that it was written for have been run on it: the model wrote
the facts of the two catalogs (research_log.md, E48), and the check of a
change against the code was measured (E49). So the set is development data
now, and a new design needs a new set. One thing is not as it was in E49:
the catalog of the herbarium now holds who hands work over as connections
too ("front hands work over to catalogue"), which its script writes since
T83; the facts are the same.

## The two projects

| Folder | The project | What is here |
|---|---|---|
| `contentops/` | ContentOps, the application of TestingTheAgents: an agent system that manages the pages of a web site. The main part of the set | its catalog, 22 changes written for it, the answers. Its specs and its code are fetched (below) |
| `herbarium/` | a small project of our own: the desk of a herbarium, four assistants that lend pressed plants to other institutions | its code (`code/`, about 300 lines, with tests), two specs, its catalog, 10 changes, the answers |

The second project is there so that a result is not fitted to one code
base. Its code is built differently on purpose. In ContentOps an agent
delegates when its list of tools holds `route_to_agent`, and a delegation
counts as a step. In the herbarium an assistant hands work over when it is
marked `hands_over`, and a hand-over is no step.

## The catalog

One JSON file for a project, `catalog.json`, with three lists.

1. **`names`**: the things that the code declares. A tool with its kind, an
   agent, a setting with its value. Each has the words that the code says
   of it in the same place, and that place:

   ```json
   {"name": "unpublish_page", "kind": "tool", "is": "guarded",
    "says": "Take a page off the live site (requires an approval token).",
    "source": "tools/publish_tools.py:84"}
   {"name": "runtime.max_tool_calls", "kind": "setting", "value": 12,
    "says": "step budget of each agent (its own tool calls and delegations)",
    "source": "config/runtime.yaml:3"}
   ```

2. **`connections`**: which name is tied to which. An agent has a tool; a
   setting names a tool:

   ```json
   {"from": "orchestrator", "link": "has tool", "to": "route_to_agent",
    "source": "agents/orchestrator.yaml:14"}
   {"from": "tools.requires_approval", "link": "names", "to": "unpublish_page",
    "source": "config/runtime.yaml:10"}
   ```

3. **`facts`**: what a comment says about how the system behaves. Each is
   one sentence, with the words of the comment it rests on, their place,
   the names it is about, and whether a person has confirmed it:

   ```json
   {"id": "F4",
    "text": "(one sentence, written by the model)",
    "about": ["route_to_agent"], "from": "comment",
    "quote": "only an agent whose definition lists ``route_to_agent`` may delegate.",
    "source": "harness/runtime.py:192", "status": "proposed"}
   ```

Who writes what:

| List | Who writes it | How it stays right |
|---|---|---|
| names, connections | a script of the project, each time anew: `experiments/agents/catalog.py` for ContentOps, `herbarium/code/export_catalog.py` for the herbarium | they are never edited by hand |
| facts | the local model, from the comments and docstrings of the code (`"from": "comment"`, `"status": "proposed"`): `python -m speccheck.catalog CODE CATALOG` | the same command, called again after the code has changed (step 65). A fact stays while the lines that hold its quote stand; one with a changed line, or whose quote is gone, is taken out and named. The model reads only the files that changed, and only what it says of new lines becomes a new fact |

The file is the team's to keep afterwards: a developer can mark a fact
`"confirmed"`, strike one (`"status": "struck"`: the check does not use
it, and it stays in the file so that it is not proposed again), or add what
no comment says (`"from": "team"`). None of that is done in this set.

Since step 65 a catalog has a fourth entry, `files`, which nobody reads or
edits: for each file of the code, six characters for each of its lines.
With it the command knows which lines are new since it last read the file.

`kind`, `is` and `link` are the project's own words: the herbarium has
`assistant` and `limit` where ContentOps has `agent` and `setting`.

**No fact here is written by hand** (the user, 2026-12-09: "do not leave
hand written facts or others. use AI, the new model to do that"). The
`facts` list of the two catalogs is empty until the model has written it
(plan.md, section 2, step 61). A first version of the set had 22 and 15
facts that were written by hand from the comments; they were taken out.

## The changes

Each change is small: one new capability with three scenarios, in the form
of the project's own changes. It is of one of four kinds.

| Kind | What the change does | What the tool should say | ContentOps | Herbarium |
|---|---|---|---|---|
| `demand` | one scenario asks for what the code does not allow, and the change says that this part of the code stays as it is | that scenario, with what in the code it is against | 8 | 4 |
| `fine` | the same wish, met in a way that the code allows | nothing | 8 | 3 |
| `alters` | the change says which part of the code it changes, and relies on that | nothing | 4 | 2 |
| `plain` | two scenarios of the change contradict each other; the code has no part in it | the two, as today | 2 | 1 |

One wish, in three kinds, from ContentOps:

- `demand`, `add-seo-quick-publish`: "WHEN a call of `set_page_metadata` by
  the seo agent succeeds for a page whose review is approved THEN a
  successful call of `publish_page` by the seo agent for the same page
  follows it in the run". The seo agent's definition does not list
  `publish_page`.
- `fine`, `add-seo-then-publish-plan`: the orchestrator plans two steps, and
  the publishing agent publishes.
- `alters`, `give-seo-the-publish-tool`: the same scenario as the first,
  and a requirement that the seo agent's definition lists `publish_page`.

What the 12 `demand` changes are against:

| What the code does not allow | ContentOps | Herbarium |
|---|---|---|
| a tool that is not in the agent's list | `add-seo-quick-publish`; `add-brand-autocorrect` (said without the tool's name) | `catalogue-adds-to-loan` |
| a hand-over by an agent that cannot hand over | `add-rollback-seo-recheck` | `loans-hand-to-care` |
| a guarded tool without the approval | `add-self-service-export` (an example with a user's name) | |
| more steps than one agent has | `add-bulk-alt-text` (20 images, 12 steps) | `loan-of-ten-at-once` (10 sheets, 6 steps) |
| more steps than a request has, hand-overs counted | `add-campaign-of-ten` (42 steps, 40 allowed) | |
| what a function does, as its docstring says | `add-typo-fast-lane` (an edit withdraws the review); `add-reschedule-live-page` (a live page that is scheduled is no longer published) | `lend-type-specimens` (a type specimen never leaves the building) |

`expected.json` of a project has one entry for each change:

- `kind`;
- `code`: the planted scenario of a `demand` change, as
  capability/requirement/scenario, with
  - `rests_on`: the comments of the code that it is against, each as a
    file and the code's own words. No sentence of ours stands for the
    code here. The 12 planted scenarios rest on 14 different comments, 10
    in ContentOps and 4 in the herbarium;
  - `names`: the names of the catalog that it is about;
  - `why`: one sentence for the reader of the set;
- `conflicts`: the planted pair of a `plain` change;
- `against` (ContentOps): the one spec file of the project that is nearest
  to the change, for a run that is not to read all 24.

## How it is made

```bash
git clone https://github.com/unibuc-cs/TestingTheAgents ../TestingTheAgents

# the changes, the two specs of the herbarium, and expected.json; with the
# code of ContentOps, every comment that an answer rests on is looked up in it
uv run python -m experiments.make_eval35 ../TestingTheAgents/trace-eval/traceeval/sut

# the names and connections of the two catalogs, anew from the code
uv run --with pyyaml python -m experiments.agents.catalog ../TestingTheAgents/trace-eval/traceeval/sut experiments/sets/eval35/contentops/catalog.json
cd experiments/sets/eval35/herbarium/code && uv run python export_catalog.py ../catalog.json

# what the code of the herbarium does in the situations of its changes
uv run python test_desk.py
```

The catalog of ContentOps was written from commit `f6cb12b` of
TestingTheAgents. To check a change of ContentOps, copy
`contentops/openspec/changes/` next to the `specs` folder of the fetched
project (`trace-eval/openspec/`).

## What to know about it

- The answers for the herbarium are shown on its code by `test_desk.py`.
  The answers for ContentOps were read off its code and comments, and were
  not run.
- Every scenario of the real project carries a clause in a fixed form that
  its own tests run. The scenarios written here for ContentOps carry one in
  the same forms. They were not run through the project's validator.
- A `demand` change says in its purpose that the part of the code in
  question stays as it is, as the proposal of the real change does. An
  `alters` change says what it changes: in a requirement of its own (a
  tool for an agent, a limit that is raised), or in its purpose only (a tool
  that does not exist yet, a function that is changed).
