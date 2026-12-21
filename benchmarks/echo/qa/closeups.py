"""Crop decoded render, following the marked actor and contact regions."""

import av
import sys
import json
from pathlib import Path
from PIL import Image, ImageDraw
from production.motion import curve

root = Path(__file__).resolve().parents[1]
shot = json.loads((root / "story.json").read_text())["shots"][0]
folder = Path(sys.argv[1])
v = av.open(str(folder / "video.mp4"))
v.streams.video[0].thread_count = 1
grid = Image.new("RGB", (12 * 128, 6 * 186))
touch = Image.new("RGB", (6 * 168, 4 * 98))
for i, f in enumerate(v.decode(video=0)):
    if i >= 190:
        break
    if i < 72:
        x, y = curve(shot["actions"][0]["tracks"]["mox.xy"], i)
        tile = (
            f.to_image()
            .resize((768, 432))
            .crop((round(x - 104), 66, round(x + 104), 368))
            .resize((128, 186))
        )
        ImageDraw.Draw(tile).text((3, 2), str(i), fill="white")
        grid.paste(tile, (i % 12 * 128, i // 12 * 186))
    if i >= 166:
        tile = f.to_image().resize((768, 432)).crop((358, 191, 526, 289))
        ImageDraw.Draw(tile).text((2, 2), str(i), fill="white")
        touch.paste(tile, ((i - 166) % 6 * 168, (i - 166) // 6 * 98))
grid.save(folder / "walk.png")
touch.save(folder / "press.png")
