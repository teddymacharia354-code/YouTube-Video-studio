"""One narration clock shared by captions, lip drawings and the mix."""

import base64
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

from toonforge.render.ffmpeg import executable

HERE = Path(__file__).resolve().parent


def timestamp(seconds):
    minutes, ms = divmod(round(seconds * 1000), 60000)
    hours, minutes = divmod(minutes, 60)
    return f"{hours:02}:{minutes:02}:{ms // 1000:02},{ms % 1000:03}"


def process(cmd):
    result = subprocess.run(list(map(str, cmd)), capture_output=True, timeout=180)
    if result.returncode:
        raise RuntimeError(result.stderr.decode(errors="replace")[-900:])


def request(line, profile, cache):
    models = Path(os.environ["STUDIO_MODELS"])
    text = line["text"]
    for word, pronunciation in profile.get("pronounce", {}).items():
        text = re.sub(
            r"\b" + re.escape(word) + r"\b", lambda _: pronunciation, text, flags=re.I
        )
    speed = line.get("speed", profile.get("speed", 1))
    key = hashlib.sha256(
        json.dumps(
            [
                profile,
                text,
                speed,
                str(models),
                (models / "kokoro-v1.0.int8.onnx").stat().st_mtime_ns,
                (models / "voices-v1.0.bin").stat().st_mtime_ns,
            ],
            sort_keys=True,
        ).encode()
    ).hexdigest()
    return cache / (key + ".wav"), text, speed, models


def voice(line, profile, base, cache):
    if line.get("file"):
        return base / line["file"]
    dest, text, speed, models = request(line, profile, cache)
    if not dest.exists():
        if Path("/proc/meminfo").exists():
            available = next(
                int(s.split()[1])
                for s in Path("/proc/meminfo").read_text().splitlines()
                if s.startswith("MemAvailable:")
            )
            if available < 1024**2:
                raise RuntimeError(
                    "Local Kokoro requires more available RAM. Use --voice-worker or supply a WAV."
                )
        with tempfile.TemporaryDirectory(dir=cache) as temp:
            output = Path(temp) / "take.wav"
            process(
                [
                    os.environ.get("STUDIO_SPEECH_PYTHON", sys.executable),
                    HERE / "speech.py",
                    models,
                    output,
                    text,
                    "--voice",
                    profile["voice"],
                    "--speed",
                    speed,
                ]
            )
            output.replace(dest)
    return dest


def dialogue(shot, fps, profiles, base, cache):
    audio = []
    poses = {}
    captions = []
    for line in shot.get("dialogue", []):
        profile = profiles[line.get("profile", "default")]
        path = voice(line, profile, base, cache)
        with wave.open(str(path)) as source:
            duration = source.getnframes() / source.getframerate()
        start = line["frame"]
        if start < 0 or start + duration * fps > shot["frames"] + 0.001:
            raise ValueError("Voice take extends past the shot")
        audio.append((path, start, line.get("gain", 0.92), "voice"))
        if line.get("caption", True):
            captions.append((start / fps, start / fps + duration, line["text"]))
        if not line.get("mouth"):
            continue
        mouth = poses.setdefault(line["mouth"], {})
        if line.get("cues"):
            cues = json.loads((base / line["cues"]).read_text())["mouthCues"]
        else:
            binary = os.environ.get("RHUBARB") or shutil.which("rhubarb")
            if not binary:
                raise RuntimeError("Set RHUBARB or supply reviewed mouthCues JSON")
            key = hashlib.sha256(
                path.read_bytes() + str(Path(binary).stat().st_mtime_ns).encode()
            ).hexdigest()
            dest = cache / (key + ".json")
            if not dest.exists():
                with tempfile.TemporaryDirectory(dir=cache) as temp:
                    output = Path(temp) / "mouth.json"
                    process(
                        [
                            binary,
                            "--threads",
                            1,
                            "-r",
                            "phonetic",
                            "-f",
                            "json",
                            "-o",
                            output,
                            path,
                        ]
                    )
                    output.replace(dest)
            cues = json.loads(dest.read_text())["mouthCues"]
        for cue in cues:
            shape = profile["visemes"][cue["value"]]
            for f in range(
                round(start + fps * cue["start"]), round(start + fps * cue["end"])
            ):
                if f in mouth:
                    raise ValueError("Overlapping mouth cues on " + line["mouth"])
                mouth[f] = shape
    return audio, poses, captions


def measure(file):
    args = [
        executable(),
        "-nostats",
        "-filter_threads",
        "1",
        "-threads",
        "1",
        "-i",
        str(file),
    ]
    measurement = subprocess.run(
        args + ["-af", "ebur128=peak=true", "-f", "null", "-"],
        capture_output=True,
        text=True,
        check=True,
        timeout=120,
    )
    summary = measurement.stderr.rsplit("Summary:", 1)[-1]
    match = re.search(r"I:\s+(-?[0-9.]+) LUFS", summary)
    peak = re.search(r"Peak:\s+(-?[0-9.]+) dBFS", summary)
    if not match:
        raise ValueError("Cannot measure production mix")
    return float(match[1]), float(peak[1]) if peak else None


def master(file, work, target):
    """Limit after gain, then remeasure. Leave headroom for intersample and AAC peaks."""
    if not -35 <= target <= -10:
        raise ValueError("Target LUFS outside -35 to -10")
    measured, _ = measure(file)
    if measured <= -69:
        return file

    def adjust(source, dest, gain, limit, release, attack):
        process(
            [
                executable(),
                "-y",
                "-filter_threads",
                "1",
                "-threads",
                "1",
                "-i",
                source,
                "-af",
                f"volume={gain}dB,alimiter=limit={limit}:latency=1:level=0:release={release}:attack={attack}",
                dest,
            ]
        )
        return dest

    initial = adjust(
        file, work / "balanced.wav", max(-24, min(18, target - measured)), 0.76, 90, 5
    )
    actual, peak = measure(initial)
    if abs(actual - target) < 0.5 and peak is not None and peak <= -3:
        return initial
    return adjust(
        initial, work / "master.wav", max(-6, min(4, target - actual)), 0.62, 20, 2
    )


def mix(project, tracks, events, work, target=None):
    duration = sum(s.frames for s in project.scenes) / project.fps
    if events:
        manifest = work / "sounds.json"
        manifest.write_text(json.dumps(events))
        process(
            [
                sys.executable,
                HERE.parent / "sfx_synth.py",
                manifest,
                "--duration",
                duration,
                "--out",
                work / "fx.wav",
            ]
        )
        tracks.append((work / "fx.wav", 0, 0.34, "effects"))
    if not tracks:
        return None
    args = [executable(), "-loglevel", "error", "-y", "-filter_complex_threads", "1"]
    chains = []
    channels = {"voice": [], "music": [], "effects": []}
    for i, (file, frame, gain, role) in enumerate(tracks):
        args.extend(["-threads", "1", "-i", file])
        delay = round(frame * 1000 / project.fps)
        if frame < 0 or frame >= duration * project.fps:
            raise ValueError("Sound starts outside the production")
        chains.append(
            f"[{i}:a]aresample=24000,adelay={delay}:all=1,volume={float(gain)},apad=whole_dur={duration},atrim=duration={duration}[t{i}]"
        )
        channels[role].append(f"[t{i}]")
    inputs = []
    for role, labels in channels.items():
        if labels:
            chains.append(
                "".join(labels) + f"amix=inputs={len(labels)}:normalize=0[{role}]"
            )
            inputs.append(f"[{role}]")
    if channels["voice"] and channels["music"]:
        chains.extend(
            [
                "[voice]asplit=2[key][dry]",
                "[music][key]sidechaincompress=threshold=.045:ratio=6:attack=8:release=240[bed]",
            ]
        )
        inputs = ["[dry]", "[bed]"] + (["[effects]"] if channels["effects"] else [])
    chains.append(
        "".join(inputs)
        + f"amix=inputs={len(inputs)}:normalize=0,alimiter=limit=0.92:level=0:latency=1[master]"
    )
    output = work / "mix.wav"
    process(
        args
        + [
            "-filter_complex",
            ";".join(chains),
            "-map",
            "[master]",
            "-ac",
            "1",
            "-ar",
            "24000",
            output,
        ]
    )
    if target is not None:
        output = master(output, work, target)
    return {
        "name": "Production mix",
        "source": "data:audio/wav;base64,"
        + base64.b64encode(output.read_bytes()).decode(),
    }
