"""Measure what your Claude Code subagents cost, and what the same tokens would have cost on Opus.

Reads only the token counts in your local Claude Code transcripts (~/.claude/projects/**/*.jsonl).
Nothing is sent anywhere. Prices are API list prices, so on a subscription plan read the
dollars as "API-equivalent value", not money you paid.

    python measure.py            # table
    python measure.py --json     # machine-readable, incl. per-day savings
"""
import collections, glob, json, os, sys

# $ per million tokens: input, output, cache read. Cache writes: 5-minute = 1.25x input, 1-hour = 2x input.
# Source: Anthropic API pricing, checked 2026-12-13. Haiku cache read assumed 0.1x input.
PRICES = {
    "claude-opus-5-5": (4.00, 20.00, 0.20),
    "claude-sonnet-5-5": (2.00, 10.00, 0.10),
    "claude-haiku-5-5": (0.10, 0.50, 0.01),
    "claude-fable-5-2": (8.00, 40.00, 0.20),
}
BASELINE = "claude-opus-5-5"


def cost(model, u):
    i, o, r = PRICES[model]
    cc = u.get("cache_creation") or {}
    w1, w5 = cc.get("ephemeral_1h_input_tokens"), cc.get("ephemeral_5m_input_tokens")
    if w1 is None and w5 is None:  # older transcripts: no split, count as 1-hour (the pricier case)
        w1, w5 = u.get("cache_creation_input_tokens") or 0, 0
    return ((u.get("input_tokens") or 0) * i + (u.get("output_tokens") or 0) * o
            + (u.get("cache_read_input_tokens") or 0) * r
            + (w5 or 0) * i * 1.25 + (w1 or 0) * i * 2) / 1e6


def measure(root):
    seen, rows, days = set(), collections.defaultdict(lambda: [0, 0.0, 0.0]), collections.Counter()
    for f in glob.glob(os.path.join(root, "**", "*.jsonl"), recursive=True):
        kind = "subagent" if os.sep + "subagents" + os.sep in f else "main"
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
                seen.add(mid)  # streamed replies repeat one message id; count it once
                c, base = cost(model, u), cost(BASELINE, u)
                r = rows[(kind, model)]
                r[0] += 1; r[1] += c; r[2] += base
                if kind == "subagent" and base > c:
                    days[(d.get("timestamp") or "")[:10]] += base - c
    return rows, days


def summary(rows):
    cheap = [v for k, v in rows.items() if k[0] == "subagent" and PRICES[k[1]][0] < PRICES[BASELINE][0]]
    actual, base = sum(v[1] for v in cheap), sum(v[2] for v in cheap)
    return actual, base, rows.get(("subagent", BASELINE), [0, 0.0, 0.0])


def main():
    root = os.path.join(os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude"), "projects")
    rows, days = measure(root)
    actual, base, leak = summary(rows)
    if "--json" in sys.argv:
        print(json.dumps({"rows": {f"{k[0]}/{k[1]}": v for k, v in rows.items()},
                          "routed_actual": actual, "routed_if_opus": base, "saved": base - actual,
                          "opus_subagent_cost": leak[1], "days": dict(sorted(days.items()))}, indent=1))
        return
    print(f"{'where':9} {'model':20} {'calls':>8} {'cost $':>10} {'if Opus $':>10}")
    for (kind, model), (n, c, b) in sorted(rows.items()):
        print(f"{kind:9} {model:20} {n:8,} {c:10,.0f} {b:10,.0f}")
    if base:
        print(f"\nCheaper subagents: ${actual:,.0f} instead of ${base:,.0f} on Opus -> saved ${base - actual:,.0f} ({100 * (base - actual) / base:.0f}%)")
    if leak[0]:
        print(f"Subagents still on Opus: {leak[0]:,} calls, ${leak[1]:,.0f}. Set `model:` on them to save more.")
    if days:
        print(f"Period: {min(days)} to {max(days)}")


if __name__ == "__main__":
    main()
