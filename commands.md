# speccheck: the commands on one page

Every command is run from the project folder, inside its `.venv`. How to
read a report is in [README.md](README.md).

## 1. Set up (once)

```
uv sync                      # on a "hardlink" error: set UV_LINK_MODE=copy and retry
python -m pytest tests       # 158 tests, no LLM
```

## 2. Try it without a GPU

The solver alone, on a formal model that is saved in the repository. The
report has the proven findings, without wording and without scenarios.

```
python -m speccheck specs/order/requirements.md --formal specs/order/formal.json --out out
python -m speccheck --change specs/auth_change/openspec/changes/admin-never-locked --formal specs/auth_change/formal.json --out out
python -m speccheck --change experiments/sets/eval20/parcels_cross/openspec/changes/add-express-shipping --examples "^Example:" --formal experiments/examples/parcels_cross/formal.json --out out     # a spec about the runs of an agent, with examples
python -m speccheck --change experiments/sets/eval22/hotel_chain/openspec/changes/add-late-arrivals --examples "^Example:" --formal experiments/examples/hotel_chain/formal.json --out out     # a contradiction that is a chain of three rules
python -m speccheck --change experiments/sets/eval33/mint_sum/openspec/changes/add-assayed-batches --examples "^Example:" --formal experiments/examples/mint_sum/formal.json --out out     # numbers that do not fit
```

## 3. Start the model

Any OpenAI-compatible server will do. Ours is vLLM with Qwen3.8-27B-FP8.

**On the cluster, through the queue** (2 GPUs, port 18200):

```
scp experiments/slurm/serve.sbatch <user>@hpc-ctrl01.acc-ub.local:speccheck/     # once
ssh <user>@hpc-ctrl01.acc-ub.local
cd ~/speccheck && sbatch --time=00:30:00 serve.sbatch      # ready in about 3 minutes
squeue -u $USER                                            # the job and its number
```

**On a machine with free GPUs, without a queue** (port 18300):

```
nvidia-smi                                                 # use only GPUs that are free
mkdir -p ~/speccheck && cd ~/speccheck                     # serve_direct.sh copied here
GPUS=0,1 nohup bash serve_direct.sh > serve_direct.log 2>&1 &
```

**Then, on your own machine:** forward the port and set the key.

```
ssh -N -L 18200:hpc-nodegpu01:18200 <user>@hpc-ctrl01.acc-ub.local     # the cluster
ssh -N -L 18300:127.0.0.1:18300 <user>@<machine>                       # the other machine
export OPENAI_API_KEY=<content of ~/speccheck/api_key>                 # api_key_18300 for port 18300
```

In PowerShell the last line is `$env:OPENAI_API_KEY = "<the key>"`.

## 4. Check a spec

```
python -m speccheck path/to/spec.md --base-url http://localhost:18200/v1
python -m speccheck path/to/spec.md --base-url http://localhost:18200/v1 --symbol-sets 3     # each finding says with how many of 3 symbol sets it was found
python -m speccheck path/to/spec.md --base-url http://localhost:18200/v1 --out some/folder   # the default is the folder of the spec
```

The spec is Markdown or plain text, in Kiro's EARS form ("WHEN ... THE
System SHALL ...") or in OpenSpec's (`### Requirement` / `#### Scenario`).

## 5. Check an OpenSpec change

```
python -m speccheck --change path/to/openspec/changes/<name> --base-url http://localhost:18200/v1
python -m speccheck --change path/to/openspec/changes/<name> --base-url http://localhost:18200/v1 --incremental
```

The first is the full run: all the specs with the change applied. The second
is cheaper and finds a little less. It formalizes the specs once, keeps them
in `openspec/.speccheck/base.json`, and formalizes only the new scenarios of
each change. It cannot be combined with `--symbol-sets`, `--second-base-url`,
`--review` or `--against`.

**Specs about the runs of an agent.** For an assistant that calls tools, with
rules about what a whole run may contain ("WHEN a call of `ship_parcel`
succeeds in a run with a plan THEN an earlier `request_signoff` was
approved"):

```
python -m speccheck --change path/to/openspec/changes/<name> --base-url http://localhost:18200/v1 --whole-run --examples "^Example:"
python -m speccheck --change path/to/openspec/changes/<name> --base-url http://localhost:18200/v1 --whole-run --against "billing-*"
```

| Option | What it does |
|---|---|
| `--whole-run` | a situation is a whole run, in which several things happen: two rules that react to two different calls can clash, and that conflict is not marked doubtful |
| `--examples PATTERN` | a scenario whose text (its name and the lines below it) matches this regular expression is one concrete case, not a rule; a conflict in a situation that says more than one of its examples does is marked doubtful |
| `--against PATTERN` | check the change only against the spec files whose name matches, besides the files it touches |

**A large project.** When the specs have more than 100 scenarios, the change
is checked in parts, without an option: one document for each spec file that
the change does not touch, holding that file and the files of the change. The
parts are formalized at the same time and give one report, in which a finding
among the rules of the change says in how many parts it was found, and what
is not doubtful comes first. Not with `--symbol-sets`, `--second-base-url` or
`--review`. `--incremental` does not split a project: its saved model holds
all the specs, which must fit one document.

## 6. What comes out

`report.md`, `findings.json` and `formal.json`, next to the spec or in
`--out`. README.md lists every file that can be written ("Run it").

To run the solver again after editing `formal.json` by hand (to remove a
wrong assumed fact, for example):

```
python -m speccheck path/to/spec.md --formal path/to/formal.json
python -m speccheck --change path/to/openspec/changes/<name> --formal out/parts/formal_*.json --out out     # a large project: the models of all its parts
```

## 7. Other options

| Option | What it does |
|---|---|
| `--samples N` | answers drawn for each rule and for the assumed facts (default 8) |
| `--temperature T` | variety of those answers (default 0.7) |
| `--model NAME` | the model to ask (default: the one the server offers) |
| `--second-base-url URL` | a second model translates every rule again; finds more ambiguities |
| `--review` | also let the LLM review the text (off by default, not part of the formal check) |

The second model has a server of its own, on port 18201:

```
cd ~/speccheck && sbatch --time=00:40:00 serve_second.sbatch                    # on the cluster
ssh -N -L 18201:hpc-nodegpu01:18201 <user>@hpc-ctrl01.acc-ub.local
python -m speccheck path/to/spec.md --base-url http://localhost:18200/v1 --second-base-url http://localhost:18201/v1
```

To let that model do every step in Qwen's place (experiment E44), its
server needs a longer window, and the answer of the read step must fit into
it (`READ_MAX_TOKENS = 8192` in `speccheck/formalize.py`, in the copy of
the code that the run is made from):

```
cd ~/speccheck && sbatch --time=04:00:00 --export=ALL,MAX_MODEL_LEN=16384 serve_second.sbatch
python -m speccheck path/to/spec.md --base-url http://localhost:18201/v1
```

A third model, `openai/gpt-oss-120b`, did every step in experiment E45. It
has a server script of its own (port 18202), and `serve_direct.sh` can
start it outside the queue. Nothing in the code changes for it:

```
cd ~/speccheck && sbatch --time=04:00:00 serve_third.sbatch                        # on the cluster
ssh -N -L 18202:hpc-nodegpu01:18202 <user>@hpc-ctrl01.acc-ub.local
python -m speccheck path/to/spec.md --base-url http://localhost:18202/v1

MODEL=openai/gpt-oss-120b GPU_MEMORY=0.92 GPUS=0,1 nohup bash serve_direct.sh > serve_direct.log 2>&1 &    # without a queue
```

## 8. Run an evaluation

A set is a folder with one sub-folder for each spec, and the expected
findings next to it. The results go to `experiments/results/<name>.json` (the
raw runs) and `<name>.md` (the tables).

```
python -m experiments.make_eval eval20          # write a set again from the script (no LLM); all sets if none is named
python -m experiments.evaluate --base-url http://localhost:18200/v1 --specs experiments/sets/eval18 --runs 3 --symbol-sets 1 --name my_run
python -m experiments.evaluate --base-url http://localhost:18200/v1 --specs experiments/sets/eval15 --runs 3 --symbol-sets 1 --name my_run_incremental --incremental
python -m experiments.evaluate --base-url http://localhost:18200/v1 --specs experiments/sets/eval20 --runs 3 --symbol-sets 1 --name my_run_agents --whole-run --examples "^Example:"    # specs about the runs of an agent
python -m experiments.evaluate --rescore experiments/results/my_run.json          # score saved runs again, no LLM
python -m experiments.two_models experiments/results/E44_eval12_qwen.json experiments/results/E44_eval12_next70b.json    # one set run with two models, in one table (no LLM)
python -m experiments.evaluate --rescore experiments/results/my_run.json --second-base-url http://localhost:18201/v1    # add the second model to saved runs
python -m experiments.evaluate --rescore experiments/results/my_run.json --conditions-base-url http://localhost:18200/v1 --name my_run_conditions    # ask the question about two conditions on saved runs that were made without it
python -m experiments.evaluate --rescore experiments/results/my_run.json --applies-base-url http://localhost:18200/v1 --name my_run_applies    # the same for the question whether what one rule demands makes another rule apply
python -m experiments.evaluate --rescore experiments/results/my_run.json --outcomes-base-url http://localhost:18200/v1 --name my_run_outcomes    # the same for the question about two outcomes
python -m experiments.evaluate --rescore experiments/results/my_run.json --things-base-url http://localhost:18200/v1 --name my_run_things    # the same for the question whether two rules that clash speak of the same thing
python -m experiments.evaluate --rescore experiments/results/my_run.json --words-base-url http://localhost:18200/v1 --name my_run_words    # the same for the question whether two rules that clash do so as they are written
python -m experiments.evaluate --rescore experiments/results/my_run.json --outcomes-again-base-url http://localhost:18200/v1 --name my_run_again    # ask the questions about two outcomes, two conditions and whether a rule applies again on runs that have them (to compare two prompts on the same runs)
```

The changes of the OpenSpec tool's own repository (`experiments/sets/real1`
to `real5`) are run the same way, once each, and read with two more scripts:

```
python -m experiments.evaluate --base-url http://localhost:18200/v1 --specs experiments/sets/real2 --runs 1 --symbol-sets 1 --name my_real_run
python -m experiments.real.tally experiments/results/my_real_run.json            # what the conflicts about the changes rest on
python -m experiments.real.translations experiments/results/my_real_run.json     # how many rules got an agreed translation, and why not
```

## 9. A real project of an agent system (TestingTheAgents)

[TestingTheAgents](https://github.com/unibuc-cs/TestingTheAgents) has 33 spec files
and four open changes under `trace-eval/openspec`. In its specs an example is
a scenario whose clause says `use: scenario`, and the specs of the
application are named `fs-*`. In bash:

```
git clone https://github.com/unibuc-cs/TestingTheAgents ../TestingTheAgents
T=../TestingTheAgents/trace-eval/openspec/changes

# 1. every change against all 33 spec files, in parts: 30 to 60 minutes each on two GPUs
for change in $T/add-*; do
    python -m speccheck --change $change --whole-run --examples "^use: scenario$" \
        --base-url http://localhost:18200/v1 --out out/agents_all/$(basename $change)
done

# 2. against the 24 spec files of the application, from the saved parts (the model only words the findings)
for change in $T/add-*; do
    python -m speccheck --change $change --examples "^use: scenario$" --against "fs-*" \
        --formal "out/agents_all/$(basename $change)/parts/formal_*.json" \
        --base-url http://localhost:18200/v1 --out out/agents/$(basename $change)
done

# 3. one table for the four changes
python -m experiments.agents.tally $T out/agents
python -m experiments.agents.tally $T out/agents_all
```

For one change, replace the loop by its name: `--change
$T/add-instant-bulk-takedown-workflow`. Which of the four can be built is in
`$T/README.md`; what speccheck finds is in experiments.md, section 8.

The newest such check is saved in `experiments/TestingAgents/`, one folder
for each change (its README says what the files are). Without a GPU, the
reports and the table are made again from it, the same to the letter:

```
for change in $T/add-*; do
    python -m speccheck --change $change --examples "^use: scenario$" --against "fs-*" \
        --formal "experiments/TestingAgents/$(basename $change)/parts/formal_*.json" \
        --out out/agents/$(basename $change)
done
python -m experiments.agents.tally $T experiments/TestingAgents
```

## 10. When you are done

The server holds its GPUs until it is stopped.

```
scancel <job number>                         # on the cluster
kill $(cat ~/speccheck/serve_direct.pid)     # on the other machine
```
