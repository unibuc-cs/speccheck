"""speccheck on a real project of an agent system: TestingTheAgents. No planted answers.

The project is a testbed for the tests of an agent system. Its folder
trace-eval/openspec holds 33 spec files (24 about the application, `fs-*`, and
9 about the test harness, `testbed-*`) and four open changes that each add a
workflow. Its authors say in openspec/changes/README.md which of the four can
be built. It is cloned next to this repository and only read (commands.md,
section 9, has the commands with their times):

    git clone https://github.com/unibuc-cs/TestingTheAgents ../TestingTheAgents
    T=../TestingTheAgents/trace-eval/openspec/changes

    # each change against the specs of the application, in parts, and against the code
    python -m speccheck --change $T/<name> --whole-run --examples "^use: scenario$" --against "fs-*" \
        --catalog experiments/TestingAgents/catalog.json --base-url URL --out out/agents/<name>
    # one table for all changes
    python -m experiments.agents.tally $T out/agents

In these specs an example is a scenario whose clause says `use: scenario`.
The newest check is saved in experiments/TestingAgents/ (research_log.md, T87).
"""
