"""catalog.py: what the code of a project says about itself, in one file. LLM.

A spec can ask for something that the code of its project does not allow,
and no other spec says so. The catalog is where the tool reads what the code
allows. It is one JSON file with three lists:

    names        the things that the code declares: a tool, an agent, a setting
    connections  which name is tied to which: an agent has a tool
    facts        what a comment of the code says about how the system behaves

A script of the project writes the names and the connections from the code.
This module writes the facts, with the model, and nobody edits them by hand:

    python -m speccheck.catalog CODE CATALOG --base-url http://localhost:18200/v1

1. Every text file under CODE goes to the model, with the names of CATALOG.
2. The model goes through the comments and docstrings of the file. Of each
   statement it copies the words and says whether they describe how the
   system behaves. If they do, it writes the behaviour as one sentence.
3. Such a sentence is kept as a fact only if the copied words are in the
   file. It gets their place, `file:line`, and the names of the catalog
   that it is about.

The facts that are already in CATALOG are replaced.
"""

import argparse
import json
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .llm import LLM

# The files that are read, and how much of one goes into one request.
SUFFIXES = {".py", ".yaml", ".yml", ".toml", ".md"}
PIECE = 12_000  # characters
MAX_TOKENS = 8192

# The model is asked for every statement, also those that are no fact. Asked
# for the facts alone it sometimes gave an empty list for a file in which it
# found a dozen when it was asked again (Qwen4-35B-A3B, 2026-12-09).
FACTS_SYSTEM = """\
You read one file of the code of a software project. Go through its comments \
and docstrings from the top of the file to its end, and give one entry for \
each statement that they make. A statement is a sentence, or a clause that \
says one thing.

For every entry give:
- "quote": the words of the statement, copied from the file exactly as they \
stand there.
- "says": "behaviour" if the statement says how the system behaves: a limit, \
a condition under which something is refused or allowed, what an action \
changes, what is counted, who may do what. "other" for everything else: how \
the code is organised, how something is implemented, what a parameter is \
called, an example of use, a note for developers.
- "text": for "behaviour", one sentence that says the behaviour in plain \
words and is complete by itself. Name the things it is about; do not write \
"this function", "this file" or "it". Say only what the statement says: read \
nothing off the code, and add nothing that you know from elsewhere. For \
"other", an empty text.
- "about": for "behaviour", the names from the list of names that the \
statement is about. For "other", an empty list.

A file without comments and docstrings has no entries.

Example, from the code of a ski lift:

    MAX_WIND = 60  # the lift stops taking new riders above this wind speed (km/h)

    def board(self, pass_id):
        \"\"\"Called by the gate controller, once for each scan.

        A day pass that was scanned less than ten minutes ago does not open
        the gate again.
        \"\"\"

{"statements": [
 {"quote": "the lift stops taking new riders above this wind speed (km/h)",
  "says": "behaviour",
  "text": "The lift takes no new riders when the wind speed is above 60 km/h.",
  "about": ["MAX_WIND"]},
 {"quote": "Called by the gate controller, once for each scan.",
  "says": "other", "text": "", "about": []},
 {"quote": "A day pass that was scanned less than ten minutes ago does not open the gate again.",
  "says": "behaviour",
  "text": "A day pass does not open the gate again within ten minutes after it was scanned.",
  "about": ["board"]}]}
"""

FACTS_SCHEMA = {
    "type": "object",
    "properties": {"statements": {"type": "array", "items": {
        "type": "object",
        "properties": {"quote": {"type": "string"},
                       "says": {"type": "string", "enum": ["behaviour", "other"]},
                       "text": {"type": "string"},
                       "about": {"type": "array", "items": {"type": "string"}}},
        "required": ["quote", "says", "text", "about"],
        "additionalProperties": False}}},
    "required": ["statements"],
    "additionalProperties": False,
}


def plain(text: str) -> str:
    """`text` as one line of words: without the marks of a comment, the quotes of a docstring and the line breaks."""
    return " ".join(" ".join(re.sub(r"^\s*#\s?", "", line) for line in text.replace('"""', " ").splitlines()).split())


def _pieces(text: str, size: int = PIECE, first: int = 1) -> list[tuple[int, str]]:
    """`text` in pieces of at most `size` characters, cut between lines: (first line number, piece)."""
    pieces, start, lines, length = [], first, [], 0
    for number, line in enumerate(text.splitlines(keepends=True), start=first):
        if lines and length + len(line) > size:
            pieces.append((start, "".join(lines)))
            start, lines, length = number, [], 0
        lines.append(line)
        length += len(line)
    return pieces + ([(start, "".join(lines))] if lines else [])


def _line(piece: str, first: int, quote: str) -> int | None:
    """The line of the file on which `quote` begins, or None if the piece does not hold it."""
    words = plain(quote)
    if not words or words not in plain(piece):
        return None
    lines = piece.splitlines()
    # The quote begins on the last line from which the rest of the piece still holds it.
    for index in range(len(lines) - 1, -1, -1):
        if words in plain("\n".join(lines[index:])):
            return first + index
    return first


def statements(llm: LLM, listing: str, file: str, first: int, piece: str, temperature: float = 0.0) -> list[dict]:
    """What the model says of each statement in one piece of a file; each entry gets the `line` its words are on.

    An entry whose words are not in the piece is left out. An answer that is
    cut off is no answer: the piece is then asked for in two halves.
    """
    user = f"The names:\n{listing}\n\nThe file `{file}`:\n\n{piece}"
    answers = llm.ask(FACTS_SYSTEM, user, FACTS_SCHEMA, temperature=temperature, max_tokens=MAX_TOKENS)
    if not answers:
        halves = _pieces(piece, len(piece) // 2 + 1, first)
        if len(halves) < 2:
            return []
        return [entry for start, half in halves for entry in statements(llm, listing, file, start, half, temperature)]
    entries = [{**entry, "line": _line(piece, first, entry["quote"])} for entry in answers[0]["statements"]]
    return [entry for entry in entries if entry["line"] is not None]


def draft(llm: LLM, code: Path, names: list[dict], temperature: float = 0.0) -> list[dict]:
    """The facts that the comments of the files under `code` state, in the order of the files."""
    known = {entry["name"] for entry in names}
    listing = "\n".join(f"- {entry['name']} ({entry['kind']})" for entry in names)
    files = sorted(path for path in code.rglob("*") if path.is_file() and path.suffix in SUFFIXES)
    work = [(path.relative_to(code).as_posix(), first, piece)
            for path in files for first, piece in _pieces(path.read_text(encoding="utf-8"))]
    with ThreadPoolExecutor(max_workers=16) as pool:  # LLM calls only
        answers = list(pool.map(lambda item: statements(llm, listing, *item, temperature), work))

    facts, seen = [], set()
    for (file, _, _), entries in zip(work, answers):
        for entry in entries:
            key = (file, plain(entry["quote"]))
            if entry["says"] != "behaviour" or not entry["text"].strip() or key in seen:
                continue
            seen.add(key)
            facts.append({"id": f"F{len(facts) + 1}", "text": " ".join(entry["text"].split()),
                          "about": [name for name in dict.fromkeys(entry["about"]) if name in known],
                          "from": "comment", "quote": " ".join(entry["quote"].split()),
                          "source": f"{file}:{entry['line']}", "status": "proposed"})
    return facts


def main() -> None:
    parser = argparse.ArgumentParser(prog="python -m speccheck.catalog", description=__doc__.split("\n\n")[0],
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("code", type=Path, help="the folder with the project's code")
    parser.add_argument("catalog", type=Path, help="the catalog, with its names and connections; its facts are written")
    parser.add_argument("--base-url", required=True, help="ask the LLM at this OpenAI-compatible server")
    parser.add_argument("--model", help="the model's name on that server (default: the first it offers)")
    parser.add_argument("--reasoning", choices=["none", "low", "medium", "high"],
                        help="how much the model is to think before it answers")
    parser.add_argument("--temperature", type=float, default=0.0)
    args = parser.parse_args()

    catalog = json.loads(args.catalog.read_text(encoding="utf-8"))
    llm = LLM(args.base_url, args.model, args.reasoning)
    catalog["facts"] = draft(llm, args.code, catalog["names"], args.temperature)
    args.catalog.write_text(json.dumps(catalog, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    files = len({fact["source"].rsplit(":", 1)[0] for fact in catalog["facts"]})
    print(f"{len(catalog['facts'])} facts from {files} files, written by {llm.model}")


if __name__ == "__main__":
    main()
