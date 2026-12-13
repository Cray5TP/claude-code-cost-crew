## Delegation (paste into ~/.claude/CLAUDE.md)
The main model plans, judges, and integrates. Cheaper subagents do the rest.
- `haiku-scout`: find files, grep, count, check one fact. Read-only.
- `sonnet-researcher`: web research and summaries with sources.
- `sonnet-worker`: clearly specified edits, scripts, tests.
- `fable-critic`: only in three cases — (1) right before locking in a big design that is hard to undo, (2) when a subagent failed twice on the same error (find the cause, stop patching symptoms), (3) right before an irreversible final result (published numbers, exam answers, a release).
- Do a few-line task yourself; do not delegate it.
- Take only the summary from a subagent, not its raw tool log. A subagent's result is a claim: verify it yourself before you rely on it.
- In workflow scripts, always set `model` on subagents. If you leave it out, they inherit the main model.
