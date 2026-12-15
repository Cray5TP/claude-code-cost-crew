<p align="center"><img src="assets/hero.png" alt="Stop paying Opus prices for grep. $2,369 saved in 5 weeks, measured." width="100%"></p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-191919?style=flat-square" alt="MIT"></a>
  <img src="https://img.shields.io/badge/Claude_Code-subagents-e76624?style=flat-square" alt="Claude Code subagents">
  <img src="https://img.shields.io/badge/measured_saving-%242%2C369_%2F_5_weeks-00a888?style=flat-square" alt="measured saving">
  <a href="docs/results.pdf"><img src="https://img.shields.io/badge/results-8--slide_deck-338ced?style=flat-square" alt="results deck"></a>
</p>

<h1 align="center">💸 I saved $2,369 in 5 weeks<br>by not letting Opus do my grep.</h1>

<h3 align="center">4 drop-in Claude Code subagents route every task to the cheapest model that can do it well.<br>Measured on 1,437 real subagent runs, not estimated.</h3>

<br>

<table align="center"><tr>
<td align="center" width="33%"><h2>💰 −50%</h2><b>cost on every routed call</b><br><sub>$2,362 instead of $4,731 on Opus</sub></td>
<td align="center" width="33%"><h2>🕳️ 97%</h2><b>of the Opus leak was one agent type</b><br><sub><code>general-purpose</code> with no <code>model:</code></sub></td>
<td align="center" width="33%"><h2>🎲 $1,865+</h2><b>saved in 95% of 10,000 simulations</b><br><sub>even if Opus would have used fewer tokens</sub></td>
</tr></table>

<p align="center"><a href="#-install">🚀 Install in 30 s</a> · <a href="#-results">📊 Results</a> · <a href="#-measure-your-own">🔬 Measure yours</a> · <a href="#%EF%B8%8F-how-it-works">⚙️ How it works</a> · <a href="README.ko.md">🇰🇷 한국어</a></p>

<p align="center"><img src="assets/savings.png" alt="Where $12,206 of API-equivalent spend went" width="100%"></p>

> [!TIP]
> **Already using subagents?** Run `python measure.py` first. It reads your local transcripts and shows how much your subagents saved, and how much is still leaking to Opus.

<p align="center"><img src="assets/flow.gif" alt="Opus plans; lookups go to Haiku, reading and edits to Sonnet, rare final checks to Fable" width="88%"></p>

## Before → After

<p align="center"><img src="assets/before-after.png" alt="Before and after" width="100%"></p>

Left: raw subagent transcript lines (synthetic data). Right: what `python measure.py` prints for the same transcripts. Regenerate with `python analysis/before_after.py`.

## 🤔 Why

By default, the main Claude Code model also does the lookups, the reading and the routine edits. Those jobs don't need Opus. These four agents take them, each with a narrow tool list, and the main model keeps planning and judgment.

| Agent | Model | Job | Edits files | Output $/M tokens |
|---|---|---|:-:|--:|
| 🟢 `haiku-scout` | Haiku 5.5 | find files, grep, count, check one fact | no | 0.50 |
| 🟠 `sonnet-researcher` | Sonnet 5.5 · effort medium | web research, every fact with a source | no | 10 |
| 🟠 `sonnet-worker` | Sonnet 5.5 · effort medium | clearly specified edits, scripts, tests | yes | 10 |
| 🟡 `fable-critic` | Fable 5.2 · effort high | adversarial final check, three cases only | no | 40 |
| 🔵 main | Opus 5.5 | plan, judge, integrate | yes | 20 |

## 🚀 Install

<p align="center"><img src="assets/terminal.gif" alt="git clone, sh install.sh, python measure.py with real output" width="88%"></p>

```sh
git clone https://github.com/Cray5TP/claude-code-cost-crew
cd claude-code-cost-crew
sh install.sh            # Windows PowerShell: .\install.ps1     Korean agents: sh install.sh ko
```

The agents are copied to `~/.claude/agents/` (or `$CLAUDE_CONFIG_DIR/agents/`). Files you already have are left alone and reported as `skip`. Then paste [CLAUDE.snippet.md](CLAUDE.snippet.md) into `~/.claude/CLAUDE.md`, restart Claude Code and check `/agents`.

## 📊 Results

Five weeks of my own Claude Code use (Nov 6 – Dec 12, 2026), 1,437 subagent runs, priced at Anthropic API list prices. I'm on a subscription, so read the dollars as API-equivalent value, not money paid.

- **$2,369 saved.** 59,507 Sonnet/Haiku subagent calls cost $2,362 instead of $4,731 on Opus.
- **The leak.** $4,972 of subagent work still ran on Opus, and **97% of it came from `general-purpose` agents** with no `model:` set. They inherit the main model.
- **The saving survives the obvious objection.** "Opus would have used fewer tokens" is modeled in a 10,000-draw Monte Carlo simulation. Savings stay above **$1,865** in 95% of draws.

<table><tr>
<td width="50%"><img src="assets/fig1-cost-per-run.png" alt="Fig. 1 cost per run by model"><br><sub><b>Fig. 1</b> Cost per run, log scale. Median Sonnet run $1.10 vs. Opus $7.70.</sub></td>
<td width="50%"><img src="assets/fig3-simulation.png" alt="Fig. 3 Monte Carlo"><br><sub><b>Fig. 3</b> Savings if Opus's own token use differed: 5th–95th percentile $1,865–$4,064.</sub></td>
</tr><tr>
<td><img src="assets/fig2-opus-leak.png" alt="Fig. 2 leak by agent type"><br><sub><b>Fig. 2</b> Subagent runs that stayed on Opus, by agent type.</sub></td>
<td><img src="assets/fig4-cumulative.png" alt="Fig. 4 cumulative savings"><br><sub><b>Fig. 4</b> Savings over 32 active days.</sub></td>
</tr></table>

Methods, priors and limitations are in the **[8-slide results deck (PDF)](docs/results.pdf)** ([PPTX](docs/results.pptx)). Limits in one line: one developer, one workload, output quality of routed work not scored, counterfactual modeled.

## 🔬 Measure your own

```sh
python measure.py                                         # table: cost per model, saving, Opus leak
python analysis/analyze.py && python analysis/build_deck.py   # your own figures and deck (needs numpy, playwright, python-pptx)
```

`measure.py` reads only the token counts in your local transcripts. Nothing is sent anywhere. 📮 **Post your numbers in an issue** — I'd love to see how they compare.

## ⚙️ How it works

- **One file per agent.** The frontmatter sets `model`, `effort` and `tools`; the body is its prompt. A read-only agent can't edit by accident.
- **Three cases for the expensive critic:** right before locking in a hard-to-undo design, after a subagent failed twice on the same error, and right before an irreversible result (published numbers, a release).
- **Rules for the main model** ([CLAUDE.snippet.md](CLAUDE.snippet.md)): do few-line tasks yourself, take back only summaries, treat a subagent's result as a claim and verify it, and always set `model` on workflow subagents.

## 🛠️ Customize

- Change `model:` if a model isn't on your plan (for example `sonnet` instead of `fable`).
- Run `python check.py` after editing; `python test_measure.py` checks the measurement on a synthetic transcript.

## ⭐ If this saved you money

Star the repo so others find it, and share your `measure.py` result.

## 📄 License

MIT
