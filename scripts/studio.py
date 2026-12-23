#!/usr/bin/env python3
"""studio.py - single entry point for the video-studio pipeline (Claude, Codex, OpenCode, anything with a shell).

Phase order (do not skip; each phase has a gate):
  1 research -> 2 hooks -> 3 script -> 4 plan -> 5 build -> 6 review -> 7 deliver

  studio.py doctor                         what can this machine render?
  studio.py niche list|show|new|check|use  channel profiles (switch niches per video; build your own)
  studio.py add-engine <zip|dir>           add another upstream skill/repo into engines/ safely
  studio.py init <slug> ["brief"] [--niche N] [--platform shorts|youtube]  scaffold ./<slug>/ (+ niche profile, style lock)
  studio.py route "<brief>" [flags]        recommend mode/engines (writes route.json when run in a project)
  studio.py status                         phase table: which artifacts exist, which gate is next
  studio.py gate <phase|all>               validate a phase's artifacts (exit 1 + reasons on failure)
  studio.py style [--preset ..|--accent ..]  lock palette/type/motion tokens for every engine
  studio.py produce <story.json|project.toon> --out <dir>  compile, inspect or render directed shots
  studio.py character validate|repair|compile|preview <character.json>  custom artwork characters
  studio.py capture <html> ...             deterministic frame capture (canvas/HTML engines) -> mp4/mov
  studio.py sfx events.json ...            synthesise SFX for animation segments
  studio.py compose [timeline.json]        stitch segments + overlays + audio + captions -> out/master.mp4
  studio.py review <video> [flags]         automated QA of the RENDERED video + critic prompts
  studio.py deliver                        platform exports, poster, captions, hand-off.md (after review PASS)

Run from the project directory (or pass --project). Everything is plain files: any agent can resume.
"""
import argparse, json, os, re, shutil, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
PHASES = ["research", "hooks", "script", "plan", "build", "review", "deliver"]

TEMPLATES = {
"brief.md": """# Brief
- Idea (user's words): {brief}
- Audience:
- Platform + format:        (shorts/reels/tiktok 9:16 | youtube 16:9 | web)
- Length target:
- Goal / action at the end:
- Constraints (brand, must-include, must-avoid):
- Assets provided (paths):
- Delegation: user said "decide for me"? yes/no   (if yes, every choice is logged in CREATIVE.md)
""",
"research/research.md": """# Research
## Claim / angle being tested
(one testable sentence)
## What already works (competitor / outlier / format evidence)
| source (url, date) | why it worked (hook, format, length) | what viewers asked for |
|---|---|---|
## Evidence for the facts we will state (primary sources only; no number without a source)
| fact | source (author/org, year, url) | strength (RCT/standard/primary data/single account) |
|---|---|---|
## Counter-positions
## Verdict
(HOLDS | HOLDS WITH CAVEAT | CONTESTED | DOES NOT HOLD)  -> one line why
## Angle chosen + the format skeleton we borrow (structure, not words)
""",
"research/concept.md": """# Concept (viewer psychology first - references/16-viewer-psychology.md, section 11)
(Fill all 8 steps in your own words. Be specific: name the moment, not "make it engaging". Mark what is established research vs your creative hypothesis.)
## Step 1 - The experience (what does the viewer get to FEEL/DO?)
(curiosity / humour / suspense / discovery / hope ...; which viewer relationship: protagonist / detective / observer / participant / decision-maker / explorer / spectator)
## Step 2 - Mechanisms used (and why each applies; do not force all)
(information gap, open loops, prediction error, incongruity, mental simulation, stakes, underdog, social status, contradiction ...)
## Step 3 - Central promise (why is this worth the viewer's time?)
(one sentence)
## Step 4 - Progression (what CHANGES as it unfolds? list the 4-6 turns, each must change the situation)
(1. ... 2. ... )
## Step 5 - Stakes (why should they care?)
(emotional or intellectual)
## Step 6 - Payoff (what makes it feel worthwhile? how does the promise resolve?)
(...)
## Step 7 - Packaging (title + thumbnail concept that accurately promise this; pattern from section 5)
(...)
## Step 8 - Satisfaction check (will they feel it delivered? name the biggest risk)
(...)
## Weaknesses and retention risks (where would viewers leave, early / middle / end? section 9.4)
(...)
""",
"hooks.md": """# Hooks (spoken + visual, first 2 seconds)
PROMISE: (one sentence: what the viewer gets)
| # | pattern | spoken (<=12 words) | visual (what moves/appears) | why it holds |
|---|---|---|---|---|
(10 variants, >= 6 different patterns)
CHOSEN: #  - because ...
WEAKEST: #
Muted test: does the visual alone sell the promise? yes/no
""",
"script.md": """# SCRIPT - working title
PROMISE:
META: platform=  target=  s  calculated=  s  pillar=  format=
(speaking rate 2.7 words/s short-form, ~2.5 long-form; totals within 15% of target)

## BEAT 1 - HOOK - 00:00-00:02
VO:    ""
TEXT:  -
SHOT:  
SOUND: -
## BEAT 2 - 
VO:    ""
TEXT:  
SHOT:  
SOUND: 
## BEAT n - CTA / LANDING
""",
"storyboard.md": """# Storyboard (one row per beat; durations add up to the script)
| beat | t0-t1 | engine | what is on screen | motion/camera | on-screen text | sfx/music cue |
|---|---|---|---|---|---|---|
""",
"CREATIVE.md": """# CREATIVE.md - decisions, style lock, honesty (the project's memory; every agent reads this first)
## Mode + engines (from route.py; override only with a reason)
- mode:   primary engine:   supporting:
## Style lock (run studio.py style)  - palette / type / line weight / motion tokens live in style/style-lock.json
- reference look (name a real style, not 'premium modern'):
- character sheet / assets locked: 
## Format
- {w}x{h} @ {fps} fps, platform:
## Voice + sound
- voice: provider/voice id/language/accent      - music: source, licence, URL, author
## Honesty
- every number sourced in research.md; generated vs real labelled; no invented UI/results
## Decision log (one line each: what, why)
- {date}  initial scaffold
""",
"timeline.json": """{{
  "width": {w}, "height": {h}, "fps": {fps},
  "segments": [],
  "overlays": [],
  "audio": {{"narration": "", "music": "", "sfx": "", "music_db": -16, "target_lufs": -14, "true_peak": -1.5}},
  "captions": {{"srt": "", "burn": true}}
}}
""",
}


def proj(a):
    return Path(getattr(a, "project", None) or ".").resolve()


def state_path(p):
    return p / "state.json"


def load_state(p):
    f = state_path(p)
    return json.loads(f.read_text()) if f.exists() else {"phases": {}, "rounds": {"review": 0}}


def save_state(p, st):
    state_path(p).write_text(json.dumps(st, indent=2))


def read(p, rel):
    f = p / rel
    return f.read_text(errors="ignore") if f.exists() else ""


def words(s):
    return len(re.findall(r"[A-Za-z0-9'’]+", s))


# ----------------------------- gates -----------------------------
def gate_research(p):
    t = read(p, "research/research.md"); errs = []
    if len(t) < 150: errs.append("research/research.md missing or empty")
    if not re.search(r"verdict", t, re.I) or not re.search(r"HOLDS|CONTESTED|DOES NOT HOLD", t): errs.append("needs a '## Verdict' (HOLDS / HOLDS WITH CAVEAT / CONTESTED / DOES NOT HOLD)")
    if "DOES NOT HOLD" in t and "→" not in t and "->" not in t: errs.append("verdict DOES NOT HOLD: stop and report; do not proceed to hooks")
    if not re.search(r"https?://|\b(19|20)\d\d\b", t): errs.append("no sources (url or year) found; every fact needs one")
    errs += gate_concept(p)
    return errs


def gate_concept(p):
    c = read(p, "research/concept.md"); errs = []
    if not c: return ["research/concept.md missing (fill the 8-step concept: references/16-viewer-psychology.md section 11)"]
    secs = re.split(r"^## ", c, flags=re.M)[1:]
    for n in range(1, 9):
        sec = next((x for x in secs if x.startswith(f"Step {n}")), None)
        body = "\n".join(l for l in (sec or "").splitlines()[1:] if l.strip() and not l.strip().startswith("(")) if sec else ""
        if len(body.strip()) < 25: errs.append(f"concept.md Step {n} is empty or still the template prompt")
    wk = next((x for x in secs if x.startswith("Weaknesses")), "")
    if len("\n".join(l for l in wk.splitlines()[1:] if l.strip() and not l.strip().startswith("("))) < 25: errs.append("concept.md: name the weaknesses / retention risks")
    return errs


def gate_hooks(p):
    t = read(p, "hooks.md"); errs = []
    rows = [l for l in t.splitlines() if l.startswith("|") and not re.match(r"\|\s*(#|-)", l)]
    if len(rows) < 8: errs.append(f"need >= 8 hook variants in the table (found {len(rows)})")
    pats = {l.split("|")[2].strip().lower() for l in rows if len(l.split("|")) > 3}
    if len(pats) < 5: errs.append(f"use >= 6 different patterns (found {len(pats)})")
    m = re.search(r"CHOSEN:\s*#?\s*(\d+)", t)
    if not m: errs.append("missing 'CHOSEN: #n'")
    else:
        for l in rows:
            c = [x.strip() for x in l.split("|")]
            if len(c) > 3 and c[1] == m.group(1) and words(c[3]) > 12: errs.append(f"chosen spoken hook is {words(c[3])} words (max 12)")
    banned = ["stop scrolling", "you won't believe", "this will change your life", "nobody talks about", "the ultimate guide", "attention!"]
    for b in banned:
        if b in t.lower().split("weakest")[0] and "banned" not in t.lower(): errs.append(f"banned phrase in hooks: '{b}'")
    if not re.search(r"PROMISE:[ \t]*\S", t): errs.append("missing PROMISE line")
    return errs


def gate_script(p):
    t = read(p, "script.md"); errs = []
    if not re.search(r"PROMISE:[ \t]*\S", t): errs.append("missing PROMISE")
    beats = re.findall(r"^## BEAT", t, re.M)
    if len(beats) < 3: errs.append("need >= 3 beats (hook, body, landing)")
    vo = re.findall(r'^VO:[ \t]*"(.+)"', t, re.M)
    if not vo: errs.append("no VO lines found (VO: \"...\")")
    m = re.search(r"target=\s*(\d+)\s*s.*?calculated=\s*(\d+(?:\.\d+)?)", t, re.S)
    if m and abs(float(m.group(2)) - float(m.group(1))) > 0.15 * float(m.group(1)): errs.append(f"calculated length {m.group(2)}s deviates >15% from target {m.group(1)}s: change content, not speed")
    h = read(p, "hooks.md")
    mm = re.search(r"CHOSEN:\s*#?\s*(\d+)", h)
    if vo and mm:
        for l in h.splitlines():
            c = [x.strip() for x in l.split("|")]
            if len(c) > 3 and c[1] == mm.group(1):
                key = re.sub(r"\W+", " ", c[3].lower()).strip()[:25]
                if key and key not in re.sub(r"\W+", " ", vo[0].lower()): errs.append("BEAT 1 VO does not use the CHOSEN hook line from hooks.md")
    if re.search(r"[—–]", t): errs.append("em/en dash found in script (AI tell; rewrite)")
    if re.search(r"\b(imagine|in today's world|let's dive|game[- ]changer)\b", t, re.I): errs.append("AI-sounding phrase found (imagine / let's dive / game-changer ...)")
    return errs


def gate_plan(p):
    errs = []
    if len(read(p, "storyboard.md")) < 200: errs.append("storyboard.md missing/empty")
    c = read(p, "CREATIVE.md")
    if not re.search(r"mode:\s*\S", c) and "mode:" not in c.lower(): errs.append("CREATIVE.md: fill mode/engines")
    if not (p / "style" / "style-lock.json").exists(): errs.append("run `studio.py style` first (style/style-lock.json): consistency across engines depends on it")
    try:
        T = json.loads(read(p, "timeline.json") or "{}")
        if not (T.get("segments") or T.get("shots")): errs.append("timeline.json needs planned segments or directed shots")
    except Exception as e:
        errs.append(f"timeline.json invalid: {e}")
    return errs


def gate_build(p):
    outs = [p / "out" / n for n in ("draft.mp4", "master.mp4", "video.mp4")]
    return [] if any(o.exists() and o.stat().st_size > 10000 for o in outs) else ["no rendered out/draft.mp4 or out/master.mp4 (run studio.py compose)"]


def gate_review(p):
    errs = []
    rep = p / "qa" / "report.json"
    if not rep.exists(): return ["run `studio.py review out/master.mp4` (automated QA) first"]
    r = json.loads(rep.read_text())
    if r.get("result") != "PASS": errs.append(f"automated QA = {r.get('result')}: " + "; ".join(r.get("fails", [])[:4]))
    cn = read(p, "qa/critic-notes.md")
    if "VERDICT: SHIP" not in cn: errs.append("qa/critic-notes.md must exist and end with 'VERDICT: SHIP' (after the 4 critics looked at qa/sheets/*.png)")
    return errs


def gate_deliver(p):
    fin = list((p / "out" / "final").glob("*.mp4")) if (p / "out" / "final").exists() else []
    errs = []
    if not fin: errs.append("out/final/*.mp4 missing (run studio.py deliver)")
    if len(read(p, "handoff.md")) < 100: errs.append("handoff.md missing")
    return errs


GATES = {"research": gate_research, "hooks": gate_hooks, "script": gate_script, "plan": gate_plan, "build": gate_build, "review": gate_review, "deliver": gate_deliver}


def run_gate(p, ph, quiet=False):
    errs = GATES[ph](p)
    st = load_state(p)
    st["phases"][ph] = {"passed": not errs, "at": time.strftime("%Y-%m-%d %H:%M:%S"), "errors": errs}
    save_state(p, st)
    if not quiet:
        print(f"[{'PASS' if not errs else 'FAIL'}] {ph}")
        for e in errs: print("   -", e)
    return not errs


# ----------------------------- commands -----------------------------
def cmd_init(a):
    p = Path(a.slug).resolve()
    nd = {}
    if a.niche:
        sys.path.insert(0, str(HERE)); import niche as N
        d = N.find(a.niche) or sys.exit(f"niche '{a.niche}' not found (studio.py niche list)")
        nd = N.parse_defaults((d / "niche.md").read_text())
        errs, _ = N.check(a.niche)
        if errs: print("niche warnings:", "; ".join(errs[:3]))
        if a.platform: nd["platform"] = a.platform
        if a.platform in ("shorts", "reels", "tiktok"): nd["format"] = "1080x1920"; nd["length_s"] = "45"
        m = re.match(r"(\d+)x(\d+)", nd.get("format", ""))
        if m and (a.width, a.height) == (1080, 1920): a.width, a.height = int(m.group(1)), int(m.group(2))
        if nd.get("fps", "").isdigit(): a.fps = int(nd["fps"])
    if p.exists() and any(p.iterdir()) and not a.force: sys.exit(f"{p} exists and is not empty (use --force)")
    fmt = {"w": a.width, "h": a.height, "fps": a.fps, "brief": a.brief or "", "date": time.strftime("%Y-%m-%d")}
    for rel, t in TEMPLATES.items():
        f = p / rel; f.parent.mkdir(parents=True, exist_ok=True)
        if not f.exists() or a.force: f.write_text(t.format(**fmt) if "{" in t else t)
    for d in ["out/seg", "out/final", "audio", "raw", "qa", "style", "work", "assets"]: (p / d).mkdir(parents=True, exist_ok=True)
    save_state(p, {"created": fmt["date"], "phases": {}, "rounds": {"review": 0}, "skill": str(SKILL), "niche": a.niche})
    if a.niche:
        N.use(a.niche, p)
        (p / "brief.md").write_text(read(p, "brief.md") + f"\n- Niche: {a.niche} (niche.md + bible.md copied here; the channel's rules apply to every phase)\n")
        sa = nd.get("style_args", "")
        if sa:
            subprocess.run([sys.executable, str(HERE / "style_lock.py")] + sa.split() + ["--out", str(p / "style")])
        c = read(p, "CREATIVE.md") + f"\n- {fmt['date']}  niche '{a.niche}': mode={nd.get('mode')} engine={nd.get('primary_engine')} (+{nd.get('supporting','-')}) platform={nd.get('platform')} {nd.get('format')} style_args='{sa}'\n"
        (p / "CREATIVE.md").write_text(c.replace("- mode:   primary engine:   supporting:", f"- mode: {nd.get('mode','')} primary engine: {nd.get('primary_engine','')} supporting: {nd.get('supporting','')}"))
    if a.brief:
        cmdr = [sys.executable, str(HERE / "route.py"), a.brief, "--json"] + (["--niche", a.niche] if a.niche else []) + (["--platform", a.platform] if a.platform else [])
        subprocess.run(cmdr, stdout=open(p / "route.json", "w"))
    print(f"project scaffolded: {p}\nnext: read {SKILL}/SKILL.md phase 1; fill research/research.md (brief in brief.md).")
    print("route:", (p / "route.json").read_text()[:400] if (p / "route.json").exists() else "(run studio.py route '<brief>')")


def cmd_status(a):
    p = proj(a); st = load_state(p)
    nxt = None
    print(f"project: {p}")
    for i, ph in enumerate(PHASES, 1):
        ok = GATES[ph](p) == []
        if not ok and nxt is None: nxt = ph
        s = st["phases"].get(ph, {})
        print(f"  {i} {ph:9s} {'PASS' if ok else 'todo'}  {('(gate last run ' + s['at'] + ')') if s else ''}")
    print("NEXT:", nxt or "all gates pass - deliver is done")
    if nxt: print("run:  studio.py gate", nxt)


def cmd_gate(a):
    p = proj(a)
    phs = PHASES if a.phase == "all" else [a.phase]
    ok = True
    for ph in phs:
        r = run_gate(p, ph)
        ok &= r
        if not r and a.phase == "all": break
    sys.exit(0 if ok else 1)


def sub(script, extra):
    sys.exit(subprocess.call([sys.executable, str(HERE / script)] + extra))


def cmd_review(a):
    p = proj(a)
    st = load_state(p); st["rounds"]["review"] = st["rounds"].get("review", 0) + 1; save_state(p, st)
    if st["rounds"]["review"] > 3: print("NOTE: review round", st["rounds"]["review"], "- if still failing, ship the best version and list open issues in handoff.md (max 2 fix rounds).")
    rc = subprocess.call([sys.executable, str(HERE / "review_video.py"), a.video, "--out", str(p / "qa")] + a.rest)
    print("\nNEXT: view qa/sheets/*.png, run the 4 critics (Director, Picture, Taste, Viewer) in qa/CRITIC_PROMPTS.md, write qa/critic-notes.md (end with VERDICT: SHIP|FIX), apply fixes, re-render, re-review once.")
    sys.exit(rc)


def cmd_deliver(a):
    p = proj(a)
    src = Path(a.video) if a.video else p / "out" / "master.mp4"
    if not a.video and not src.exists(): src = p / "out" / "video.mp4"
    if not src.exists(): sys.exit(f"{src} not found")
    if not a.force and not run_gate(p, "review", quiet=True):
        print("review gate not passed:"); [print("  -", e) for e in GATES["review"](p)]
        sys.exit("fix review first (or --force to export anyway and say so in handoff.md)")
    fin = p / "out" / "final"; fin.mkdir(parents=True, exist_ok=True)
    slug = p.name
    master = fin / f"{slug}_master.mp4"
    shutil.copy2(src, master)
    try:
        from production.quality import probe as media_probe
        from toonforge.render.ffmpeg import executable
        probe = media_probe(master)
        ffmpeg = executable()
    except ImportError:
        ffmpeg = "ffmpeg"
        probe = json.loads(subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", str(master)], capture_output=True, text=True).stdout)
    vs = next(s for s in probe["streams"] if s["codec_type"] == "video")
    W, H = int(vs["width"]), int(vs["height"])
    made = [master.name]

    def enc(name, vf, crf=18, extra=()):
        o = fin / name
        subprocess.run([ffmpeg, "-threads", "1", "-filter_threads", "1", "-y", "-loglevel", "error", "-i", str(master), "-vf", vf, "-c:v", "libx264", "-threads", "1", "-preset", "medium", "-crf", str(crf),
                        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", *extra, str(o)], check=True)
        made.append(name)
    plats = a.platforms.split(",") if a.platforms else (["shorts"] if H > W else ["youtube"])
    if "shorts" in plats or "reels" in plats or "tiktok" in plats:
        if H > W: enc(f"{slug}_vertical_1080x1920.mp4", "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2")
    if "youtube" in plats:
        if W >= H: enc(f"{slug}_youtube_1920x1080.mp4", "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2")
    if "x" in plats: enc(f"{slug}_x_720p.mp4", "scale='min(1280,iw)':-2", 23)
    # poster = frame 0 unless a better time given
    subprocess.run([ffmpeg, "-threads", "1", "-filter_threads", "1", "-y", "-loglevel", "error", "-ss", str(a.poster_t), "-i", str(master), "-frames:v", "1", "-update", "1", str(fin / f"{slug}_poster.png")])
    made.append(f"{slug}_poster.png")
    for srt in list(p.glob("*.srt")) + list(p.glob("audio/*.srt")) + list(p.glob("captions/*.srt")) + list(p.glob("out/*.srt")):
        shutil.copy2(srt, fin / srt.name); made.append(srt.name)
    rep = json.loads(read(p, "qa/report.json") or "{}")
    ho = [f"# Hand-off - {slug}", "", f"Master: out/final/{master.name}", f"Spec: {W}x{H}, {float(probe['format']['duration']):.1f}s",
          "Files: " + ", ".join(made), "",
          "## QA", f"automated: {rep.get('result','not run')}", f"loudness: {(rep.get('loudness') or {}).get('lufs')} LUFS", f"warnings left: {len(rep.get('warnings', []))}",
          "", "## What was real vs generated / sources / licences", "(fill: music url+licence, generated assets, data sources from research/research.md)",
          "", "## True caption (never claim 'made in 10 minutes' or 'one shot' unless true)", "", "## Open issues (what was knowingly not fixed)", "",
          "## Where the decisions live", "CREATIVE.md (decision log), research/research.md, hooks.md, script.md, storyboard.md, qa/"]
    (p / "handoff.md").write_text("\n".join(ho))
    run_gate(p, "deliver")
    print("delivered:\n  " + "\n  ".join(str(fin / m) for m in made))


PASS = {"niche": "niche.py", "add-engine": "add_engine.py", "route": "route.py", "capture": "capture_frames.py", "sfx": "sfx_synth.py", "compose": "compose.py", "style": "style_lock.py", "doctor": "doctor.py", "character": "character.py"}


def main():
    if len(sys.argv) > 1 and sys.argv[1] in PASS:
        cmd, r = sys.argv[1], sys.argv[2:]
        if cmd == "style" and "--out" not in r: r += ["--out", "style"]
        if cmd == "compose":
            if not r or r[0].startswith("-"): r = ["timeline.json"] + r
            if "--out" not in r: r += ["--out", "out/master.mp4"]
        sub(PASS[cmd], r)
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    sp.add_parser("doctor")
    s = sp.add_parser("init"); s.add_argument("slug"); s.add_argument("brief", nargs="?"); s.add_argument("--width", type=int, default=1080)
    s.add_argument("--height", type=int, default=1920); s.add_argument("--fps", type=int, default=30); s.add_argument("--force", action="store_true")
    s.add_argument("--niche", help="channel profile slug (studio.py niche list)"); s.add_argument("--platform")
    for n in ("status",):
        s = sp.add_parser(n); s.add_argument("--project")
    s = sp.add_parser("gate"); s.add_argument("phase", choices=PHASES + ["all"]); s.add_argument("--project")
    s = sp.add_parser("review"); s.add_argument("video"); s.add_argument("--project"); s.add_argument("rest", nargs=argparse.REMAINDER)
    s = sp.add_parser("deliver"); s.add_argument("video", nargs="?"); s.add_argument("--project"); s.add_argument("--platforms"); s.add_argument("--poster-t", type=float, default=0)
    s.add_argument("--force", action="store_true")
    for n in ("route", "style", "capture", "sfx", "compose"):
        s = sp.add_parser(n); s.add_argument("rest", nargs=argparse.REMAINDER)
    a, extra = ap.parse_known_args()
    if a.cmd == "doctor": sub("doctor.py", extra)
    elif a.cmd == "init": cmd_init(a)
    elif a.cmd == "status": cmd_status(a)
    elif a.cmd == "gate": cmd_gate(a)
    elif a.cmd == "review": cmd_review(a)
    elif a.cmd == "deliver": cmd_deliver(a)
    elif a.cmd == "route": sub("route.py", a.rest)
    elif a.cmd == "style": sub("style_lock.py", a.rest + (["--out", "style"] if "--out" not in a.rest else []))
    elif a.cmd == "capture": sub("capture_frames.py", a.rest)
    elif a.cmd == "sfx": sub("sfx_synth.py", a.rest)
    elif a.cmd == "compose":
        r = a.rest or ["timeline.json"]
        if "--out" not in r: r += ["--out", "out/master.mp4"]
        sub("compose.py", r)


if __name__ == "__main__":
    import os, sys
    from pathlib import Path
    here = Path(__file__).resolve().parent
    root = Path(os.environ.get("TOONFORGE_ROOT", here.parents[1] / "Codex-gen"))
    python = root / ".venv/bin/python"
    if sys.argv[1:2] == ["produce"]:
        runtime = str(python) if python.exists() else sys.executable
        os.execv(runtime, [runtime, str(here / "produce.py"), *sys.argv[2:]])
    if sys.argv[1:2] in (["review"],["deliver"]) and python.exists() and Path(sys.prefix)!=python.parent.parent:
        os.execv(str(python),[str(python),*sys.argv])
    main()
