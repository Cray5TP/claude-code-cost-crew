"""Regenerate assets/before-after.png by running the tool on its own synthetic input.

    python analysis/before_after.py
"""
import os
from PIL import Image, ImageDraw, ImageFont

BG, PANEL, FG, DIM = (22, 24, 29), (13, 17, 23), (201, 209, 217), (125, 133, 144)
RED, GREEN, AMBER = (255, 123, 114), (126, 231, 135), (240, 190, 90)
W, M, PW = 1600, 20, 770  # image width, margin, panel width


def font(size, mono=True, extra=None):
    names = extra or (["consola.ttf", "DejaVuSansMono.ttf", "LiberationMono-Regular.ttf", "Menlo.ttc"] if mono
             else ["segoeui.ttf", "arial.ttf", "DejaVuSans.ttf", "LiberationSans-Regular.ttf", "Helvetica.ttc"])
    for n in names:
        try:
            return ImageFont.truetype(n, size)
        except OSError:
            pass
    return ImageFont.load_default()


def _fit(t, f, w):
    """Hard-wrap one line to pixel width w; continuation lines are indented."""
    out = []
    while f.getlength(t) > w and len(t) > 4:
        k = len(t)
        while k > 1 and f.getlength(t[:k]) > w:
            k -= 1
        cut = t.rfind(" ", 0, k)
        k = cut if cut > k // 2 else k
        out.append(t[:k])
        t = "  " + t[k:].lstrip()
    return out + [t]


def term(lines, size=14, title="terminal", width=PW, min_h=0):
    """Render text lines (str or (str, color)) as a terminal-style panel image."""
    f, lh = font(size), int(size * 1.45)
    kf = font(size, False, ["malgun.ttf", "NanumGothic.ttf", "NotoSansCJK-Regular.ttc"])  # Hangul fallback
    rows = []
    for ln in lines:
        t, c = (ln, FG) if isinstance(ln, str) else ln
        ff = kf if any(ord(ch) > 127 for ch in t) else f
        rows += [(x, c, ff) for x in _fit(t, ff, width - 24)]
    h = max(34 + len(rows) * lh + 18, min_h)
    im = Image.new("RGB", (width, h), PANEL)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, width, 26], fill=(33, 38, 45))
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse([10 + i * 18, 8, 20 + i * 18, 18], fill=c)
    d.text((80, 5), title, font=font(13, False), fill=DIM)
    y = 34
    for t, c, ff in rows:
        d.text((12, y), t, font=ff, fill=c)
        y += lh
    return im


def _wrap(text, f, w):
    out, cur = [], ""
    for word in text.split():
        if f.getlength((cur + " " + word).strip()) > w:
            out.append(cur)
            cur = word
        else:
            cur = (cur + " " + word).strip()
    return out + [cur]


def compose(before, after, cap_b, cap_a, out):
    """Two labelled panels on a dark background, one caption under each, 1600 px wide."""
    panels = []
    for im in (before, after):
        if im.width != PW:
            im = im.resize((PW, round(im.height * PW / im.width)), Image.LANCZOS)
        panels.append(im)
    ph = max(p.height for p in panels)
    cf, lf = font(17, False), font(26, False)
    caps = [_wrap(c, cf, PW) for c in (cap_b, cap_a)]
    H = M + 44 + ph + 14 + 24 * max(len(c) for c in caps) + M
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    for i, (p, label, col, cap) in enumerate(zip(panels, ("Before", "After"), (RED, GREEN), caps)):
        x = M + i * (PW + M)
        d.text((x, M), label, font=lf, fill=col)
        img.paste(p, (x, M + 44))
        for j, ln in enumerate(cap):
            d.text((x, M + 44 + ph + 14 + j * 24), ln, font=cf, fill=(170, 177, 187))
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    img.save(out)
    print("wrote", out, img.size)


import contextlib, io, json, pathlib, random, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import measure


def fake_transcripts(root):
    """Synthetic Claude Code transcripts: main sessions on Opus, subagents on cheaper models, a small Opus leak."""
    rnd = random.Random(7)
    plan = [("main", "claude-opus-5-5", 60), ("subagent", "claude-haiku-5-5", 140),
            ("subagent", "claude-sonnet-5-5", 90), ("subagent", "claude-opus-5-5", 12)]
    n = 0
    for kind, model, count in plan:
        d = root / "proj" / "sess" / ("subagents" if kind == "subagent" else "")
        d.mkdir(parents=True, exist_ok=True)
        with open(d / f"{model}.jsonl", "w") as fh:
            for _ in range(count):
                n += 1
                u = {"input_tokens": rnd.randint(200, 3000), "output_tokens": rnd.randint(300, 9000),
                     "cache_read_input_tokens": rnd.randint(20000, 160000),
                     "cache_creation": {"ephemeral_1h_input_tokens": rnd.randint(0, 20000), "ephemeral_5m_input_tokens": 0}}
                day = f"2026-11-{rnd.randint(10, 28):02d}T10:{rnd.randint(0, 59):02d}:00Z"
                fh.write(json.dumps({"type": "assistant", "timestamp": day, "cwd": "/home/me/proj",
                                     "message": {"id": f"msg_{n:05d}", "model": model, "role": "assistant", "usage": u}}) + "\n")


with tempfile.TemporaryDirectory() as tmp:
    tmp = pathlib.Path(tmp)
    fake_transcripts(tmp / "projects")
    raw = (tmp / "projects" / "proj" / "sess" / "subagents" / "claude-sonnet-5-5.jsonl").read_text().splitlines()[:6]
    import os
    os.environ["CLAUDE_CONFIG_DIR"] = str(tmp)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        measure.main()
    out = buf.getvalue().rstrip().splitlines()

before = [("$ head -n 6 ~/.claude/projects/proj/sess/subagents/claude-sonnet-5-5.jsonl", DIM)] + [(r[:92] + " ...", FG) for r in raw] + [("... 84 more lines here, 3 more files. Which agent leaked to Opus? How much did routing save?", AMBER)]
after = [("$ python measure.py", DIM)] + [(l, GREEN if l.startswith("Cheaper") else AMBER if l.startswith("Subagents") else FG) for l in out]
compose(term(before, 13, "raw transcripts", min_h=34 + 15 * 20), term(after, 14, "measure.py", min_h=34 + 15 * 20),
        "Raw Claude Code transcript lines (synthetic, 302 calls). Token counts are buried in JSON; nobody can see cost or leaks.",
        "Real output of python measure.py on those same synthetic transcripts: cost per model, the Opus baseline, what routing saved.",
        str(ROOT / "assets" / "before-after.png"))
