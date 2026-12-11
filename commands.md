# speccheck: the commands on one page

New here? [QUICKSTART.md](QUICKSTART.md) goes from a clone to a first
report. This page has every command, also those of our own work: the model
on our cluster, the other options, the evaluations, the real project.

Every command is run from the project folder. Put `uv run` before `python`,
or activate the project's `.venv` once.

## 1. Set up (once)

QUICKSTART.md, step 1.

## 2. Try it without a GPU

The solver alone, on a formal model that is saved in the repository. The
report has the proven findings, without wording and without scenarios.
QUICKSTART.md, step 2, has the two smallest examples. Three more, of specs
about the runs of an agent:

```
python -m speccheck --change experiments/sets/eval20/parcels_cross/openspec/changes/add-express-shipping --examples "^Example:" --formal experiments/examples/parcels_cross/formal.json --out out     # a spec about the runs of an agent, with examples
python -m speccheck --change experiments/sets/eval22/hotel_chain/openspec/changes/add-late-arrivals --examples "^Example:" --formal experiments/examples/hotel_chain/formal.json --out out     # a contradiction that is a chain of three rules
python -m speccheck --change experiments/sets/eval33/mint_sum/openspec/changes/add-assayed-batches --examples "^Example:" --formal experiments/examples/mint_sum/formal.json --out out     # numbers that do not fit
```

## 3. Start the model

What a server must offer, and the `vllm serve` command that we use, is in
QUICKSTART.md, step 3. On our own machines it is started by two scripts.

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

**Without a GPU:** a hosted model of OpenAI, with the key in `.env`
(QUICKSTART.md, step 3).

## 4. Check a spec

```
python -m speccheck path/to/spec.md --base-url http://localhost:18200/v1
python -m speccheck path/to/spec.md --base-url http://localhost:18200/v1 --symbol-sets 3     # each finding says with how many of 3 symbol sets it was found (about a minute for 5 rules)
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

What the three options mean is in QUICKSTART.md, step 4.

**A large project.** When the specs have more than 100 scenarios, the change
is checked in parts, without an option: one document for each spec file that
the change does not touch, holding that file and the files of the change. The
parts are formalized at the same time and give one report, in which a finding
among the rules of the change says in how many parts it was found, and what
is not doubtful comes first. Not with `--symbol-sets`, `--second-base-url` or
`--review`. `--incremental` does not split a project: its saved model holds
all the specs, which must fit one document.

**A change against the code.** With a catalog of the project's code (section
7 says how one is made), each rule of the change is also held against the
code: does it demand what the code, as it is, does not allow?

```
python -m speccheck --change path/to/openspec/changes/<name> --base-url http://localhost:18200/v1 --catalog path/to/catalog.json
```

Such a rule comes into the report under "Against the code", with what the
code fixes and the names it rests on, and `code_rules.json` says what was
found for every rule of the change. A rule is not reported when the change
says, in its proposal or in the purpose of its spec files, that it alters
that part of the code, or when what the rule lacks is a name that the
change itself brings (a word that it writes as code and the catalog does
not have). Where a rule counts something against a limit of the code, the
finding says with which number: "This is with the largest value that its
condition allows, 20; with other values it may be obeyed." Without
`--catalog` nothing changes. A sentence that says what somebody does from
now on is not taken for the change altering them: each name that the
change is read as altering is asked about once more, alone, and stays
altered only if the change says what it does to its code. A limit that
the change raises is counted with its new number. A change that edits
an agent's file and names no tool for it ("`agents/seo.yaml` (the
hand-over)") does not give it a tool: the model is asked about the one
tool that a rule needs, and a change that means to give it has to name
it.

The main model does this check too, and writes the facts of a catalog
(section 7). It was measured against the fourth model on two sets
(experiments.md 8.14 to 8.16): the main model reports 54 and 52 of 65
planted scenarios, and a change that should have no finding has one in 3
of 80 and 6 of 40 runs. The fourth model (section 7, port 18203), which
the check was first built with, reports 44 and 36, with 2 of 80 and 4 of
40, in about a third of the time: name its port to use it instead. With
the four repairs of experiments.md 8.17 to 8.20, which were measured with
the main model only, it reports 63 of 65 on the second set and 63 of 80
on a third, with a finding on a change that should have none in 1 of 40
and 3 of 55 runs.
GUIDE.md 5.3 follows one line of the code to a finding.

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

A fourth model, `Qwen/Qwen4-35B-A3B-FP8`, did every step in experiment E47.
The check against the code (section 5) and the catalog of a project's code
(below) were first built with it, and it does both in about a third of the
main model's time, with fewer findings. It needs a newer vLLM
than the other servers, so it has an environment of its own, which
`setup_qwen4.sh` makes once (the installation and a download of 60 GB). Its
server is on port 18203 and switches the model's thinking off:

```
bash setup_qwen4.sh                                  # once; on a login node without a GPU: BACKEND=cu132 bash setup_qwen4.sh
cd ~/speccheck && sbatch --gres=gpu:1 serve_fourth.sbatch                          # on the cluster; ready in about 3 minutes
ssh -N -L 18203:hpc-nodegpu01:18203 <user>@hpc-ctrl01.acc-ub.local
python -m speccheck path/to/spec.md --base-url http://localhost:18203/v1
```

**The catalog of a project's code.** One JSON file with the names that the
code declares (tools, agents, skills, settings), how they are connected,
and what the comments of the code say about how the system behaves, as
facts. A script of the project writes the names and the connections; the
model writes the facts, and each fact carries the words of the comment and
their place. For the real project of section 9 (about 2 minutes on one
GPU; the first command needs PyYAML, `pip install pyyaml`):

```
python -m experiments.agents.catalog ../TestingTheAgents/trace-eval/traceeval/sut out/catalog.json     # names and connections
python -m speccheck.catalog ../TestingTheAgents/trace-eval/traceeval/sut out/catalog.json --base-url http://localhost:18200/v1    # the facts
```

After the code has changed, call the same two commands again. The second
one keeps every fact whose comment still stands, with what the team has
marked on it (`"status": "confirmed"`, or `"struck"` for a fact that is
wrong and that the check is not to use). It reads only the files that
changed, and prints the facts that it takes out and the new ones (here
from a run with the fourth model):

```
593 facts: 575 kept, 18 new, 3 taken out because their lines changed, 4 because their words are gone. 3 of 58 files read by Qwen/Qwen4-35B-A3B-FP8
gone     F166 (harness/runtime.py:180, proposed): A route_to_agent call with an unknown target, a non-object context, or a chain already at the depth limit gets an error result instead of running the target agent.
new      F597 (harness/runtime.py:188): A delegation the agent may not make, an unknown target, arguments or a context that are not an object, or a chain already at the depth limit gets an error result instead of running the target agent.
```

## 8. Run an evaluation

A set is a folder with one sub-folder for each spec, and the expected
findings next to it. The results go to `experiments/results/<name>.json` (the
raw runs) and `<name>.md` (the tables). A clone has only the tables. The
raw runs of our experiments come with one command, and a new one is saved
with the other:

```
bash experiments/large_files.sh load     # fetch the raw runs (1.4 GB) into experiments/results/
bash experiments/large_files.sh save     # after an evaluation: put the new raw runs on GitHub
```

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

The sets for the check against the code, `eval35` to `eval37`, have a
script of their own. It runs every change by the command of section 5, with
the catalog of its project, and counts:

```
python -m experiments.eval35 --base-url http://localhost:18200/v1 --contentops ../TestingTheAgents/trace-eval/openspec --name my_run    # 160 runs
python -m experiments.eval35 --set eval36 --base-url http://localhost:18200/v1 --contentops ../TestingTheAgents/trace-eval/openspec --name my_run36    # 145 runs
python -m experiments.eval35 --set eval37 --base-url http://localhost:18200/v1 --contentops ../TestingTheAgents/trace-eval/openspec --name my_run37 --keep out/kept37    # 105 runs; the translation of every run is kept
python -m experiments.eval35 --set eval37 --base-url http://localhost:18200/v1 --contentops ../TestingTheAgents/trace-eval/openspec --name my_run37_again --formal-from out/kept37    # the check against the code alone, on the kept translations (to compare two versions of it)
python -m experiments.eval35 --set eval36 --changes add-site-refresh add-translation-batch --only contentops --runs 2 --base-url http://localhost:18200/v1 --contentops ../TestingTheAgents/trace-eval/openspec --name my_try    # only the named changes
python -m experiments.eval35 --rescore experiments/results/E49_eval35.json           # count saved runs again, no LLM
python -m experiments.eval35_facts experiments/sets/eval35/contentops experiments/results/E48_contentops_draft1.json    # which comments of the set a drafted catalog holds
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

# 1. every change against the 24 spec files of the application, in parts, and against the code: 54 minutes for the first change alone on two GPUs, 153 to 177 for the four at once
for change in $T/add-*; do
    python -m speccheck --change $change --whole-run --examples "^use: scenario$" --against "fs-*"         --catalog experiments/TestingAgents/catalog.json --base-url http://localhost:18200/v1 --out out/agents/$(basename $change)
done

# 2. one table for the four changes
python -m experiments.agents.tally $T out/agents
```

For one change, replace the loop by its name: `--change
$T/add-instant-bulk-takedown-workflow`. Without `--against "fs-*"` a change
is checked against all 33 spec files, those of the test harness too (30 to
60 minutes). Which of the four can be built is in `$T/README.md`; what
speccheck finds is in experiments.md, section 8.

`--catalog` holds each change also against the code of the application
(section 7 says what a catalog is and how it is made); without it the loop
checks the specs only. The newest such check is saved in
`experiments/TestingAgents/`, one folder for each change, with the catalog
that it used (its README says what the files are). Without a GPU, the
reports and the table are made again from it, with the same contradictions
and without the model's wording; the findings against the code need the
model:

```
for change in $T/add-*; do
    python -m speccheck --change $change --examples "^use: scenario$" --against "fs-*"         --formal "experiments/TestingAgents/$(basename $change)/parts/formal_*.json"         --out out/agents/$(basename $change)
done
python -m experiments.agents.tally $T experiments/TestingAgents
```

Against one spec file the check against the code takes 7 minutes on two
GPUs (2 minutes on one with the fourth model). The catalog of the test set
`eval35/`, whose facts the fourth model wrote, works as well:

```
python -m speccheck --change $T/add-instant-bulk-takedown-workflow --whole-run --examples "^use: scenario$" --against "fs-0214*"         --catalog experiments/sets/eval35/contentops/catalog.json --base-url http://localhost:18200/v1 --out out/agents/takedown
```

## 10. When you are done

The server holds its GPUs until it is stopped.

```
scancel <job number>                         # on the cluster
kill $(cat ~/speccheck/serve_direct.pid)     # on the other machine
```
