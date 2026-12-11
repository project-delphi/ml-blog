---
paths:
  - ".claude/hooks/**"
  - ".claude/settings.json"
---

# The Bash hooks

`.claude/settings.json` wires two `PreToolUse` hooks on `Bash`:

- `block-main-commit.sh` refuses `git commit` while HEAD is on `main`, unless the same
  command first creates a branch (`git switch -c`, `checkout -b`, `worktree add`).
- `block-bare-python.sh` refuses a bare `python`, `python3` or `pip` in command
  position, after dropping whole-line comments.

Both match on raw command text, not on what the shell would execute, so a heredoc that
merely writes those words can be denied too. Keep them failing
open, with a message, when `jq` is missing: a policy hook that silently stops enforcing
is worse than one that is obviously off.

After touching a hook, run its sibling test, which asserts the full allow/block matrix:
`.claude/hooks/test-block-main-commit.sh` or `.claude/hooks/test-block-bare-python.sh`.
Add a row there for any new case you handle. Shellcheck runs on `.claude/hooks/` at
every commit through pre-commit.

The same file denies the Read tool on `docs/`, `_freeze/`, `posts/**/index_files/` and
`posts/**/index_cache/`. Those are machine-written and large; widen the list rather than
narrow it.
