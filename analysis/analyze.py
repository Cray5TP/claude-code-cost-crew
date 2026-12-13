"""Per-run analysis behind the figures: cost per subagent run, leak by agent type, bootstrap CI, Monte Carlo sensitivity.

Reads only token counts and the agent type from local Claude Code transcripts. Writes aggregates
(no prompts, no descriptions, no paths) to results.json.   python analysis/analyze.py
"""
import collections, glob, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from measure import PRICES, BASELINE, cost

RNG = np.random.default_rng(20261213)  # fixed seed: figures are reproducible


def parts(model, u):
    """cost() split into [input + cache writes, output, cache reads]; sums to cost(model, u)."""
    i, o, cr = PRICES[model]
    cc = u.get("cache_creation") or {}
    w1, w5 = cc.get("ephemeral_1h_input_tokens"), cc.get("ephemeral_5m_input_tokens")
    if w1 is None and w5 is None:
        w1, w5 = u.get("cache_creation_input_tokens") or 0, 0
    return np.array([(u.get("input_tokens") or 0) * i + (w5 or 0) * i * 1.25 + (w1 or 0) * i * 2,
                     (u.get("output_tokens") or 0) * o, (u.get("cache_read_input_tokens") or 0) * cr]) / 1e6


def runs(root):
    """One record per subagent run: agent type, dominant model, cost, cost-if-Opus, cost split by token kind."""
    seen, out = set(), []
    for f in glob.glob(os.path.join(root, "**", "subagents", "**", "*.jsonl"), recursive=True):
        meta_f = f[:-6] + ".meta.json"
        try:
            atype = json.load(open(meta_f, encoding="utf-8")).get("agentType") or "unknown"
        except (OSError, ValueError):
            atype = "unknown"
        r = {"type": atype, "models": collections.Counter(), "cost": 0.0, "base": 0.0, "day": None,
             "parts_base": np.zeros(3), "parts_cost": np.zeros(3), "calls": 0, "cheap_cost": 0.0, "cheap_base": 0.0}
        with open(f, encoding="utf-8", errors="ignore") as fh:
            for line in fh:
                if '"usage"' not in line:
                    continue
                try:
                    d = json.loads(line)
                except ValueError:
                    continue
                m = d.get("message") or {}
                u, mid, model = m.get("usage"), m.get("id"), m.get("model")
                if not u or model not in PRICES or mid in seen:
                    continue
                seen.add(mid)
                c, b = cost(model, u), cost(BASELINE, u)
                r["models"][model] += 1; r["cost"] += c; r["base"] += b; r["calls"] += 1
                r["day"] = r["day"] or (d.get("timestamp") or "")[:10]
                if PRICES[model][0] < PRICES[BASELINE][0]:  # only cheap-model calls count toward savings
                    r["cheap_cost"] += c; r["cheap_base"] += b
                    r["parts_cost"] += parts(model, u); r["parts_base"] += parts(BASELINE, u)
        if r["calls"]:
            r["model"] = r["models"].most_common(1)[0][0]
            out.append(r)
    return out


def main():
    root = os.path.join(os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude"), "projects")
    R = runs(root)
    cheap = [r for r in R if r["cheap_base"] > 0]
    res = {"n_runs": len(R), "n_cheap_runs": len(cheap)}

    # Fig 1: cost per run by model (USD), quantiles on a log scale
    res["per_run"] = {}
    for mod in PRICES:
        v = np.array([r["cost"] for r in R if r["model"] == mod and r["cost"] > 0])
        if len(v):
            q = np.percentile(v, [5, 25, 50, 75, 95])
            res["per_run"][mod] = {"n": int(len(v)), "q": [float(x) for x in q], "mean": float(v.mean()),
                                   "sum": float(v.sum()), "sample": sorted(float(x) for x in RNG.choice(v, min(400, len(v)), replace=False))}

    # Fig 2: runs that stayed on Opus, by agent type
    leak = collections.defaultdict(lambda: [0, 0.0])
    for r in R:
        if r["model"] == BASELINE:
            leak[r["type"]][0] += 1; leak[r["type"]][1] += r["cost"]
    res["leak_by_type"] = sorted(([k, n, c] for k, (n, c) in leak.items()), key=lambda x: -x[2])

    # Fig 4: bootstrap 95% CI of the savings rate over routed runs (resample runs with replacement)
    c = np.array([r["cheap_cost"] for r in cheap]); b = np.array([r["cheap_base"] for r in cheap])
    idx = RNG.integers(0, len(c), (10_000, len(c)))
    rate = 1 - c[idx].sum(1) / b[idx].sum(1)
    res["savings_rate"] = {"point": float(1 - c.sum() / b.sum()), "ci95": [float(x) for x in np.percentile(rate, [2.5, 97.5])]}
    res["saved_usd"] = float(b.sum() - c.sum())

    # Fig 3: Monte Carlo on the counterfactual. If Opus had done these runs itself, its token use
    # could differ: output x k_out (Opus may be terser), input/cache x k_ctx (inline work rides a bigger context).
    # Priors (assumptions, stated in the figure): k_out ~ U(0.6, 1.1), k_ctx ~ U(0.9, 1.6).
    pb = np.sum([r["parts_base"] for r in cheap], 0)       # Opus cost split: [input+write, output, cache read]
    pc = np.sum([r["parts_cost"] for r in cheap], 0)
    k_out = RNG.uniform(0.6, 1.1, 10_000); k_ctx = RNG.uniform(0.9, 1.6, 10_000)
    opus = (pb[0] + pb[2]) * k_ctx + pb[1] * k_out
    sim = opus - pc.sum()
    res["montecarlo"] = {"priors": {"k_out": [0.6, 1.1], "k_ctx": [0.9, 1.6]}, "n": 10_000,
                         "p5_p50_p95": [float(x) for x in np.percentile(sim, [5, 50, 95])],
                         "hist": np.histogram(sim, bins=40)[0].tolist(), "edges": np.histogram(sim, bins=40)[1].tolist(),
                         "share_parts_opus": (pb / pb.sum()).tolist()}
    # one-at-a-time sensitivity (tornado): each factor at its prior bounds, other at 1
    assert abs(pb.sum() - b.sum()) < 1e-6 and abs(pc.sum() - c.sum()) < 1e-6  # parts add up to cost()
    res["tornado"] = {"k_out": [float((pb[0] + pb[2]) + pb[1] * k - pc.sum()) for k in (0.6, 1.1)],
                      "k_ctx": [float((pb[0] + pb[2]) * k + pb[1] - pc.sum()) for k in (0.9, 1.6)],
                      "base": float(pb.sum() - pc.sum())}
    days = sorted({r["day"] for r in R if r["day"]})
    res["period"] = [days[0], days[-1]] if days else None
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results.json")
    json.dump(res, open(out, "w"), indent=1)
    print(json.dumps({k: res[k] for k in ("n_runs", "n_cheap_runs", "savings_rate", "saved_usd", "leak_by_type", "tornado")}, indent=1))
    print("montecarlo p5/p50/p95", res["montecarlo"]["p5_p50_p95"], "opus parts", res["montecarlo"]["share_parts_opus"])
    for m, v in res["per_run"].items():
        print(m, v["n"], [round(x, 3) for x in v["q"]], round(v["sum"]))


if __name__ == "__main__":
    main()
