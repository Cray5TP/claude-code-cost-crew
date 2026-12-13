"""Checks every agent file: frontmatter present, name matches file name, model and tools set."""
import pathlib, sys

ok = True
for p in sorted(pathlib.Path(__file__).parent.glob("**/agents/*.md")):
    parts = p.read_text(encoding="utf-8").split("---", 2)
    meta = dict(l.split(":", 1) for l in parts[1].strip().splitlines()) if len(parts) == 3 else {}
    meta = {k.strip(): v.strip() for k, v in meta.items()}
    errs = [m for m, bad in [
        ("no frontmatter", not meta),
        ("name != file name", meta.get("name") != p.stem),
        ("missing model", not meta.get("model")),
        ("missing tools", not meta.get("tools")),
        ("missing description", not meta.get("description")),
        ("empty body", len(parts) < 3 or not parts[2].strip()),
    ] if bad]
    print(("FAIL " if errs else "ok   ") + str(p.relative_to(p.parents[2] if p.parent.parent.name == "ko" else p.parents[1])), *errs)
    ok &= not errs
sys.exit(0 if ok else 1)
