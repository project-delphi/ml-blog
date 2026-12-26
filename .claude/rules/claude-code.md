# Claude Code specifics

`AGENTS.md` holds what every agent shares. These lines are about Claude Code's own
tools, so they load in every Claude session and no other agent needs them.

## Tool gotchas

- **The Bash hooks match raw command text.** A heredoc that merely writes `python3`,
  `pip` or `git commit` into a file can be denied too. Write such text with the Write
  tool, and pass a long commit message through a file (`git commit -F`).
- **Read is denied on `docs/`, `_freeze/` and `index_files/`** by `.claude/settings.json`.
  Ask `scripts/docs_query.py`, or `docs-inspect` when the question takes more than one
  call.

## When to delegate

Three subagents live in `.claude/agents/`. Each absorbs a large volume of output and
hands back a verdict, since a subagent's tool output never enters the calling session.

| Agent | Use it for |
|---|---|
| `render-verify` | the whole project render, the `docs/` deletion check, `make check-posts` |
| `docs-inspect` | any yes/no or count question about rendered output under `docs/` |
| `post-locate` | finding where something is said or configured across the posts |

**Do not delegate the prose.** A fresh agent re-reads `AGENTS.md`, `STYLE.md` and the
post before it can write a sentence, then hands back a diff that has to be read and
re-verified anyway. The three defects in *Before you ship a post* live between
artifacts and need the whole post in one head, which is exactly what delegation gives
away.

## Review and landing

- **Name the `/code-review` level.** With no level it silently reuses the last one
  typed. A prose-only change gets `low`: the recipe hunts correctness bugs, and a `.qmd`
  prose diff has none to find. Reserve `high` and `ultra` for `posts/**/src/*.py`, `scripts/`,
  `widgets.js` and `.claude/hooks/`. Don't run `/simplify` and `/code-review` over the
  same diff: the recipes overlap and you pay twice.
- **The `land` skill merges.** It runs branch → commit → push → PR → review, and merges
  to `main` itself when the review reports nothing blocking. Use it when the change is
  meant to land; do the steps by hand when the user asked only for a PR to look at.
