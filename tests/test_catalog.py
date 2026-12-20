"""Tests for catalog.py: the model writes the facts of a catalog, and they're kept over time (steps 61 and 65).

No LLM, no GPU: a stand-in with fixed answers takes the LLM's place.
"""

from speccheck.catalog import _where, draft, update
from speccheck.code_check import catalog_excerpt


class Inventing:
    """A stand-in for llm.LLM that answers with three statements.

    One is quoted over two lines of the file, one isn't in the file, and one isn't about behaviour.
    """

    def ask(self, system, user, schema, samples=1, temperature=0.0, max_tokens=4096):
        return [{"statements": [
            {"quote": "The gate opens at dawn.", "says": "behaviour", "text": "The gate opens at dawn.",
             "about": ["gate", "moon"]},
            {"quote": "The gate never opens.", "says": "behaviour", "text": "The gate never opens.", "about": ["gate"]},
            {"quote": "closes at dusk", "says": "other", "text": "", "about": []}]}]


GATE = '"""The gate.\n\nThe gate opens\nat dawn."""\n# closes at dusk\n'


def test_a_statement_is_a_fact_only_with_words_of_the_file(tmp_path):
    (tmp_path / "gate.py").write_text(GATE, encoding="utf-8")
    (tmp_path / "gate.pyc").write_text("not read", encoding="utf-8")
    facts = draft(Inventing(), tmp_path, [{"name": "gate", "kind": "tool"}])
    assert facts == [{"id": "F1", "text": "The gate opens at dawn.", "about": ["gate"], "from": "comment",
                      "quote": "The gate opens at dawn.", "source": "gate.py:3", "status": "proposed"}]


def test_the_lines_that_hold_a_quote():
    assert _where(GATE, "The gate opens at dawn.") == (3, 4) and _where(GATE, "closes at dusk") == (5, 5)
    assert _where(GATE, "The gate.") == (1, 1) and _where(GATE, "gate opens at") == (3, 4)
    assert _where(GATE, "The gate opens at noon.") is None and _where(GATE, "") is None
    assert _where("# open\n\n# shut\n# open\n", "open") == (4, 4)  # the last place the words appear


class Reader:
    """A stand-in for llm.LLM that reads every comment of a file as a statement about behaviour."""

    model = "stand-in"

    def __init__(self):
        self.files = []

    def ask(self, system, user, schema, samples=1, temperature=0.0, max_tokens=4096):
        file, body = user.split("The file `", 1)[1].split("`:\n\n", 1)
        self.files.append(file)
        return [{"statements": [{"quote": line.split("# ", 1)[1], "says": "behaviour",
                                 "text": f"In {file}: {line.strip()}", "about": ["gate"]}
                                for line in body.splitlines() if "# " in line]}]


def test_a_catalog_is_kept_while_the_lines_of_its_comments_stand(tmp_path):
    gate, bell = tmp_path / "gate.py", tmp_path / "bell.py"
    gate.write_text("# the gate opens at dawn\nOPEN = 6  # the hour of opening\n# the gate closes at dusk\n", encoding="utf-8")
    bell.write_text("# the bell rings at noon\n", encoding="utf-8")
    of_the_team = {"id": "D1", "text": "The gate is green.", "about": ["gate"], "from": "team", "status": "confirmed"}
    catalog = {"names": [{"name": "gate", "kind": "tool"}], "connections": [], "facts": [of_the_team]}

    def listed():
        return [(fact["id"], fact.get("source"), fact["status"]) for fact in catalog["facts"]]

    # The first reading takes every file, and every comment becomes a fact. A fact not from a comment stays as it is.
    llm = Reader()
    done = update(llm, tmp_path, catalog)
    assert sorted(llm.files) == ["bell.py", "gate.py"] and done["kept"] == 1 and len(done["new"]) == 4
    assert listed() == [("F1", "bell.py:1", "proposed"), ("F2", "gate.py:1", "proposed"), ("F3", "gate.py:2", "proposed"),
                        ("F4", "gate.py:3", "proposed"), ("D1", None, "confirmed")]
    assert {file: len(record) for file, record in catalog["files"].items()} == {"bell.py": 6, "gate.py": 18}

    # Nothing changed, so no file is read and every fact is kept.
    llm = Reader()
    assert update(llm, tmp_path, catalog) == {"read": [], "kept": 5, "new": [], "changed": [], "gone": []}
    assert llm.files == []

    # A developer confirms two facts and strikes one. Then one file is edited: a line goes in at the top, the
    # hour on a comment's line goes up, and there's a new comment on storms. The other comments stand.
    for index, status in ((1, "confirmed"), (2, "confirmed"), (3, "struck")):
        catalog["facts"][index]["status"] = status
    gate.write_text("import bell\n# the gate opens at dawn\nOPEN = 7  # the hour of opening\n# the gate closes at dusk\n"
                    "# the gate stays shut in a storm\n", encoding="utf-8")
    llm = Reader()
    done = update(llm, tmp_path, catalog)
    assert llm.files == ["gate.py"] and done["read"] == ["gate.py"] and done["kept"] == 4 and done["gone"] == []
    assert [fact["id"] for fact in done["changed"]] == ["F3"] and [fact["id"] for fact in done["new"]] == ["F5", "F6"]
    # The confirmed fact has its new line. The fact about the hour is a new one, to be looked at again. The
    # struck fact is still there, and isn't proposed again.
    assert listed() == [("F1", "bell.py:1", "proposed"), ("F2", "gate.py:2", "confirmed"), ("F5", "gate.py:3", "proposed"),
                        ("F4", "gate.py:4", "struck"), ("F6", "gate.py:5", "proposed"), ("D1", None, "confirmed")]
    assert catalog["facts"][2]["text"] == "In gate.py: OPEN = 7 # the hour of opening"

    # The check isn't shown the struck fact.
    shown = catalog_excerpt(catalog, {"gate"})
    assert "the gate opens at dawn" in shown and "closes at dusk" not in shown and "The gate is green." in shown

    # A comment is reworded: its fact goes, and the new wording is a new fact.
    gate.write_text(gate.read_text(encoding="utf-8").replace("closes at dusk", "closes an hour after dusk"), encoding="utf-8")
    done = update(Reader(), tmp_path, catalog)
    assert [fact["id"] for fact in done["gone"]] == ["F4"] and [fact["id"] for fact in done["new"]] == ["F7"]
    assert done["changed"] == [] and done["kept"] == 5

    # A deleted file takes its facts with it. A name that the catalog no longer has leaves `about`.
    bell.unlink()
    catalog["names"] = [{"name": "door", "kind": "tool"}]
    done = update(Reader(), tmp_path, catalog)
    assert [fact["id"] for fact in done["gone"]] == ["F1"] and sorted(catalog["files"]) == ["gate.py"]
    assert done["read"] == [] and all(fact["about"] == [] for fact in catalog["facts"] if fact["from"] == "comment")


def test_a_catalog_from_before_the_digests_is_read_once_more(tmp_path):
    (tmp_path / "gate.py").write_text("# the gate opens at dawn\n# the gate closes at dusk\n", encoding="utf-8")
    old = {"id": "F8", "text": "The gate opens at dawn.", "about": ["gate"], "from": "comment",
           "quote": "the gate opens at dawn", "source": "gate.py:7", "status": "confirmed"}
    catalog = {"names": [{"name": "gate", "kind": "tool"}], "connections": [], "facts": [old]}
    done = update(Reader(), tmp_path, catalog)
    assert done["read"] == ["gate.py"] and done["kept"] == 1 and [fact["id"] for fact in done["new"]] == ["F9"]
    assert [(fact["id"], fact["source"], fact["status"]) for fact in catalog["facts"]] == \
        [("F8", "gate.py:1", "confirmed"), ("F9", "gate.py:2", "proposed")]
