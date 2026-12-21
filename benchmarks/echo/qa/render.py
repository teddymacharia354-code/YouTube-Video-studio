"""Render a verified project at 720p using the shared low-memory path."""

import json
import sys
from pathlib import Path
from toonforge.studio.render import export_video
from toonforge.studio.model import Project

folder = Path(__file__).resolve().parents[1] / "master"
sys.path.insert(0, str(folder.parents[2] / "scripts"))
from production.resume import prime_shots  # noqa: E402

source = folder / "project.toon"
target = folder / "video.mp4"
indices = [int(i) for i in sys.argv[1:]] or None
prime_shots(source, target, width=1280, height=720, indices=indices)
if indices is None:
    project = Project.model_validate(json.loads(source.read_bytes()))
    print(export_video(project, target, width=1280, height=720, resume=True))
