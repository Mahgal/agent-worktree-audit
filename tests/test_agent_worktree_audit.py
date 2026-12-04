import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from agent_worktree_audit import parse_porcelain, parse_status, detect_conflicts, render, DEMO, main

def test_parse_porcelain():
    txt = "worktree /repo\nHEAD abc\nbranch refs/heads/main\n\nworktree /repo-a\nHEAD def\ndetached\n"
    trees = parse_porcelain(txt)
    assert len(trees) == 2 and trees[0]["branch"] == "main" and trees[1]["branch"] == "(detached)"

def test_parse_porcelain_empty():
    assert parse_porcelain("") == []

def test_parse_status_rename():
    assert parse_status(" M src/a.py\nR  old.py -> new.py\n?? notes.txt\n") == ["src/a.py", "new.py", "notes.txt"]

def test_detect_conflicts():
    c = detect_conflicts(DEMO)
    assert list(c) == ["src/auth.py"] and len(c["src/auth.py"]) == 2

def test_no_conflict_when_disjoint():
    trees = [{"path": "/a", "dirty": ["x.py"]}, {"path": "/b", "dirty": ["y.py"]}]
    assert detect_conflicts(trees) == {}

def test_render_demo_mentions_conflict():
    text, conflicts = render(DEMO)
    assert "CONFLICT RISK" in text and "src/auth.py" in text

def test_render_clean():
    text, conflicts = render([{"path": "/a", "branch": "main", "dirty": []}])
    assert "No cross-worktree" in text and conflicts == {}

def test_demo_exit_code_is_one():
    assert main(["--demo"]) == 1

def test_missing_repo_exit_code():
    assert main(["--repo", "/nonexistent-xyz"]) == 2

def test_parse_prunable_and_locked():
    txt = ("worktree /repo\nbranch refs/heads/main\n\n"
           "worktree /gone\nbranch refs/heads/agent/x\nprunable gitdir file points to non-existent location\n\n"
           "worktree /held\nbranch refs/heads/agent/y\nlocked\n")
    trees = parse_porcelain(txt)
    assert trees[1].get("prunable") is True and trees[2].get("locked") is True

def test_render_marks_prunable():
    trees = [{"path": "/gone", "branch": "agent/x", "dirty": [], "prunable": True}]
    text, _ = render(trees)
    assert "prunable" in text

def test_prunable_tree_excluded_from_conflicts():
    trees = [{"path": "/a", "dirty": ["x.py"]}, {"path": "/gone", "dirty": [], "prunable": True}]
    assert detect_conflicts(trees) == {}
