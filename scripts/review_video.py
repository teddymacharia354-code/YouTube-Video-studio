#!/usr/bin/env python3
"""review_video.py - automatic QA of a RENDERED video (the 'check the render' gate).

Measures what an AI judge cannot (it samples ~1 fps and cannot hear):
  spec . loudness/true peak . silence . black frames . freezes/static spans
  pops & one-frame flashes . cut rate / pacing . HOOK (first N seconds) . ending
  caption file sanity (optional .srt)
and writes sheets the agent MUST then look at (contact, phone-size, hook strip, ending strip,
around-event frames), plus ready-to-use critic prompts.

    python3 review_video.py out/draft.mp4 --out qa --platform shorts --hook-seconds 3
    python3 review_video.py out/final.mp4 --out qa --srt captions.srt --strict

Exit code 0 = automated PASS, 1 = automated FAIL (see qa/report.md). The visual critics
(qa/CRITIC_PROMPTS.md) are a second, separate step - see references/14-review-qa.md.
"""
import argparse, json, math, os, re, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

PLATFORMS = {
    # name: (aspect 'v'|'h'|'any', max_seconds, loudness_target)
    "shorts": ("v", 180, -14), "reels": ("v", 90, -14), "tiktok": ("v", 600, -14),
    "youtube": ("h", 3600 * 12, -14), "x": ("any", 140, -14), "web": ("any", 9999, -16), "any": ("any", 9999, -14),
}


try:
    from production.quality import probe as media_probe
    from toonforge.render.ffmpeg import executable
except ImportError:
    media_probe = None


def sh(cmd, text=True):
    if media_probe and cmd[0]=="ffmpeg":
        cmd=[executable(),"-threads","1","-filter_threads","1",*cmd[1:]]
    return subprocess.run(cmd, capture_output=True, text=text)


def probe(path):
    if media_probe:
        return media_probe(path)
    r = sh(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(path)])
    return json.loads(r.stdout)


def loudness(path):
    r = sh(["ffmpeg", "-nostats", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"])
    t = r.stderr
    seg = t[t.rfind("Summary:"):] if "Summary:" in t else t
    g = lambda pat: (float(m.group(1)) if (m := re.search(pat, seg)) else None)
    return {"lufs": g(r"I:\s+(-?[\d.]+)\s+LUFS"), "lra": g(r"LRA:\s+(-?[\d.]+)\s+LU"), "tp": g(r"Peak:\s+(-?[\d.]+)\s+dBFS")}


def silences(path, noise=-50, dur=0.6):
    r = sh(["ffmpeg", "-nostats", "-i", str(path), "-af", f"silencedetect=noise={noise}dB:d={dur}", "-f", "null", "-"])
    starts = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", r.stderr)]
    ends = [(float(a), float(b)) for a, b in re.findall(r"silence_end: ([\d.]+) \| silence_duration: ([\d.]+)", r.stderr)]
    out = []
    for i, s in enumerate(starts):
        e = ends[i][0] if i < len(ends) else None
        out.append((max(s, 0), e))
    return out


def tail_level(path, dur, seconds=0.35):
    r = sh(["ffmpeg", "-nostats", "-ss", str(max(0, dur - seconds)), "-i", str(path), "-af", "volumedetect", "-f", "null", "-"])
    m = re.search(r"mean_volume: (-?[\d.]+) dB", r.stderr)
    return float(m.group(1)) if m else None


def decode_gray(path, fps, w=96):
    h = 0
    # probe scaled size
    r = sh(["ffmpeg", "-v", "error", "-i", str(path), "-vf", f"fps={fps},scale={w}:-2,format=gray", "-f", "rawvideo", "-"], text=False)
    raw = np.frombuffer(r.stdout, dtype=np.uint8)
    # figure out height from stream aspect
    info = probe(path)
    vs = next(s for s in info["streams"] if s["codec_type"] == "video")
    ar = int(vs["height"]) / int(vs["width"])
    h = int(round(w * ar / 2.0)) * 2
    n = raw.size // (w * h)
    return raw[: n * w * h].reshape(n, h, w).astype(np.float32)


def frames_at(path, times, out_dir, width=360):
    paths = []
    for i, t in enumerate(times):
        p = Path(out_dir) / f"_f{i:03d}.png"
        sh(["ffmpeg", "-y", "-v", "error", "-ss", f"{max(t,0):.3f}", "-i", str(path), "-frames:v", "1", "-vf", f"scale={width}:-2", str(p)])
        if p.exists():
            paths.append((t, p))
    return paths


def font(sz=16):
    for f in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/Library/Fonts/Arial Bold.ttf", "C:/Windows/Fonts/arialbd.ttf"]:
        if os.path.exists(f):
            return ImageFont.truetype(f, sz)
    return ImageFont.load_default()


def sheet(items, dest, cols, label=True):
    if not items:
        return None
    ims = [(t, Image.open(p).convert("RGB")) for t, p in items]
    w, h = ims[0][1].size
    rows = math.ceil(len(ims) / cols)
    S = Image.new("RGB", (cols * w, rows * h), (14, 10, 20))
    f = font(max(12, w // 14))
    for i, (t, im) in enumerate(ims):
        S.paste(im, ((i % cols) * w, (i // cols) * h))
        if label:
            d = ImageDraw.Draw(S)
            x, y = (i % cols) * w + 4, (i // cols) * h + 4
            d.rectangle([x - 2, y - 2, x + w // 3, y + w // 12], fill=(0, 0, 0))
            d.text((x, y), f"{t:.2f}s", fill=(255, 225, 80), font=f)
        os.remove(ims[i][1].filename) if hasattr(ims[i][1], "filename") and os.path.exists(ims[i][1].filename) else None
    S.save(dest)
    return dest


def parse_srt(path):
    txt = Path(path).read_text(encoding="utf-8", errors="ignore").replace("\r", "")
    cues = []
    for blk in re.split(r"\n\s*\n", txt.strip()):
        lines = blk.split("\n")
        m = None
        for i, l in enumerate(lines):
            m = re.match(r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)", l.strip())
            if m:
                g = list(map(int, m.groups()))
                s = g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000
                e = g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000
                cues.append((s, e, " ".join(lines[i + 1:]).strip()))
                break
    return cues


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--out", default="qa")
    ap.add_argument("--platform", default="any", choices=list(PLATFORMS))
    ap.add_argument("--hook-seconds", type=float, default=3.0)
    ap.add_argument("--srt")
    ap.add_argument("--target-lufs", type=float, default=None)
    ap.add_argument("--no-audio-ok", action="store_true", help="silent video is intended")
    ap.add_argument("--strict", action="store_true", help="treat warnings as failures")
    ap.add_argument("--brief", help="path to brief/script; its first spoken line is echoed for the hook check")
    a = ap.parse_args()

    vid = Path(a.video)
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    info = probe(vid)
    vs = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
    au = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    fails, warns, notes = [], [], []
    if not vs:
        print("no video stream"); sys.exit(1)
    W, H = int(vs["width"]), int(vs["height"])
    num, den = vs["r_frame_rate"].split("/")
    FPS = float(num) / float(den or 1)
    DUR = float(info["format"]["duration"])
    pix = vs.get("pix_fmt")
    plat = PLATFORMS[a.platform]
    target = a.target_lufs if a.target_lufs is not None else plat[2]

    # ---- spec
    if pix != "yuv420p": warns.append(f"pix_fmt {pix} (use yuv420p for universal playback)")
    if vs["codec_name"] not in ("h264", "hevc", "vp9", "av1"): warns.append(f"codec {vs['codec_name']}")
    if W % 2 or H % 2: fails.append("odd dimensions")
    if plat[0] == "v" and H <= W: fails.append(f"{a.platform} needs vertical video, got {W}x{H}")
    if plat[0] == "h" and W <= H: warns.append(f"{a.platform} usually wants horizontal video, got {W}x{H}")
    if DUR > plat[1]: fails.append(f"duration {DUR:.1f}s exceeds {a.platform} limit {plat[1]}s")
    if FPS < 23.9: warns.append(f"low frame rate {FPS:.2f}")

    # ---- audio
    L = None
    if au:
        L = loudness(vid)
        if L["lufs"] is None: warns.append("could not measure loudness")
        else:
            if abs(L["lufs"] - target) > 2.5: (fails if abs(L["lufs"] - target) > 5 else warns).append(f"loudness {L['lufs']:.1f} LUFS vs target {target} (+-2.5)")
        if L["tp"] is not None and L["tp"] > -0.5: fails.append(f"true/sample peak {L['tp']:.1f} dBFS (clips; keep <= -1.0)")
        elif L["tp"] is not None and L["tp"] > -1.0: warns.append(f"peak {L['tp']:.1f} dBFS is hot")
        sil = silences(vid)
        for s, e in sil:
            e = e if e is not None else DUR
            if s < 0.2 and e > 0.5: warns.append(f"audio silent for first {e:.1f}s (hook needs sound or a visual punch immediately)")
            elif e - s > 2.5 and e < DUR - 0.2: warns.append(f"audio dead air {s:.1f}-{e:.1f}s")
        tl = tail_level(vid, DUR)
        if tl is not None and tl > -22: warns.append(f"audio ends abruptly (last 0.35s mean {tl:.0f} dB; fade the tail)")
    elif not a.no_audio_ok:
        fails.append("no audio stream (pass --no-audio-ok if intentional)")

    # ---- picture analysis
    afps = 30 if DUR <= 120 else 12
    G = decode_gray(vid, afps)
    n = len(G)
    d = np.zeros(n)
    d[1:] = np.abs(G[1:] - G[:-1]).mean(axis=(1, 2))
    lum = G.mean(axis=(1, 2))
    sd = G.std(axis=(1, 2))
    t_of = lambda i: i / afps

    # spikes -> persistent change = hard cut, non-persistent = one-frame flash/pop
    cuts, flashes, pops = [], [], []
    for i in range(2, n - 2):
        if d[i] > 4 and d[i] > 3 * max(d[i - 1], d[i + 1], 0.3):
            persistent = np.abs(G[i + 2] - G[i - 1]).mean() > 0.55 * d[i]
            (cuts if persistent else flashes).append(i)
    for i in range(2, n - 2):  # two-frame flashes
        if d[i] > 10 and d[i + 1] > 10 and np.abs(G[min(i + 2, n - 1)] - G[i - 1]).mean() < 0.35 * min(d[i], d[i + 1]) and i not in flashes:
            flashes.append(i)
    cuts = [c for k, c in enumerate(sorted(cuts)) if k == 0 or c - sorted(cuts)[k - 1] > 2]

    # black frames (mid-film)
    black = []
    run = None
    for i in range(n):
        dark = lum[i] < 8 and sd[i] < 4
        if dark and run is None: run = i
        if (not dark or i == n - 1) and run is not None:
            if t_of(i) - t_of(run) >= 0.3: black.append((t_of(run), t_of(i)))
            run = None
    for s, e in black:
        if s > 0.6 and e < DUR - 0.6 and e - s > 1.0: fails.append(f"black frames {s:.1f}-{e:.1f}s")
        elif s > 0.6 and e < DUR - 0.6: warns.append(f"brief black {s:.1f}-{e:.1f}s")

    # static spans (slide-like)
    static = []
    run = None
    for i in range(1, n):
        quiet = d[i] < 0.06
        if quiet and run is None: run = i
        if (not quiet or i == n - 1) and run is not None:
            if t_of(i) - t_of(run) >= 1.5: static.append((t_of(run), t_of(i)))
            run = None
    for s, e in static:
        tail_hold = e >= DUR - 0.2 and (e - s) <= 3.0
        if tail_hold: notes.append(f"end hold {s:.1f}-{e:.1f}s (ok)")
        elif e - s >= 6: fails.append(f"frozen/static picture {s:.1f}-{e:.1f}s ({e-s:.1f}s)")
        elif e - s >= 3: warns.append(f"static picture {s:.1f}-{e:.1f}s ({e-s:.1f}s): give it a reveal/camera move or cut it")

    # stagnant motion windows (nothing new for >2.5 s)
    en = np.array([d[int(s * afps): int((s + 1) * afps)].mean() if int((s + 1) * afps) <= n else 0 for s in range(int(DUR))])
    stag = []
    run = None
    for s, v in enumerate(en):
        low = v < 0.25
        if low and run is None: run = s
        if (not low or s == len(en) - 1) and run is not None:
            if s - run >= 3 and not (s >= DUR - 3): stag.append((run, s))
            run = None
    for s, e in stag: warns.append(f"low motion {s}-{e}s: something new should happen every 2-4 s")

    # ---- hook
    H_s = min(a.hook_seconds, DUR)
    hk = {}
    f0_ok = 12 < lum[0] < 245 and sd[0] > 10
    hk["frame0_has_content"] = bool(f0_ok)
    first_motion_t = next((t_of(i) for i in range(1, n) if d[i] > 0.8), None)
    hk["first_motion_s"] = first_motion_t
    hk["cuts_in_hook"] = [round(t_of(c), 2) for c in cuts if t_of(c) <= H_s]
    hk["motion_energy"] = float(d[: int(H_s * afps) + 1].mean())
    # visual events in hook window: cuts + big motion peaks
    ev = len(hk["cuts_in_hook"]) + int(np.sum((d[: int(H_s * afps) + 1] > 3.0)) > 0)
    hk["visual_events"] = ev
    if not f0_ok: warns.append("frame 0 is nearly blank/flat: it is the thumbnail and the first impression")
    if first_motion_t is None or first_motion_t > 1.0: fails.append(f"HOOK: no visible movement until {first_motion_t if first_motion_t is not None else 'never'}s (needs motion within the first second)")
    elif first_motion_t > 0.5: warns.append(f"HOOK: first movement at {first_motion_t:.2f}s (aim for < 0.5s)")
    if hk["motion_energy"] < 0.6: warns.append(f"HOOK: low motion energy in first {H_s:.0f}s ({hk['motion_energy']:.2f})")
    if DUR >= 12 and not hk["cuts_in_hook"] and hk["motion_energy"] < 2.0: warns.append("HOOK: no cut/reframe in the first seconds; check the hook strip for a visual that sells the promise")

    # ---- ending
    end_motion = float(d[-int(0.4 * afps):].mean()) if n > 3 else 0
    end_info = {"end_motion": end_motion}
    if end_motion > 6 and not (au and (tail_level(vid, DUR) or 0) < -22): warns.append("ending cuts mid-motion; add a landing hold or fade")

    # pacing
    shots = np.diff([0] + [t_of(c) for c in cuts] + [DUR])
    pacing = {"cuts": len(cuts), "cuts_per_min": round(len(cuts) / DUR * 60, 1), "avg_shot_s": round(float(shots.mean()), 2),
              "longest_shot_s": round(float(shots.max()), 2)}
    if flashes: warns.append(f"one-frame flashes at {[round(t_of(i),2) for i in flashes[:6]]}s: verify on the 'around' sheets")
    if pops: warns.append(f"possible pops at {[round(t_of(i),2) for i in pops[:6]]}s: verify on the 'around' sheets")

    # ---- captions
    cap = None
    if a.srt:
        cues = parse_srt(a.srt)
        cap = {"cues": len(cues)}
        bad = 0
        for i, (s, e, t) in enumerate(cues):
            cps = len(t) / max(e - s, 0.01)
            if e > DUR + 0.3 or s < 0: bad += 1; warns.append(f"caption {i+1} outside video ({s:.1f}-{e:.1f})")
            if cps > 22: warns.append(f"caption {i+1} reads too fast ({cps:.0f} chars/s): {t[:40]}")
            if e - s < 0.35: warns.append(f"caption {i+1} flashes for {e-s:.2f}s")
            if i and s < cues[i - 1][1] - 0.02: warns.append(f"caption {i+1} overlaps previous")
        if cues and cues[0][0] > 2.0: warns.append(f"first caption starts at {cues[0][0]:.1f}s")
        if cues and cues[-1][1] < DUR - 4: notes.append("captions end >4s before the video ends")

    # ---- sheets
    sh_dir = out / "sheets"; sh_dir.mkdir(exist_ok=True)
    tmp = out / "_tmp"; tmp.mkdir(exist_ok=True)
    step = 1.0 if DUR <= 60 else (2.0 if DUR <= 180 else 5.0)
    times = list(np.arange(0.05, DUR - 0.05, step))[:60]
    sheet(frames_at(vid, times, tmp, 200), sh_dir / "contact.png", 10)
    sheet(frames_at(vid, times[:24], tmp, 360), sh_dir / "phone_360px.png", 8)
    ht = [0, 0.1, 0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 2.5, H_s]
    sheet(frames_at(vid, [t for t in ht if t <= DUR], tmp, 300), sh_dir / "hook_strip.png", 5)
    sheet(frames_at(vid, [max(0, DUR - x) for x in (3, 2, 1.2, 0.7, 0.3, 0.05)], tmp, 300), sh_dir / "ending_strip.png", 6)
    around = []
    for i in (flashes + pops)[:2] + cuts[:1]:
        around += [max(0, t_of(i) + k / afps) for k in range(-3, 5)]
    if around: sheet(frames_at(vid, around[:16], tmp, 260), sh_dir / "around_events.png", 8)
    # first frame as poster candidate
    sh(["ffmpeg", "-y", "-v", "error", "-i", str(vid), "-frames:v", "1", str(sh_dir / "frame0_thumbnail.png")])
    try:
        for p in tmp.glob("*"): p.unlink()
        tmp.rmdir()
    except Exception:
        pass

    # ---- verdict
    if a.strict: fails += warns; warns = []
    result = "FAIL" if fails else "PASS"
    rep = {"video": str(vid), "result": result, "spec": {"w": W, "h": H, "fps": round(FPS, 3), "duration": round(DUR, 2), "pix_fmt": pix,
           "codec": vs["codec_name"], "audio": au["codec_name"] if au else None}, "loudness": L, "hook": hk, "ending": end_info,
           "pacing": pacing, "captions": cap, "fails": fails, "warnings": warns, "notes": notes,
           "static_spans": static, "black": black}
    (out / "report.json").write_text(json.dumps(rep, indent=2, default=float))

    md = [f"# Automated QA - {vid.name}", "", f"AUTOMATED: {result}", ""]
    md += ["## Spec", f"- {W}x{H} @ {FPS:.2f} fps, {DUR:.1f}s, {vs['codec_name']} {pix}, audio: {au['codec_name'] if au else 'none'}"]
    if L: md += [f"- Loudness {L['lufs']} LUFS (target {target}), LRA {L['lra']}, peak {L['tp']} dBFS"]
    md += ["", "## Hook (first %.1fs)" % H_s, f"- frame 0 has content: {hk['frame0_has_content']}", f"- first movement: {first_motion_t}",
           f"- cuts inside hook: {hk['cuts_in_hook']}", f"- motion energy: {hk['motion_energy']:.2f}", f"- visual events: {hk['visual_events']}",
           "", "## Pacing", f"- {pacing}"]
    if cap: md += ["", "## Captions", f"- {cap}"]
    md += ["", "## FAILS" if fails else "## Fails: none"] + [f"- {x}" for x in fails]
    md += ["", "## Warnings" if warns else "## Warnings: none"] + [f"- {x}" for x in warns]
    if notes: md += ["", "## Notes"] + [f"- {x}" for x in notes]
    md += ["", "## Look at these before shipping (the automatic pass cannot judge them)",
           "- sheets/hook_strip.png: does the first 3s show the promise with motion, readable MUTED?",
           "- sheets/phone_360px.png: is text legible at phone size? safe zones respected?",
           "- sheets/contact.png: does the visual style stay consistent scene to scene?",
           "- sheets/ending_strip.png: does it land (not just stop)?",
           "- sheets/around_events.png (if present): is each flagged pop/flash a defect or intentional?"]
    (out / "report.md").write_text("\n".join(md))

    crit = f"""# Critic prompts (four lenses; run each in a FRESH read-only sub-agent or fresh context; give only the spec + these files)
Files: {out}/sheets/*.png, {out}/report.md, brief/script/storyboard. Do NOT share builder reasoning.
Each critic: list issues with timestamp + concrete fix, most important first; drop any claim you cannot confirm on a frame.

## 1 DIRECTOR
- Muted, from hook_strip.png alone: what is this video about and why keep watching? (restate test: one sentence)
- Does the hook visual show/prove the promise within 2-3 s? Is the spoken/on-screen hook <= 12 words and concrete?
- Weakest 3 seconds? Does it land at the end (outcome, not a summary)? Does anything promised in the hook go undelivered?
## 2 PICTURE
- Motion fluid (no teleporting, no linear easing, no idle wobble filler)? Style consistent across scenes (palette, line weight, type, character look)?
- Text legible on phone_360px.png and inside safe zones? One focal point per frame? Brand/style tokens respected?
## 3 TASTE (anti-AI pass)
- Generic AI mannerisms: contrast reveals ("it's not X, it's Y"), 'Imagine...', explanatory labels narrating the picture, summary cards, em dashes, gradient/glass/purple-blue defaults, default font, stock ukulele music, meme SFX.
- Swap test: could a competitor run this unchanged? Mute-each-line test: does the picture already say it?
## 4 VIEWER (viewer psychology - references/16-viewer-psychology.md)
- Is there a clear central promise, and is it kept? Is every opened loop paid (no unfulfilled promise, no unexplained twist)?
- Meaningful progression vs mere stimulation: does each turn CHANGE the situation, or is it louder/faster repetition? Where would viewers leave (early/middle/end, section 9.4)?
- Emotion/stakes: does the viewer understand what matters and to whom? Is the humour/twist earned (understandable in retrospect)?
- Closure + natural continuation (not an ad). Score the ten principles (novelty, curiosity, clarity, investment, anticipation, progression, surprise, reward, closure, continuation) 0-2 each; flag any 0.
- Packaging truth: does the thumbnail/title promise exactly what the video delivers?
Write findings to {out}/critic-notes.md ending with a line 'VERDICT: SHIP' or 'VERDICT: FIX' and the numbered fix list.
"""
    (out / "CRITIC_PROMPTS.md").write_text(crit)

    print("\n".join(md[:30]))
    print(f"\nreport -> {out}/report.md | sheets -> {out}/sheets | critics -> {out}/CRITIC_PROMPTS.md")
    sys.exit(0 if result == "PASS" else 1)


if __name__ == "__main__":
    main()
