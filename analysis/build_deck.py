"""Builds the results deck (PNG slides, PDF, PPTX) and README figures from results.json.

    python analysis/analyze.py      # first: writes results.json from your transcripts
    python analysis/build_deck.py   # then: writes analysis/deck/*, docs/results.pdf, docs/results.pptx, assets/fig*.png
"""
import json, math, pathlib
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).parent
REPO = HERE.parent
R = json.load(open(HERE / "results.json"))
CUM = json.load(open(REPO / "assets" / "src" / "data.json"))["cumulative"]

# Validated light categorical slots 1-4 (dataviz reference palette); labels always shown (contrast relief rule).
COL = {"claude-opus-5-5": "#257de0", "claude-sonnet-5-5": "#f47230", "claude-haiku-5-5": "#00b894", "claude-fable-5-2": "#f2a600"}
NAME = {"claude-opus-5-5": "Opus 5.5", "claude-sonnet-5-5": "Sonnet 5.5", "claude-haiku-5-5": "Haiku 5.5", "claude-fable-5-2": "Fable 5.2"}
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
usd = lambda v: f"${v:,.0f}"
money = lambda v: f"${v:,.2f}" if v >= 0.1 else f"${v:.3f}"  # small medians (Haiku) need more digits


def svg(w, h, body):
    return f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="Inter" font-size="15" fill="{INK2}">{body}</svg>'


def fig_box():
    """Fig. 1 - cost per subagent run, log scale: whiskers p5-p95, box IQR, median, sampled runs."""
    W, H, L, Rm, T = 1180, 470, 150, 40, 20
    lo, hi = -3, 3
    X = lambda v: L + (W - L - Rm) * (math.log10(max(v, 10 ** lo)) - lo) / (hi - lo)
    rows = [m for m in COL if m in R["per_run"]]
    rh = (H - T - 60) / len(rows)
    b = "".join(f'<line x1="{X(10**e):.1f}" x2="{X(10**e):.1f}" y1="{T}" y2="{H-50}" stroke="{GRID}"/>'
                f'<text x="{X(10**e):.1f}" y="{H-24}" text-anchor="middle" font-family="JetBrains Mono" font-size="14">{"$"+format(10**e, "g")}</text>' for e in range(lo, hi + 1))
    for i, m in enumerate(rows):
        d = R["per_run"][m]; q = d["q"]; y = T + rh * i + rh / 2; c = COL[m]
        for j, v in enumerate(d["sample"]):
            jy = y + ((j * 37) % 23 - 11) * 1.6
            b += f'<circle cx="{X(v):.1f}" cy="{jy:.1f}" r="2.6" fill="{c}" fill-opacity=".28"/>'
        b += (f'<line x1="{X(q[0]):.1f}" x2="{X(q[4]):.1f}" y1="{y:.1f}" y2="{y:.1f}" stroke="{INK}" stroke-width="1.5"/>'
              f'<rect x="{X(q[1]):.1f}" y="{y-16:.1f}" width="{X(q[3])-X(q[1]):.1f}" height="32" rx="4" fill="{c}" fill-opacity=".9" stroke="#fff" stroke-width="2"/>'
              f'<line x1="{X(q[2]):.1f}" x2="{X(q[2]):.1f}" y1="{y-16:.1f}" y2="{y+16:.1f}" stroke="{INK}" stroke-width="3"/>'
              f'<text x="{L-16}" y="{y-3:.1f}" text-anchor="end" font-weight="600" fill="{INK}" font-size="17">{NAME[m]}</text>'
              f'<text x="{L-16}" y="{y+17:.1f}" text-anchor="end" font-family="JetBrains Mono" font-size="13">n={d["n"]:,}</text>'
              f'<text x="{X(q[4])+12:.1f}" y="{y+5:.1f}" font-family="JetBrains Mono" font-size="14" fill="{INK}">median {money(q[2])}</text>')
    b += f'<text x="{(L+W-Rm)/2}" y="{H}" text-anchor="middle" font-size="14">Cost per subagent run (USD, API list price, log scale)</text>'
    return svg(W, H + 6, b)


def fig_leak():
    """Fig. 2 - runs that stayed on Opus, by agent type."""
    rows = R["leak_by_type"]; tot = sum(r[2] for r in rows)
    W, L, Rm, bh, gap = 1180, 210, 330, 46, 22
    H = len(rows) * (bh + gap) + 50
    X = lambda v: L + (W - L - Rm) * v / rows[0][2]
    b = ""
    for i, (t, n, c) in enumerate(rows):
        y = 10 + i * (bh + gap)
        b += (f'<rect x="{L}" y="{y}" width="{max(X(c)-L, 4):.1f}" height="{bh}" rx="4" fill="{COL["claude-opus-5-5"]}"/>'
              f'<text x="{L-16}" y="{y+bh/2+6}" text-anchor="end" font-weight="600" fill="{INK}" font-size="18" font-family="JetBrains Mono">{t}</text>'
              f'<text x="{X(c)+14:.1f}" y="{y+bh/2+6}" font-family="JetBrains Mono" font-size="17" fill="{INK}">{usd(c)} · {n} runs · {100*c/tot:.0f}%</text>')
    return svg(W, H, b)


def fig_mc():
    """Fig. 3a - Monte Carlo distribution of savings under uncertain counterfactual token use."""
    m = R["montecarlo"]; h, e = m["hist"], m["edges"]
    W, H, L, Rm, T, B = 760, 400, 60, 20, 40, 52
    X = lambda v: L + (W - L - Rm) * (v - e[0]) / (e[-1] - e[0])
    Y = lambda v: T + (H - T - B) * (1 - v / max(h))
    bw = (W - L - Rm) / len(h)
    b = "".join(f'<rect x="{L+i*bw+1:.1f}" y="{Y(v):.1f}" width="{bw-2:.1f}" height="{H-B-Y(v):.1f}" rx="2" fill="{COL["claude-sonnet-5-5"]}" fill-opacity=".85"/>' for i, v in enumerate(h))
    b += f'<line x1="{L}" x2="{W-Rm}" y1="{H-B}" y2="{H-B}" stroke="#999"/>'
    for v in range(2000, int(e[-1]) + 1, 1000):
        b += f'<text x="{X(v):.1f}" y="{H-B+22}" text-anchor="middle" font-family="JetBrains Mono" font-size="15">${v//1000}k</text>'
    p5, p50, p95 = m["p5_p50_p95"]; pt = R["tornado"]["base"]
    for v, lab, dy, col in ((p5, "p5", 0, INK2), (p50, "median", 0, INK2), (p95, "p95", 0, INK2), (pt, "measured (k=1)", 22, INK)):
        b += (f'<line x1="{X(v):.1f}" x2="{X(v):.1f}" y1="{T-6+dy}" y2="{H-B}" stroke="{col}" stroke-width="{2 if col==INK else 1.2}" stroke-dasharray="{"" if col==INK else "4 4"}"/>'
              f'<text x="{X(v):.1f}" y="{T-12+dy}" text-anchor="middle" font-family="JetBrains Mono" font-size="15" fill="{col}">{lab} {usd(v)}</text>')
    b += f'<text x="{(L+W-Rm)/2}" y="{H-4}" text-anchor="middle" font-size="14">Savings over the period (USD), 10,000 draws</text>'
    return svg(W, H, b)


def fig_tornado():
    """Fig. 3b - one-at-a-time sensitivity at prior bounds."""
    t = R["tornado"]; base = t["base"]; pri = R["montecarlo"]["priors"]
    W, H, L, Rm = 560, 400, 150, 30
    lo, hi = 1500, 4600
    X = lambda v: L + (W - L - Rm) * (v - lo) / (hi - lo)
    b = f'<line x1="{X(base):.1f}" x2="{X(base):.1f}" y1="40" y2="{H-70}" stroke="{INK}" stroke-width="2"/><text x="{X(base):.1f}" y="30" text-anchor="middle" font-family="JetBrains Mono" font-size="17" fill="{INK}">{usd(base)}</text>'
    for i, (k, lab) in enumerate((("k_ctx", "context ×k"), ("k_out", "output ×k"))):
        a, c = t[k]; y = 80 + i * 110
        b += (f'<rect x="{X(min(a,c)):.1f}" y="{y}" width="{abs(X(c)-X(a)):.1f}" height="44" rx="4" fill="{COL["claude-sonnet-5-5"]}" fill-opacity=".85"/>'
              f'<text x="{L-14}" y="{y+20}" text-anchor="end" font-weight="600" fill="{INK}" font-size="20">{lab}</text>'
              f'<text x="{L-14}" y="{y+40}" text-anchor="end" font-family="JetBrains Mono" font-size="15">{pri[k][0]}–{pri[k][1]}</text>'
              f'<text x="{X(a):.1f}" y="{y+66}" text-anchor="middle" font-family="JetBrains Mono" font-size="17">{usd(a)}</text>'
              f'<text x="{X(c):.1f}" y="{y+66}" text-anchor="middle" font-family="JetBrains Mono" font-size="17">{usd(c)}</text>')
    b += f'<text x="{(L+W-Rm)/2}" y="{H-24}" text-anchor="middle" font-size="17">Savings (USD) at each prior bound</text>'
    return svg(W, H, b)


def fig_cum():
    """Fig. 4 - cumulative savings (top) and daily savings (bottom), separate panels, shared time axis."""
    from datetime import date
    W, L, Rm = 1180, 70, 40
    d0, d1 = date.fromisoformat(CUM[0][0]), date.fromisoformat(CUM[-1][0]); span = (d1 - d0).days
    X = lambda s: L + (W - L - Rm) * (date.fromisoformat(s) - d0).days / span
    daily = [(k, v - (CUM[i-1][1] if i else 0)) for i, (k, v) in enumerate(CUM)]
    T1, H1 = 30, 260; Y1 = lambda v: T1 + H1 * (1 - v / 2500)
    T2, H2 = 340, 120; dmax = max(v for _, v in daily); Y2 = lambda v: T2 + H2 * (1 - v / dmax)
    b = "".join(f'<line x1="{L}" x2="{W-Rm}" y1="{Y1(v):.1f}" y2="{Y1(v):.1f}" stroke="{GRID}"/><text x="{L-10}" y="{Y1(v)+5:.1f}" text-anchor="end" font-family="JetBrains Mono" font-size="13">${v//1000}k</text>' for v in (0, 1000, 2000))
    b += f'<polyline points="{" ".join(f"{X(k):.1f},{Y1(v):.1f}" for k, v in CUM)}" fill="none" stroke="{COL["claude-sonnet-5-5"]}" stroke-width="2.5"/>'
    b += f'<circle cx="{X(CUM[-1][0]):.1f}" cy="{Y1(CUM[-1][1]):.1f}" r="5" fill="{COL["claude-sonnet-5-5"]}" stroke="#fff" stroke-width="2"/><text x="{X(CUM[-1][0])-10:.1f}" y="{Y1(CUM[-1][1])-14:.1f}" text-anchor="end" font-family="JetBrains Mono" font-size="17" font-weight="700" fill="{INK}">{usd(CUM[-1][1])}</text>'
    b += f'<text x="{L}" y="{T1-10}" font-size="14" font-weight="600" fill="{INK}">Cumulative</text><text x="{L}" y="{T2-14}" font-size="14" font-weight="600" fill="{INK}">Per day (max {usd(dmax)})</text>'
    b += f'<line x1="{L}" x2="{W-Rm}" y1="{T2+H2}" y2="{T2+H2}" stroke="#999"/>'
    b += "".join(f'<rect x="{X(k)-6:.1f}" y="{Y2(v):.1f}" width="12" height="{T2+H2-Y2(v):.1f}" rx="2" fill="{COL["claude-sonnet-5-5"]}" fill-opacity=".85"/>' for k, v in daily)
    for s, lab in (("2026-11-06", "Nov 6"), ("2026-11-13", "Nov 13"), ("2026-11-20", "Nov 20"), ("2026-11-27", "Nov 27"), ("2026-12-04", "Dec 4"), (CUM[-1][0], "Dec 12")):
        b += f'<text x="{X(s):.1f}" y="{T2+H2+24}" text-anchor="{"end" if s==CUM[-1][0] else "middle"}" font-family="JetBrains Mono" font-size="13">{lab}</text>'
    return svg(W, T2 + H2 + 34, b)


CSS = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;700&display=block');
*{box-sizing:border-box;margin:0;padding:0}
body{background:#fff;color:#191919;font-family:Inter,sans-serif;-webkit-font-smoothing:antialiased}
.slide{width:1920px;height:1080px;position:relative;padding:86px 110px 0;overflow:hidden;background:#fff}
.slide+.slide{break-before:page}
.tag{font:600 18px 'JetBrains Mono';color:#257de0;letter-spacing:.06em}
h1{font:800 56px/1.12 Inter;letter-spacing:-.03em;margin:14px 0 18px;max-width:1500px}
.lede{font:400 26px/1.5 Inter;color:#444;max-width:1500px}
.foot{position:absolute;left:110px;right:110px;bottom:40px;display:flex;justify-content:space-between;font:400 15px 'JetBrains Mono';color:#999;border-top:1px solid #eee;padding-top:16px}
.fig{margin-top:30px}.fig svg{width:1700px;height:auto;max-height:560px}.duo svg{height:auto}
.cap{font:400 19px/1.55 Inter;color:#555;margin-top:18px;max-width:1650px}.cap b{color:#191919}
.cols{display:grid;grid-template-columns:1fr 1fr;gap:56px;margin-top:40px}
.box{border:1px solid #e6e6e6;border-radius:14px;padding:28px 32px}
.box h3{font:700 24px Inter;margin-bottom:14px}
.box p,.box li{font:400 21px/1.6 Inter;color:#333} .box ul{padding-left:24px}
.mono{font-family:'JetBrains Mono'}
table{border-collapse:collapse;font:400 20px 'JetBrains Mono';width:100%}
td,th{padding:14px 16px;border-bottom:1px solid #eee;text-align:right}.left td:nth-child(-n+3),.left th:nth-child(-n+3){text-align:left} th{color:#666;font-weight:500} td:first-child,th:first-child{text-align:left}
.eq{font:400 23px/1.7 'JetBrains Mono';background:#f6f8fa;border-radius:10px;padding:20px 26px;margin:6px 0 16px}
.kpis{display:grid;grid-template-columns:repeat(3,1fr);gap:28px;margin-top:46px}
.kpi{border-left:4px solid var(--c);padding:6px 0 6px 24px}.kpi .v{font:700 64px 'JetBrains Mono';letter-spacing:-.03em}.kpi .l{font:400 21px/1.4 Inter;color:#555;margin-top:6px}
.dot{display:inline-block;width:14px;height:14px;border-radius:4px;margin-right:8px;vertical-align:-1px}
"""


def deck():
    n_calls = 59507
    p5, p50, p95 = R["montecarlo"]["p5_p50_p95"]; pri = R["montecarlo"]["priors"]
    leak = R["leak_by_type"]; leak_tot = sum(r[2] for r in leak)
    ci = R["savings_rate"]["ci95"]
    period = "Nov 6 – Dec 12, 2026"
    S = []
    S.append(f'''<div class="slide" style="padding-top:220px"><div class="tag">CLAUDE-CODE-COST-CREW · RESULTS</div>
<h1 style="font-size:76px;max-width:1600px">Routing Claude Code subagents to cheaper models: a five-week cost measurement</h1>
<p class="lede">{R["n_runs"]:,} subagent runs from one developer's real transcripts, priced at Anthropic API list prices.</p>
<div class="kpis"><div class="kpi" style="--c:#f47230"><div class="v">{usd(R["saved_usd"])}</div><div class="l">saved vs. the same tokens on Opus</div></div>
<div class="kpi" style="--c:#257de0"><div class="v">{100*leak[0][2]/leak_tot:.0f}%</div><div class="l">of the remaining Opus subagent spend came from one agent type</div></div>
<div class="kpi" style="--c:#00b894"><div class="v">{usd(p5)}+</div><div class="l">savings in 95% of simulated counterfactuals</div></div></div>
<div class="foot"><span>Cray5TP · github.com/Cray5TP/claude-code-cost-crew</span><span>{period}</span></div></div>''')
    S.append(f'''<div class="slide"><div class="tag">01 · BACKGROUND</div><h1>One expensive model doing every job</h1>
<p class="lede">By default, Claude Code's main model also does lookups, reading and routine edits. Subagents can run on cheaper models, each with a narrow tool list.</p>
<table class="left" style="margin-top:50px;width:1700px;font-size:24px"><tr><th>Agent</th><th>Model</th><th>Job</th><th>Edits files</th><th>Output $/M tok</th></tr>
<tr><td><span class="dot" style="background:#00b894"></span>haiku-scout</td><td>Haiku 5.5</td><td>find · grep · count</td><td>no</td><td>0.50</td></tr>
<tr><td><span class="dot" style="background:#f47230"></span>sonnet-researcher</td><td>Sonnet 5.5</td><td>web research, cited</td><td>no</td><td>10</td></tr>
<tr><td><span class="dot" style="background:#f47230"></span>sonnet-worker</td><td>Sonnet 5.5</td><td>specified edits, tests</td><td>yes</td><td>10</td></tr>
<tr><td><span class="dot" style="background:#f2a600"></span>fable-critic</td><td>Fable 5.2</td><td>final check, 3 cases only</td><td>no</td><td>40</td></tr>
<tr><td><span class="dot" style="background:#257de0"></span>main</td><td>Opus 5.5</td><td>plan · judge · integrate</td><td>yes</td><td>20</td></tr></table>
<p class="cap" style="margin-top:34px"><b>Questions.</b> (1) How much does routing save at list prices? (2) Where does subagent spend still go to Opus? (3) How sensitive is the saving to the assumption that Opus would have used the same tokens?</p>
<div class="foot"><span>claude-code-cost-crew</span><span>2</span></div></div>''')
    S.append(f'''<div class="slide"><div class="tag">02 · METHODS</div><h1>Measured from transcripts, priced per token</h1>
<div class="cols"><div><div class="eq">C<sub>m</sub>(u) = p<sub>in</sub>u<sub>in</sub> + p<sub>out</sub>u<sub>out</sub> + p<sub>cr</sub>u<sub>cr</sub><br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;+ 1.25p<sub>in</sub>u<sub>w,5m</sub> + 2p<sub>in</sub>u<sub>w,1h</sub><br>Saving = Σ<sub>calls</sub> [ C<sub>Opus</sub>(u) − C<sub>m</sub>(u) ]</div>
<div class="box"><ul><li>Source: local <span class="mono">~/.claude/projects/**/*.jsonl</span>, {period}</li><li>Only token counts and agent type are read; streamed duplicates removed by message id</li><li>{R["n_runs"]:,} subagent runs; {n_calls:,} calls on Sonnet/Haiku</li><li>Uncertainty: bootstrap over runs (10,000×) and Monte Carlo on the counterfactual (10,000×, seed fixed)</li></ul></div></div>
<div><table><tr><th>$ / M tokens</th><th>input</th><th>output</th><th>cache read</th></tr>
<tr><td>Opus 5.5</td><td>4.00</td><td>20.00</td><td>0.20</td></tr><tr><td>Sonnet 5.5</td><td>2.00</td><td>10.00</td><td>0.10</td></tr>
<tr><td>Haiku 5.5</td><td>0.10</td><td>0.50</td><td>0.01*</td></tr><tr><td>Fable 5.2</td><td>8.00</td><td>40.00</td><td>0.20</td></tr></table>
<p class="cap">Anthropic API list prices, checked 2026-12-13. *Assumed 0.1× input. The author is on a subscription plan: dollars are API-equivalent value, not money paid.</p>
<p class="cap"><b>Counterfactual.</b> "Same tokens on Opus" is the baseline. Fig. 3 relaxes it: output ×k<sub>out</sub> ~ U({pri["k_out"][0]}, {pri["k_out"][1]}), context ×k<sub>ctx</sub> ~ U({pri["k_ctx"][0]}, {pri["k_ctx"][1]}).</p></div></div>
<div class="foot"><span>claude-code-cost-crew · analysis/analyze.py</span><span>3</span></div></div>''')
    S.append(f'''<div class="slide"><div class="tag">03 · RESULTS</div><h1>A typical Sonnet run costs about a seventh of a typical Opus run</h1>
<div class="fig">{fig_box()}</div>
<p class="cap"><b>Fig. 1.</b> Cost per subagent run by the model that handled most of its calls. Box: interquartile range; thick line: median; whiskers: 5th–95th percentile; dots: up to 400 randomly sampled runs. Medians: Sonnet ${R["per_run"]["claude-sonnet-5-5"]["q"][2]:.2f}, Opus ${R["per_run"]["claude-opus-5-5"]["q"][2]:.2f}. Runs differ in size, so this compares typical jobs, not identical ones.</p>
<div class="foot"><span>claude-code-cost-crew</span><span>4</span></div></div>''')
    S.append(f'''<div class="slide"><div class="tag">04 · RESULTS</div><h1>{100*leak[0][2]/leak_tot:.0f}% of the Opus subagent spend came from <span class="mono" style="font-size:52px">general-purpose</span> agents</h1>
<div class="fig">{fig_leak()}</div>
<p class="cap"><b>Fig. 2.</b> Subagent runs whose calls ran mostly on Opus, grouped by agent type (total {usd(leak_tot)}). These agents had no <span class="mono">model:</span> and inherited the main model. At Sonnet prices the same tokens would cost half, about {usd(leak_tot/2)} less.</p>
<div class="box" style="margin-top:30px;max-width:1500px"><p><b>Action.</b> Send lookups and edits to the named agents, and give every workflow or general-purpose subagent an explicit <span class="mono">model</span>.</p></div>
<div class="foot"><span>claude-code-cost-crew</span><span>5</span></div></div>''')
    S.append(f'''<div class="slide"><div class="tag">05 · SIMULATION</div><h1>The saving holds when the "same tokens" assumption is relaxed</h1>
<div class="duo" style="display:grid;grid-template-columns:980px 620px;gap:100px;margin-top:30px">{fig_mc().replace('<svg width="760" height="400"','<svg width="980" height="516"')}{fig_tornado().replace('<svg width="560" height="400"','<svg width="620" height="443"')}</div>
<p class="cap"><b>Fig. 3.</b> (a) Savings under 10,000 random counterfactuals: if Opus had done this work itself, its output could be shorter (k<sub>out</sub>) and its context larger (k<sub>ctx</sub>, inline work rides the main conversation). 5th–95th percentile: {usd(p5)}–{usd(p95)}; median {usd(p50)}. (b) One factor at a time at its prior bounds. The priors are assumptions, not measurements; the context factor dominates because cache reads and writes are {100*(R["montecarlo"]["share_parts_opus"][0]+R["montecarlo"]["share_parts_opus"][2]):.0f}% of the Opus-equivalent cost.</p>
<div class="foot"><span>claude-code-cost-crew · seed 20261213</span><span>6</span></div></div>''')
    S.append(f'''<div class="slide"><div class="tag">06 · RESULTS</div><h1>Savings accrued steadily across {len(CUM)} active days</h1>
<div class="fig">{fig_cum()}</div>
<p class="cap"><b>Fig. 4.</b> Savings from Sonnet/Haiku subagents vs. the same tokens on Opus, by calendar day of each call. Days without subagent use are skipped. The saving rate is fixed by the price ratio (Sonnet is half of Opus on every token type): bootstrap 95% CI {100*ci[0]:.1f}–{100*ci[1]:.1f}%.</p>
<div class="foot"><span>claude-code-cost-crew</span><span>7</span></div></div>''')
    S.append(f'''<div class="slide"><div class="tag">07 · CONCLUSIONS</div><h1>Route the easy work, then measure where it leaks</h1>
<div class="cols"><div class="box"><h3>Findings</h3><ul><li>{usd(R["saved_usd"])} saved in five weeks (50% on routed calls)</li><li>{usd(leak_tot)} in subagent runs that stayed on Opus, {100*leak[0][2]/leak_tot:.0f}% from general-purpose agents</li><li>Under relaxed assumptions, savings stay above {usd(p5)} in 95% of draws</li><li>Fable reviews: {usd(R["per_run"]["claude-fable-5-2"]["sum"])} in {R["per_run"]["claude-fable-5-2"]["n"]} runs, so keep them rare</li></ul></div>
<div class="box"><h3>Limitations</h3><ul><li>One developer, one workload, five weeks</li><li>Output quality of routed work was not scored; the main model reviewed each result</li><li>Counterfactual token use is modeled, not observed</li><li>List prices; subscription users pay a flat fee</li></ul></div></div>
<p class="cap" style="margin-top:40px"><b>Reproduce on your own data:</b> <span class="mono">python measure.py</span> · <span class="mono">python analysis/analyze.py && python analysis/build_deck.py</span></p>
<div class="foot"><span>github.com/Cray5TP/claude-code-cost-crew</span><span>8</span></div></div>''')
    return S


def main():
    slides = deck()
    out = HERE / "deck"; out.mkdir(exist_ok=True); (REPO / "docs").mkdir(exist_ok=True)
    html = f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}@page{{size:1920px 1080px;margin:0}}</style></head><body>{''.join(slides)}</body></html>"
    (out / "deck.html").write_text(html, encoding="utf-8")
    figs = {"fig1-cost-per-run": fig_box(), "fig2-opus-leak": fig_leak(), "fig3-simulation": f'<div style="display:flex;gap:60px">{fig_mc()}{fig_tornado()}</div>', "fig4-cumulative": fig_cum()}
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1920, "height": 1080})
        pg.goto((out / "deck.html").as_uri()); pg.wait_for_load_state("networkidle"); pg.evaluate("document.fonts.ready")
        pg.pdf(path=str(REPO / "docs" / "results.pdf"), width="1920px", height="1080px", print_background=True)
        for i, el in enumerate(pg.query_selector_all(".slide"), 1):
            el.screenshot(path=str(out / f"slide{i:02d}.png"))
        fp = b.new_page(device_scale_factor=2)
        for name, s in figs.items():
            fp.set_content(f"<html><head><style>{CSS}body{{padding:28px;display:inline-block}}</style></head><body>{s}</body></html>")
            fp.wait_for_load_state("networkidle"); fp.evaluate("document.fonts.ready")
            fp.query_selector("body").screenshot(path=str(REPO / "assets" / f"{name}.png"))
        b.close()
    from pptx import Presentation
    from pptx.util import Emu
    prs = Presentation(); prs.slide_width, prs.slide_height = Emu(12192000), Emu(6858000)
    for f in sorted(out.glob("slide*.png")):
        prs.slides.add_slide(prs.slide_layouts[6]).shapes.add_picture(str(f), 0, 0, prs.slide_width, prs.slide_height)
    cp = prs.core_properties  # replace the template's default author
    cp.author = cp.last_modified_by = "Cray5TP"; cp.title = "claude-code-cost-crew results"
    prs.save(REPO / "docs" / "results.pptx")
    print("slides", len(slides), "->", out, "| docs/results.pdf, docs/results.pptx, assets/fig*.png")


if __name__ == "__main__":
    main()
