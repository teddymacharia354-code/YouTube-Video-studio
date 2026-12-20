#!/usr/bin/env python3
"""doctor.py - what can this machine do?

Checks the tools the engines need and prints which pipeline routes are usable.
Never prints secret values, only whether an env var is set.

    python3 doctor.py            # human readable
    python3 doctor.py --json     # machine readable
"""
import argparse, json, os, shutil, subprocess, sys, importlib.util


def which(cmd):
    return shutil.which(cmd)


def run(cmd, timeout=20):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return (r.stdout or r.stderr).strip()
    except Exception as e:  # noqa
        return ""


def have_py(mod):
    return importlib.util.find_spec(mod) is not None


def chromium_ok():
    if not have_py("playwright"):
        return False, "python playwright not installed (pip install playwright && playwright install chromium)"
    code = ("from playwright.sync_api import sync_playwright as s\n"
            "with s() as p:\n b=p.chromium.launch();b.close();print('ok')")
    out = run([sys.executable, "-c", code], 60)
    return out.endswith("ok"), ("" if out.endswith("ok") else out.splitlines()[-1] if out else "launch failed")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    c = {}
    c["python"] = sys.version.split()[0]
    c["ffmpeg"] = bool(which("ffmpeg")) and bool(which("ffprobe"))
    c["node"] = run(["node", "-v"]) if which("node") else None
    c["npm"] = bool(which("npm"))
    c["uv"] = bool(which("uv"))
    c["numpy"] = have_py("numpy")
    c["pillow"] = have_py("PIL")
    ok, why = chromium_ok()
    c["chromium_python"] = ok
    c["chromium_note"] = why
    eng_node = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "engines", "html-explainer", "node")
    c["playwright_core_node"] = bool(which("node")) and bool(run(["node", "-e", f"try{{require.resolve('playwright-core',{{paths:[{json.dumps(eng_node)},process.cwd()]}});console.log('y')}}catch(e){{}}"]))
    c["whisper"] = have_py("whisper") or have_py("faster_whisper")
    c["edge_tts"] = have_py("edge_tts")
    c["remotion_cli"] = bool(which("npx")) and os.path.isdir(os.path.join(os.getcwd(), "node_modules", "remotion"))
    keys = {k: bool(os.environ.get(k)) for k in
            ["ELEVENLABS_API_KEY", "OPENAI_API_KEY", "GEMINI_API_KEY", "DEEPGRAM_API_KEY",
             "YOUTUBE_API_KEY", "BRAVE_API_KEY", "FAL_KEY", "REPLICATE_API_TOKEN"]}
    c["keys_present"] = keys
    c["fonts_dejavu"] = os.path.exists("/usr/share/fonts/truetype/dejavu")

    routes = {}
    base = c["ffmpeg"] and c["numpy"] and c["pillow"]
    canvas = base and c["chromium_python"]
    routes["capture-any-canvas-html (stickman rig, art-motion, cartoon code-drawn)"] = canvas
    routes["art-motion engine (python3 render.py)"] = canvas
    routes["html-explainer engine (node + playwright-core installed in engines/html-explainer/node, + Chrome/Chromium; edge-tts or other TTS for VO)"] = bool(
        base and c["node"] and c["playwright_core_node"])
    routes["remotion (video-director / content-kit) - needs npm install in the project"] = bool(c["node"] and c["npm"])
    routes["footage edit (ffmpeg + whisper)"] = bool(c["ffmpeg"] and c["whisper"])
    routes["compose + review + deliver (core, always required)"] = base
    c["routes"] = routes

    fix = []
    if not c["ffmpeg"]: fix.append("install ffmpeg + ffprobe (required by everything)")
    if not c["numpy"] or not c["pillow"]: fix.append("pip install numpy pillow")
    if not ok: fix.append("pip install playwright && python3 -m playwright install chromium  (needed to render canvas/HTML animation)")
    if c["node"] and not c["playwright_core_node"]: fix.append("html-explainer: cd engines/html-explainer/node && npm install   (installs playwright-core; needs network once)")
    if not c["whisper"]: fix.append("optional: pip install faster-whisper (captions + footage cuts) or set DEEPGRAM_API_KEY")
    if not c["edge_tts"] and not keys["ELEVENLABS_API_KEY"] and not keys["OPENAI_API_KEY"]:
        fix.append("optional voice: pip install edge-tts (free) or set ELEVENLABS_API_KEY / OPENAI_API_KEY")
    c["fix"] = fix

    if a.json:
        print(json.dumps(c, indent=2))
        return 0 if base else 1

    print(f"python {c['python']} | node {c['node']} | ffmpeg {'yes' if c['ffmpeg'] else 'NO'} | uv {'yes' if c['uv'] else 'no'}")
    print(f"numpy {c['numpy']} | pillow {c['pillow']} | chromium(py) {c['chromium_python']} {c['chromium_note']}")
    print(f"whisper {c['whisper']} | edge-tts {c['edge_tts']} | playwright-core(node) {c['playwright_core_node']}")
    print("keys set:", ", ".join(k for k, v in keys.items() if v) or "none")
    print("\nUsable routes:")
    for k, v in routes.items():
        print(f"  [{'x' if v else ' '}] {k}")
    if fix:
        print("\nTo fix:")
        for f in fix:
            print("  -", f)
    return 0 if base else 1


if __name__ == "__main__":
    sys.exit(main())
