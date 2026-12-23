from pathlib import Path
from io import BytesIO
import copy
import json
import sys

import pytest
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "benchmarks/custom-character/tools"))

from production import characters, motion  # noqa: E402
from produce import build  # noqa: E402

BENCH = ROOT / "benchmarks/custom-character"
PIP = BENCH / "characters/pip.json"
BRAM = BENCH / "characters/bram.json"


def load(path):
    data = json.loads(path.read_text())
    data["source_path"] = str(path)
    return data


def test_validate_proof_characters():
    for path in (PIP, BRAM):
        report = characters.validate_character(path)
        assert report["ok"], report["errors"]
        assert report["parts"] >= 20
        assert report["warnings"] == []


def test_validate_reports_missing_parts_pivots_layers_formats_and_suggestions(tmp_path):
    data = load(PIP)
    base = PIP.parent
    del data["parts"]["foot_near"]
    del data["parts"]["head"]["pivot"]
    data["parts"]["clothing"]["layer"] = data["parts"]["torso"]["layer"]
    data["parts"]["head"]["art"] = "../art/pip/not-there.png"
    data["parts"]["eyes"]["variants"]["open"] = "../art/pip/eyes_missing.png"
    data["parts"]["scarf"]["art"] = str(tmp_path / "scarf.gif")
    Image.new("RGB", (8, 8), "#ff0000").save(tmp_path / "scarf.gif")
    report = characters.validate_character(data, base)
    assert not report["ok"]
    codes = {error["code"] for error in report["errors"]}
    assert {"missing_part_role", "missing_pivot", "duplicate_layer", "unsupported_format", "missing_artwork"} <= codes
    for key in ("missing_pivot", "duplicate_layer", "unsupported_format"):
        error = next(item for item in report["errors"] if item["code"] == key)
        assert error.get("suggestion")
    assert report["suggestions"]


def test_validate_broken_attachment_and_expression_variants(tmp_path):
    data = load(PIP)
    base = PIP.parent
    data["parts"]["hand_near"]["attachments"]["grip"] = [400, 400]
    data["attachments"]["head.top"]["point"] = [-5, 200]
    data["expressions"]["surprised"]["eyes"] = "sparkle"
    report = characters.validate_character(data, base)
    codes = {error["code"] for error in report["errors"]}
    assert "broken_attachment" in codes
    assert "unknown_variant" in codes
    variant_error = next(error for error in report["errors"] if error["code"] == "unknown_variant")
    assert "open" in variant_error["suggestion"]


def test_repair_fixes_layers_and_layer_order():
    data = load(PIP)
    base = PIP.parent
    data["parts"]["clothing"]["layer"] = data["parts"]["torso"]["layer"]
    del data["parts"]["scarf"]["layer"]
    data["layer_order"] = list(reversed(data["layer_order"]))
    broken = characters.validate_character(data, base)
    assert not broken["ok"]
    fixed, changes = characters.repair_character(data, base)
    assert changes
    report = characters.validate_character(fixed, base)
    assert report["ok"], report["errors"]


def test_compile_maps_custom_art_onto_existing_rig():
    rig = characters.compile_character(PIP)
    nodes = characters._part_mapping(rig["nodes"])
    assert rig["character"]["id"] == "pip"
    assert rig["character"]["root"] == "pip"
    assert len(rig["chains"]) == 3
    # Custom artwork is loaded as PNG image elements, not rediscovered geometry.
    for node_id in ("head_art", "torso_art", "eyes", "mouth", "upper_arm_near"):
        node = nodes[node_id]
        element = node.get("art") or node["choices"][node["default"]]
        assert element["kind"] == "image"
        assert element["source"].startswith("data:image/png;base64,")
    # Aimed custom parts stay rigid so the engine rotates instead of stretching art.
    assert nodes["upper_arm_near"]["rigid"] is True
    assert nodes["upper_leg_near"]["rigid"] is True
    # Existing pivots/joints and limits are carried by the same node structure.
    assert nodes["head"]["pivot"] == [0.0, -92.0]
    assert nodes["head"]["limits"] == [-24, 24]
    assert rig["character"]["attachments"]["hand_near.grip"]["node"] == "hand_near"
    assert rig["character"]["part_attachments"]["hand_near.grip"]["pixel"] == [22, 14]
    assert rig["character"]["part_attachments"]["hand_near.grip"]["point"] == [15.0, 0.0]
    assert rig["character"]["expressions"]["happy"]["mouth"] == "smile"
    assert "mouth.choice" in rig["character"]["expression_tracks"]["happy"]
    # Same definition gives the same identity hash and exact same artwork bytes.
    again = characters.compile_character(PIP)
    assert again["character"]["source_hash"] == rig["character"]["source_hash"]


def test_namespace_compiles_two_characters_without_id_collisions():
    rig = characters.compile_character(PIP, namespace="hero")
    nodes = characters._part_mapping(rig["nodes"])
    assert rig["character"]["root"] == "hero"
    assert "hero_head" in nodes and "head" not in nodes
    assert rig["character"]["attachments"]["hand_near.grip"]["node"] == "hero_hand_near"
    assert rig["character"]["expression_tracks"]["happy"]["hero_mouth.choice"] == "smile"
    assert {chain["target"] for chain in rig["chains"]} == {"hero_foot", "hero_farFoot", "hero_reach"}
    two = characters.merge_rigs({}, [rig, characters.compile_character(BRAM, namespace="rival")])
    assert len(two["characters"]) == 2
    assert "rival_head" in characters._part_mapping(two["nodes"])


def test_rigid_aim_does_not_scale_artwork_and_limits_clamp():
    art = {"kind": "rect", "width": 4, "height": 4, "fill": "#fff"}
    rigid = dict(id="limb", art=dict(art), pivot=[0, 0], aim="tip", length=10, rigid=True)
    flexible = dict(id="limb", art=dict(art), pivot=[0, 0], aim="tip", length=10)
    values = {"tip": [20, 0]}
    rigid_out = motion.evaluate(rigid, values, {})
    flexible_out = motion.evaluate(flexible, values, {})
    assert rigid_out["transform"][0] == pytest.approx(1.0)
    assert flexible_out["transform"][0] == pytest.approx(2.0)
    limited = dict(id="head", art=dict(art), limits=[-10, 10], pivot=[0, 0])
    out = motion.evaluate(limited, {"head.angle": 45}, {})
    # cos(10 degrees) in matrix[0]; unclamped would be cos(45).
    assert out["transform"][0] == pytest.approx(motion.math.cos(motion.math.radians(10)))


def test_resolve_cast_expressions_and_dialogue_mouths(tmp_path):
    spec = {
        "characters": {"hero": "characters/pip.json", "rival": "characters/bram.json"},
        "profiles": {"default": {"visemes": {"A": "flat"}}},
    }
    shot = {
        "id": "cast",
        "frames": 30,
        "cast": [{"character": "hero", "namespace": "hero", "xy": [100, 200]}, {"character": "rival", "namespace": "rival"}],
        "expressions": [{"frame": 0, "character": "hero", "expression": "neutral"}, {"frame": 10, "character": "hero", "expression": "happy"}],
        "dialogue": [{"frame": 5, "text": "Hi", "mouth": "mouth", "character": "hero"}],
    }
    rig, meta = characters.resolve_shot_rig(spec, shot, BENCH)
    assert {character["namespace"] for character in meta["characters"]} == {"hero", "rival"}
    assert meta["initial_tracks"]["hero.xy"] == [[0, [100, 200]]]
    assert "hero_foot" in meta["initial_tracks"]
    tracks = meta["expression_tracks"]
    assert tracks["hero_mouth.choice"][0] == [0, "flat", "hold"]
    assert tracks["hero_mouth.choice"][1] == [10, "smile", "hold"]
    assert shot["dialogue"][0]["mouth"] == "hero_mouth"


def test_build_custom_character_shots_and_continuity(tmp_path):
    actions = {
        "tracks": {
            "pip.xy": [[0, [140, 150]], [2, [160, 150]]],
            "head.angle": [[0, 0], [2, 12]],
            "reach": [[0, [-26, 0]], [2, [30, -70]]],
            "hand_near.choice": [[0, "relax", "hold"], [1, "point", "hold"]],
        }
    }
    spec = {
        "title": "custom art test",
        "width": 320,
        "height": 240,
        "fps": 24,
        "shots": [
            {"id": "one", "frames": 3, "character": "characters/pip.json", "actions": [actions],
             "expressions": [{"frame": 0, "character": None, "expression": "neutral"}, {"frame": 1, "character": None, "expression": "happy"}]},
            {"id": "two", "frames": 2, "character": "characters/pip.json", "actions": [actions],
             "expressions": [{"frame": 0, "character": None, "expression": "happy"}]},
        ],
    }
    project, _ = build(spec, BENCH, tmp_path, tmp_path)
    from toonforge.studio.model import Project
    project = Project.model_validate_json(project.serialize())
    from toonforge.studio.render import frame_markup
    import resvg_py

    # Character art reaches the compiled project as an image element.
    scene = project.scenes[0]
    acting = next(layer for layer in scene.layers if layer.id == "Acting")
    first = acting.cels[0][0]
    stage = first["children"][0] if first.get("id") == "stage" else first
    serialized = json.dumps(stage)
    assert '"kind": "image"' in serialized
    assert '"source": "data:image/png;base64,' in serialized

    # Layer order: torso group paints torso, clothing, scarf, head; head paints
    # hair back, head skin, eyes, brows, mouth, hair fringe, cap.
    nodes = characters._part_mapping(stage.get("children", []))
    def find(node_id, items):
        for item in items:
            if item.get("id") == node_id:
                return item
            found = find(node_id, item.get("children", []))
            if found:
                return found
        return None
    torso = find("torso", [stage])
    assert [child["id"] for child in torso["children"]] == ["torso_art", "clothing", "scarf", "head"]
    head = find("head", [stage])
    assert [child["id"] for child in head["children"]] == ["hair_back", "head_art", "eyes", "brows", "mouth", "hair_front", "cap"]

    # Rendered pixels: the original coat teal appears, and motion/expression change frames.
    def png(scene_index, frame):
        return resvg_py.svg_to_bytes(svg_string=frame_markup(project, project.scenes[scene_index], frame))

    image0 = Image.open(BytesIO(png(0, 0))).convert("RGB")
    image1 = Image.open(BytesIO(png(0, 2))).convert("RGB")
    assert png(0, 0) != png(0, 2)
    colors = {color for _, color in image0.getcolors(maxcolors=200000)}
    assert any(abs(r - 34) < 18 and abs(g - 113) < 18 and abs(b - 124) < 18 for r, g, b in colors)

    # Same character definition gives the same head art bytes in the next shot.
    def head_source(scene):
        acting = next(layer for layer in scene.layers if layer.id == "Acting")
        items = acting.cels[min(acting.cels)]
        stage = items[0]
        return find("head_art", [stage])["source"]
    assert head_source(project.scenes[0]) == head_source(project.scenes[1])

    # Existing renderer can encode the compiled custom character project.
    from toonforge.studio.render import export_video
    from production import quality
    movie = tmp_path / "custom.mp4"
    export_video(project, movie)
    report = quality.inspect_video(movie, 24, 5, 320, 240, False)
    assert report["frames"] == 5


def test_build_procedural_rig_still_works(tmp_path):
    """The existing vector rig path is unchanged when no custom character is used."""
    rig = json.loads((ROOT / "benchmarks/echo/mox.json").read_text())
    shot = {
        "id": "legacy",
        "frames": 2,
        "rig": rig,
        "actions": [{"tracks": {
            "mox.xy": [[0, [100, 100]]],
            "foot": [[0, [90, 160]]], "farFoot": [[0, [110, 160]]],
            "reach": [[0, [-70, 10]]], "upper.angle": [[0, 0], [1, 8]], "bow": [[0, [0, 0]]],
        }}],
        "contacts": [],
    }
    spec = {"width": 240, "height": 240, "fps": 24, "shots": [shot]}
    project, _ = build(spec, ROOT / "benchmarks/echo", tmp_path, tmp_path)
    from toonforge.studio.render import frame_markup
    import resvg_py
    a = resvg_py.svg_to_bytes(svg_string=frame_markup(project, project.scenes[0], 0))
    b = resvg_py.svg_to_bytes(svg_string=frame_markup(project, project.scenes[0], 1))
    assert a != b
    assert "<path" in frame_markup(project, project.scenes[0], 0)
