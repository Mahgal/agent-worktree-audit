#!/usr/bin/env python3
"""Audit git worktrees used by parallel coding agents.

Shows, in one table, every worktree of a repo: branch, dirty-file count,
and files modified in more than one worktree (merge-conflict time bombs
when several agents edit the same tree in parallel).
"""
import argparse, json, subprocess, sys
from pathlib import Path

DEMO = [
    {"path": "/repo", "branch": "main", "dirty": []},
    {"path": "/repo-agent-a", "branch": "agent/fix-auth", "dirty": ["src/auth.py", "src/api.py"]},
    {"path": "/repo-agent-b", "branch": "agent/add-tests", "dirty": ["src/auth.py", "tests/test_auth.py"]},
    {"path": "/repo-agent-c", "branch": "agent/docs", "dirty": []},
]

def parse_porcelain(text):
    """Parse `git worktree list --porcelain` output into dicts."""
    trees, cur = [], {}
    for line in text.splitlines():
        if not line.strip():
            if cur: trees.append(cur); cur = {}
            continue
        key, _, val = line.partition(" ")
        if key == "worktree": cur["path"] = val
        elif key == "branch": cur["branch"] = val.replace("refs/heads/", "")
        elif key == "detached": cur["branch"] = "(detached)"
        elif key == "bare": cur["branch"] = "(bare)"
        elif key == "locked": cur["locked"] = True
        elif key == "prunable": cur["prunable"] = True
    if cur: trees.append(cur)
    for t in trees: t.setdefault("branch", "(unknown)")
    return trees

def parse_status(text):
    """Parse `git status --porcelain` into changed file paths."""
    files = []
    for line in text.splitlines():
        if len(line) > 3:
            files.append(line[3:].split(" -> ")[-1].strip())
    return files

def detect_conflicts(trees):
    """Return {file: [worktree paths]} for files dirty in 2+ worktrees."""
    seen = {}
    for t in trees:
        for f in t.get("dirty", []):
            seen.setdefault(f, []).append(t["path"])
    return {f: ps for f, ps in seen.items() if len(ps) > 1}

def render(trees):
    conflicts = detect_conflicts(trees)
    lines = ["agent-worktree-audit  %d worktree(s)" % len(trees),
             "%-22s %-20s %s" % ("Worktree", "Branch", "Dirty"),
             "-" * 62]
    for t in trees:
        dirty = t.get("dirty", [])
        note = "%d file(s)" % len(dirty) if dirty else "clean"
        if t.get("prunable"): note += "  [prunable: directory gone]"
        if t.get("locked"): note += "  [locked]"
        lines.append("%-22s %-20s %s" % (Path(t["path"]).name or t["path"],
                                         t["branch"], note))
    if conflicts:
        lines.append("")
        lines.append("CONFLICT RISK: same file modified in multiple worktrees:")
        for f, ps in sorted(conflicts.items()):
            lines.append("  %s  <- %s" % (f, ", ".join(Path(p).name for p in ps)))
    else:
        lines.append("")
        lines.append("No cross-worktree file conflicts.")
    return "\n".join(lines), conflicts

def audit_repo(repo):
    out = subprocess.run(["git", "-C", repo, "worktree", "list", "--porcelain"],
                         capture_output=True, text=True, timeout=30)
    if out.returncode != 0:
        raise RuntimeError(out.stderr.strip() or "git worktree list failed")
    trees = parse_porcelain(out.stdout)
    for t in trees:
        st = subprocess.run(["git", "-C", t["path"], "status", "--porcelain"],
                            capture_output=True, text=True, timeout=30)
        t["dirty"] = parse_status(st.stdout) if st.returncode == 0 else []
    return trees

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--demo", action="store_true", help="run on bundled fixture")
    ap.add_argument("--repo", default=".", help="path inside the git repo")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    try:
        trees = DEMO if args.demo else audit_repo(args.repo)
    except (RuntimeError, subprocess.TimeoutExpired, FileNotFoundError) as e:
        print("error: %s" % e, file=sys.stderr); return 2
    text, conflicts = render(trees)
    if args.json:
        print(json.dumps({"worktrees": trees, "conflicts": conflicts}, indent=2))
    else:
        print(text)
    return 1 if conflicts else 0

if __name__ == "__main__":
    sys.exit(main())
