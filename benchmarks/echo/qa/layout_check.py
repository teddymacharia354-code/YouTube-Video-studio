import json
import io
import sys
from pathlib import Path
from PIL import Image
import resvg_py
from toonforge.studio.model import Project
from toonforge.studio.render import frame_markup

folder = Path(sys.argv[1])
p = Project.model_validate(json.loads((folder / "project.toon").read_text()))
for scene, marks in zip(
    p.scenes,
    [
        [0, 9, 15, 22, 29, 39, 50, 59, 67, 73, 81, 95],
        [0, 19, 37, 49, 65, 76, 80, 95, 108, 116, 130, 135],
        [5, 11, 18, 29, 43, 53, 65, 79, 89, 98, 107, 119],
    ],
):
    sheet = Image.new("RGB", (1152, 864))
    for i, f in enumerate(marks):
        png = resvg_py.svg_to_bytes(svg_string=frame_markup(p, scene, f))
        image = Image.open(io.BytesIO(png))
        sheet.paste(image.resize((384, 216)), (i % 3 * 384, i // 3 * 216))
    sheet.save(folder / (scene.id + "-proof.png"))
