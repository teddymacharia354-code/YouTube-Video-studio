"""Rebuild audio only, retaining the approved drawing IDs so shot caches stay valid."""

from pathlib import Path
import sys
import json
import tempfile

home = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(home.parents[1] / "scripts"))
from production import sound  # noqa: E402
from toonforge.studio.model import Project  # noqa: E402

spec = json.loads((home / "story.json").read_text())
path = home / "master/project.toon"
p = json.loads(path.read_text())
timeline = Project(
    fps=spec["fps"], scenes=[dict(frames=s["frames"]) for s in p["scenes"]]
)
tracks, events = [], []
offset = 0
with tempfile.TemporaryDirectory(dir=home) as folder:
    for s in spec["shots"]:
        a, _, _ = sound.dialogue(s, timeline.fps, spec["profiles"], home, Path(folder))
        tracks.extend(
            (file, frame + offset, gain, role) for file, frame, gain, role in a
        )
        for t in s.get("audio", []):
            tracks.append(
                (home / t["file"], offset + t["frame"], t.get("gain", 1), t["role"])
            )
        for e in s.get("events", []):
            events.append({**e, "t": (e["frame"] + offset) / timeline.fps})
        offset += s["frames"]
    p["audio"] = [
        sound.mix(timeline, tracks, events, Path(folder), spec["target_lufs"])
    ]
    temp = Path(folder) / "new.toon"
    temp.write_text(json.dumps(p, ensure_ascii=False, separators=(",", ":")))
    temp.replace(path)
