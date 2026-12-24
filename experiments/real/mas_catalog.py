"""Write what the code of mas-pipeline declares into a catalog file. No LLM.

    uv run --with pyyaml python -m experiments.real.mas_catalog CODE CATALOG

CODE     a copy of the project's code: its folders agents, pipelines, skills, config and src
CATALOG  the catalog file (JSON). The script writes its names and connections
         afresh from the code and keeps the facts as they are.

The format of a catalog is in experiments/sets/eval35/README.md. This script
fits mas-pipeline only. It knows that
    an agent     is a file agents/<name>.md that begins with a YAML header, and
                 that the header's `tools` and `skills` are what the agent has;
    a tool       is a class with a `name` and a `description` whose base is a
                 `...Tool`, anywhere under src;
    a skill      is a file skills/<name>.md with such a header;
    a pipeline   is a file pipelines/<name>.yaml whose nodes each name the
                 agent that runs them (`role`);
    a setting    is a value in config/settings.yaml, named by its path
                 (`agent.max_turns`).
The facts are written afterwards by `python -m speccheck.catalog CODE CATALOG`.
"""

import ast
import json
import re
import sys
from pathlib import Path

import yaml


def _header(path: Path) -> tuple[dict, list[str]]:
    """Return the YAML header of a Markdown file, and the file's lines."""
    text = path.read_text(encoding="utf-8")
    parts = text.split("---", 2)
    return (yaml.safe_load(parts[1]) or {} if len(parts) == 3 else {}), text.splitlines()


def _line(lines: list[str], key: str, start: int = 0) -> int:
    """Return the number of the first line from `start` on that begins with `key:`, counting from 1."""
    return next((number for number, line in enumerate(lines[start:], start + 1) if line.strip().startswith(f"{key}:")),
                start + 1)


def _tools(code: Path) -> list[dict]:
    """Return a name for each tool class under src."""
    found = []
    for path in sorted((code / "src").rglob("*.py")):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if not isinstance(node, ast.ClassDef):
                continue
            if not any(getattr(base, "id", getattr(base, "attr", "")).endswith("Tool") for base in node.bases):
                continue
            own = {target.id: (statement.value, statement.lineno) for statement in node.body
                   if isinstance(statement, ast.Assign) for target in statement.targets if isinstance(target, ast.Name)}
            try:
                name, says = ast.literal_eval(own["name"][0]), ast.literal_eval(own["description"][0])
            except (KeyError, ValueError):
                continue  # a base class, or a tool that gets its name when it's made
            found.append({"name": name, "kind": "tool", "says": " ".join(says.split()),
                          "source": f"{path.relative_to(code).as_posix()}:{own['name'][1]}"})
    return found


def _with_header(code: Path, folder: str, kind: str) -> tuple[list[dict], list[dict]]:
    """Return a name for each Markdown file of `folder`, and a connection for each tool and skill its header lists."""
    names, connections = [], []
    for path in sorted((code / folder).glob("*.md")):
        header, lines = _header(path)
        file = f"{folder}/{path.name}"
        # What the header says besides the description and the lists: `readonly: true`, `max_turns: 30`.
        marks = ", ".join(f"{key}: {str(value).lower() if isinstance(value, bool) else value}"
                          for key, value in header.items() if key not in ("description", "tools", "skills", "name"))
        names.append({"name": path.stem, "kind": kind, "says": str(header.get("description", "")).strip(),
                      **({"is": marks} if marks else {}), "source": f"{file}:{_line(lines, 'description')}"})
        for key, link in (("tools", "has tool"), ("skills", "has skill")):
            for other in header.get(key) or []:
                connections.append({"from": path.stem, "link": link, "to": other, "source": f"{file}:{_line(lines, key)}"})
    return names, connections


def _pipelines(code: Path) -> tuple[list[dict], list[dict]]:
    """Return a name for each pipeline, and a connection for each agent that one of its nodes names."""
    names, connections = [], []
    for path in sorted((code / "pipelines").glob("*.y*ml")):
        text = path.read_text(encoding="utf-8")
        pipeline, lines = yaml.safe_load(text) or {}, text.splitlines()
        file, name = f"pipelines/{path.name}", pipeline.get("pipeline", path.stem)
        names.append({"name": name, "kind": "pipeline", "says": str(pipeline.get("description", "")).strip(),
                      "source": f"{file}:{_line(lines, 'pipeline')}"})
        at = 0
        for node in pipeline.get("nodes") or []:
            at = _line(lines, "- name", at)
            if node.get("role"):
                connections.append({"from": name, "link": "runs agent", "to": node["role"], "source": f"{file}:{at}"})
    return names, connections


def _settings(code: Path) -> list[dict]:
    """Return a name for each value of config/settings.yaml, with the comment on its line or just above it."""
    path = code / "config" / "settings.yaml"
    if not path.exists():
        return []
    lines, found, above = path.read_text(encoding="utf-8").splitlines(), [], []
    values = yaml.safe_load("\n".join(lines)) or {}
    keys: list[tuple[int, str]] = []  # the keys the current line is under: (indent, key)
    for number, line in enumerate(lines, 1):
        if line.strip().startswith("#"):
            above.append(line.strip().lstrip("# "))
            continue
        entry = re.match(r"^(\s*)([\w.-]+):\s*(.*)$", line)
        if not entry:
            above = []
            continue
        indent = len(entry.group(1))
        keys = [(depth, key) for depth, key in keys if depth < indent] + [(indent, entry.group(2))]
        value = values
        for _, key in keys:
            value = value.get(key) if isinstance(value, dict) else None
        if value is not None and not isinstance(value, dict):
            comment = re.search(r"\s#\s*(.+)$", entry.group(3))
            says = " ".join(above + ([comment.group(1).strip()] if comment else []))
            found.append({"name": ".".join(key for _, key in keys), "kind": "setting", "value": value,
                          **({"says": says} if says else {}), "source": f"config/settings.yaml:{number}"})
        above = []
    return found


def declared(code: Path) -> tuple[list[dict], list[dict]]:
    """Return the names and connections that the code under `code` declares."""
    agents, has = _with_header(code, "agents", "agent")
    skills, needs = _with_header(code, "skills", "skill")
    pipelines, runs = _pipelines(code)
    return _tools(code) + agents + skills + pipelines + _settings(code), has + needs + runs


def main() -> None:
    code, target = Path(sys.argv[1]), Path(sys.argv[2])
    catalog = json.loads(target.read_text(encoding="utf-8")) if target.exists() else {}
    names, connections = declared(code)
    catalog = {**catalog, "project": "mas-pipeline", "names": names, "connections": connections,
               "facts": catalog.get("facts", [])}
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(catalog, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    kinds: dict[str, int] = {}
    for entry in names:
        kinds[entry["kind"]] = kinds.get(entry["kind"], 0) + 1
    print(", ".join(f"{count} {kind}s" for kind, count in kinds.items()), f"and {len(connections)} connections")


if __name__ == "__main__":
    main()
