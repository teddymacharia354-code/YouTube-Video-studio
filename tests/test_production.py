from pathlib import Path
import sys
import json
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from produce import build, isolated_edits, mode
from production import motion, assets, mesh, sound, quality
from route import production_mode
from toonforge.studio.render import export_video, frame_markup
from toonforge.studio.model import Project
import resvg_py


def test_motion():
    assert motion.curve([[0, [0, 0], "linear", 5], [10, [10, 0]]], 5) == [5, 5]
    assert motion.curve([[1, 3, "hold"], [5, 4]], 4) == 3
    assert motion.curve([[0, 3, "in"], [2, 7]], 1) == 4
    with pytest.raises(ValueError):
        motion.curve([[0, 1], [0, 4]], 0)
    chain = dict(root=[0, 0], lengths=[3, 4], target="goal")
    assert motion.solve(chain, {"goal": [3, 4]})[1] == pytest.approx([3, 4])
    assert motion.solve(chain, {"goal": [99, 0]})[1] == pytest.approx([7, 0])
    shot = dict(
        frames=12,
        actions=[dict(tracks={"x": [[0, 0], [1, 10]]})],
        springs={"lag": {"source": "x"}},
    )

    def values():
        return [v["lag"] for _, _, _, v in motion.animate({}, shot, 24, {})]

    assert values() == values() and 0 < values()[1] < 10


def test_plant():
    node = dict(id="foot", transform=motion.IDENTITY)
    parent = motion.transform(30, 7, 45, 1.4, 1.1)
    motion.plant([node], {"foot": dict(point=[0, 1], at=[4, 9])}, parent)
    assert motion.point(
        motion.multiply(parent, node["transform"]), [0, 1]
    ) == pytest.approx((4, 9))


def test_mesh():
    cage = dict(
        vertices=[[0, 0, None], [10, 0, "pin"], [0, 10, None]], triangles=[[0, 1, 2]]
    )
    warped = mesh.warp("M0 0 Q5 5 10 0 L12 13Z", cage, {"pin": [2, 4]})
    assert "Q 6.00000 7.00000 12.00000 4.00000" in warped and "12 13" in warped
    with pytest.raises(ValueError):
        mesh.warp("M0 0 A2 2 0 0 0 1 1", cage, {"pin": [0, 0]})


def test_mode():
    for brief, result in [
        ("cartoon gag", "ANIMATION"),
        ("chart of population", "HTML-EXPLAINER"),
        ("character presents a diagram", "HYBRID"),
    ]:
        assert production_mode(brief) == result
    with pytest.raises(ValueError):
        mode(dict(id="x", rig="r", mode="html"))


def test_original_cels_and_patch(tmp_path):
    item = dict(id="ink", kind="path", d="M0 0Q32 3 32 32L0 32Z", fill="#0088ff")
    spec = dict(
        width=64,
        height=64,
        fps=24,
        shots=[
            dict(id="first", frames=4, cels={"0": [item], "3": []}),
            dict(id="second", frames=3, art=[item]),
        ],
    )
    p, _ = build(spec, tmp_path, tmp_path, tmp_path)
    p = Project.model_validate_json(p.serialize())

    def pixels(p, n):
        return resvg_py.svg_to_bytes(svg_string=frame_markup(p, p.scenes[0], n))

    q = isolated_edits(
        p,
        [
            dict(
                op="art.update",
                scene_id="first",
                layer_id="Acting",
                frame=1,
                id="ink",
                fields=dict(fill="#ee3333"),
            )
        ],
    )
    assert pixels(p, 1) != pixels(q, 1)
    assert pixels(p, 0) == pixels(q, 0) == pixels(q, 2)
    assert pixels(q, 2) != pixels(q, 3)
    file = tmp_path / "test.mp4"
    from production.resume import prime_shots

    saved = tmp_path / "input.toon"
    saved.write_text(q.serialize())
    prime_shots(saved, file)
    cached = list((tmp_path / ".shot-cache").glob("*.mp4"))
    assert len(cached) == 2 and not file.exists()
    for i in range(2):
        export_video(q, file, resume=True)
        assert set(cached) == set((tmp_path / ".shot-cache").glob("*.mp4"))
        assert quality.inspect_video(file, 24, 7, 64, 64, False)["frames"] == 7
    with pytest.raises(ValueError):
        quality.inspect_video(file, 24, 7, 64, 64, True)
    with pytest.raises(ValueError):
        quality.inspect_video(file, 24, 8, 64, 64, False)


def test_layered_svg(tmp_path):
    artwork = tmp_path / "x.svg"
    artwork.write_text('<svg><g fill="#fff"><path id="free" d="M5 1L1 9Z"/></g></svg>')
    assert assets.svg(artwork)["children"][0]["children"][0]["fill"] == "#fff"
    artwork.write_text("<svg><text>unsupported</text></svg>")
    with pytest.raises(ValueError):
        assets.svg(artwork)


def test_voice_and_ducking(tmp_path):
    home = Path(__file__).parents[1] / "benchmarks/orchard"
    story = json.loads((home / "story.json").read_text())
    shot = story["shots"][0]
    tracks, mouth, srt = sound.dialogue(shot, 24, story["profiles"], home, tmp_path)
    assert mouth["mouth"][77] == "teeth" and mouth["mouth"][82] == "flat"
    assert srt[0][0] == 77 / 24
    tracks.append((home / "kokoro.wav", 0, 0.25, "music"))
    proj = Project(scenes=[dict(frames=124)])
    assert sound.mix(proj, tracks, [], tmp_path)["source"].startswith("data:audio/wav;")


@pytest.mark.parametrize("attachment", ["origin", "binding"])
def test_contact_through_moving_parents(attachment):
    # A two-link drafting tool meets a rotating work surface under a moving camera.
    chain = dict(
        root=[0, 0], lengths=[28, 24], target="goal", elbow="joint", wrist="tip"
    )
    rig = dict(
        chains=[chain],
        nodes=[
            dict(
                id="carriage",
                children=[
                    dict(
                        id="nib",
                        origin="tip",
                        art=dict(kind="path", d="M0 0L4 3Z", fill="#000"),
                    )
                ],
            ),
            dict(id="table", art=dict(kind="rect", width=20, height=5)),
        ],
    )
    shot = dict(
        frames=19,
        actions=[
            dict(
                tracks={
                    "goal": [[0, [24, 8]]],
                    "carriage.xy": [[0, [0, 0]], [18, [6, 2]]],
                    "carriage.angle": [[0, -30], [18, 15]],
                    "carriage.scale": [[0, [0.94, 1.1]]],
                    "nib.angle": [[0, 2], [18, -70]],
                    "table.xy": [[0, [22, 15]], [18, [28, 8]]],
                    "table.angle": [[0, -30], [18, 45]],
                    "camera": [[0, [12, 2, 6, 1.4]]],
                }
            )
        ],
        contacts=[
            dict(
                id="nib",
                chain="tip",
                point=[4, 3],
                surface="table",
                at=[8, 3],
                start=0,
                end=18,
            )
        ],
    )
    if attachment == "binding":
        del rig["nodes"][0]["children"][0]["origin"]
        rig["bindings"] = {"nib": {"from": "tip"}}
    for _, view, nodes, v in motion.animate(rig, shot, 24, {}):
        art = dict(motion.transforms(nodes))
        nib = motion.point(motion.multiply(view, art["nib"][1]), [4, 3])
        goal = motion.point(motion.multiply(view, art["table"][1]), [8, 3])
        assert nib == pytest.approx(goal, abs=1e-6)
        assert motion.math.dist(v["joint"], v["tip"]) == pytest.approx(24)
    shot["contacts"][0]["at"] = [500, 330]
    with pytest.raises(ValueError, match="misses contact"):
        next(motion.animate(rig, shot, 24, {}))


def test_stage_targets_and_flow():
    chain = dict(
        root=[0, 0],
        lengths=[35, 35],
        target="target",
        space=[dict(id="root", pivot=[3, 4])],
    )
    for f in range(10):
        values = {"root.angle": f * 5, "root.xy": [f, 2 * f], "target": [20, 35]}
        _, p = motion.solve(chain, values)
        assert motion.point(
            motion.transform(f, 2 * f, f * 5, pivot=[3, 4]), p
        ) == pytest.approx([20, 35])
    keys = [[0, 0, "flow"], [4, 3, "flow"], [9, 9, "flow"], [15, 9, "flow"], [19, 5]]
    samples = [motion.curve(keys, i / 10) for i in range(191)]
    assert max(samples) == 9 and min(samples) == 0
    assert samples[41] - samples[39] > 0.1
    assert samples[90:151] == pytest.approx([9] * 61)


def test_rendered_tool_follows_moving_surface(tmp_path):
    """Test the whole compiler with unrelated art and a rotating parent."""
    from io import BytesIO
    from PIL import Image

    rig = {
        "nodes": [
            {
                "id": "pivot",
                "children": [
                    {
                        "id": "tip",
                        "art": {
                            "kind": "path",
                            "d": "M-5 -3H0V3H-5Z",
                            "fill": "#ff0000",
                        },
                    }
                ],
            },
            {
                "id": "paper",
                "art": {"kind": "path", "d": "M0 -6H4V6H0Z", "fill": "#0000ff"},
            },
        ],
        "chains": [
            {
                "target": "goal",
                "elbow": "joint",
                "wrist": "end",
                "root": [0, 0],
                "lengths": [19, 19],
            }
        ],
        "bindings": {"tip": {"from": "end"}},
    }
    shot = {
        "id": "plotter",
        "frames": 9,
        "rig": rig,
        "actions": [
            {
                "tracks": {
                    "goal": [[0, [10, 12]]],
                    "pivot.xy": [[0, [14, 26]]],
                    "pivot.angle": [[0, -20], [8, 20]],
                    "tip.angle": [[0, 20], [8, -20]],
                    "paper.xy": [
                        [0, [24, 28], "flow"],
                        [4, [31, 28], "flow"],
                        [8, [45, 28]],
                    ],
                }
            }
        ],
        "contacts": [
            {
                "id": "tip",
                "chain": "end",
                "point": [0, 0],
                "surface": "paper",
                "at": [0, 0],
                "start": 0,
                "end": 8,
            }
        ],
    }
    p, _ = build(
        dict(width=64, height=64, fps=24, shots=[shot]), tmp_path, tmp_path, tmp_path
    )
    p = Project.model_validate_json(p.serialize())
    edges = []
    for f in range(9):
        png = resvg_py.svg_to_bytes(svg_string=frame_markup(p, p.scenes[0], f))
        with Image.open(BytesIO(png)) as image:
            rgb = image.convert("RGB")
            row = [rgb.getpixel((x, 28)) for x in range(rgb.width)]
        tip = max(
            i for i, (r, g, b) in enumerate(row) if r > 180 and g < 110 and b < 110
        )
        paper = min(
            i for i, (r, g, b) in enumerate(row) if r < 110 and g < 110 and b > 180
        )
        assert 1 <= paper - tip <= 2  # allow one antialiased edge pixel
        edges.append(paper)
    assert edges == sorted(edges) and edges[0] == 24 and edges[-1] == 45
