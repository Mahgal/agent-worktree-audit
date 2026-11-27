# agent-worktree-audit

![agent-worktree-audit demo](demo.png)

**See every coding-agent worktree in one table — and catch the file two agents are both editing before it becomes a merge conflict.** On the bundled 4-worktree fixture it flags `src/auth.py` modified in two agent worktrees in **0.059 s** (median of 7 `--demo` runs, measured 2026-11-27). Stdlib only, no install.

## Why now

Running several coding agents in parallel worktrees is today's GitHub Trending story: stablyai/orca (+2,231 stars on 2026-11-25) and pingdotgg/t3code (+1,809) both orchestrate agent fleets in separate worktrees (ghtrends.dev, checked 2026-11-27). Those tools launch the agents; nothing tells you when two of them are editing the same file. agent-worktree-audit is that missing check: one command, one table, exit code 1 when a conflict is brewing — ready to drop into a pre-merge hook.

## Quick start (30 seconds, zero setup)

```bash
git clone https://github.com/Mahgal/agent-worktree-audit.git
cd agent-worktree-audit
python3 agent_worktree_audit.py --demo     # bundled 4-worktree fixture
python3 agent_worktree_audit.py --repo /path/to/your/repo
```

## What it shows

Real output of `python3 agent_worktree_audit.py --demo` (captured verbatim to `demo.txt`):

```text
agent-worktree-audit  4 worktree(s)
Worktree               Branch               Dirty
--------------------------------------------------------------
repo                   main                 clean
repo-agent-a           agent/fix-auth       2 file(s)
repo-agent-b           agent/add-tests      2 file(s)
repo-agent-c           agent/docs           clean

CONFLICT RISK: same file modified in multiple worktrees:
  src/auth.py  <- repo-agent-a, repo-agent-b
```

Before: four terminals, four `git status` runs, and a surprise at merge time. After: one table and the colliding file named. Exit code is 1 when conflicts exist (the demo exits 1 by design), 0 when clean, 2 on error. `--json` gives machine-readable output for scripts and agents.

## Tests

```bash
python3 tests/run_tests.py   # 9/9, stdlib only
```

Covers porcelain parsing (including detached HEAD and empty output), rename parsing, conflict detection, clean rendering, and exit codes.

## License

MIT
