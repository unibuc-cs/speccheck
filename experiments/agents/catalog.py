"""catalog.py: what the code of TestingTheAgents declares, as a catalog file. No LLM.

    uv run --with pyyaml python -m experiments.agents.catalog SUT CATALOG

SUT      the application's code (TestingTheAgents/trace-eval/traceeval/sut)
CATALOG  the catalog file (JSON). Its names and connections are written anew
         from the code; its facts are kept as they are, and each is looked up
         in the code again.

A catalog has three lists (the format is in experiments/sets/eval35/README.md):

    names        the things the code declares: a tool with its kind, an agent,
                 a setting with its value, a skill; each with what the code
                 says of it in the same place, and that place
    connections  which agent has which tool and skill; which setting names
                 which tool or agent
    facts        what a comment or a developer says about how the system
                 behaves. This script writes none. It prints the facts whose
                 quote is no longer in the file they name: the code changed
                 there. `python -m speccheck.catalog SUT CATALOG` then reads
                 the changed files again and takes these facts out.

The script is this project's: it knows that a tool is a function under
`@tool(name, kind, description)`, an agent a YAML file under agents/, and the
settings the file config/runtime.yaml. Another project needs its own.
"""

import ast
import json
import re
import sys
from pathlib import Path

import yaml


def _tools(sut: Path) -> list[dict]:
    """One name for each function under `@tool(name, kind, description, ...)`."""
    found = []
    for path in sorted((sut / "tools").glob("*.py")):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            for call in getattr(node, "decorator_list", []):
                if isinstance(call, ast.Call) and getattr(call.func, "id", "") == "tool":
                    name, kind, says = (ast.literal_eval(arg) for arg in call.args[:3])
                    found.append({"name": name, "kind": "tool", "is": kind, "says": says,
                                  "source": f"tools/{path.name}:{call.lineno}"})
    return found


def _line(lines: list[str], key: str, start: int = 0) -> int:
    """The number of the first line from `start` on that begins with `key:`, counted from 1."""
    return next(number for number, line in enumerate(lines[start:], start + 1) if line.strip().startswith(f"{key}:"))


def _agents(sut: Path) -> tuple[list[dict], list[dict]]:
    """One name for each agent definition, and a connection for each tool and skill it lists."""
    names, connections = [], []
    for path in sorted((sut / "agents").glob("*.yaml")):
        text = path.read_text(encoding="utf-8")
        agent, lines = yaml.safe_load(text), text.splitlines()
        entry = {"name": agent["name"], "kind": "agent", "says": agent["description"],
                 "source": f"agents/{path.name}:{_line(lines, 'name')}"}
        if agent.get("orchestrator"):
            entry["is"] = "orchestrator"
        names.append(entry)
        for key, link in (("tools", "has tool"), ("skills", "has skill")):
            for other in agent.get(key, []):
                connections.append({"from": agent["name"], "link": link, "to": other,
                                    "source": f"agents/{path.name}:{_line(lines, key)}"})
    return names, connections


def _skills(sut: Path) -> list[dict]:
    """One name for each skill: a folder with a SKILL.md that begins with a YAML header."""
    found = []
    for path in sorted((sut / "skills").glob("*/SKILL.md")):
        text = path.read_text(encoding="utf-8")
        header = yaml.safe_load(text.split("---")[1])
        found.append({"name": header["name"], "kind": "skill", "says": header["description"],
                      "source": f"skills/{path.parent.name}/SKILL.md:{_line(text.splitlines(), 'name')}"})
    return found


def _settings(sut: Path) -> list[dict]:
    """One name for each setting of config/runtime.yaml, with its value and the comment on its line."""
    text = (sut / "config" / "runtime.yaml").read_text(encoding="utf-8")
    lines, found = text.splitlines(), []
    for section, settings in yaml.safe_load(text).items():
        start = _line(lines, section)
        for key, value in settings.items():
            number = _line(lines, key, start)
            entry = {"name": f"{section}.{key}", "kind": "setting", "value": value,
                     "source": f"config/runtime.yaml:{number}"}
            comment = re.search(r"\s#\s*(.+)$", lines[number - 1])
            if comment:
                entry["says"] = comment.group(1).strip()
            found.append(entry)
    return found


def declared(sut: Path) -> tuple[list[dict], list[dict]]:
    """The names and the connections that the code under `sut` declares."""
    agents, connections = _agents(sut)
    settings = _settings(sut)
    names = _tools(sut) + agents + _skills(sut) + settings
    known = {entry["name"] for entry in names if entry["kind"] in ("tool", "agent")}
    for setting in settings:  # a setting that names a tool or an agent: `tools.requires_approval`, `routing.default_agent`
        values = setting["value"] if isinstance(setting["value"], list) else [setting["value"]]
        for value in values:
            if isinstance(value, str) and value in known:
                connections.append({"from": setting["name"], "link": "names", "to": value, "source": setting["source"]})
    return names, connections


def _plain(text: str) -> str:
    """`text` as one line of words: without the marks of a comment, the quotes of a docstring and the line breaks."""
    return " ".join(" ".join(re.sub(r"^\s*#\s?", "", line) for line in text.replace('"""', " ").splitlines()).split())


def stale(sut: Path, facts: list[dict]) -> list[dict]:
    """The facts from a comment whose quote is no longer in the file that they name."""
    gone = []
    for fact in facts:
        if fact.get("from") != "comment":
            continue
        path = sut / fact["source"].split(":")[0]
        words = _plain(path.read_text(encoding="utf-8")) if path.exists() else ""
        if _plain(fact["quote"]) not in words:
            gone.append(fact)
    return gone


def main() -> None:
    sut, target = Path(sys.argv[1]), Path(sys.argv[2])
    catalog = json.loads(target.read_text(encoding="utf-8")) if target.exists() else {}
    names, connections = declared(sut)
    catalog = {**catalog, "project": catalog.get("project", "ContentOps, the application of TestingTheAgents"),
               "code": catalog.get("code", "trace-eval/traceeval/sut"),
               "names": names, "connections": connections, "facts": catalog.get("facts", [])}
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(catalog, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    kinds = {}
    for entry in names:
        kinds[entry["kind"]] = kinds.get(entry["kind"], 0) + 1
    print(", ".join(f"{count} {kind}s" for kind, count in kinds.items()), f"and {len(connections)} connections")
    gone = stale(sut, catalog["facts"])
    print(f"{len(catalog['facts'])} facts, {len(gone)} to read again")
    for fact in gone:
        print(f"  {fact['id']} ({fact['source']}): the quote is no longer there")


if __name__ == "__main__":
    main()
