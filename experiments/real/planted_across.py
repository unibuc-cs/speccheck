"""Plant one conflict in each rebuilt change of a real project, against a spec file the change doesn't touch.

    python -m experiments.real.planted_across CASES OUT

CASES is the folder that `history.py --all-specs` made. For each change the
script picks an existing scenario by a fixed rule (`target`): a spec file
that the change doesn't touch, taken at random with the change's name as
the seed, and in it one scenario at random among those with a WHEN line and
a single THEN line. Our scenario (OURS below) repeats the condition of that
scenario word for word, and demands something that can't hold together with
what it demands, as in real4. It goes into the first spec file of the
change that adds requirements.

OUT/<case>/ is the case with our scenario added, and a file `against` that
names the spec file of the pair. `project.py run` then checks the change
against that file alone, which is the part of a full check that holds both
rules. OUT/listed.json names the pair of each case by its labels. A change
that OURS doesn't name is only printed with its target.
"""
import json
import random
import re
import shutil
import sys
from pathlib import Path

from experiments.real.planted import with_planted
from speccheck.change import merge

# case -> (name of our requirement, its sentence, name of our scenario, what it demands)
OURS = {
    "2026-04-07-agent-loop": (
        "Plain tool output", "A tool SHALL hand its output back as plain text.", "Tool result as text",
        ["it SHALL return the result text as a plain `str`, not wrapped in a `ToolResult`"]),
    "2026-04-07-context-builder": (
        "Rate limits fail fast", "A rate-limited call SHALL fail at once.", "Rate limit is not retried",
        ["the system SHALL raise the error at once", "it SHALL NOT retry the call"]),
    "2026-04-07-project-manager": (
        "Identity layer hides the host", "The system prompt SHALL NOT reveal the host.", "No platform info in the prompt",
        ["the identity layer SHALL NOT include the OS name, the Python version or the project root path"]),
    "2026-04-07-tool-system": (
        "No retry on HTTP 429", "A call that the API rate-limits SHALL be given up.", "Give up on HTTP 429",
        ["the system SHALL NOT retry the call", "it SHALL return an error to the caller immediately"]),
    "2026-04-07-user-system": (
        "Gemini models are not routed", "Gemini models SHALL be refused.", "Gemini model is refused",
        ["it SHALL raise `ValueError`", "it SHALL NOT return an adapter"]),
    "2026-04-08-coordinator": (
        "Pending tasks wait for the coordinator", "A pending task SHALL NOT be claimed by an agent.",
        "Claim of a pending task is refused", ["status SHALL stay 'pending'", "owner SHALL stay unset"]),
    "2026-04-08-file-manager": (
        "Later registration wins", "Registering a tool again SHALL replace it.", "Duplicate registration replaces the tool",
        ["the system SHALL replace the existing tool with the new one", "it SHALL NOT raise an error"]),
    "2026-04-08-pipeline-engine": (
        "Anonymous pipeline runs", "A pipeline run SHALL NOT be tied to a user.", "Current user is not resolved",
        ["it SHALL return `None`"]),
    "2026-04-08-task-system": (
        "Runtime context stays out of the prompt", "The system prompt SHALL NOT carry runtime context.",
        "Runtime context is dropped", ["the system message content SHALL NOT contain a Runtime Context section"]),
    "2026-04-09-anthropic-adapter": (
        "Every node names its input", "A node without an input SHALL be refused.", "Node without input is rejected",
        ["it SHALL be rejected with a validation error", "it SHALL NOT be treated as an entry node"]),
    "2026-04-09-courseware-pipeline": (
        "Reactive compact keeps the history", "A reactive compact SHALL NOT shorten the history.",
        "Reactive compact summarizes nothing",
        ["it SHALL keep as many recent messages as autocompact keeps", "it SHALL NOT summarize the history"]),
    "2026-04-09-hooks": (
        "One agent at a time", "The Coordinator SHALL run its agents one after the other.",
        "Independent tasks run in sequence",
        ["it SHALL spawn them one at a time, with a single spawn_agent call in a turn",
         "it SHALL wait for each agent to finish before it spawns the next"]),
    "2026-04-09-mcp-integration": (
        "Results stay out of the conversation", "A finished agent SHALL NOT add to the conversation.",
        "No message for a completed agent", ["no message SHALL be appended to state.messages"]),
    "2026-04-09-permission": (
        "Sub-agent errors reach the caller", "An error of a sub-agent SHALL reach its caller.",
        "Sub-agent exception is propagated",
        ["it SHALL propagate the exception to the caller", "it SHALL NOT call fail_agent_run"]),
    "2026-04-09-rag-pipeline": (
        "Tool traffic is stripped on load", "Loaded messages SHALL NOT hold tool traffic.", "Tool messages are removed",
        ["`clean_orphan_messages(messages)` SHALL return the messages without the tool_calls and the tool results"]),
    "2026-04-09-session-memory-compact": (
        "Runs are returned as plain data", "A run SHALL be handed out as plain data.", "Get run returns a dict",
        ["it SHALL return a plain `dict` of the run's fields, not a WorkflowRun instance"]),
    "2026-04-09-skill-system": (
        "Tool calls end silently", "The end of a tool call SHALL NOT be announced.", "No event at the end of a tool call",
        ["call_stream SHALL NOT yield a `StreamEvent` of type \"tool_end\""]),
    "2026-04-10-add-rest-api-session-runner": (
        "Parameters are passed as given", "A parameter SHALL reach the tool as the LLM wrote it.", "String stays a string",
        ["`cast_params` SHALL leave the value as the string `\"30\"`"]),
    "2026-04-10-pipeline-interrupt": (
        "Text is delivered once, at the end", "Text SHALL be held back until the stream ends.", "No event for a text chunk",
        ["call_stream SHALL NOT yield a `StreamEvent` for the chunk", "the text SHALL be held back until the stream ends"]),
    "2026-04-10-sandbox-isolation": (
        "Runs keep the old session table", "A run SHALL point to the table of user sessions.",
        "Session key points to user_sessions", ["`session_id` SHALL reference `user_sessions(id)`"]),
    "2026-04-11-add-agent-pipeline-layered-storage": (
        "Anthropic text deltas are dropped", "A text delta from Anthropic SHALL be ignored.",
        "Anthropic text delta is ignored", ["call_stream SHALL ignore the event", "it SHALL NOT yield a `StreamEvent`"]),
    "2026-04-11-add-export-rest": (
        "Only the latest agent message is kept", "The hot storage SHALL keep one message for an agent.",
        "Earlier agent messages are dropped", ["only the last appended message SHALL be returned"]),
    "2026-04-11-add-files-knowledge-rest": (
        "Rules reject foreign events", "A rule SHALL refuse an event that isn't its own.", "Foreign event raises",
        ["the rule SHALL raise `TypeError`"]),
    "2026-04-11-add-notify-layer": (
        "Projects are listed oldest first", "Projects SHALL be listed in the order they were created.",
        "Oldest project comes first", ["it SHALL return the active projects ordered by created_at ascending"]),
    "2026-04-11-add-telemetry-collection": (
        "Missing documents are skipped", "A document that doesn't exist SHALL be skipped.", "Unknown document is skipped",
        ["it SHALL return without raising an error"]),
    "2026-04-11-add-web-frontend-mvp": (
        "Tiers are not model names", "A tier name SHALL NOT be routed.", "Tier name is refused",
        ["it SHALL raise `ValueError`", "it SHALL NOT return an adapter"]),
    "2026-04-11-refactor-extract-event-bus": (
        "Tools stay out of the request", "A call SHALL NOT send its tools to the API.", "Tools are not sent",
        ["the tools SHALL NOT be included in the request body"]),
    "2026-04-11-refactor-gateway-use-session-runner": (
        "Agent hooks replace global hooks", "A hook of an agent SHALL replace the global one.", "Only the agent's hook fires",
        ["only the hook of agents/writer.md SHALL execute when the writer agent calls shell",
         "the hook of settings.yaml SHALL NOT execute"]),
    "2026-04-12-add-chat-ui": (
        "Failed sub-agents stay silent", "A failed sub-agent SHALL NOT write to the conversation.",
        "No notification for a failed sub-agent",
        ["it SHALL NOT append a notification message", "it SHALL NOT signal wakeup"]),
    "2026-04-12-add-docker-compose-full-stack": (
        "Unknown agent paths are not found", "A request for a path that names no agent SHALL get 404.",
        "Invalid name returns 404", ["the response status SHALL be 404"]),
    "2026-04-13-add-integration-smoke-tests": (
        "A sub-agent out of turns has failed", "Running out of turns SHALL count as a failure.", "MAX_TURNS is a failure",
        ["the background coroutine SHALL call `fail_agent_run`", "it SHALL NOT call `complete_agent_run`"]),
    "2026-04-13-add-local-embedding": (
        "Any file can be uploaded", "An upload SHALL NOT be refused for its extension.", "Unlisted extension is accepted",
        ["it SHALL register the file", "it SHALL NOT raise an error"]),
    "2026-04-13-add-memory-injection-link": (
        "Tool calls stay out of the history", "The history SHALL NOT hold tool calls.", "No assistant message for tool calls",
        ["state.messages SHALL NOT contain an assistant message with tool_calls"]),
    "2026-04-13-add-phase8-deployment-hardening": (
        "Reactive compact drops nothing", "A reactive compact SHALL keep the recent messages.",
        "Reactive compact keeps all recent messages",
        ["it SHALL keep at least as many recent messages as autocompact", "it SHALL NOT summarize aggressively"]),
    "2026-04-14-activate-permission-and-mcp-github": (
        "Chunks are buffered", "A text chunk SHALL be buffered, not passed on.", "Text chunk is buffered",
        ["call_stream SHALL buffer the content", "it SHALL NOT yield a `StreamEvent` of type \"text_delta\""]),
    "2026-04-14-add-clawbot-third-party-chat": (
        "Memories are never deleted by a tool", "A tool SHALL NOT delete a memory.", "Delete is refused",
        ["it SHALL NOT delete the memory", "it SHALL return `ToolResult(output=\"Delete is not allowed\", success=False)`"]),
    "2026-04-14-add-subagent-data-parity": (
        "Compact failures are not counted", "A failed compact SHALL NOT be counted.", "Counter is reset on a compact exception",
        ["`consecutive_compact_failures` SHALL be set to 0"]),
    "2026-04-15-add-project-info-tools": (
        "Pipeline names are exact", "A pipeline name SHALL match its file exactly.", "No fallback to a variant file",
        ["it SHALL raise `FileNotFoundError`", "it SHALL NOT return `pipelines/blog_generation.yaml`"]),
    "2026-04-15-claw": (
        "The user can always type", "The chat input SHALL never be disabled.", "Input stays enabled while streaming",
        ["the input area and the send button SHALL stay enabled"]),
    "2026-04-15-improve-run-observability-and-ops": (
        "Notifications are polled", "A notification SHALL NOT be pushed to a client.", "No SSE frame for a notification",
        ["the client SHALL NOT receive an SSE frame"]),
    "2026-04-15-refactor-run-detail-to-dag-main-view": (
        "Memories are write-once", "A memory SHALL NOT be changed once it is written.", "Update is refused",
        ["it SHALL NOT update the memory",
         "it SHALL return `ToolResult(output=\"Memories cannot be changed\", success=False)`"]),
}


def scenarios(text: str) -> list[tuple]:
    """Return (requirement, scenario, condition lines, THEN and later lines) for each scenario of a spec file."""
    found, requirement = [], None
    for line in text.splitlines():
        if line.startswith("### Requirement:"):
            requirement = line[len("### Requirement:"):].strip()
        elif line.startswith("#### Scenario:"):
            found.append((requirement, line[len("#### Scenario:"):].strip(), [], []))
        elif found and (found[-1][3] or re.match(r"\s*-\s*\*\*THEN\*\*", line)):
            found[-1][3].extend([line.strip()] if line.strip() else [])
        elif found and line.strip():
            found[-1][2].append(line.strip())
    return found


def target(specs: Path, touched: list, seed: str) -> tuple | None:
    """Pick the scenario to plant against: (spec file, requirement, scenario, condition lines, THEN line)."""
    draw = random.Random(seed)
    others = sorted(file.parent.name for file in specs.glob("*/spec.md") if file.parent.name not in touched)
    draw.shuffle(others)
    for name in others:
        fit = [s for s in scenarios((specs / name / "spec.md").read_text(encoding="utf-8"))
               if s[0] and len(s[3]) == 1 and len(s[3][0]) <= 220 and not s[3][0].endswith(":")
               and s[2] and all(re.match(r"-\s*\*\*(GIVEN|WHEN|AND)\*\*", line) and not line.endswith(":") for line in s[2])
               and any("**WHEN**" in line for line in s[2])]
        if fit:
            requirement, scenario, condition, then = draw.choice(fit)
            return name, requirement, scenario, condition, then[0]
    return None


def main() -> None:
    cases, out = Path(sys.argv[1]), Path(sys.argv[2])
    shutil.rmtree(out, ignore_errors=True)
    written, listed = [], {}
    for case in json.loads((cases / "cases.json").read_text(encoding="utf-8")):
        if "skipped" in case:
            continue
        name = case["case"]
        change = Path("openspec") / "changes" / case["name"]
        try:
            merge(cases / name / change)
        except ValueError:
            continue  # a change that our merge refuses isn't run
        deltas = [file for file in sorted((cases / name / change / "specs").glob("*/spec.md"))
                  if "## ADDED Requirements" in file.read_text(encoding="utf-8")]
        picked = target(cases / name / "openspec" / "specs", case["capabilities"], name)
        if not deltas or not picked:
            print(f"{name}: left out, {'no spec file adds requirements' if not deltas else 'no scenario to plant against'}")
            continue
        spec, requirement, scenario, condition, then = picked
        if name not in OURS:
            print(f"\n{name} -> {spec} / {requirement} / {scenario}\n   " + "\n   ".join([*condition, then]))
            continue
        our_requirement, sentence, our_scenario, demands = OURS[name]
        shutil.copytree(cases / name / "openspec", out / name / "openspec")
        file = out / name / change / "specs" / deltas[0].parent.name / "spec.md"
        block = "\n".join([f"### Requirement: {our_requirement}", sentence, "", f"#### Scenario: {our_scenario}", *condition,
                           f"- **THEN** {demands[0]}", *(f"- **AND** {more}" for more in demands[1:])])
        file.write_text(with_planted(file.read_text(encoding="utf-8"), block), encoding="utf-8", newline="\n")
        (out / name / "against").write_text(spec + "\n", encoding="utf-8")
        label = {(s["capability"], s["requirement"], s["scenario"]): label
                 for label, s in merge(out / name / change).scenarios.items() if s["status"] != "removed"}
        listed[name] = [[label[spec, requirement, scenario], label[deltas[0].parent.name, our_requirement, our_scenario]]]
        written.append(case)
    if written:
        (out / "cases.json").write_text(json.dumps(written, indent=1), encoding="utf-8")
        (out / "listed.json").write_text(json.dumps({"pairs": listed}, indent=1), encoding="utf-8")
    print(f"\nwrote {len(written)} planted changes to {out}")


if __name__ == "__main__":
    main()
