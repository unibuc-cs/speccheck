"""What the code of the herbarium desk declares, as a catalog file. No LLM.

    python export_catalog.py CATALOG        (from this folder)

The names and connections of CATALOG are written anew from the code: the tools and the
assistants of herbarium/desk.py, and the limits of herbarium/limits.toml with the comment on
each line. The facts of CATALOG are kept, and each is looked up in the code again: a fact whose
quote is no longer in its file is printed, to be read again.

The format of a catalog is in ../../README.md.
"""

import json
import re
import sys
from pathlib import Path

from herbarium.desk import ASSISTANTS, LIMITS, TOOLS

CODE = Path(__file__).parent / "herbarium"


def _line(file: str, start: str) -> int:
    """The number of the first line of `file` that holds `start`, counted from 1."""
    lines = (CODE / file).read_text(encoding="utf-8").splitlines()
    return next(number for number, line in enumerate(lines, 1) if start in line)


def declared() -> tuple[list[dict], list[dict]]:
    names, connections = [], []
    for tool in TOOLS.values():
        names.append({"name": tool.name, "kind": "tool", "is": tool.kind, "says": tool.does,
                      "source": f"desk.py:{_line('desk.py', f'Tool(\"{tool.name}\"')}"})
    for assistant in ASSISTANTS.values():
        source = f"desk.py:{_line('desk.py', f'Assistant(\"{assistant.name}\"')}"
        entry = {"name": assistant.name, "kind": "assistant", "says": assistant.does, "source": source}
        if assistant.hands_over:
            entry["is"] = "hands work over"
            # In the code this is a mark on one assistant. Here it is also a connection to each of the others:
            # the check shows a connection as "these and no others", and so says who does not hand work over.
            connections += [{"from": assistant.name, "link": "hands work over to", "to": other, "source": source}
                            for other in ASSISTANTS if other != assistant.name]
        names.append(entry)
        connections += [{"from": assistant.name, "link": "has tool", "to": tool, "source": source} for tool in assistant.tools]
    lines = (CODE / "limits.toml").read_text(encoding="utf-8").splitlines()
    for section, limits in LIMITS.items():
        for key, value in limits.items():
            number = next(n for n, line in enumerate(lines, 1) if line.startswith(f"{key} =")
                          and n > lines.index(f"[{section}]"))
            entry = {"name": f"{section}.{key}", "kind": "limit", "value": value, "source": f"limits.toml:{number}"}
            comment = re.search(r"\s#\s*(.+)$", lines[number - 1])
            if comment:
                entry["says"] = comment.group(1).strip()
            names.append(entry)
            for other in value if isinstance(value, list) else []:
                if other in TOOLS:
                    connections.append({"from": entry["name"], "link": "names", "to": other, "source": entry["source"]})
    return names, connections


def _plain(text: str) -> str:
    """`text` as one line of words: without the marks of a comment, the quotes of a docstring and the line breaks."""
    return " ".join(" ".join(re.sub(r"^\s*#\s?", "", line) for line in text.replace('"""', " ").splitlines()).split())


def main() -> None:
    target = Path(sys.argv[1])
    catalog = json.loads(target.read_text(encoding="utf-8")) if target.exists() else {}
    names, connections = declared()
    catalog = {**catalog, "project": "The desk of a herbarium", "code": "code/herbarium",
               "names": names, "connections": connections, "facts": catalog.get("facts", [])}
    target.write_text(json.dumps(catalog, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(f"{len(names)} names, {len(connections)} connections, {len(catalog['facts'])} facts")
    for fact in catalog["facts"]:
        if fact.get("from") == "comment":
            file = CODE / fact["source"].split(":")[0]
            if _plain(fact["quote"]) not in _plain(file.read_text(encoding="utf-8")):
                print(f"  to read again: {fact['id']} ({fact['source']}): the quote is no longer there")


if __name__ == "__main__":
    main()
