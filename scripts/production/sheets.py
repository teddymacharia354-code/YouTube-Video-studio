"""Render an isolated art group from chosen exposures, preserving nested transforms."""

from io import BytesIO
from math import ceil
from PIL import Image, ImageDraw
import resvg_py
from toonforge.studio.editor import multiply
from toonforge.studio.render import frame_markup


def isolate(items, name, world=(1, 0, 0, 1, 0, 0)):
    for item in items:
        transform = multiply(world, item.transform)
        if item.id == name:
            return item.model_copy(update={"transform": transform})
        found = isolate(item.children, name, transform)
        if found is not None:
            return found


def sheet(project, selection, path):
    scene = project.scene(selection["scene"])
    layer = next(x for x in scene.layers if x.id == selection["layer"])
    tiles = selection["tiles"]
    cols = min(4, len(tiles))
    if not cols or len(tiles) > 24:
        raise ValueError("Choose 1–24 drawings")
    board = Image.new("RGB", (cols * 260, ceil(len(tiles) / cols) * 324), "#ffefd0")
    pen = ImageDraw.Draw(board)
    for i, (frame, label) in enumerate(tiles):
        if not 0 <= frame < scene.frames:
            raise ValueError("Sheet frame outside shot")
        index = layer.exposure(frame)
        drawing = isolate(layer.cels.get(index, []), selection["id"])
        if drawing is None:
            raise ValueError(f"Missing drawing on frame {frame}")
        single = scene.model_copy(
            update={
                "layers": [layer.model_copy(update={"cels": {0: [drawing]}})],
                "background": "none",
            }
        )
        markup = frame_markup(project, single, 0)
        rgba = Image.open(BytesIO(resvg_py.svg_to_bytes(svg_string=markup))).convert(
            "RGBA"
        )
        bounds = rgba.getbbox()
        if not bounds:
            raise ValueError(f"Invisible drawing on frame {frame}")
        crop = rgba.crop(bounds)
        crop.thumbnail((234, 265))
        x, y = i % cols * 260, i // cols * 324
        board.paste(crop, (x + (260 - crop.width) // 2, y + 277 - crop.height), crop)
        pen.text(
            (x + 18, y + 289), f"{frame:03}    {label}", fill="#253648", font_size=15
        )
    board.save(path)
