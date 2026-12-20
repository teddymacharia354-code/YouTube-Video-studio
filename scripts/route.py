#!/usr/bin/env python3
"""route.py - decide HOW to make the video (rule-based, transparent, overridable).

    python3 route.py "30s stickman fight, funny, for shorts"
    python3 route.py "explain how vaccines work with real data" --platform youtube --duration 240
    python3 route.py "make this interview punchier" --footage raw/interview.mp4
    python3 route.py "..." --json > route.json

The agent should treat the result as a default and log any override (with a reason) in CREATIVE.md.
"""
import argparse, json, os, re

SIG = {
    "footage": r"\b(interview|talking[- ]head|podcast|raw footage|my recording|rough cut|b-?roll|clean up my|cut my|trim my|retakes?|reel from)\b",
    "promo": r"\b(promo|launch|product demo|brand film|trailer|ad\b|advert|commercial|sizzle|saas|app demo|logo (sting|reveal))\b",
    "explainer": r"\b(explain|explainer|how .{1,30} works?|why does|what is|teach|tutorial|lesson|science|data|chart|statistics|timeline|history of|infographic|comparison|framework|process|steps?)\b",
    "animation": r"\b(story|fight|battle|chase|comedy|skit|funny|character|cartoon|stickman|mascot|animation|animated|scene|dialogue|talking (face|character))\b",
    "stickman": r"\b(stickman|stick figure|fight|chase|parkour|action|punch|kick|dance)\b",
    "character": r"\b(mascot|character (design|sheet|acting)|expressions?|lip[- ]?sync|talking character|rig(ged)?|svg character)\b",
    "art": r"\b(ghibli|monet|impression|van gogh|ink painting|8-?bit|pixel|vaporwave|bauhaus|cubis|rembrandt|art history|painting|painterly|watercolou?r|woodcut|style of)\b",
    "html": r"\b(html|css|gsap|motion graphics?|mg video|kinetic (type|text)|data viz|dashboard|infographic)\b",
    "hybrid": r"\b(both|hybrid|combine|mix(ed)?|animation (and|with|\+) (html|explainer|charts?)|explainer (and|with|\+) animation|characters? (and|with) (charts?|data))\b",
    "3d": r"\b(3d|blender|three\.?js|cinematic 3d)\b",
}
STYLES = {
    "stickman": ["ink-outline flat (stickman-rig default)", "rubberhose 1930s (art-motion 33_rubberhose)", "shadow-puppet silhouette (34_shadowpuppet)"],
    "explainer": ["Kurzgesagt flat science (y1)", "Swiss grid + data (html-explainer swiss-grid / NYT graph)", "3Blue1Brown-style math (t1_3b1b)"],
    "art": ["Ghibli watercolour (25_ghibli)", "Shinkai light (35_shinkai)", "ink wash (17_ink)"],
    "promo": ["Linear-style dark UI film (video-director)", "bold kinetic type (html-explainer kinetic-type)", "warm grain brand (html-explainer warm-grain)"],
    "footage": ["clean captions + punch-ins (footage track)", "comic overlays on talking head", "minimal lower-thirds"],
    "character": ["flat vector mascot (cartoon-motion code-drawn SVG)", "chibi pixel", "paper cut-out"],
}
PLAT = {"shorts": (1080, 1920, 30), "reels": (1080, 1920, 30), "tiktok": (1080, 1920, 30), "youtube": (1920, 1080, 30),
        "x": (1080, 1080, 30), "web": (1920, 1080, 30)}


def score(text):
    t = text.lower()
    return {k: len(re.findall(p, t)) for k, p in SIG.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("brief")
    ap.add_argument("--footage")
    ap.add_argument("--platform", default=None)
    ap.add_argument("--duration", type=float)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--niche")
    a = ap.parse_args()
    nd = {}
    if a.niche:
        import sys as _s; _s.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import niche as N
        d = N.find(a.niche)
        if d: nd = N.parse_defaults((d / "niche.md").read_text())
    s = score(a.brief)
    reasons = []
    has_footage = bool(a.footage and os.path.exists(a.footage)) or s["footage"] > 0
    plat = a.platform
    if not plat:
        m = re.search(r"\b(reels?|tiktok|shorts?|youtube)\b", a.brief.lower())
        plat = {"reel": "reels", "reels": "reels", "tiktok": "tiktok", "short": "shorts", "shorts": "shorts", "youtube": "youtube"}.get(m.group(1)) if m else None
    if not plat:
        plat = "youtube" if (a.duration and a.duration > 120) or "long-form" in a.brief.lower() else "shorts"
    w, h, fps = PLAT.get(plat, (1080, 1920, 30))

    if has_footage:
        mode, primary = "FOOTAGE", "footage-edit"
        eng = ["askitar-editing/video-editor", "ai-video-marketing/rough-cut+transcribe+subtitles", "video-director/footage.md", "remotion overlays (optional)"]
        reasons.append("source footage present/mentioned")
        if s["explainer"] or s["animation"]: eng.append("overlay motion graphics via html-explainer frames or stickman clips (compose.py overlays)")
    elif s["promo"] and s["promo"] >= max(s["explainer"], s["animation"]):
        mode, primary = "PROMO", "remotion-video-director"
        eng = ["video-director (Remotion)", "voice-direction", "image-generation", "sound-design/cinetic cues"]
        reasons.append("promo/launch/demo language")
    elif s["hybrid"] or (s["explainer"] >= 1 and s["animation"] >= 1 and s["stickman"] + s["character"] + s["art"] >= 1):
        mode, primary = "HYBRID", "html-explainer + animation engine"
        anim = "stickman-rig" if s["stickman"] else ("cartoon-motion" if s["character"] else ("art-motion" if s["art"] else "stickman-rig"))
        eng = ["html-explainer (data/diagram/explainer scenes)", f"{anim} (character/story scenes)", "compose.py (single timeline)", "style_lock.py (shared tokens)"]
        reasons.append("both explanation (data/diagrams) and narrative/character cues -> segment-and-stitch hybrid")
    elif s["explainer"] > s["animation"] or s["html"]:
        mode, primary = "HTML-EXPLAINER", "html-explainer"
        eng = ["html-explainer", "voice-direction or edge-tts", "compose.py (captions/music if needed)"]
        reasons.append("information-dense explanation / motion graphics -> deterministic HTML+GSAP frames")
    else:
        mode = "ANIMATION"
        if s["art"]: primary = "art-motion"
        elif s["character"]: primary = "cartoon-motion"
        elif s["3d"]: primary = "cartoon-3d-shorts"
        else: primary = "stickman-rig"
        eng = [primary, "capture_frames.py", "sfx_synth.py", "compose.py"]
        reasons.append(f"story/character/action brief -> {primary}")
    if nd:
        if nd.get("mode"): mode = nd["mode"]; reasons.append(f"niche '{a.niche}' default mode")
        if nd.get("primary_engine"): primary = nd["primary_engine"]
        if nd.get("supporting"): eng = [e for e in eng if nd["supporting"] not in e] + [nd["supporting"] + " (niche supporting engine)"]
        if primary not in " ".join(eng): eng.insert(0, primary)
        if not a.platform and nd.get("platform"): plat = nd["platform"]
        mm = re.match(r"(\d+)x(\d+)", nd.get("format", ""))
        if mm and not a.platform: w, h = int(mm.group(1)), int(mm.group(2))
        if nd.get("fps", "").isdigit(): fps = int(nd["fps"])
        if nd.get("length_s", "").isdigit() and not a.duration and not a.platform: a.duration = float(nd["length_s"])
    reg_f = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "engines", "registry.json")
    extra = []
    if os.path.exists(reg_f):
        for e in json.load(open(reg_f)).get("engines", []):
            if any(re.search(k, a.brief, re.I) for k in e.get("keywords", [])): extra.append(f"{e['name']} (registered: {e['skill_docs'][0] if e.get('skill_docs') else e['path']})")
    eng += extra
    key = "footage" if mode == "FOOTAGE" else "promo" if mode == "PROMO" else "explainer" if "HTML" in mode or mode == "HYBRID" else \
        ("art" if primary == "art-motion" else "character" if primary == "cartoon-motion" else "stickman")
    dur = a.duration or (45 if plat in ("shorts", "reels", "tiktok") else 240)
    confidence = "high" if max(s.values()) >= 2 else ("medium" if max(s.values()) == 1 else "low (brief is vague: decide, log the assumption, or ask ONE batched question)")
    res = {
        "niche": a.niche, "mode": mode, "primary_engine": primary, "engines": eng, "platform": plat,
        "format": {"width": w, "height": h, "fps": fps}, "duration_hint_s": dur,
        "style_candidates": STYLES.get(key, []), "signals": {k: v for k, v in s.items() if v}, "reasons": reasons, "confidence": confidence,
        "pipeline": ["1 research", "2 hooks", "3 script", "4 plan+style lock", "5 build", "6 review rendered video", "7 deliver"],
        "notes": ["Hybrid = render each scene with its best engine, stitch with compose.py on ONE narration clock",
                  "Always lock style first (style_lock.py) so engines share palette/type/line/motion"],
    }
    if a.json:
        print(json.dumps(res, indent=2)); return
    print(f"MODE: {mode}   PRIMARY: {primary}   PLATFORM: {plat} {w}x{h}@{fps}   confidence: {confidence}")
    print("engines:", "; ".join(eng)); print("why:", "; ".join(reasons)); print("style candidates:", " | ".join(res["style_candidates"]))


if __name__ == "__main__":
    main()
