#!/usr/bin/env python3
"""style_lock.py - one source of truth for look + motion so mixed engines stay consistent.

Writes into --out (default ./style):
  style-lock.json   canonical tokens (palette, type, line weight, motion, camera, audio)
  theme.css         CSS variables (same names html-explainer's theme.css uses, plus --vs-* extras)
  tokens.js         const STYLE = {...}  for canvas engines (stickman rig, art-motion scenes, cartoon code-drawn)
  tokens.ts         export const STYLE   for Remotion
  palette.png       swatch sheet to eyeball

    python3 style_lock.py --accent "#FF4B3E" --bg "#12081F" --mood bold --out style
    python3 style_lock.py --preset neon-night --out style
    python3 style_lock.py --list
"""
import argparse, colorsys, json
from pathlib import Path

PRESETS = {
    "neon-night":   dict(bg="#12081F", accent="#FF4B3E", signal="#2E7BFF", ink="#241726", paper="#FDF7F0", mood="bold"),
    "clean-paper":  dict(bg="#F7F5EE", accent="#E4572E", signal="#1B6CA8", ink="#17140F", paper="#FFFFFF", mood="calm"),
    "tech-cyan":    dict(bg="#07121C", accent="#1FA8C9", signal="#FFB703", ink="#06101A", paper="#EAF6FB", mood="precise"),
    "warm-story":   dict(bg="#2A1A12", accent="#F2A541", signal="#7BC8A4", ink="#1E120C", paper="#FFF3E0", mood="warm"),
    "mono-editorial": dict(bg="#0E0E0F", accent="#F5F5F5", signal="#FF3B30", ink="#0E0E0F", paper="#F5F5F5", mood="calm"),
    "kurzgesagt-flat": dict(bg="#1A1446", accent="#FF6B6B", signal="#4ECDC4", ink="#120C34", paper="#FFF7E8", mood="bold"),
}
MOTION = {
    # easing is a cubic-bezier; durations in seconds. Entrances ease OUT, exits ease IN and run ~75% as long.
    "bold":    dict(enter=0.35, exit=0.26, stagger=0.06, ease_out=[0.16, 1, 0.3, 1], ease_in=[0.7, 0, 0.84, 0], spring_damping=0.7, hold_min=0.45),
    "calm":    dict(enter=0.55, exit=0.41, stagger=0.09, ease_out=[0.22, 1, 0.36, 1], ease_in=[0.64, 0, 0.78, 0], spring_damping=0.9, hold_min=0.7),
    "precise": dict(enter=0.42, exit=0.31, stagger=0.07, ease_out=[0.19, 1, 0.22, 1], ease_in=[0.55, 0.06, 0.68, 0.19], spring_damping=0.8, hold_min=0.55),
    "warm":    dict(enter=0.5, exit=0.37, stagger=0.08, ease_out=[0.25, 0.8, 0.25, 1], ease_in=[0.6, 0, 0.8, 0.2], spring_damping=0.75, hold_min=0.6),
}


def hex2rgb(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def rgb2hex(r):
    return "#%02X%02X%02X" % tuple(max(0, min(255, int(round(x)))) for x in r)


def shift(h, dl=0.0, ds=0.0, dh=0.0):
    r, g, b = [x / 255 for x in hex2rgb(h)]
    hh, ll, ss = colorsys.rgb_to_hls(r, g, b)
    hh = (hh + dh) % 1.0; ll = max(0, min(1, ll + dl)); ss = max(0, min(1, ss + ds))
    return rgb2hex([x * 255 for x in colorsys.hls_to_rgb(hh, ll, ss)])


def lum(h):
    r, g, b = hex2rgb(h); return 0.299 * r + 0.587 * g + 0.114 * b


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--preset", choices=list(PRESETS))
    ap.add_argument("--bg"); ap.add_argument("--accent"); ap.add_argument("--signal")
    ap.add_argument("--ink"); ap.add_argument("--paper"); ap.add_argument("--mood", choices=list(MOTION))
    ap.add_argument("--font-display", default="'Montserrat','Inter','DejaVu Sans',system-ui,sans-serif")
    ap.add_argument("--font-body", default="'Inter','DejaVu Sans',system-ui,sans-serif")
    ap.add_argument("--line", type=float, default=10.0, help="base line weight in px at 1080p for drawn characters/strokes")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--size", default="1080x1920")
    ap.add_argument("--out", default="style")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    if a.list:
        for k, v in PRESETS.items(): print(k, v)
        return
    base = dict(PRESETS.get(a.preset or "neon-night"))
    for k in ("bg", "accent", "signal", "ink", "paper", "mood"):
        v = getattr(a, k)
        if v: base[k] = v
    w, h = [int(x) for x in a.size.split("x")]
    accent = base["accent"]
    pal = {
        "bg0": base["bg"], "bg1": shift(base["bg"], 0.05),
        "accent": accent, "accentLight": shift(accent, 0.12), "accentDeep": shift(accent, -0.12),
        "signal": base["signal"], "warn": "#FFB020", "ok": "#3DDC84",
        "ink": base["ink"], "paper": base["paper"],
        "text": "#FFFFFF" if lum(base["bg"]) < 128 else base["ink"],
        "textDim": "rgba(255,255,255,.62)" if lum(base["bg"]) < 128 else "rgba(23,20,15,.62)",
    }
    mot = MOTION[base.get("mood", "bold")]
    lock = {
        "format": {"width": w, "height": h, "fps": a.fps, "safe": {"top": 0.11, "bottom": 0.22, "side": 0.055} if h > w else {"top": 0.06, "bottom": 0.10, "side": 0.05}},
        "palette": pal, "type": {"display": a.font_display, "body": a.font_body},
        "line": {"base": a.line, "outline": "ink", "round_caps": True},
        "motion": {**mot, "rule": "no linear easing; one dominant direction per film; something new every 2-4 s; deliberate holds",
                   "camera": "smootherstep glides, axial push on holds, cut mid-motion with matched direction"},
        "audio": {"lufs": -14, "true_peak": -1.5, "music_under_voice_db": -10},
        "rules": ["one hero colour per frame (accent)", "brand font everywhere", "text inside safe zones", "same line weight across engines"],
    }
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    (out / "style-lock.json").write_text(json.dumps(lock, indent=2))
    css = [":root{"]
    css += [f"  --bg-0: {pal['bg0']};", f"  --bg-1: {pal['bg1']};", f"  --accent: {pal['accent']};", f"  --accent-light: {pal['accentLight']};",
            f"  --accent-deep: {pal['accentDeep']};", f"  --signal: {pal['signal']};", f"  --warn: {pal['warn']};", f"  --ok: {pal['ok']};",
            f"  --text: {pal['text']};", f"  --text-dim: {pal['textDim']};", f"  --paper: {pal['paper']};", f"  --ink: {pal['ink']};",
            f"  --vs-font-display: {a.font_display};", f"  --vs-font-body: {a.font_body};", f"  --vs-line: {a.line}px;",
            f"  --vs-enter: {mot['enter']}s;", f"  --vs-exit: {mot['exit']}s;",
            f"  --vs-ease-out: cubic-bezier({','.join(map(str, mot['ease_out']))});", f"  --vs-ease-in: cubic-bezier({','.join(map(str, mot['ease_in']))});", "}"]
    (out / "theme.css").write_text("\n".join(css))
    (out / "tokens.js").write_text("const STYLE = " + json.dumps(lock, indent=2) + ";\nif (typeof module !== 'undefined') module.exports = STYLE;\n")
    (out / "tokens.ts").write_text("export const STYLE = " + json.dumps(lock, indent=2) + " as const;\n")
    try:
        from PIL import Image, ImageDraw
        keys = ["bg0", "bg1", "accent", "accentLight", "accentDeep", "signal", "warn", "ok", "ink", "paper"]
        im = Image.new("RGB", (len(keys) * 90, 120), (30, 30, 30)); d = ImageDraw.Draw(im)
        for i, k in enumerate(keys):
            d.rectangle([i * 90, 0, i * 90 + 90, 90], fill=pal[k]); d.text((i * 90 + 4, 98), k, fill=(255, 255, 255))
        im.save(out / "palette.png")
    except Exception:
        pass
    print(f"style lock -> {out}/ (style-lock.json, theme.css, tokens.js, tokens.ts, palette.png)")
    print("html-explainer: also run  make_theme.py --project . --seed", accent, "  then keep theme.css vars in sync")


if __name__ == "__main__":
    main()
