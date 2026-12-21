"""Import layered vector drawings and raster artwork as editable Studio assets."""

from base64 import b64encode
from xml.etree import ElementTree

from PIL import Image


def image(path, width, height):
    with Image.open(path) as source:
        mime = Image.MIME[source.format]
        if mime not in ("image/png", "image/webp", "image/jpeg"):
            raise ValueError("Use PNG, WebP or JPEG artwork")
    return dict(
        kind="image",
        width=width,
        height=height,
        source="data:" + mime + ";base64," + b64encode(path.read_bytes()).decode(),
    )


def svg(path):
    """Strict absolute-coordinate subset. Refuse unsupported nodes rather than drop artwork."""
    root = ElementTree.parse(path).getroot()

    def read(node, style):
        tag = node.tag.split("}")[-1]
        attrs = dict(node.attrib)
        key = attrs.pop("id", None)
        allowed = {
            "d",
            "x",
            "y",
            "width",
            "height",
            "cx",
            "cy",
            "r",
            "rx",
            "ry",
            "fill",
            "stroke",
            "stroke-width",
            "opacity",
            "transform",
            "viewBox",
            "version",
        }
        if unknown := set(attrs) - allowed:
            raise ValueError(f"{path}: unsupported SVG attributes {unknown}")
        item = {}
        if "transform" in attrs:
            matrix = attrs["transform"]
            if not matrix.startswith("matrix("):
                raise ValueError("Flatten SVG transforms to matrix(a b c d e f)")
            item["transform"] = [
                float(v) for v in matrix[7:-1].replace(",", " ").split()
            ]
        if "opacity" in attrs:
            item["opacity"] = float(attrs["opacity"])
        if key:
            item["id"] = key
        style = {
            **style,
            **{
                name: attrs[name]
                for name in ("fill", "stroke", "stroke-width")
                if name in attrs
            },
        }
        if tag in ("svg", "g"):
            if tag == "svg" and "viewBox" in attrs:
                x, y, w, h = map(float, attrs["viewBox"].replace(",", " ").split())
                if (
                    x
                    or y
                    or float(attrs.get("width", w)) != w
                    or float(attrs.get("height", h)) != h
                ):
                    raise ValueError("Use a zero-origin SVG in project units")
            return dict(
                **item, kind="group", children=[read(child, style) for child in node]
            )
        item.update(
            fill=style.get("fill", "#000000"),
            stroke=style.get("stroke", "none"),
            stroke_width=float(style.get("stroke-width", 1)),
        )
        if tag == "path":
            return dict(**item, kind="path", d=attrs["d"])
        if tag in ("circle", "ellipse"):
            return dict(
                **item,
                kind="ellipse",
                x=float(attrs.get("cx", 0)),
                y=float(attrs.get("cy", 0)),
                width=2 * float(attrs.get("rx", attrs.get("r"))),
                height=2 * float(attrs.get("ry", attrs.get("r"))),
            )
        if tag == "rect":
            return dict(
                **item,
                kind="rect",
                x=float(attrs.get("x", 0)),
                y=float(attrs.get("y", 0)),
                width=float(attrs["width"]),
                height=float(attrs["height"]),
                radius=float(attrs.get("rx", 0)),
            )
        raise ValueError(f"Unsupported SVG element {tag}")

    return read(root, {})


def load(value, base):
    if isinstance(value, str):
        path = base / value
        if path.suffix.lower() == ".svg":
            return svg(path)
        with Image.open(path) as raster:
            width, height = raster.size
        return image(path, width, height)
    return value
