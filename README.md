# claude-code-cost-crew

Four Claude Code subagents that send each kind of work to the cheapest model that can do it well, plus a short `CLAUDE.md` rule block that tells the main model when to use them.

[한국어 README](README.ko.md)

| Agent | Model | Use it for | Can edit files |
|---|---|---|---|
| `haiku-scout` | Haiku | find files, grep, count, check one fact | no |
| `sonnet-researcher` | Sonnet, effort medium | web research and summaries, every fact with a source | no |
| `sonnet-worker` | Sonnet, effort medium | clearly specified edits, scripts, running tests | yes |
| `fable-critic` | Fable, effort high | adversarial final check, only in three cases (below) | no |

The main model (for example Opus) keeps planning, judging, and putting results together. It hands lookups and routine edits down, takes back only a short summary, and checks that summary before relying on it.

## Why
- Lookups such as "where is this function" do not need the main model. Sent to Haiku, they cost less and keep long tool output out of the main conversation.
- Each agent has a narrow tool list, so a read-only agent cannot edit files by accident.
- The most expensive model is held back for the few checks where a mistake is hard to undo:
  1. right before locking in a big design that is hard to undo,
  2. when a subagent failed twice on the same error,
  3. right before an irreversible final result (published numbers, exam answers, a release).

## Install
macOS / Linux / Git Bash:
```sh
git clone https://github.com/Cray5TP/claude-code-cost-crew
sh claude-code-cost-crew/install.sh        # Korean agents: sh install.sh ko
```
Windows PowerShell:
```powershell
git clone https://github.com/Cray5TP/claude-code-cost-crew
.\claude-code-cost-crew\install.ps1         # Korean agents: .\install.ps1 -Lang ko
```
The scripts copy the agents to `~/.claude/agents/` (or `$CLAUDE_CONFIG_DIR/agents/`). Files you already have are left alone and reported as `skip`.

Then paste [CLAUDE.snippet.md](CLAUDE.snippet.md) into your `~/.claude/CLAUDE.md` so the main model knows when to delegate. Restart Claude Code and check `/agents`.

## Customize
- Each agent is one Markdown file: the frontmatter sets `model`, `effort`, and `tools`; the body is its system prompt. Edit freely.
- If a model alias is not available on your plan, change `model:` to one that is (for example `sonnet` instead of `fable`).
- Run `python check.py` after editing; it checks that every agent file has a name matching its file name, a model, tools, and a description.

## Lessons from daily use
- Keep the instruction "a subagent's result is a claim; verify it" in the main rules. Summaries sometimes leave out small changes.
- In workflow scripts, always set `model` on subagents; if you leave it out, they inherit the main (expensive) model.
- Do a few-line task yourself. Writing the brief costs more than the task.

## License
MIT
