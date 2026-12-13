"""Self-check for measure.py on a synthetic transcript: duplicates counted once, prices applied."""
import json, os, tempfile
import measure

with tempfile.TemporaryDirectory() as root:
    os.makedirs(os.path.join(root, "p", "s", "subagents"))
    u = {"input_tokens": 1_000_000, "output_tokens": 1_000_000}
    line = {"timestamp": "2026-01-02T00:00:00Z", "message": {"id": "m1", "model": "claude-sonnet-5-5", "usage": u}}
    with open(os.path.join(root, "p", "s", "subagents", "a.jsonl"), "w") as f:
        f.write(json.dumps(line) + "\n" + json.dumps(line) + "\n")  # same id twice = one call
    rows, days = measure.measure(root)
    n, c, base = rows[("subagent", "claude-sonnet-5-5")]
    assert n == 1, n
    assert abs(c - 12.0) < 1e-9 and abs(base - 24.0) < 1e-9, (c, base)  # 2+10 vs 4+20
    assert abs(days["2026-01-02"] - 12.0) < 1e-9
    actual, b, leak = measure.summary(rows)
    assert (actual, b, leak[0]) == (12.0, 24.0, 0)
print("ok")
