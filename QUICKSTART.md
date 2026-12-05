# speccheck: from a clone to a report on your own specs

This page is for somebody who wants to try the tool. Steps 1 and 2 take ten
minutes and need no GPU. From step 3 on you need a language model on a
server. What the tool does is in [README.md](README.md).

## 1. Install

You need git and [uv](https://docs.astral.sh/uv/). uv fetches the two
libraries that the tool uses, the Z3 solver and the OpenAI client, and
Python itself if yours is older than 3.12.

```
git clone https://github.com/unibuc-cs/spelcheck
cd spelcheck
uv sync
uv run python -m pytest tests -q
```

The last command must end with `164 passed`. The tests need no model.

If `uv sync` stops with a "hardlink" error on Windows, set
`UV_LINK_MODE=copy` and run it again.

## 2. See it work, without a model

The tool works in two halves. A model writes every requirement as a
formula, and the Z3 solver then proves what is wrong with the formulas. For
some specs the formulas are saved in the repository (`formal.json`), so the
second half can be run alone.

**A spec of five lines** (`specs/order/requirements.md`). Its rule R2 says
"when stock is unavailable, backorder the order", and its rule R3 says
"never backorder":

```
uv run python -m speccheck specs/order/requirements.md --formal specs/order/formal.json --out out/order
```

It prints the report and writes it to `out/order/report.md`. The report
begins:

```
5 requirements analysed: 2 conflict(s), 1 gap(s), 0 ambiguity(ies).

## 1. Conflict

*Proven:* Requirements R2, R3 cannot all be obeyed in this situation:
- FALSE: inventory_available (The inventory for the ordered items is available.)
- TRUE: order_submitted (An order has been submitted by a customer.)
```

Without a model a finding is these proven lines only. With a model it also
has a paragraph in plain words and two choices, "A) keep as-is" and
"B) change" (README.md, "A worked example").

**A change to an OpenSpec project** (`specs/auth_change/openspec`). The
specs lock an account after five failed logins, and the change adds
"administrators are never locked out":

```
uv run python -m speccheck --change specs/auth_change/openspec/changes/admin-never-locked --formal specs/auth_change/formal.json --out out/auth
```

The report shows what the change breaks: `Requirements R3, R5 cannot all be
obeyed`, for an administrator with five failed logins.

**A real project.** [experiments/TestingAgents/](experiments/TestingAgents/)
holds the check of the four changes of
[TestingTheAgents](https://github.com/unibuc-cs/TestingTheAgents), a
project with 33 spec files: the reports as the model worded them, and what
the model answered. Its README says what was found and what was not.

## 3. Connect a model

Every number in this repository was measured with one model,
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
| `--max-model-len 32768` | the first request for a document, the one that lists its rules, may get an answer of 24,576 tokens. A server with a shorter window refuses it |
| `enable_thinking: false` | the model answers at once. With thinking on, one request took nearly two minutes |
| `--max-num-seqs 128` | with vLLM's default the server did not start for this model |
| `--data-parallel-size 2` (add it for two GPUs) | one copy of the model on each GPU |

The script that we run on our cluster, with three more settings that only
our machine needs, is `experiments/slurm/serve.sbatch`.

Then tell the tool where the server is. The key is read from
`OPENAI_API_KEY`; a server that was started without a key accepts any
value.

```
export OPENAI_API_KEY=<the key of your server>        # PowerShell: $env:OPENAI_API_KEY = "<the key>"
uv run python -m speccheck specs/order/requirements.md --base-url http://localhost:18200/v1 --out out/order_model
```

This takes about a minute and gives the findings of step 2 with their
wording. The report says a little more than that of step 2: it has a
scenario, which needs the model, and it marks the second conflict, R1
against R5, as doubtful (README.md, "A worked example").

**Without a GPU: a hosted model of OpenAI.** Write your key into a file
named `.env` in the folder of the clone. Git ignores that file.

```
OPENAI_API_KEY=sk-...
```

Then give the address of OpenAI and the name of a model:

```
uv run --env-file .env python -m speccheck specs/order/requirements.md --base-url https://api.openai.com/v1 --model gpt-6-luna --out out/order_openai
```

Five things to know before you do:

- The text of the spec goes to OpenAI, and the run is billed to your key.
  The account needs credits: without them ours was stopped after 50
  requests, which is less than this spec of five rules takes.
- The model is asked not to think, as our server is set. `--reasoning low`
  (or `medium`, `high`) lets it think before each answer, which is slower
  and dearer. By OpenAI's pages some models always think, `gpt-6.2-sol`
  among them.
- A hosted model may refuse a setting that our server takes: a temperature
  that the tool chooses, several answers to one request. The tool then
  says so and goes on without that setting. `gpt-6-luna` refused none of
  these.
- Give `--env-file .env` only with this address: the key in the file goes
  to whatever server `--base-url` names.
- Every number in this repository was measured with Qwen, none with a
  hosted model. This command has not yet run to its end: `gpt-6-luna`
  answered the first 22 requests as it should, and then the account's
  limit stopped the run. The whole way was tried with our own model behind
  a server that refuses requests as OpenAI does, and gave the same two
  conflicts and the same gap for this spec.

**Another server or another model.** The tool needs the OpenAI chat API
with two things: an answer that is held to a JSON schema (`response_format`
of type `json_schema`), and several answers to one request (`n`). Our
experiments ran on vLLM only. Two other models were tried with nothing
changed for them, and found far fewer of the planted contradictions (29 and
90 of 162, where Qwen finds 147). So a test with another model tests that
model as well.

## 4. Check your own specs

**One spec file**, Markdown or plain text. The requirements are in Kiro's
form ("WHEN ... THE System SHALL ...") or in OpenSpec's
(`### Requirement` and `#### Scenario`):

```
uv run python -m speccheck path/to/spec.md --base-url http://localhost:18200/v1 --out out/myspec
```

**A change of an OpenSpec project**, checked against the specs that exist
(`openspec/specs/<capability>/spec.md`):

```
uv run python -m speccheck --change path/to/openspec/changes/<name> --base-url http://localhost:18200/v1 --out out/<name>
```

**Specs about an agent that calls tools** have three options:

| Option | What it says |
|---|---|
| `--whole-run` | the rules are about a whole run, in which several things happen: "WHEN a call of `ship_parcel` succeeds in a run with a plan THEN an earlier `request_signoff` was approved". Two rules that react to two different calls can then clash, and that conflict is not marked doubtful |
| `--examples PATTERN` | a scenario whose text (its name and the lines below it) matches this regular expression is one concrete case, not a rule for all cases. A conflict in a situation that says more than one of its examples does is marked doubtful |
| `--against PATTERN` | check the change only against the spec files whose name matches, besides the files it touches |

The real project of step 2, checked from scratch. In its specs an example
is a scenario with the line `use: scenario`, and the spec files of the
application are named `fs-*`:

```
git clone https://github.com/unibuc-cs/TestingTheAgents ../TestingTheAgents
uv run python -m speccheck --change ../TestingTheAgents/trace-eval/openspec/changes/add-instant-bulk-takedown-workflow --whole-run --examples "^use: scenario$" --against "fs-*" --base-url http://localhost:18200/v1 --out out/bulk
```

What this command gave us is in `experiments/TestingAgents/`, so you can
set your report next to ours.

**How long it takes.** A spec of 5 rules: about a minute. A change to a
small project about an agent, 9 rules: under five minutes. A spec of 100
requirements: about 10 minutes. The change above: 43 minutes on two GPUs.
A project with more than 100 scenarios does not fit into one request, so
its change is checked in parts, one document for each spec file, and the
report says in how many of them a finding came up. One spec file may have
about 140 requirements (`READ_MAX_TOKENS` in `speccheck/formalize.py`).

## 5. Read the report

Everything is in the folder given with `--out`: `report.md` to read,
`findings.json` with the same findings as data, and `formal.json` with the
formulas (for a project in parts, `parts/`). README.md lists every file
("Run it").

The title of a finding says how far to trust it:

| In the title | Meaning |
|---|---|
| no remark | proven from the rules alone. Wrong only if a rule was written as the wrong formula |
| `if the assumed facts hold` | proven with a fact that the model added, such as "access cannot be both granted and denied". The report quotes the fact: judge it |
| `doubtful: ...` | proven, but probably not real. The report says why |
| `found in 18 of 24 parts` | for a project in parts: in how many documents it came up. The higher, the better |
| `Not checked` | the requirement could not be written as a formula, so nothing was looked for |

The full table, with real titles, is in README.md ("How sure is a
finding").

Two things to know before you judge a report:

- **Two runs give two reports.** The model's answers vary, so most findings
  come back in a second run and some do not. Run a check twice if a finding
  matters.
- **A finding is a proof about the formulas.** When one looks wrong, open
  `formal.json` and read how its rules were translated.

What the tool does not find is listed in [experiments.md](experiments.md),
section 9, each with an example.

## 6. What helps us

For each check you make: the folder given with `--out`, the command, and
for the findings you read, one word each: a real problem, a false alarm, or
unclear. A real problem that the report does not show is worth even more.
