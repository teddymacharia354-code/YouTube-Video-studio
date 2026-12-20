#!/usr/bin/env python3
"""compose.py - ONE timeline for every engine (the hybrid glue).

Each engine renders its own segment (silent or with audio) to a file. compose.py normalises them to
one resolution / fps / pixel format, joins them (hard cut or crossfade), lays alpha overlays on top
(e.g. a chart or character clip over an explainer scene), mixes narration + music + sfx with
sidechain ducking, masters loudness in two passes, and optionally burns captions.

    python3 compose.py timeline.json --out out/master.mp4
    python3 compose.py timeline.json --out out/draft.mp4 --draft        # half-res, fast

timeline.json
{
  "width": 1080, "height": 1920, "fps": 30,
  "fit": "cover" | "contain",                       # how off-aspect segments are fitted (default contain+blur-free pad)
  "segments": [
    {"id":"hook",  "engine":"stickman-rig",  "src":"out/seg/hook.mp4",  "trim":[0,3.0], "transition":"cut"},
    {"id":"why",   "engine":"html-explainer","src":"out/seg/why.mp4",   "transition":"fade:0.25"},
    {"id":"proof", "engine":"footage",       "src":"raw/clip.mp4",      "trim":[12.0,19.5]}
  ],
  "overlays": [
    {"src":"out/seg/chart.mov","at":6.0,"duration":4.0,"x":"(W-w)/2","y":"H*0.12","scale":0.9}
  ],
  "audio": {
    "narration":"audio/narration.wav", "music":"audio/bed.mp3", "sfx":"audio/sfx.wav",
    "music_db":-16, "duck_db":10, "target_lufs":-14, "true_peak":-1.5, "fade_out":0.8,
    "use_segment_audio": false                       # true = keep each segment's own audio (footage)
  },
  "captions": {"srt":"captions.srt", "burn":true, "font":"DejaVu Sans", "size":64, "margin_v":420,
               "primary":"&H00FFFFFF", "outline":"&H00241726", "bold":true}
}
Segment durations come from the files (after trim). Overlays are timed on the FINAL timeline.
"""
import argparse, json, os, re, subprocess, sys, tempfile
from pathlib import Path


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.stderr.write(" ".join(map(str, cmd))[:600] + "\n" + r.stderr[-1800:] + "\n")
        sys.exit(r.returncode)
    return r


def dur(path):
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nk=1:nw=1", str(path)])
    return float(r.stdout.strip())


def has_audio(path):
    r = run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=codec_type", "-of", "csv=p=0", str(path)])
    return "audio" in r.stdout


def measure_loudnorm(path, i, tp):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af",
                        f"loudnorm=I={i}:TP={tp}:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True)
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr, re.S)
    return json.loads(m.group(0)) if m else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("timeline")
    ap.add_argument("--out", required=True)
    ap.add_argument("--draft", action="store_true")
    ap.add_argument("--crf", type=int, default=16)
    a = ap.parse_args()

    base = Path(a.timeline).resolve().parent
    T = json.loads(Path(a.timeline).read_text())
    W, H, FPS = int(T.get("width", 1080)), int(T.get("height", 1920)), float(T.get("fps", 30))
    sc = 0.5 if a.draft else 1.0
    OW, OH = int(W * sc) // 2 * 2, int(H * sc) // 2 * 2
    crf = 28 if a.draft else a.crf
    fit = T.get("fit", "contain")
    P = lambda s: str((base / s) if not os.path.isabs(s) else s)

    segs = T["segments"]
    if not segs:
        sys.exit("no segments")
    work = Path(tempfile.mkdtemp(prefix="compose_"))
    inputs, filt, labels, durs, trans = [], [], [], [], []
    keep_audio = bool(T.get("audio", {}).get("use_segment_audio"))
    aud_labels = []
    for i, s in enumerate(segs):
        src = P(s["src"])
        trim = s.get("trim")
        args = []
        if trim:
            args += ["-ss", str(trim[0]), "-t", str(trim[1] - trim[0])]
        args += ["-i", src]
        inputs += args
        d = (trim[1] - trim[0]) if trim else dur(src)
        durs.append(d)
        trans.append(s.get("transition", "cut"))
        if fit == "cover":
            vf = f"scale={OW}:{OH}:force_original_aspect_ratio=increase,crop={OW}:{OH}"
        else:
            vf = f"scale={OW}:{OH}:force_original_aspect_ratio=decrease,pad={OW}:{OH}:(ow-iw)/2:(oh-ih)/2:color=black"
        filt.append(f"[{i}:v]{vf},fps={FPS},setsar=1,format=yuv420p,setpts=PTS-STARTPTS[v{i}]")
        labels.append(f"v{i}")
        if keep_audio:
            if has_audio(src):
                filt.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,asetpts=PTS-STARTPTS[a{i}]")
            else:
                filt.append(f"anullsrc=r=48000:cl=stereo,atrim=0:{d},asetpts=PTS-STARTPTS[a{i}]")
            aud_labels.append(f"a{i}")

    # join with xfade where requested
    cur, cur_d = labels[0], durs[0]
    acur = aud_labels[0] if keep_audio else None
    for i in range(1, len(segs)):
        tr = trans[i]
        if tr.startswith("fade") or tr.startswith("xfade"):
            x = float(tr.split(":")[1]) if ":" in tr else 0.3
            x = min(x, durs[i] - 0.05, cur_d - 0.05)
            filt.append(f"[{cur}][{labels[i]}]xfade=transition=fade:duration={x}:offset={cur_d - x:.3f}[x{i}]")
            cur_d = cur_d + durs[i] - x
            if keep_audio:
                filt.append(f"[{acur}][{aud_labels[i]}]acrossfade=d={x}[ax{i}]"); acur = f"ax{i}"
        else:
            filt.append(f"[{cur}][{labels[i]}]concat=n=2:v=1:a=0[x{i}]")
            cur_d += durs[i]
            if keep_audio:
                filt.append(f"[{acur}][{aud_labels[i]}]concat=n=2:v=0:a=1[ax{i}]"); acur = f"ax{i}"
        cur = f"x{i}"

    # overlays
    n_in = len(segs)
    ovs = T.get("overlays", [])
    for k, o in enumerate(ovs):
        inputs += ["-i", P(o["src"])]
        idx = n_in + k
        at, d = float(o["at"]), float(o.get("duration", dur(P(o["src"]))))
        scale = float(o.get("scale", 1.0))
        filt.append(f"[{idx}:v]format=rgba,fps={FPS},scale=iw*{scale*sc if o.get('absolute') else scale}:-2,"
                    f"setpts=PTS-STARTPTS+{at}/TB[o{k}]")
        x, y = o.get("x", "(W-w)/2"), o.get("y", "(H-h)/2")
        filt.append(f"[{cur}][o{k}]overlay=x='{x}':y='{y}':enable='between(t,{at},{at + d})':eof_action=pass:format=auto[ov{k}]")
        cur = f"ov{k}"
    n_in += len(ovs)

    # captions
    cap = T.get("captions") or {}
    if cap.get("srt") and cap.get("burn", True):
        srt = P(cap["srt"]).replace("\\", "/").replace(":", "\\:").replace("'", "\\'")
        k = 288.0 / OH  # libass style units are in a 288px-tall script space
        style = (f"FontName={cap.get('font','DejaVu Sans')},FontSize={cap.get('size',64)*sc*k:.2f},Bold={1 if cap.get('bold',True) else 0},"
                 f"PrimaryColour={cap.get('primary','&H00FFFFFF')},OutlineColour={cap.get('outline','&H00241726')},BorderStyle=1,"
                 f"Outline={max(1.0,5*sc*k):.2f},Shadow=0,Alignment=2,MarginV={int(cap.get('margin_v',420)*sc*k)},MarginL={int(60*sc*k)},MarginR={int(60*sc*k)},WrapStyle=0")
        filt.append(f"[{cur}]subtitles='{srt}':force_style='{style}':original_size={OW}x{OH}[cap]")
        cur = "cap"

    # audio mix (separate pass so we can master it)
    A = T.get("audio", {})
    total = cur_d
    audio_wav = None
    if A and any(A.get(k) for k in ("narration", "music", "sfx")) or keep_audio:
        audio_wav = work / "mix.wav"
        ai, af, parts = [], [], []
        k = 0
        if keep_audio:
            # render the segment audio chain into the main graph is complex; do a quick separate graph
            pass
        if A.get("narration"):
            ai += ["-i", P(A["narration"])]; af.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume=1.0[nar]"); k += 1
        if A.get("music"):
            ai += ["-stream_loop", "-1", "-i", P(A["music"])]
            md = float(A.get("music_db", -16))
            af.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume={md}dB,atrim=0:{total:.3f},"
                      f"afade=t=out:st={max(0,total-float(A.get('fade_out',0.8))):.3f}:d={float(A.get('fade_out',0.8))}[mus]"); k += 1
        if A.get("sfx"):
            ai += ["-i", P(A["sfx"])]; af.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo[sfx]"); k += 1
        if A.get("narration") and A.get("music") and A.get("duck", True):
            dd = float(A.get("duck_db", 10))
            af.append(f"[nar]asplit=2[nar1][nar2];[mus][nar1]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=350:makeup=1[musd]")
            parts = ["[nar2]", "[musd]"] + (["[sfx]"] if A.get("sfx") else [])
        else:
            parts = [f"[{x}]" for x in (["nar"] if A.get("narration") else []) + (["mus"] if A.get("music") else []) + (["sfx"] if A.get("sfx") else [])]
        if keep_audio and not parts:
            parts = []
        if parts:
            af.append("".join(parts) + f"amix=inputs={len(parts)}:normalize=0:duration=longest,atrim=0:{total:.3f}[mix]")
            run(["ffmpeg", "-y", "-loglevel", "error"] + ai + ["-filter_complex", ";".join(af), "-map", "[mix]", "-ar", "48000", str(audio_wav)])
        else:
            audio_wav = None

        if audio_wav:
            # two-pass loudness master
            I, TP = float(A.get("target_lufs", -14)), float(A.get("true_peak", -1.5))
            m = measure_loudnorm(audio_wav, I, TP)
            mastered = work / "master.wav"
            if m:
                ln = (f"loudnorm=I={I}:TP={TP}:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
                      f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
            else:
                ln = f"loudnorm=I={I}:TP={TP}:LRA=11"
            run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(audio_wav), "-af", f"{ln},alimiter=limit={10**(TP/20):.4f}", "-ar", "48000", str(mastered)])
            audio_wav = mastered

    out = Path(a.out); out.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["ffmpeg", "-y", "-loglevel", "error"] + inputs
    if audio_wav:
        cmd += ["-i", str(audio_wav)]
    amap = []
    if audio_wav:
        amap = ["-map", f"{n_in}:a", "-c:a", "aac", "-b:a", "192k", "-shortest"]
    elif keep_audio:
        filt.append(f"[{acur}]anull[aout]"); amap = ["-map", "[aout]", "-c:a", "aac", "-b:a", "192k"]
    cmd += ["-filter_complex", ";".join(filt), "-map", f"[{cur}]"] + amap + [
        "-c:v", "libx264", "-preset", "medium" if not a.draft else "veryfast", "-crf", str(crf), "-pix_fmt", "yuv420p",
        "-g", str(int(FPS)), "-r", str(FPS), "-movflags", "+faststart", str(out)]
    run(cmd)
    print(f"composed {len(segs)} segment(s), {len(ovs)} overlay(s), {total:.2f}s -> {out}")


if __name__ == "__main__":
    main()
