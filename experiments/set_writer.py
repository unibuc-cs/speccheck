"""set_writer.py: writes one project of the sets eval35 to eval42 from the changes that their scripts list. No LLM.

    write_project(ROOT / "herbarium", HERBARIUM, ("demand",), HERBARIUM_SPECS,
                  code=ROOT / "herbarium" / "code" / "herbarium", as_request=True)

A change is a dict (`change` in make_eval35.py, make_eval36.py and make_eval37.py) with its
requirements (`req`) and their scenarios (`sc`). Written into the folder of the project:

    openspec/changes/<name>/proposal.md            why, what changes, the capabilities
    openspec/changes/<name>/specs/<cap>/spec.md    the purpose and the requirements of the change
    openspec/specs/<cap>/spec.md                   the project's own specs, when they are given
    expected.json                                  what the check should give for every change

The catalog and the code of a project are files of their own: they are read here, or copied
from the set that has them, and never written.
"""

import json
import re
import shutil
import textwrap
from pathlib import Path


def write_project(folder: Path, changes: list[dict], planted: tuple, specs: dict | None = None,
                  code: Path | None = None, source: Path | None = None, as_request: bool = False) -> None:
    """Write one project into `folder`; the name of the folder is the name of the project.

    planted     the kinds of change with one planted scenario (write_change)
    specs       the project's own specs: {capability: (purpose, [requirement, ...])}
    code        the folder of the project's code: every comment that an answer rests on is looked up there
    source      the same project in an earlier set: its catalog is copied, and its specs
    as_request  how `code` of a change is worded (_said_of_the_code)

    Every name of an answer is looked up in the catalog.
    """
    name = folder.name
    if source:
        folder.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source / "catalog.json", folder / "catalog.json")
        if name != "contentops":  # the specs of ContentOps are fetched with the project
            shutil.copytree(source / "openspec" / "specs", folder / "openspec" / "specs", dirs_exist_ok=True)
    catalog = json.loads((folder / "catalog.json").read_text(encoding="utf-8"))
    known = {entry["name"] for entry in catalog["names"]}
    expected = {}
    assert len({one["name"] for one in changes}) == len(changes)
    for one in changes:
        expected[one["name"]] = write_change(folder, one, name, planted, as_request)
        for answer in expected[one["name"]]["code"]:
            assert set(answer["names"]) <= known, (one["name"], answer["names"])
            for comment in answer["rests_on"] if code else []:
                words = _plain((code / comment["file"]).read_text(encoding="utf-8"))
                assert _plain(comment["quote"]) in words, (one["name"], comment)
    for cap, (text, requirements) in (specs or {}).items():
        _write(folder / "openspec" / "specs" / cap / "spec.md",
               "\n".join([f"# {cap}", "", "## Purpose", "", *textwrap.wrap(text, 118), "", "## Requirements", "",
                          *(_requirement(requirement) for requirement in requirements)]))
    _write(folder / "expected.json", json.dumps(expected, indent=1, ensure_ascii=False) + "\n")
    kinds = [one["kind"] for one in changes]
    print(f"{name}: {len(changes)} changes:", ", ".join(f"{kinds.count(kind)} {kind}" for kind in dict.fromkeys(kinds)))


def write_change(folder: Path, one: dict, project: str, planted: tuple, as_request: bool = False) -> dict:
    """Write the files of one change under `folder` and return its entry of expected.json:

        {"kind": "demand", "conflicts": [],
         "code": [{"scenario": "label-check-before-loan/A corrected sheet .../The catalogue assistant adds the sheet",
                   "rests_on": [{"file": "desk.py", "quote": "An assistant uses the tools in its own list ..."}],
                   "names": ["catalogue", "add_to_loan"], "why": "`add_to_loan` is not in the ... list of tools"}]}

    A change of a kind in `planted` has exactly one scenario with `code`, the one to be reported. A
    change of the kind `plain` has one pair of scenarios with the same `clash`: its "conflicts".
    """
    here = folder / "openspec" / "changes" / one["name"]
    sentence, entry = _said_of_the_code(one, as_request)
    purpose = " ".join(part for part in (one["problem"], one["idea"], sentence) if part)
    title = f"{one['cap'][:7].upper()}: {one['title']}" if project == "contentops" else one["title"]
    owner = ["**Owner:** content-ops", ""] if project == "contentops" else []
    spec = [f"# {title}", "", *owner, "## Purpose", "", *textwrap.wrap(purpose, 118), "", "## ADDED Requirements", ""]
    spec += [_requirement(requirement) for requirement in one["reqs"]]
    _write(here / "specs" / one["cap"] / "spec.md", "\n".join(spec))
    # Only the changes of eval35 replace requirements (`modified`); only those of eval36 on list files (`impact`).
    replaced = one.get("modified", {})
    for cap, requirements in replaced.items():
        _write(here / "specs" / cap / "spec.md",
               "\n".join(["## MODIFIED Requirements", "", *(_requirement(requirement) for requirement in requirements)]))
    modified = "\n".join(f"- `{cap}`: {', '.join(requirement['name'] for requirement in requirements)}"
                         for cap, requirements in replaced.items())
    impact = ["## Impact", "", *(line for file in one.get("impact", ())
                                 for line in textwrap.wrap(f"- {file}", 118, subsequent_indent="  ")), ""]
    _write(here / "proposal.md", "\n".join([
        "## Why", "", *textwrap.wrap(one["problem"], 118), "", "## What Changes", "",
        *textwrap.wrap(f"- {one['idea']}", 118, subsequent_indent="  "),
        *(textwrap.wrap(f"- {entry}", 118, subsequent_indent="  ") if entry else []), "",
        "## Capabilities", "", "### New Capabilities", f"- `{one['cap']}`: {one['title']}", "",
        "### Modified Capabilities", "", modified or "None.", "", *(impact if one.get("impact") else [])]))
    scenarios = [(f"{one['cap']}/{requirement['name']}/{scenario['name']}", scenario)
                 for requirement in one["reqs"] for scenario in requirement["scenarios"]]
    found = [{"scenario": path, **scenario["code"],
              "rests_on": [{"file": file, "quote": quote} for file, quote in scenario["code"]["rests_on"]]}
             for path, scenario in scenarios if scenario["code"]]
    clashes = {}
    for path, scenario in scenarios:
        if scenario["clash"]:
            clashes.setdefault(scenario["clash"], []).append(path)
    assert len(found) == (one["kind"] in planted) and len(clashes) == (one["kind"] == "plain"), one["name"]
    assert all(len(pair) == 2 for pair in clashes.values()), one["name"]
    expected = {"kind": one["kind"], "code": found, "conflicts": list(clashes.values())}
    if one["against"]:
        expected["against"] = one["against"]
    return expected


def _said_of_the_code(one: dict, as_request: bool) -> tuple[str, str]:
    """What a change says of the code: (the last sentence of its purpose, the entry of the proposal's list).

    From eval37 on `code` is a sentence, and it is both. In eval35 and eval36 (as_request) it is
    the end of one: "it adds no tool and no agent" gives "This is a change request: it adds no
    tool and no agent." and "In the code: It adds no tool and no agent.".
    """
    said = one["code"]
    if said and as_request:
        return f"This is a change request: {said}.", f"In the code: {said[0].upper() + said[1:]}."
    return said, said


def _requirement(requirement: dict) -> str:
    """One requirement as OpenSpec writes it: its header, its sentence, and each scenario with its clause."""
    parts = [f"### Requirement: {requirement['name']}", "", *textwrap.wrap(requirement["sentence"], 118), ""]
    for scenario in requirement["scenarios"]:
        parts += [f"#### Scenario: {scenario['name']}", ""]
        lines = (("WHEN", scenario["when"]), ("THEN", scenario["then"]), *(("AND", more) for more in scenario["ands"]))
        for word, text in lines:
            parts += textwrap.wrap(f"- **{word}** {text}", 118, subsequent_indent="  ")
        parts += [""]
        if scenario["clause"]:
            parts += ["```yaml clause", scenario["clause"], "```", ""]
    return "\n".join(parts)


def _plain(text: str) -> str:
    """`text` as one line of words: without the marks of a comment, the quotes of a docstring and the line breaks."""
    return " ".join(" ".join(re.sub(r"^\s*#\s?", "", line) for line in text.replace('"""', " ").splitlines()).split())


def _write(path: Path, text: str) -> None:
    """Write a text file with LF line endings; make its folders."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")
