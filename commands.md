# speccheck: the commands on one page

New here? [QUICKSTART.md](QUICKSTART.md) takes you from a clone to a first
report. This page has every command. Sections 4 to 7 are for anyone who
checks specs. Sections 3 and 8 to 10 are for our own work: the model on our
cluster, the evaluations, the real project.

Run every command from the project folder. Put `uv run` before `python`,
or activate the project's `.venv` once.

## 1. Set up (once)

See QUICKSTART.md, step 1.

## 2. Try it without a GPU

This runs the solver alone, on a `formal.json` saved in the repository. The
report has the proven findings, with no wording and no scenarios.
QUICKSTART.md, step 2, has the two smallest examples. Here are three more,
on specs about the runs of an agent:

```
python -m speccheck --change experiments/sets/eval20/parcels_cross/openspec/changes/add-express-shipping --examples "^Example:" --formal experiments/examples/parcels_cross/formal.json --out out     # a spec about the runs of an agent, with examples
python -m speccheck --change experiments/sets/eval22/hotel_chain/openspec/changes/add-late-arrivals --examples "^Example:" --formal experiments/examples/hotel_chain/formal.json --out out     # a contradiction that is a chain of three rules
python -m speccheck --change experiments/sets/eval33/mint_sum/openspec/changes/add-assayed-batches --examples "^Example:" --formal experiments/examples/mint_sum/formal.json --out out     # numbers that do not fit
```

## 3. Start the model

QUICKSTART.md, step 3, says what a server must offer and gives the
`vllm serve` command we use. On our own machines, two scripts start it.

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

In PowerShell, the last line is `$env:OPENAI_API_KEY = "<the key>"`.

**Without a GPU:** a hosted OpenAI model, with the key in `.env`
(QUICKSTART.md, step 3).

## 4. Check a spec

```
python -m speccheck path/to/spec.md --base-url http://localhost:18200/v1
python -m speccheck path/to/spec.md --base-url http://localhost:18200/v1 --out some/folder   # the default is the folder of the spec
```

The spec is Markdown or plain text, in Kiro's form ("WHEN ... THE
System SHALL ...") or in OpenSpec's (`### Requirement` / `#### Scenario`).

## 5. Check an OpenSpec change

```
python -m speccheck --change path/to/openspec/changes/<name> --base-url http://localhost:18200/v1
```

This checks all the specs with the change applied.

**Specs about the runs of an agent.** For an assistant that calls tools, with
rules about what a whole run may contain ("WHEN a call of `ship_parcel`
succeeds in a run with a plan THEN an earlier `request_signoff` was
approved"):

```
python -m speccheck --change path/to/openspec/changes/<name> --base-url http://localhost:18200/v1 --whole-run --examples "^Example:"
python -m speccheck --change path/to/openspec/changes/<name> --base-url http://localhost:18200/v1 --whole-run --against "billing-*"
```

QUICKSTART.md, step 4, explains the three options.

**A large project.** When the specs have more than 100 scenarios, the tool
checks the change in parts on its own and writes one report (GUIDE.md 5.2).
It refuses `--review` then.

**A change against the code.** With a catalog of the project's code (section
7 says how to make one), the tool also holds each rule of the change against
the code. Does the rule demand something the code, as it is, doesn't allow?

```
python -m speccheck --change path/to/openspec/changes/<name> --base-url http://localhost:18200/v1 --catalog path/to/catalog.json
```

Such a rule goes into the report under "Against the code", with the catalog
lines it rests on. `code_rules.json` says what was found for every rule of
the change. Without `--catalog`, this check doesn't run.

If the change says it alters something, or brings it in itself, the tool
doesn't hold that thing against it. GUIDE.md 5.3 explains this, and the path
from a line of the code to a finding. For how often such a finding is
right, see README.md ("Where the project stands").

## 6. What comes out

You get `report.md`, `findings.json` and `formal.json`, next to the spec or
in `--out`. You also get `usage.json`: how many requests the check sent to
the model, how many tokens their prompts and the answers had, and the
seconds it took. At the end, the run prints the requests and the tokens in
one line. README.md lists every file the tool can write ("Run it").

To run the solver again after you've edited `formal.json` by hand (say, to
remove a wrong assumed fact from its list `background`):

```
python -m speccheck path/to/spec.md --formal path/to/formal.json
python -m speccheck --change path/to/openspec/changes/<name> --formal out/parts/formal_*.json --out out     # a large project: the formal_*.json of all its parts
```

With `--formal`, give `--examples` and `--against` as in the first run.
`--whole-run` is saved in the file.

## 7. Other options

| Option | What it does |
|---|---|
| `--samples N` | answers drawn each time the tool asks something it counts: a rule's translations, the assumed facts, each question about the rules and the code (default 8) |
| `--temperature T` | how varied those answers are (default 0.7) |
| `--model NAME` | the model to ask (default: the one the server offers) |
| `--reasoning EFFORT` | how much the model thinks before each answer: `none`, `low`, `medium`, `high` (QUICKSTART.md, step 3) |
| `--jobs N` | for a project checked in parts: how many parts the solver takes at the same time (default 4). Give it no more than the machine has processors. A long part can take 2 GB of memory there |
| `--review` | the model also reads the text as a reviewer. Its notes go into the report and into `refined.md`. They're a judgement, not a proof (off by default; experiments.md 8.3) |

**The catalog of a project's code.** It's one JSON file. It holds the names
the code declares (tools, agents, skills, settings), how they're connected,
and, as facts, what the code's comments say about how the system behaves.
You make it in two steps:

1. A script writes the names and the connections, without a model. Each
   project needs its own script, since only the project knows where it
   declares its tools and agents. Ours for TestingTheAgents is
   `experiments/agents/catalog.py`. The file format is in
   experiments/sets/eval35/README.md ("The catalog").
2. The model writes the facts, for any project. Each fact carries the words
   of its comment and where they are in the code.

For the real project of section 9, this takes about 2 minutes on one GPU.
The first command needs PyYAML, which `uv run --with pyyaml` fetches:

```
uv run --with pyyaml python -m experiments.agents.catalog ../TestingTheAgents/trace-eval/traceeval/sut out/catalog.json     # names and connections
python -m speccheck.catalog ../TestingTheAgents/trace-eval/traceeval/sut out/catalog.json --base-url http://localhost:18200/v1    # the facts
```

After the code changes, run the same two commands again. The second one
keeps every fact whose comment still stands, along with what the team
marked on it: `"status": "confirmed"`, or `"struck"` for a fact that's
wrong and that the check shouldn't use. It reads only the files that
changed. It prints how many facts it kept, took out and added. Then it
prints one line for each fact it took out (`gone`, `changed`) and for each
new one (`new`), with its id, its place in the code and its sentence.

## 8. Run an evaluation

A set is a folder with one sub-folder for each spec, with the expected
findings next to it. The results go to `experiments/results/<name>.json` (the
raw runs) and `<name>.md` (the tables). A clone has only the tables. One
command fetches the raw runs of our experiments, and the other saves new
ones:

```
bash experiments/large_files.sh load     # fetch the raw runs (2 GB) into experiments/results/
bash experiments/large_files.sh save     # after an evaluation: put the new raw runs on GitHub
```

```
python -m experiments.make_eval eval20          # write a set again from the script (no LLM); all sets if none is named
python -m experiments.evaluate --base-url http://localhost:18200/v1 --specs experiments/sets/eval18 --runs 3 --name my_run
python -m experiments.evaluate --base-url http://localhost:18200/v1 --specs experiments/sets/eval20 --runs 3 --name my_run_agents --whole-run --examples "^Example:"    # specs about the runs of an agent
python -m experiments.evaluate --rescore experiments/results/my_run.json          # score saved runs again, no LLM
python -m experiments.evaluate --rescore experiments/results/my_run.json --conditions-base-url http://localhost:18200/v1 --name my_run_conditions    # ask one question again on saved runs, and score them
```

The last command asks the model one question again, on saved runs. The
option says which one (GUIDE.md 3.3 and 5.1 explain what each question is
for):

| Option | The question |
|---|---|
| `--conditions-base-url` | can the conditions of two rules that clash both hold? (for runs made without it) |
| `--applies-base-url` | does what one rule demands make another rule apply? |
| `--outcomes-base-url` | can two outcomes both be true? |
| `--things-base-url` | do two rules that clash talk about the same thing? |
| `--words-base-url` | do two rules that clash do so as they're written? |
| `--outcomes-again-base-url` | the questions about two outcomes, two conditions and whether a rule applies, asked again on runs that have them (to compare two prompts on the same runs) |

The sets for the check against the code, `eval35` to `eval42`, have their
own script. It runs every change with the command of section 5 and its
project's catalog, then counts the results:

```
python -m experiments.eval35 --base-url http://localhost:18200/v1 --contentops ../TestingTheAgents/trace-eval/openspec --name my_run    # 160 runs
python -m experiments.eval35 --set eval36 --base-url http://localhost:18200/v1 --contentops ../TestingTheAgents/trace-eval/openspec --name my_run36    # 145 runs
python -m experiments.eval35 --set eval37 --base-url http://localhost:18200/v1 --contentops ../TestingTheAgents/trace-eval/openspec --name my_run37 --keep out/kept37    # 105 runs; the translation of every run is kept
python -m experiments.eval35 --set eval37 --base-url http://localhost:18200/v1 --contentops ../TestingTheAgents/trace-eval/openspec --name my_run37_again --formal-from out/kept37    # the check against the code alone, on the kept translations (to compare two versions of it)
python -m experiments.eval35 --set eval36 --changes add-site-refresh add-translation-batch --only contentops --runs 2 --base-url http://localhost:18200/v1 --contentops ../TestingTheAgents/trace-eval/openspec --name my_try    # only the named changes
python -m experiments.eval35 --rescore experiments/results/E49_eval35.json           # count saved runs again, no LLM
python -m experiments.eval35_facts experiments/sets/eval35/contentops experiments/results/E48_contentops_draft1.json    # which comments of the set a drafted catalog holds
```

`--contentops` takes the `openspec` folder of your copy of TestingTheAgents.
Its application is called ContentOps.

Both scripts take `--samples N`, like speccheck (section 7), and their
tables show what a run asked of the model on average. We ran every set with
8 answers and with 4 (experiments.md 10.7). One script writes the folders
for those runs and puts the pairs side by side. Its first lines say how to
run a pair:

```
python -m experiments.compare_samples --sets out/e57             # the sets in five folders, one for each kind
python -m experiments.compare_samples --agents 4 out/agents_4    # the four changes of section 9, checked with --samples 4 into out/agents_4/<name>
python -m experiments.compare_samples                            # experiments/results/E57.md, from the saved runs (no LLM, 15 minutes)
```

The changes from the OpenSpec tool's own repository (`experiments/sets/real1`
to `real5`) run the same way, once each. Two more scripts read the results:

```
python -m experiments.evaluate --base-url http://localhost:18200/v1 --specs experiments/sets/real2 --runs 1 --name my_real_run
python -m experiments.real.tally experiments/results/my_real_run.json            # what the conflicts about the changes rest on
python -m experiments.real.translations experiments/results/my_real_run.json     # how many rules got an agreed translation, and why not
```

## 9. A real project of an agent system (TestingTheAgents)

[TestingTheAgents](https://github.com/unibuc-cs/TestingTheAgents) has 33 spec files
and four open changes under `trace-eval/openspec`. In its specs, an example is
a scenario with the line `use: scenario` under it, and the application's
specs are named `fs-*`. In bash:

```
git clone https://github.com/unibuc-cs/TestingTheAgents ../TestingTheAgents
T=../TestingTheAgents/trace-eval/openspec/changes

# 1. every change against the 24 spec files of the application, in parts, and against the code. On two GPUs the takedown change alone takes 54 minutes; started together, the four took 153 to 177 minutes each
for change in $T/add-*; do
    python -m speccheck --change $change --whole-run --examples "^use: scenario$" --against "fs-*" \
        --catalog experiments/TestingAgents/catalog.json --base-url http://localhost:18200/v1 --out out/agents/$(basename $change)
done

# 2. one table for the four changes
python -m experiments.agents.tally $T out/agents
```

For one change, replace the loop with its name: `--change
$T/add-instant-bulk-takedown-workflow`. Without `--against "fs-*"`, a change
is checked against all 33 spec files, including those of the test harness
(30 to 60 minutes). `$T/README.md` says which of the four can be built. What
speccheck finds is in experiments.md, section 8.

`--catalog` also holds each change against the application's code (section
7 says what a catalog is and how to make one). Without it, the loop checks
the specs only. We saved the latest such check in
`experiments/TestingAgents/`, one folder for each change, with the catalog
it used. Its README says what the files are. Without a GPU, you can rebuild
the reports and the table from it. You get the same contradictions, without
the model's wording. The findings against the code need the model:

```
for change in $T/add-*; do
    python -m speccheck --change $change --examples "^use: scenario$" --against "fs-*" \
        --formal "experiments/TestingAgents/$(basename $change)/parts/formal_*.json" \
        --out out/agents/$(basename $change)
done
python -m experiments.agents.tally $T experiments/TestingAgents
```

For a short trial, give `--against "fs-0214*"`. Against one spec file, the
check with the catalog takes 7 minutes on two GPUs.

## 10. A second real project of an agent system (mas-pipeline)

[mas-pipeline](https://github.com/CodingCodingK/mas-pipeline) (MIT licence)
keeps its changes in `openspec/changes/archive`, all of them built. We
checked it as of its commit `5c53ee9` (experiments.md 8.29). Its documents
are long: start the model server with `--max-model-len 65536` instead of
32768 (experiments.md 9.43). In bash:

```
git clone https://github.com/CodingCodingK/mas-pipeline ../mas-pipeline && git -C ../mas-pipeline checkout 5c53ee9
URL=http://localhost:18200/v1

# 1. each archived change as a project of its own, next to all the spec files of the commit before it
python experiments/real/history.py ../mas-pipeline out/mas --all-specs

# 2. the full check of one change, and the table. The pairs that we listed by reading are in mas_pipeline_listed.json
python -m experiments.real.project run out/mas out/mas_full $URL 2026-04-07-agent-loop
python -m experiments.real.project tally out/mas out/mas_full experiments/real/mas_pipeline_listed.json

# 3. one scenario of ours planted in each change, checked against the one spec file it clashes with
python -m experiments.real.planted_across out/mas out/mas_planted
JOBS=4 python -m experiments.real.project run out/mas_planted out/mas_planted_run $URL
python -m experiments.real.project tally out/mas_planted out/mas_planted_run out/mas_planted/listed.json
```

`project run` without a case name checks every case of the folder. It skips
a case whose report is already there, so a round that stopped can go on.

Our own runs are among the raw files that `bash experiments/large_files.sh
load` fetches. The full checks are in `E62_full.json` and `E62_full_2.json`
to `E62_full_4.json`. `E62_full_again.json` has the second run of one of
them, which is the run that E62.md counts. The planted ones are in
`E62_planted1.json` and `E62_planted2.json`, those against the code in
`E62_code.json`. `E63_full.json` has the three full checks that had no
report then, run once more with `--jobs` (experiments/results/E63.md). To
count the full checks again, write the runs out as folders, a later run
after an earlier one:

```
for f in E62_full E62_full_2 E62_full_3 E62_full_4 E62_full_again E63_full; do
    python -m experiments.real.project unpack experiments/results/$f.json out/mas_full
done
python -m experiments.real.project tally out/mas out/mas_full experiments/real/mas_pipeline_listed.json
```

**Against the code.** A case folder that holds a `catalog.json` is checked
with `--catalog`. We made the catalog from the code as it was just before
the change was opened, and checked the change next to the spec files it
touches (`history.py` without `--all-specs`). `experiments/results/E62.md`
names that commit for each of the 11 changes that were open before they
were built. For one of them:

```
python experiments/real/history.py ../mas-pipeline out/mas_touched
mkdir -p out/code && git -C ../mas-pipeline archive 95e3c5ef4a agents pipelines skills config src | tar -x -C out/code
uv run --with pyyaml python -m experiments.real.mas_catalog out/code out/mas_touched/2026-04-15-claw/catalog.json    # names and connections
python -m speccheck.catalog out/code out/mas_touched/2026-04-15-claw/catalog.json --base-url $URL                    # the facts
python -m experiments.real.project run out/mas_touched out/mas_code $URL 2026-04-15-claw
```

## 11. When you are done

The server holds on to its GPUs until you stop it.

```
scancel <job number>                         # on the cluster
kill $(cat ~/speccheck/serve_direct.pid)     # on the other machine
```
