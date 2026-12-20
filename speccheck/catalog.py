"""Write the facts of a project's catalog: what the comments in its code say the system does. LLM.

A spec can ask for something that the code of its project doesn't allow, and no other
spec says so. The catalog is where the tool reads what the code allows. It's one JSON
file with three lists:

    names        the things that the code declares: a tool, an agent, a setting
    connections  which name is tied to which: an agent has a tool
    facts        what a comment of the code says about how the system behaves

A script of the project writes the names and the connections from the code. This
module writes the facts, with the model, and nobody edits their words:

    python -m speccheck.catalog CODE CATALOG --base-url http://localhost:18200/v1

1. Every text file under CODE goes to the model, with the names of CATALOG.
2. The model goes through the file's comments and docstrings. For each statement it
   copies the words and says whether they describe how the system behaves. If they do,
   it writes the behaviour as one sentence.
3. Such a sentence is kept as a fact only if the copied words are in the file. It gets
   their place, `file:line`, and the names of the catalog that it's about.

The catalog is kept over time: you run the command again after the code has changed,
the model reads only the files that changed, and a fact stays as long as the lines of
its comment stand (`update` has the details).

A fact has a status. "proposed": the model wrote it, and nobody has looked. A developer
who has read it sets "confirmed", or "struck" for a fact that's wrong. The check against
the code (code_check.py) doesn't use a struck fact. It stays in the file, so the next
reading doesn't propose it again.
"""

import argparse
import hashlib
import json
import re
from pathlib import Path

from .llm import LLM, TEXT, array_schema, in_threads, object_schema

# The files that are read, and how much of one goes into one request.
SUFFIXES = {".py", ".yaml", ".yml", ".toml", ".md"}
PIECE = 12_000  # characters
MAX_TOKENS = 8192
MARK = 6  # characters of the digest that the catalog holds of each line of a file

# The model goes through every statement of the comments, also those that aren't
# facts, and says of each whether it's about how the system behaves.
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

FACTS_SCHEMA = object_schema(statements=array_schema(object_schema(
    quote=TEXT, says={"type": "string", "enum": ["behaviour", "other"]}, text=TEXT, about=array_schema(TEXT))))


def plain(text: str) -> str:
    """Return `text` as one line of words, without comment marks, docstring quotes or line breaks."""
    return " ".join(" ".join(re.sub(r"^\s*#\s?", "", line) for line in text.replace('"""', " ").splitlines()).split())


def _pieces(text: str, size: int = PIECE, first: int = 1) -> list[tuple[int, str]]:
    """Cut `text` between lines into pieces of at most `size` characters: (first line number, piece)."""
    pieces, start, lines, length = [], first, [], 0
    for number, line in enumerate(text.splitlines(keepends=True), start=first):
        if lines and length + len(line) > size:
            pieces.append((start, "".join(lines)))
            start, lines, length = number, [], 0
        lines.append(line)
        length += len(line)
    return pieces + ([(start, "".join(lines))] if lines else [])


def _line(piece: str, first: int, quote: str) -> int | None:
    """Return the line of the file on which `quote` begins, or None if the piece doesn't hold it."""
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
    """Ask the model about the statements in one piece of a file, and return its entries with their `line`.

    An entry's `line` is the one its words are on, and an entry whose words aren't in the
    piece is left out. An answer that's cut off is no answer: then we ask about the
    piece in two halves.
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


def draft(llm: LLM, code: Path, names: list[dict], temperature: float = 0.0, only: set[str] | None = None) -> list[dict]:
    """Return the facts that the comments of the files under `code` state, in the order of the files.

    only  read these files and no others (paths relative to `code`)
    """
    known = {entry["name"] for entry in names}
    listing = "\n".join(f"- {entry['name']} ({entry['kind']})" for entry in names)
    files = sorted(path for path in code.rglob("*") if path.is_file() and path.suffix in SUFFIXES
                   and (only is None or path.relative_to(code).as_posix() in only))
    work = [(path.relative_to(code).as_posix(), first, piece)
            for path in files for first, piece in _pieces(path.read_text(encoding="utf-8"))]
    answers = in_threads(lambda item: statements(llm, listing, *item, temperature), work)

    facts, seen = [], set()
    for (file, _, _), entries in zip(work, answers):
        for entry in entries:
            key = (file, plain(entry["quote"]))
            if entry["says"] != "behaviour" or not entry["text"].strip() or key in seen:
                continue
            seen.add(key)
            facts.append({"id": f"F{len(facts) + 1}", "text": " ".join(entry["text"].split()),
                          "about": [name for name in dict.fromkeys(entry["about"]) if name in known],
                          "from": "comment", "quote": plain(entry["quote"]),
                          "source": f"{file}:{entry['line']}", "status": "proposed"})
    return facts


def _where(text: str, quote: str) -> tuple[int, int] | None:
    """Return the first and last lines of `text` that hold `quote`, counted from 1, or None if it isn't there.

    Words that are there several times are taken where they're last, as in `_line`.
    """
    words, parts = plain(quote), [plain(line) for line in text.splitlines()]
    starts, at = [], 0
    for part in parts:  # where the words of each line begin in the words of the whole text
        starts.append(at)
        at += len(part) + 1 if part else 0
    found = " ".join(part for part in parts if part).rfind(words)
    if not words or found < 0:
        return None
    first, last = (max(index for index, start in enumerate(starts) if parts[index] and start <= place)
                   for place in (found, found + len(words) - 1))
    return first + 1, last + 1


def _line_digests(text: str) -> list[str]:
    """Return a short digest of each line of `text`, the same however the line is indented."""
    return [hashlib.sha256(" ".join(line.split()).encode("utf-8")).hexdigest()[:MARK] for line in text.splitlines()]


def _file(fact: dict) -> str:
    """Return the file a fact's words are in (its "source" is `file:line`)."""
    return fact["source"].rsplit(":", 1)[0]


def update(llm: LLM, code: Path, catalog: dict, temperature: float = 0.0) -> dict:
    """Bring the facts of `catalog` up to date with the code under `code`, in place.

    A file that hasn't changed since the last reading isn't read again: the catalog holds a
    short digest of each line of every file, under "files". A changed file is read whole,
    but only what the model says of new or changed lines becomes a new fact, with the next
    id. A fact is kept by the lines that hold its copied words, not by what the model says
    this time: while they stand, it keeps its id, sentence and status, and gets its new
    line number. A fact with a changed line, or whose words are gone, is taken out. A
    catalog without facts gets its first draft.

    Return {"read": the files the model read, "kept": how many facts were kept, "new": the
    new facts, "changed": the facts taken out because their lines changed, "gone": those
    whose words are no longer there}.
    """
    texts = {path.relative_to(code).as_posix(): path.read_text(encoding="utf-8")
             for path in sorted(code.rglob("*")) if path.is_file() and path.suffix in SUFFIXES}
    marks = {file: _line_digests(text) for file, text in texts.items()}
    # The digests of the lines of each file at its last reading (catalog["files"]).
    seen = {file: {record[at:at + MARK] for at in range(0, len(record), MARK)}
            for file, record in catalog.get("files", {}).items()}
    # The files that are new or have changed since then: the model reads these.
    read = {file for file in texts if "".join(marks[file]) != catalog.get("files", {}).get(file)}
    # The lines of each file to read that weren't there at its last reading, counted from 1.
    fresh = {file: {number for number, mark in enumerate(marks[file], 1) if mark not in seen.get(file, ())}
             for file in read}
    known = {entry["name"] for entry in catalog["names"]}
    kept, changed, gone = [], [], []
    for fact in catalog.get("facts", []):
        if fact.get("from") != "comment":  # a fact that isn't from a comment is left as it is
            kept.append(fact)
            continue
        file = _file(fact)
        where = _where(texts[file], fact["quote"]) if file in texts else None
        lines = set(range(where[0], where[1] + 1)) if where else set()
        if where is None:
            gone.append(fact)
        elif file in seen and lines & fresh.get(file, set()):
            changed.append(fact)
        else:
            # Its `about` loses the names the catalog no longer has.
            kept.append({**fact, "about": [name for name in fact["about"] if name in known],
                         "source": f"{file}:{where[0]}"})
            if file not in seen:
                # The catalog holds no digests of this file: the fact is kept, and only
                # the other lines count as new.
                fresh[file] -= lines

    number = max((int(fact["id"][1:]) for fact in catalog.get("facts", []) if re.fullmatch(r"F\d+", fact["id"])),
                 default=0)
    new = []
    for fact in draft(llm, code, catalog["names"], temperature, only=read) if read else []:
        file = _file(fact)
        where = _where(texts[file], fact["quote"])
        if where is None or not set(range(where[0], where[1] + 1)) & fresh[file]:
            continue  # nothing of it is new
        number += 1
        new.append({**fact, "id": f"F{number}", "source": f"{file}:{where[0]}"})

    order = {file: index for index, file in enumerate(texts)}
    placed = [fact for fact in kept + new if fact.get("from") == "comment"]
    placed.sort(key=lambda fact: (order[_file(fact)], int(fact["source"].rsplit(":", 1)[1])))
    catalog["facts"] = placed + [fact for fact in kept if fact.get("from") != "comment"]
    catalog["files"] = {file: "".join(marks[file]) for file in texts}
    return {"read": sorted(read), "kept": len(kept), "new": new, "changed": changed, "gone": gone}


def main() -> None:
    """Run the command: write the facts into the catalog file, and print what was kept, added and taken out."""
    parser = argparse.ArgumentParser(prog="python -m speccheck.catalog", description=__doc__.split("\n\n")[0],
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("code", type=Path, help="the folder with the project's code")
    parser.add_argument("catalog", type=Path, help="the catalog, with its names and connections. Its facts are "
                                                   "written; those that it has are kept while their lines stand")
    parser.add_argument("--base-url", required=True, help="ask the LLM at this OpenAI-compatible server")
    parser.add_argument("--model", help="the model's name on that server (default: the first it offers)")
    parser.add_argument("--reasoning", choices=["none", "low", "medium", "high"],
                        help="how much the model is to think before it answers")
    parser.add_argument("--temperature", type=float, default=0.0)
    args = parser.parse_args()

    catalog = json.loads(args.catalog.read_text(encoding="utf-8"))
    llm = LLM(args.base_url, args.model, args.reasoning)
    first = not catalog.get("facts")
    done = update(llm, args.code, catalog, args.temperature)
    args.catalog.write_text(json.dumps(catalog, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(f"{len(catalog['facts'])} facts: {done['kept']} kept, {len(done['new'])} new, {len(done['changed'])} taken "
          f"out because their lines changed, {len(done['gone'])} because their words are gone. "
          f"{len(done['read'])} of {len(catalog['files'])} files read by {llm.model}")
    for fact in done["gone"]:
        print(f"gone     {fact['id']} ({fact['source']}, {fact['status']}): {fact['text']}")
    for fact in done["changed"]:
        print(f"changed  {fact['id']} ({fact['source']}, {fact['status']}): {fact['text']}")
    for fact in [] if first else done["new"]:  # in a first draft every fact is new
        print(f"new      {fact['id']} ({fact['source']}): {fact['text']}")


if __name__ == "__main__":
    main()
