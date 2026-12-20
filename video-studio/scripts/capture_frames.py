#!/usr/bin/env python3
"""capture_frames.py - deterministic frame capture for any HTML animation.

Works with any page that exposes ONE of:
    window.seekToFrame(f)        (stickman rig / video-studio canvas template)
    window.renderFrame(tSeconds) (art-motion engine style)
    window.seekTo(tSeconds)      (generic)
and an element (default #c / canvas) or the full viewport to screenshot.

Why: real-time screen recording drops frames. Seeking is deterministic, so every
frame is identical on every run (fluid motion, zero stutter).

Examples
  # 30 s, 30 fps, vertical, capture then encode with audio
  python3 capture_frames.py anim.html --frames 900 --fps 30 --size 1080x1920 \
        --selector '#c' --query capture=1 --out out/seg/anim.mp4 --audio audio/sfx.wav

  # long clips: run in chunks (each bash call is limited to ~300 s on some agents)
  python3 capture_frames.py anim.html --frames 900 --start 0   --end 450 --frames-dir work/f
  python3 capture_frames.py anim.html --frames 900 --start 450 --end 900 --frames-dir work/f
  python3 capture_frames.py --encode-only --frames-dir work/f --fps 30 --out out/seg/anim.mp4

  # transparent overlay (ProRes 4444 .mov) for compositing over other scenes
  python3 capture_frames.py chart.html --frames 120 --fps 30 --alpha --out out/seg/chart.mov
"""
import argparse, os, subprocess, sys, time
from pathlib import Path


def encode(frames_dir, fps, out, audio, alpha, crf, ext):
    out = Path(out); out.parent.mkdir(parents=True, exist_ok=True)
    pat = str(Path(frames_dir) / f"f_%05d.{ext}")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", pat]
    if audio:
        cmd += ["-i", audio]
    if alpha:
        cmd += ["-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le"]
    else:
        cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", str(crf), "-pix_fmt", "yuv420p",
                "-g", str(int(fps)), "-movflags", "+faststart"]
    if audio:
        cmd += ["-c:a", "aac", "-b:a", "192k", "-shortest"]
    cmd += ["-r", str(fps), str(out)]
    subprocess.run(cmd, check=True)
    print("encoded ->", out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("html", nargs="?")
    ap.add_argument("--frames", type=int, help="total frame count of the animation")
    ap.add_argument("--duration", type=float, help="seconds (alternative to --frames)")
    ap.add_argument("--fps", type=float, default=30)
    ap.add_argument("--size", default="1080x1920")
    ap.add_argument("--selector", default="#c", help="CSS selector of the canvas/element to screenshot; '' = full page")
    ap.add_argument("--query", default="capture=1", help="query string appended to the file URL")
    ap.add_argument("--seek", default="auto", help="auto | seekToFrame | renderFrame | seekTo")
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--end", type=int, default=None)
    ap.add_argument("--frames-dir", default=None)
    ap.add_argument("--format", choices=["jpg", "png"], default=None)
    ap.add_argument("--quality", type=int, default=93)
    ap.add_argument("--alpha", action="store_true", help="transparent background, PNG frames, ProRes 4444 out")
    ap.add_argument("--out", help="output mp4/mov; omit to only capture frames")
    ap.add_argument("--audio")
    ap.add_argument("--crf", type=int, default=16)
    ap.add_argument("--encode-only", action="store_true")
    ap.add_argument("--keep-frames", action="store_true")
    a = ap.parse_args()

    ext = "png" if a.alpha else (a.format or "jpg")
    fdir = Path(a.frames_dir or (Path(a.out).with_suffix("").as_posix() + "_frames" if a.out else "frames"))
    fdir.mkdir(parents=True, exist_ok=True)

    if not a.encode_only:
        if not a.html:
            ap.error("html path required")
        from playwright.sync_api import sync_playwright
        w, h = [int(x) for x in a.size.lower().split("x")]
        total = a.frames or int(round((a.duration or 0) * a.fps))
        if not total:
            ap.error("--frames or --duration required")
        end = min(a.end or total, total)
        url = Path(a.html).resolve().as_uri() + ("?" + a.query if a.query else "")
        t0 = time.time()
        with sync_playwright() as p:
            br = p.chromium.launch(args=["--disable-gpu", "--force-color-profile=srgb"])
            pg = br.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
            errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
            pg.goto(url)
            pg.wait_for_timeout(400)
            try:
                pg.evaluate("document.fonts && document.fonts.ready")
            except Exception:
                pass
            seek = a.seek
            if seek == "auto":
                for name in ("seekToFrame", "renderFrame", "seekTo"):
                    if pg.evaluate(f"typeof window.{name}==='function'"):
                        seek = name
                        break
                else:
                    sys.exit("page exposes no seekToFrame/renderFrame/seekTo")
            use_time = seek in ("renderFrame", "seekTo")
            el = pg.locator(a.selector) if a.selector else None
            for f in range(a.start, end):
                arg = (f / a.fps) if use_time else f
                pg.evaluate(f"window.{seek}({arg})")
                dest = str(fdir / f"f_{f:05d}.{ext}")
                kw = {"path": dest, "type": ext if ext == "png" else "jpeg"}
                if ext == "jpg":
                    kw["quality"] = a.quality
                if a.alpha:
                    kw["omit_background"] = True
                (el.screenshot(**kw) if el else pg.screenshot(**kw))
                if (f - a.start) % 100 == 0:
                    print(f"frame {f}/{end}  {time.time()-t0:.0f}s", flush=True)
            br.close()
        if errs:
            print("PAGE ERRORS:", *sorted(set(errs))[:5], sep="\n  ")
        print(f"captured {a.start}..{end} in {time.time()-t0:.0f}s")

    if a.out and (a.encode_only or (a.end is None or a.end >= (a.frames or 0))):
        encode(fdir, a.fps, a.out, a.audio, a.alpha, a.crf, ext)
        if not a.keep_frames and not a.encode_only:
            pass  # frames kept by default so chunked/failed runs can resume; delete the dir yourself when done


if __name__ == "__main__":
    main()
