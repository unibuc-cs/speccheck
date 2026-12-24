"""Rebuild each archived change of a cloned OpenSpec project, next to the specs just before it.

    python experiments/real/history.py REPO OUT
    python experiments/real/history.py REPO OUT --all-specs

The script reads the repository with git only, and runs nothing in it. For
every folder openspec/changes/archive/<date>-<name> it uses two commits:
    A      the commit that added the folder (the archive commit)
    A^     its parent, where the change is still active and the specs don't have it yet
Each case goes to OUT/<date>-<name>/ as an OpenSpec project of its own:
    openspec/specs/<capability>/spec.md              the spec files the change touches, as of A^
    openspec/changes/<name>/specs/<capability>/...   the delta files, as of A (the archived copy)
    after/<capability>/spec.md                       the same spec files as of A, for comparison
and a line about it goes to OUT/cases.json. With --all-specs, a case holds
every spec file of the project as of A^, not just those the change touches.
"""
import json
import subprocess
import sys
from pathlib import Path


def git(repo: Path, *args: str) -> str | None:
    """Return what a git command prints in the repository `repo`, or None if it fails."""
    done = subprocess.run(["git", "-C", str(repo), *args], capture_output=True)
    return done.stdout.decode("utf-8", errors="replace") if done.returncode == 0 else None


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def main() -> None:
    repo, out = Path(sys.argv[1]), Path(sys.argv[2])
    all_specs = "--all-specs" in sys.argv[3:]
    archive = "openspec/changes/archive"
    cases = []
    for folder in git(repo, "ls-tree", "-d", "--name-only", "HEAD", archive + "/").split():
        dated = folder.rsplit("/", 1)[1]
        name = dated[11:] if dated[:4].isdigit() and dated[4] == "-" else dated
        case = {"case": dated, "name": name}
        added = git(repo, "log", "--diff-filter=A", "--format=%H", "--reverse", "--", folder)
        if not added or not added.split():
            cases.append({**case, "skipped": "no commit adds it"})
            continue
        commit = added.split()[0]
        before = commit + "^"
        listed = git(repo, "ls-tree", "-r", "--name-only", commit, folder + "/specs") or ""
        deltas = [path for path in listed.split("\n") if path.endswith("/spec.md")]
        active = git(repo, "ls-tree", "-d", "--name-only", before, f"openspec/changes/{name}")
        case.update(commit=commit[:10],
                    date=(git(repo, "log", "-1", "--format=%ad", "--date=short", commit) or "").strip(),
                    active_before=active not in (None, ""), capabilities=[path.split("/")[-2] for path in deltas])
        if not deltas:
            cases.append({**case, "skipped": "no delta specs"})
            continue
        root = out / dated
        new_capabilities = []
        for path in deltas:
            capability = path.split("/")[-2]
            write(root / "openspec" / "changes" / name / "specs" / capability / "spec.md",
                  git(repo, "show", f"{commit}:{path}"))
            old = git(repo, "show", f"{before}:openspec/specs/{capability}/spec.md")
            if old is None:
                new_capabilities.append(capability)
            else:
                write(root / "openspec" / "specs" / capability / "spec.md", old)
            new = git(repo, "show", f"{commit}:openspec/specs/{capability}/spec.md")
            if new is not None:
                write(root / "after" / capability / "spec.md", new)
        proposal = git(repo, "show", f"{commit}:{folder}/proposal.md")
        if proposal:
            write(root / "openspec" / "changes" / name / "proposal.md", proposal)
        (root / "openspec" / "specs").mkdir(parents=True, exist_ok=True)
        if all_specs:
            for path in (git(repo, "ls-tree", "-r", "--name-only", before, "openspec/specs") or "").split("\n"):
                if path.endswith("/spec.md"):
                    write(root / path, git(repo, "show", f"{before}:{path}"))
        cases.append({**case, "new_capabilities": new_capabilities})

    write(out / "cases.json", json.dumps(cases, indent=1))
    print(len(cases), "archived changes;", sum("skipped" not in c for c in cases), "written;",
          sum(c.get("active_before", False) for c in cases), "were active in the commit before their archive")


if __name__ == "__main__":
    main()
