# speccheck: from a clone to a report on your own specs

For what the tool is and how it works, see [README.md](README.md).

## 1. Install

You need git and [uv](https://docs.astral.sh/uv/). uv fetches the two
libraries the tool uses, the Z3 solver and the OpenAI client. It also fetches
Python itself if yours is older than 3.12.

```
git clone https://github.com/unibuc-cs/speccheck
cd speccheck
uv sync
uv run python -m pytest tests -q
```

The last command must end with `225 passed`. The tests don't need a model.

If `uv sync` stops with a "hardlink" error on Windows, set
`UV_LINK_MODE=copy` and run it again.

## 2. See it work, without a model

The tool works in three stages (README.md). A model writes every
requirement as a formula, the Z3 solver proves what's wrong with the
formulas, and the model puts the result into words. For some specs we saved
the formulas in the repository (`formal.json`), so you can run the solver
alone.

**A sample spec of five lines** (`specs/order/requirements.md`). Its rule R2 says
"when stock is unavailable, backorder the order", and R3 says
"never backorder":

```
uv run python -m speccheck specs/order/requirements.md --formal specs/order/formal.json --out out/order
```

It prints the report and writes it to `out/order/report.md`. The report
begins:

```
5 requirements analysed: 2 conflict(s) (1 doubtful), 1 gap(s), 0 ambiguity(ies).

## 1. Conflict

*Proven:* Requirements R2, R3 cannot all be obeyed in this situation:
- FALSE: inventory_available (The inventory for the submitted order is available.)
- TRUE: order_submitted (An order has been submitted by a customer.)
```

Without a model, a finding is just these proven lines. With a model, it also
gets a paragraph in plain words and two choices, "A) keep as-is" and
"B) change" (README.md, "A worked example").

**A change to an OpenSpec project** (`specs/auth_change/openspec`). The
specs lock an account after five failed logins, and the change adds
"administrators are never locked out":

```
uv run python -m speccheck --change specs/auth_change/openspec/changes/admin-never-locked --formal specs/auth_change/formal.json --out out/auth
```

The report shows what the change breaks: `Requirements R3, R5 cannot all be
obeyed`, for an administrator with five failed logins. Each scenario of the
project is one rule with a label, and the table at the end of the report
tells you which scenarios R3 and R5 are.

**A real project.** [experiments/TestingAgents/](experiments/TestingAgents/)
holds our check of the four changes of
[TestingTheAgents](https://github.com/unibuc-cs/TestingTheAgents), a
project with 33 spec files. You'll find the reports as the model worded
them, and what the model answered. Its README says what was found and what
wasn't.

## 3. Connect a model

We measured nearly every number in this repository with one model,
**Qwen3.8-27B-FP8**, served by [vLLM](https://docs.vllm.ai) 0.31 on H100
GPUs. One GPU is enough for a spec, and two are better for a large project.
This is how we start it:

```
vllm serve Qwen/Qwen3.8-27B-FP8 --port 18200 \
    --max-model-len 32768 --max-num-seqs 128 \
    --reasoning-parser qwen3 --default-chat-template-kwargs '{"enable_thinking": false}' \
    --limit-mm-per-prompt '{"image": 0, "video": 0}' --enable-prefix-caching
```

| Setting | Why |
|---|---|
| `--max-model-len 32768` | the first request for a document, the one that lists its rules, asks for an answer of up to 24,576 tokens. A server with a shorter window refuses it. A document of more than about 7,500 tokens, some 95 scenarios, needs more: `65536` works with this model (experiments.md 9.43) |
| `enable_thinking: false` | the model answers straight away. With thinking on, one request took nearly two minutes |
| `--max-num-seqs 128` | with vLLM's default, the server didn't start for this model |
| `--data-parallel-size 2` (add it for two GPUs) | one copy of the model on each GPU |

The server is ready when `curl http://localhost:18200/v1/models` answers
with the model's name. Then tell the tool where the server is:

```
uv run python -m speccheck specs/order/requirements.md --base-url http://localhost:18200/v1 --out out/order_model
```

The server above has no key, so there's nothing else to set. If yours has
one, put it in `OPENAI_API_KEY` first: `export OPENAI_API_KEY=<the key>`,
or in PowerShell `$env:OPENAI_API_KEY = "<the key>"`.

This takes one to two minutes. The report has the findings from step 2, now
in plain words, plus one more scenario (README.md, "A worked example").

**Without a GPU: a hosted OpenAI model.** Put your key in a file named
`.env` in the clone's folder. Git ignores that file.

```
OPENAI_API_KEY=sk-...
```

Then give OpenAI's address and the name of a model:

```
uv run --env-file .env python -m speccheck specs/order/requirements.md --base-url https://api.openai.com/v1 --model gpt-6-luna --out out/order_openai
```

- The text of your spec goes to OpenAI, and the run is billed to your key.
- The tool asks the model not to think, to match how our server is set up.
  `--reasoning low` (or `medium`, `high`) lets it think before each answer.
- Only give `--env-file .env` with this address. The key in the file goes
  to whatever server `--base-url` names.
- We only checked that the connection works. No number in this repository
  comes from a hosted model.

**Another server or another model.** The tool needs the OpenAI chat API
with two features: answers held to a JSON schema (`response_format` of type
`json_schema`), and several answers to one request (`n`). We wrote the
prompts with Qwen3.8, so a test with another model tests that model too.

## 4. Check your own specs

**One spec file**, Markdown or plain text. The requirements can be in Kiro's
form ("WHEN ... THE System SHALL ...") or in OpenSpec's
(`### Requirement` and `#### Scenario`). The tool reads other forms too, since
the model lists the requirements it finds, but we only measured these two:

```
uv run python -m speccheck path/to/spec.md --base-url http://localhost:18200/v1 --out out/myspec
```

**A change to an OpenSpec project**, checked against the specs that exist
(`openspec/specs/<capability>/spec.md`):

```
uv run python -m speccheck --change path/to/openspec/changes/<name> --base-url http://localhost:18200/v1 --out out/<name>
```

**Three more options.** The first two are for specs about an agent that
calls tools, and the third is for any large project. The examples come from
a small test project, a dispatcher that ships parcels.

**`--whole-run`: use it when the rules talk about a whole run of the
agent.** Two rules of the dispatcher:

```
- **WHEN** a call of `ship_parcel` succeeds in a run with a plan
- **THEN** an earlier call of `request_signoff` in the run was approved

- **WHEN** an express request is handled in a run
- **THEN** `request_signoff` is not called in the run
```

An express request that ships a parcel in a run with a plan can't obey
both. The first rule wants a sign-off, and the second forbids asking for
one. Without the option, the tool reads a spec as rules about one moment.
These two rules react to two different things, a call that succeeds and a
request that's handled, and two things seldom happen at the very same
moment. So the tool finds the contradiction but marks it `doubtful: needs
two events at the same moment`. With `--whole-run`, it knows both happen
in one run, and it reports the contradiction as a real one.

**`--examples PATTERN`: use it when some scenarios are examples.** Two
scenarios of the dispatcher, shortened:

```
#### Scenario: Example: the parcel was never delivered
- **WHEN** the same request runs while k7 is still in the warehouse
- **THEN** `book_return` is never called

#### Scenario: Example: the customer cancels
- **WHEN** the same request runs and the customer cancels the return
- **THEN** `book_return` is called once
```

Each describes one case, and both are right. But the tool reads every
scenario as a rule for all cases, and as rules these two contradict each
other. When the parcel is in the warehouse and the customer cancels,
`book_return` would have to be called both never and once. The option tells
the tool which scenarios are examples. PATTERN is a regular expression, and
a scenario counts as an example when its name or a line under it matches.
Here the names begin with "Example:", so the option is
`--examples "^Example:"`. The tool then marks the contradiction above
`doubtful: the situation says more than the example does`. An example that
breaks a rule on its own is still reported as real. One where a parcel is
shipped and nobody signed off, for instance, breaks the first rule above.

**`--against PATTERN`: use it when part of the project has nothing to do
with the change.** Normally a change is checked against every spec of the
project. With `--against "billing-*"`, it's checked only against the specs
whose folder name begins with `billing-` (`openspec/specs/billing-.../spec.md`),
and against those the change itself alters. The run is shorter. This
pattern is a file-name pattern with `*`, not a regular expression.

The last two options only work with `--change`. GUIDE.md 5.1 explains the
first two, and 5.2 explains `--against`.

**A large project.** When the specs have more than 100 scenarios, the tool
checks a change in parts on its own, with no option needed. Each part is one
spec file plus the files the change touches (GUIDE.md 5.2). A finding then
says in how many parts it came up. A part can hold about 140 rules. More
don't fit into the model's first answer. The solver takes 4 parts at a
time, and `--jobs N` changes that (commands.md, section 7).

**All three on a real project, with its code.**
[TestingTheAgents](https://github.com/unibuc-cs/TestingTheAgents) is the
project from step 2: an agent system that manages the pages of a web site.
An orchestrator hands each request to a specialist, and a page only goes
live after a review. Its folder `trace-eval/openspec` holds 33 specs and
four changes that its authors wrote. One of the changes, an emergency
workflow that takes down up to 60 pages at once, can't be built as written,
and the authors explain why in the project (`changes/README.md`). So this is
a check with a known answer.

The command below checks that change. Its options are set for this
project:

- `--whole-run`, because the rules are about runs of the agents: "WHEN a
  call of `unpublish_page` succeeds in a run with a plan THEN an earlier
  `request_approval` in the run was approved".
- `--examples "^use: scenario$"`, because in these specs an example is a
  scenario with the line `use: scenario` under it.
- `--against "fs-*"`, because 24 of the specs describe the application and
  are named `fs-*`. The other 9 describe the test harness.
- `--catalog experiments/TestingAgents/catalog.json`, to hold the change
  against the application's code too. The catalog is one JSON file: the
  agents, tools and settings the code declares, how they're connected, and
  what its comments say about how the system behaves. A model wrote it from
  the project's code, and we saved it with our result. commands.md,
  section 7, shows how to make one.

First fetch the project next to your clone, then check the change:

```
git clone https://github.com/unibuc-cs/TestingTheAgents ../TestingTheAgents
uv run python -m speccheck --change ../TestingTheAgents/trace-eval/openspec/changes/add-instant-bulk-takedown-workflow --whole-run --examples "^use: scenario$" --against "fs-*" --catalog experiments/TestingAgents/catalog.json --base-url http://localhost:18200/v1 --out out/bulk
```

What this command gave us, finding by finding, is in
`experiments/TestingAgents/`. Its README says which finding is which of the
authors' reasons. Put your report next to ours. Yours won't match it to the
letter: two runs give two reports (step 5).

**How long it takes.** A spec of 5 rules: one to two minutes. A change to a
small project about an agent, 9 rules: under five minutes. A spec of 100
requirements: about 10 minutes. The change above: 54 minutes on two GPUs,
with the check against the code.

The tool asks every question 8 times. With `--samples 4`, the model writes
about half as many tokens, and a check takes about a third less time. On our
test sets it found about as much of what we planted. But it reported more
false conflicts on real specs, and more rules as ambiguous (experiments.md
10.7).

## 5. Read the report

Everything is in the folder you gave with `--out`:

- `report.md`, the one to read
- `findings.json`, the same findings as data
- `formal.json`, the formulas (for a project in parts, `parts/`)
- `usage.json`, what the check asked of the model: the requests, the tokens
  and the seconds

README.md lists every file ("Run it").

The title of a finding tells you how far to trust it:

| In the title | Meaning |
|---|---|
| no remark | proven from the rules alone. It's wrong only if a rule was written as the wrong formula |
| `if the assumed facts hold` | proven with a fact that the model added, such as "access cannot be both granted and denied". The report quotes the fact, so you can judge it |
| `doubtful: ...` | proven, but probably not real. The report says why |
| `found in 18 of 24 parts` | for a project in parts: in how many parts it came up. The higher, the better |
| `Not checked` | the requirement couldn't be written as a formula, so nothing was looked for |

The full table, with real titles, is in README.md ("How sure is a
finding").

Two things to know before you judge a report:

- **Two runs give two reports.** The model's answers vary, so most findings
  come back in a second run, and some don't. If a finding matters, run the
  check twice.
- **A finding is a proof about the formulas.** When one looks wrong, open
  `formal.json` and see how its rules were translated.

What the tool doesn't find is listed in [experiments.md](experiments.md),
section 9, each with an example.

## 6. What helps us

Open an issue on the repository,
[github.com/unibuc-cs/speccheck/issues](https://github.com/unibuc-cs/speccheck/issues),
one for each check you run, with:

- the command;
- for each finding you read, one word: a real problem, a false alarm, or
  unclear;
- any real problem the report doesn't show, which is worth even more;
- the folder you gave with `--out`, zipped, but only if your spec may be
  public. An issue is public, and that folder holds the text of the spec.
  Without the folder, your notes above still help on their own.
