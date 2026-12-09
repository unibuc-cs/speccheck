"""What the code of the lock office declares, as a catalog file. No LLM.

    python export_catalog.py CATALOG        (from this folder)

The names and connections of CATALOG are written anew from the code: the tools, the roles and the
table of who passes work to whom of lock/office.py, and the numbers of lock/settings.py with the
comment on each. The facts of CATALOG are kept, and each is looked up in the code again: a fact
whose quote is no longer in its file is printed, to be read again.

The format of a catalog is in ../../../eval35/README.md.
"""

import json
import re
import sys
from pathlib import Path

from lock import settings
from lock.office import PASSES_TO, ROLES, TOOLS

CODE = Path(__file__).parent / "lock"


def _line(file: str, start: str, after: int = 0) -> int:
    """The number of the first line of `file` after line `after` that holds `start`, counted from 1."""
    lines = (CODE / file).read_text(encoding="utf-8").splitlines()
    return next(number for number, line in enumerate(lines, 1) if start in line and number > after)


def _comment(file: str, number: int) -> str:
    """The comment on line `number` of `file`, or the comment lines right above it."""
    lines = (CODE / file).read_text(encoding="utf-8").splitlines()
    same = re.search(r"\s#\s*(.+)$", lines[number - 1])
    if same:
        return same.group(1).strip()
    above = []
    while number >= 2 and lines[number - 2].lstrip().startswith("#"):
        above.insert(0, lines[number - 2].lstrip().lstrip("#").strip())
        number -= 1
    return " ".join(above)


def declared() -> tuple[list[dict], list[dict]]:
    names, connections = [], []
    for tool in TOOLS.values():
        source = f"office.py:{_line('office.py', f'Tool(\"{tool.name}\"')}"
        names.append({"name": tool.name, "kind": "tool", "is": tool.kind, "says": tool.does, "source": source})
        # Who may use a tool is declared on the tool.
        connections += [{"from": role, "link": "may use", "to": tool.name, "source": source} for role in tool.roles]
    for role, does in ROLES.items():
        names.append({"name": role, "kind": "role", "says": does, "source": f"office.py:{_line('office.py', f'\"{role}\": \"')}"})
    table = _line("office.py", "PASSES_TO = {")
    for role, others in PASSES_TO.items():
        source = f"office.py:{_line('office.py', f'\"{role}\": (', table)}"
        connections += [{"from": role, "link": "passes work to", "to": other, "source": source} for other in others]
    for key in ("MOVES", "CAPS"):
        start = _line("settings.py", f"{key} = {{")
        for name, value in getattr(settings, key).items():
            names.append({"name": f"{key.lower()}.{name}", "kind": "limit", "value": value,
                          "says": _comment("settings.py", start), "source": f"settings.py:{_line('settings.py', f'\"{name}\":', start)}"})
            if name in TOOLS:
                connections.append({"from": f"{key.lower()}.{name}", "link": "limits", "to": name,
                                    "source": f"settings.py:{_line('settings.py', f'\"{name}\":', start)}"})
    for key in ("PASSAGE_MOVES", "BOATS_PER_LOCKING", "TOLL"):
        number = _line("settings.py", f"{key} =")
        names.append({"name": key.lower(), "kind": "limit", "value": getattr(settings, key),
                      "says": _comment("settings.py", number), "source": f"settings.py:{number}"})
    return names, connections


def _plain(text: str) -> str:
    """`text` as one line of words: without the marks of a comment, the quotes of a docstring and the line breaks."""
    return " ".join(" ".join(re.sub(r"^\s*#\s?", "", line) for line in text.replace('"""', " ").splitlines()).split())


def main() -> None:
    target = Path(sys.argv[1])
    catalog = json.loads(target.read_text(encoding="utf-8")) if target.exists() else {}
    names, connections = declared()
    catalog = {**catalog, "project": "The office of a canal lock", "code": "code/lock",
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
