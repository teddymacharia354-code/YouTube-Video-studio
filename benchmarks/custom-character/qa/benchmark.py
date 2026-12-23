#!/usr/bin/env python3
"""Automated quality benchmark for custom-artwork characters.

Compares the custom-artwork rig with the existing procedural Mox rig, checks
attachment/IK/proportion/layer/continuity invariants, inspects the rendered
proof outputs and writes qa/report.json plus rendered contact sheets."""

from __future__ import annotations

import io
import json
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]
SCRIPTS = REPO / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from production import assets, characters, motion, quality  # noqa: E402
from produce import build  # noqa: E402
import resvg_py  # noqa: E402
from toonforge.studio.model import Project  # noqa: E402
from toonforge.studio.render import frame_markup  # noqa: E402

QA = ROOT / "qa"
OUT = ROOT / "out"
PIP = ROOT / "characters/pip.json"
BRAM = ROOT / "characters/bram.json"
MOX = REPO / "benchmarks/echo/mox.json"


def find_node(items, name):
    for item in items:
        if item.get("id") == name:
            return item
        found = find_node(item.get("children", []), name)
        if found is not None:
            return found
    return None


def png(project, scene_index, frame):
    return resvg_py.svg_to_bytes(
        svg_string=frame_markup(project, project.scenes[scene_index], frame)
    )


def image_rgb(data):
    return Image.open(io.BytesIO(data)).convert("RGB")


def mean_change(a, b):
    pa, pb = a.load(), b.load()
    total = 0.0
    count = 0
    for y in range(0, a.height, 4):
        for x in range(0, a.width, 4):
            ra, ga, ba = pa[x, y]
            rb, gb, bb = pb[x, y]
            total += abs(ra - rb) + abs(ga - gb) + abs(ba - bb)
            count += 3
    return total / max(1, count) / 255


def save_sheet(project, selections, path, cols=4, thumb=(480, 270)):
    rows = math.ceil(len(selections) / cols)
    sheet = Image.new("RGB", (thumb[0] * cols, thumb[1] * rows), "#ffffff")
    pen = ImageDraw.Draw(sheet)
    for i, (scene_index, frame, label) in enumerate(selections):
        image = image_rgb(png(project, scene_index, frame))
        image.thumbnail(thumb)
        x, y = (i % cols) * thumb[0], (i // cols) * thumb[1]
        sheet.paste(image, (x, y))
        pen.rectangle([x + 6, y + 6, x + 12 + 7 * len(label), y + 26], fill="#101828")
        pen.text((x + 11, y + 9), label, fill="#fff5df", font_size=14)
    sheet.save(path)


def attachment_check():
    rig = characters.compile_character(PIP)
    shot = {
        "frames": 1,
        "actions": [{"tracks": {
            **characters.rest_tracks(rig, {"pip": [380, 356]}),
            "pip.xy": [[0, [380, 356]]],
            "reach": [[0, [30, -31]]],
        }}],
    }
    for _, _, art, values in motion.animate(rig, shot, 24, {}):
        matrices = dict(motion.transforms(art))
        attachment = rig["character"]["part_attachments"]["hand_near.grip"]
        parent, world = matrices[attachment["node"]]
        pixel = attachment["pixel"]
        grip = motion.point(world, pixel)
        expected = (380 + 30 + 15, 356 - 31)
        error = math.dist(grip, expected)
        wrist = values["wrist"]
        return {
            "grip_stage": [round(v, 3) for v in grip],
            "expected_stage": list(expected),
            "error_px": round(error, 5),
            "wrist_local": [round(v, 3) for v in wrist],
            "ok": error < 0.01,
        }
    raise AssertionError("No frame")


def rigid_aim_check():
    rig = characters.compile_character(PIP)
    nodes = characters._part_mapping(rig["nodes"])
    node = nodes["upper_arm_near"]
    out = motion.evaluate(node, {"elbow": [50, -76]}, {})
    a, b, c, d, _, _ = out["transform"]
    # Column vectors must keep unit length even when aim rotates the arm.
    return {
        "matrix_scale_x": round(math.hypot(a, b), 5),
        "matrix_scale_y": round(math.hypot(c, d), 5),
        "ok": abs(math.hypot(a, b) - 1) < 1e-6 and abs(math.hypot(c, d) - 1) < 1e-6,
    }


def layer_and_proportion_check():
    rig = characters.compile_character(PIP)
    shot = {
        "frames": 1,
        "actions": [{"tracks": {**characters.rest_tracks(rig, {"pip": [380, 356]}), "pip.xy": [[0, [380, 356]]]}}],
    }
    frame = next(motion.animate(rig, shot, 24, {}))
    stage = frame[2]
    torso = find_node(stage, "torso")
    head = find_node(stage, "head")
    torso_order = [child["id"] for child in torso["children"]]
    head_order = [child["id"] for child in head["children"]]
    expected_torso = ["torso_art", "clothing", "scarf", "head"]
    expected_head = ["hair_back", "head_art", "eyes", "brows", "mouth", "hair_front", "cap"]
    report = characters.validate_character(PIP)
    declared = json.loads(PIP.read_text())["proportions"]["height"]
    computed = report["computed_height"]
    return {
        "torso_order": torso_order,
        "head_order": head_order,
        "declared_height": declared,
        "computed_height": computed,
        "height_delta_pct": round(abs(declared - computed) / computed * 100, 2),
        "ok": torso_order == expected_torso and head_order == expected_head and abs(declared - computed) / computed < 0.2,
    }


def continuity_check(proof):
    spec = json.loads((ROOT / "scene-story.json").read_text())
    hashes = []
    for shot in spec["shots"]:
        rig, meta = characters.resolve_shot_rig(spec, shot, ROOT)
        hashes.append({character["id"]: character["source_hash"] for character in meta["characters"]})
    stable = all(row == hashes[0] for row in hashes)
    sources = []
    for scene_index in range(len(proof.scenes)):
        acting = next(layer for layer in proof.scenes[scene_index].layers if layer.id == "Acting")
        items = acting.cels[min(acting.cels)]
        stage = items[0]
        node = find_node([stage], "pip_head_art")
        sources.append(node["source"] if node else None)
    return {
        "hashes": hashes,
        "stable": stable,
        "rendered_head_art_identical_across_shots": len(set(sources)) == 1 and sources[0] is not None,
        "ok": stable and len(set(sources)) == 1 and sources[0] is not None,
    }


def held_prop_check(proof):
    spec = json.loads((ROOT / "scene-story.json").read_text())
    shot = spec["shots"][2]
    rig, meta = characters.resolve_shot_rig(spec, shot, ROOT)
    def load_node(node):
        if isinstance(node.get("art"), str):
            node["art"] = assets.load(node["art"], ROOT)
        for child in node.get("children", []):
            load_node(child)
    for node in rig.get("nodes", []):
        load_node(node)
    shot_for_motion = {**shot, "actions": [{"tracks": {**meta.get("initial_tracks", {}), **meta.get("expression_tracks", {})}}, *shot["actions"]]}
    results = []
    for frame in (78, 100, 124):
        for f, view, art, values in motion.animate(rig, shot_for_motion, 24, {}):
            if f != frame:
                continue
            # bram root maps local wrist offset into stage space.
            root_world = motion.transform(
                *values.get("bram.xy", (0, 0)),
                values.get("bram.angle", 0),
                *values.get("bram.scale", (1, 1)),
            )
            wrist_local = values["bram_wrist"]
            handle_stage = motion.point(root_world, wrist_local)
            screen = motion.point(view, handle_stage)
            image = image_rgb(png(proof, 2, frame))
            pixels = image.load()
            hits = []
            x0 = max(0, int(screen[0] - 30))
            x1 = min(image.width, int(screen[0] + 30))
            y0 = max(0, int(screen[1] - 10))
            y1 = min(image.height, int(screen[1] + 80))
            for y in range(y0, y1):
                for x in range(x0, x1):
                    r, g, b = pixels[x, y]
                    if r > 200 and g > 150 and b < 150:
                        hits.append((x, y))
            centroid = (sum(p[0] for p in hits) / len(hits), sum(p[1] for p in hits) / len(hits)) if hits else (None, None)
            results.append({
                "frame": frame,
                "handle_screen": [round(screen[0], 2), round(screen[1], 2)],
                "gold_pixels_near_hand": len(hits),
                "gold_centroid": [round(centroid[0], 2), round(centroid[1], 2)] if hits else None,
                "offset_from_handle": [round(centroid[0] - screen[0], 2), round(centroid[1] - screen[1], 2)] if hits else None,
            })
            break
    # The lantern hangs below the wrist, so the gold body centroid sits just below the handle in every frame.
    offsets = [row["offset_from_handle"] for row in results]
    consistent = all(offset is not None and 8 <= offset[1] <= 55 and abs(offset[0]) < 20 for offset in offsets)
    attached = all(row["gold_pixels_near_hand"] >= 25 for row in results)
    drift = (
        max(math.dist(a, b) for a in offsets for b in offsets)
        if all(offsets) else None
    )
    return {
        "samples": results,
        "centroid_drift_px": round(drift, 3) if drift is not None else None,
        "ok": consistent and attached and drift is not None and drift < 12,
    }


def procedural_comparison(tmp_dir):
    """Render the same small pose change through the legacy procedural rig and a custom rig."""
    mox_rig = json.loads(MOX.read_text())
    legacy_spec = {
        "width": 360, "height": 300, "fps": 24,
        "shots": [{
            "id": "legacy", "frames": 3, "rig": mox_rig,
            "actions": [{"tracks": {
                "mox.xy": [[0, [185, 230]]],
                "foot": [[0, [225, 292]]], "farFoot": [[0, [170, 292]]],
                "reach": [[0, [-70, 10]], [2, [10, -60]]],
                "upper.angle": [[0, 0], [2, 8]],
                "bow": [[0, [0, 0]]],
            }}],
        }],
    }
    custom_spec = {
        "width": 360, "height": 300, "fps": 24,
        "shots": [{
            "id": "custom", "frames": 3, "character": "characters/pip.json",
            "actions": [{"tracks": {
                "pip.xy": [[0, [160, 250]]],
                "foot": [[0, [150, 285]]], "farFoot": [[0, [170, 285]]],
                "reach": [[0, [-26, 0]], [2, [30, -80]]],
                "head.angle": [[0, 0], [2, 8]],
            }}],
        }],
    }
    (tmp_dir / "legacy").mkdir(parents=True, exist_ok=True)
    (tmp_dir / "custom").mkdir(parents=True, exist_ok=True)
    legacy, _ = build(legacy_spec, REPO, tmp_dir / "legacy", tmp_dir / "legacy")
    custom, _ = build(custom_spec, ROOT, tmp_dir / "custom", tmp_dir / "custom")
    legacy = Project.model_validate_json(legacy.serialize())
    custom = Project.model_validate_json(custom.serialize())
    l0, l2 = image_rgb(png(legacy, 0, 0)), image_rgb(png(legacy, 0, 2))
    c0, c2 = image_rgb(png(custom, 0, 0)), image_rgb(png(custom, 0, 2))
    legacy_change = mean_change(l0, l2)
    custom_change = mean_change(c0, c2)
    # Comparison image: top row legacy Mox at frame 0 and 2; bottom row custom Pip at 0 and 2.
    board = Image.new("RGB", (360 * 4, 300), "#101828")
    for i, frame in enumerate((l0, l2, c0, c2)):
        board.paste(frame, (i * 360, 0))
    board.save(QA / "compare-procedural-vs-custom.png")
    legacy_paths = frame_markup(legacy, legacy.scenes[0], 0).count("<path")
    custom_images = frame_markup(custom, custom.scenes[0], 0).count("<image")
    return {
        "legacy_mean_pixel_change": round(legacy_change, 5),
        "custom_mean_pixel_change": round(custom_change, 5),
        "legacy_svg_paths": legacy_paths,
        "custom_svg_images": custom_images,
        "ok": legacy_change > 0.001 and custom_change > 0.001 and legacy_paths > 10 and custom_images >= 10,
    }


def load_proof(name, story, tmp_dir):
    path = OUT / name / "project.toon"
    if path.exists():
        return Project.model_validate(json.loads(path.read_text()))
    spec = json.loads((ROOT / story).read_text())
    work = tmp_dir / name
    work.mkdir(parents=True, exist_ok=True)
    project, _ = build(spec, ROOT, work, work / "cache")
    return Project.model_validate_json(project.serialize())


def main():
    QA.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    import shutil
    tmp = QA / "_tmp"
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(exist_ok=True)
    checks = {
        "validate_pip": characters.validate_character(PIP),
        "validate_bram": characters.validate_character(BRAM),
        "attachment_ik": attachment_check(),
        "rigid_aim": rigid_aim_check(),
        "layers_and_proportions": layer_and_proportion_check(),
    }
    # Rendered proof projects, sheets, video inspection.
    test_project = load_proof("test", "test-story.json", tmp)
    scene_project = load_proof("scene", "scene-story.json", tmp)
    checks["continuity"] = continuity_check(scene_project)
    checks["held_prop"] = held_prop_check(scene_project)
    checks["procedural_vs_custom"] = procedural_comparison(tmp)
    save_sheet(test_project, [
        (0, 0, "stand"), (0, 30, "walk"), (0, 45, "walk 2"), (0, 92, "turn"),
        (0, 106, "look up"), (0, 132, "point"), (0, 158, "wave"), (0, 186, "jump"),
        (0, 198, "land"), (0, 224, "pick up"), (0, 240, "react"), (0, 256, "settle"),
    ], QA / "test-contact-sheet.png", cols=4)
    save_sheet(scene_project, [
        (0, 0, "s1 wide start"), (0, 90, "s1 Pip talks"), (0, 130, "s1 Bram waves"), (0, 155, "s1 end"),
        (1, 0, "s2 close-up start"), (1, 24, "s2 place lantern"), (1, 60, "s2 point up"), (1, 92, "s2 end"),
        (2, 0, "s3 two-shot start"), (2, 40, "s3 Bram walks"), (2, 72, "s3 lantern held"), (2, 124, "s3 end"),
    ], QA / "scene-contact-sheet.png", cols=4)
    videos = {}
    for name, frames in (("test", 260), ("scene", 386)):
        video = OUT / name / "video.mp4"
        if video.exists():
            videos[name] = quality.inspect_video(video, 24, frames, 960, 540, True)
    checks["rendered_videos"] = {
        "files": {name: {"bytes": (OUT / name / "video.mp4").stat().st_size, "frames": report["frames"], "mean_pixel_change": round(report["mean_pixel_change"], 5)} for name, report in videos.items()},
        "ok": len(videos) == 2 and all(report["frames"] in (260, 386) for report in videos.values()),
    }
    booleans = {
        "validate_pip": checks["validate_pip"]["ok"],
        "validate_bram": checks["validate_bram"]["ok"],
        "attachment_ik": checks["attachment_ik"]["ok"],
        "rigid_aim": checks["rigid_aim"]["ok"],
        "layers_and_proportions": checks["layers_and_proportions"]["ok"],
        "continuity": checks["continuity"]["ok"],
        "held_prop": checks["held_prop"]["ok"],
        "procedural_vs_custom": checks["procedural_vs_custom"]["ok"],
        "rendered_videos": checks["rendered_videos"]["ok"],
    }
    report = {
        "ok": all(booleans.values()),
        "checks": booleans,
        "details": checks,
        "custom_character": {
            "pip": characters.validate_character(PIP)["character"],
            "bram": characters.validate_character(BRAM)["character"],
        },
        "note": "Rendered against the production build path with an API-compatible ToonForge test runtime; run the same commands in the real ToonForge environment before release approval.",
    }
    (QA / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    for name, ok in booleans.items():
        print(f"[{'PASS' if ok else 'FAIL'}] {name}")
    print("report:", QA / "report.json")
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
