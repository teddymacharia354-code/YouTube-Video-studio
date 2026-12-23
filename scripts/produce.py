"""Compile a directed shot list into independent ToonForge cels. All frames are zero-based."""

import argparse
import json
import os
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = Path(os.environ.get("TOONFORGE_ROOT", HERE.parents[1] / "Codex-gen"))
sys.path.insert(0, str(ROOT / "src"))

from toonforge.studio.editor import apply_batch  # noqa: E402
from toonforge.studio.model import Project, next_by_id  # noqa: E402
from toonforge.studio.render import export_video, frame_markup  # noqa: E402
from production import assets, characters, motion, sound  # noqa: E402


def mode(shot):
    drawing = any(shot.get(k) for k in ("set", "rig", "art", "cels", "character", "cast"))
    if shot.get("html"):
        selected = "hybrid" if drawing else "html"
    elif drawing:
        selected = "animation"
    else:
        raise ValueError(f"{shot['id']} has no artwork or HTML source")
    if shot.get("mode", selected) != selected:
        raise ValueError(f"{shot['id']} requires {selected} for the supplied sources")
    return selected


def caption(text, project, style):
    size = min(
        style.get("size", project.height / 20), project.width * 1.42 / max(len(text), 1)
    )
    width = min(0.98 * project.width, (len(text) * 0.61 + 2) * size)
    x = (project.width - width) / 2
    y = project.height - size * 0.9
    return [
        dict(
            kind="rect",
            id="matte",
            x=x,
            y=y - size * 1.22,
            width=width,
            height=size * 1.65,
            radius=size * 0.36,
            fill=style.get("back", "#142136"),
            opacity=0.93,
        ),
        dict(
            kind="text",
            id="subtitle",
            x=x + size,
            y=y,
            text=text,
            font_size=size,
            fill=style.get("color", "#fff"),
            font=style.get("font", "sans-serif"),
        ),
    ]


def build(spec, base, work, cache):
    project = Project(
        **{
            k: spec[k]
            for k in ("title", "width", "height", "fps", "brief", "palette", "notes")
            if k in spec
        }
    )
    fps = project.fps
    tracks, events, srt = [], [], []
    offset = 0
    if not spec["shots"]:
        raise ValueError("Empty production")
    for shot in spec["shots"]:
        name = shot["id"]
        print(name, mode(shot), shot["frames"], flush=True)
        folder = work / name
        # Validate identifiers before using them for directories.
        project = apply_batch(
            project,
            [
                dict(
                    op="scene.add",
                    scene=dict(
                        id=name,
                        name=shot.get("name", name),
                        frames=shot["frames"],
                        background=shot.get("background", "#ffffff"),
                        layers=[
                            dict(id=k, name=k)
                            for k in ("Set", "Plate", "Acting", "Titles")
                        ],
                    ),
                )
            ],
        )
        folder.mkdir()
        rig, cast_meta = characters.resolve_shot_rig(spec, shot, base)
        cast_tracks = {}
        cast_tracks.update(cast_meta.get("initial_tracks", {}))
        cast_tracks.update(cast_meta.get("expression_tracks", {}))
        if cast_tracks:
            shot = {**shot, "actions": [{"tracks": cast_tracks}, *shot.get("actions", [])]}
        audio, poses, captions = sound.dialogue(
            shot, fps, spec.get("profiles", {}), base, cache
        )
        for node_name, cues in poses.items():
            details = next(_find_nodes(rig.get("nodes", []), node_name), None)
            if details is None:
                raise ValueError(f"Dialogue mouth node {node_name!r} is not in the rig")
            if "choices" in details:
                missing = sorted(set(cues.values()) - set(details["choices"]))
                if missing:
                    raise ValueError(
                        f"Mouth node {node_name!r} has no viseme variants {missing}; available: {', '.join(sorted(details['choices']))}"
                    )
        tracks.extend((p, t + offset, g, r) for p, t, g, r in audio)
        for t in shot.get("audio", []):
            tracks.append(
                (base / t["file"], offset + t["frame"], t.get("gain", 1), t["role"])
            )
        for ev in shot.get("events", []):
            events.append({**ev, "t": (ev["frame"] + offset) / fps})
        for a, b, text in captions:
            srt.append(
                f"{len(srt) + 1}\n{sound.timestamp(a + offset / fps)} --> {sound.timestamp(b + offset / fps)}\n{text}\n"
            )
        def import_node(node):
            if "art" in node:
                node["art"] = assets.load(node["art"], base)
            for option, item in node.get("choices", {}).items():
                node["choices"][option] = assets.load(item, base)
            for child in node.get("children", []):
                import_node(child)

        for node in rig.get("nodes", []):
            import_node(node)
        for key, value in rig.get("drawings", {}).items():
            rig["drawings"][key] = assets.load(value, base)
        if rig.get("characters"):
            rig["character"] = rig["characters"][0]
        scenery = assets.load(shot.get("set"), base)
        previous = {}
        drawings = {int(frame): cel for frame, cel in shot.get("cels", {}).items()}
        if any(f < 0 or f >= shot["frames"] for f in drawings):
            raise ValueError("Cel outside shot")
        held = shot.get("art", [])
        batch = min(60, max(1, 32_000_000 // (project.width * project.height)))
        for frame, view, art, values in motion.animate(rig, shot, fps, poses):
            layers = {}
            if scenery:
                layers["Set"] = [
                    dict(id="world", kind="group", transform=view, children=[scenery])
                ]
            if shot.get("html"):
                if frame % batch == 0:
                    sound.process(
                        [
                            "node",
                            HERE / "html_frames.cjs",
                            base / shot["html"],
                            folder,
                            project.width,
                            project.height,
                            fps,
                            min(batch, shot["frames"] - frame),
                            frame,
                        ]
                    )
                png = folder / f"{frame:06}.png"
                layers["Plate"] = [assets.image(png, project.width, project.height)]
                png.unlink()
            if frame in drawings:
                held = [assets.load(x, base) for x in drawings[frame]]
            if art or held or "Acting" in previous:
                layers["Acting"] = (
                    [
                        dict(
                            id="stage",
                            kind="group",
                            transform=view,
                            children=art + held,
                        )
                    ]
                    if art or held
                    else []
                )
            layers["Titles"] = sum(
                (
                    caption(s, project, spec.get("subtitles", {}))
                    for a, b, s in captions
                    if a <= frame / fps < b
                ),
                [],
            )
            cmds = []
            for layer, items in layers.items():
                if previous.get(layer, []) != items:
                    cmds.append(
                        dict(
                            op="cel.replace",
                            scene_id=name,
                            layer_id=layer,
                            frame=frame,
                            elements=items,
                        )
                    )
                    previous[layer] = items
            if cmds:
                project = apply_batch(project, cmds)
        offset += shot["frames"]
    mix = sound.mix(project, tracks, events, work, spec.get("target_lufs"))
    if mix:
        project = apply_batch(project, [dict(op="audio.add", audio=mix)])
    return project, "\n".join(srt)


def _find_nodes(items, name):
    for item in items:
        if item.get("id") == name:
            yield item
        yield from _find_nodes(item.get("children", []), name)


def isolated_edits(project, edits):
    if not edits:
        raise ValueError("Empty patch")
    for edit in edits:
        if not (edit["op"].startswith("art.") or edit["op"] == "cel.replace"):
            raise ValueError("Isolate supports art operations and cel.replace")
        scene = project.scene(edit["scene_id"])
        layer = next_by_id(scene.layers, edit["layer_id"], "layer")
        frame = edit["frame"]
        if frame + 1 < scene.frames and frame + 1 not in layer.cels:
            project = apply_batch(
                project,
                [
                    dict(
                        op="cel.create",
                        scene_id=scene.id,
                        layer_id=layer.id,
                        frame=frame + 1,
                        from_frame=frame,
                    )
                ],
            )
        project = apply_batch(project, [edit])
    return project


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "source", type=Path, help="Storyboard JSON or edited .toon file"
    )
    parser.add_argument("--out", type=Path, required=True, help="Output directory")
    parser.add_argument("--shot", action="append", help="Compile only these shot IDs")
    opt = parser.add_mutually_exclusive_group()
    opt.add_argument(
        "--sheet", type=Path, help="Group, labels and frames for the design sheet"
    )
    opt.add_argument("--plan", action="store_true")
    opt.add_argument("--compile", action="store_true")
    opt.add_argument("--frame", type=int, help="Global frame for a PNG preview")
    opt.add_argument(
        "--worker", action="store_true", help="Render on a temporary EC2 worker"
    )
    parser.add_argument(
        "--resume", action="store_true", help="Cache local rendered shots for reuse"
    )
    parser.add_argument(
        "--isolate",
        action="store_true",
        help="Confine art patches to one frame even on held drawings",
    )
    parser.add_argument(
        "--patch", type=Path, help="JSON list of native editor operations"
    )
    parser.add_argument(
        "--voice-worker",
        action="store_true",
        help="Send uncached speech lines to one isolated CPU worker",
    )
    args = parser.parse_args()
    src = args.source.resolve()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    if src.suffix == ".toon":
        if args.shot or args.plan:
            parser.error("Use a storyboard for --shot or --plan")
        project = Project.model_validate(json.loads(src.read_bytes()))
    else:
        spec = json.loads(src.read_text())
        if args.shot:
            spec["shots"] = [s for s in spec["shots"] if s["id"] in args.shot]
            if set(args.shot) != {s["id"] for s in spec["shots"]}:
                parser.error("Unknown shot")
        if args.plan:
            from route import production_mode

            print(
                json.dumps(
                    [
                        {
                            **{k: s.get(k) for k in ("id", "intent", "frames")},
                            "mode": mode(s),
                            "suggestion": production_mode(s.get("intent", "")),
                        }
                        for s in spec["shots"]
                    ],
                    indent=2,
                )
            )
            return
        cache = out / "cache"
        cache.mkdir(exist_ok=True)
        if args.voice_worker:
            from production.worker import prepare_voice

            prepare_voice(ROOT, spec, cache)
        with tempfile.TemporaryDirectory(dir=out) as tmp:
            project, srt = build(spec, src.parent, Path(tmp), cache)
        (out / "captions.srt").write_text(srt)
    if args.patch:
        edits = json.loads(args.patch.read_text())
        if args.isolate:
            project = isolated_edits(project, edits)
        else:
            project = apply_batch(project, edits)
    target = out / "project.toon"
    if src != target or args.patch:
        if src == target:
            parser.error("Use a different output directory for the edited project")
        temp = out / "project.toon.tmp"
        temp.write_text(project.serialize())
        temp.replace(target)
    if args.compile:
        return
    if args.sheet:
        from production.sheets import sheet

        sheet(project, json.loads(args.sheet.read_text()), out / "design.png")
        return
    if args.frame is not None:
        import resvg_py

        f = args.frame
        for scene in project.scenes:
            if 0 <= f < scene.frames:
                (out / f"frame-{args.frame}.png").write_bytes(
                    resvg_py.svg_to_bytes(svg_string=frame_markup(project, scene, f))
                )
                return
            f -= scene.frames
        parser.error("Frame outside project")
    movie = out / "video.mp4"
    if args.worker:
        from production.worker import remote

        remote(ROOT, target, movie)
    else:
        from toonforge.studio.render import small_host

        if args.resume and len(project.scenes) > 1 and small_host():
            import gc
            from production.resume import prime_shots

            del project
            gc.collect()
            prime_shots(target, movie)
            project = Project.model_validate(json.loads(target.read_bytes()))
        export_video(project, movie, resume=args.resume)
    from production.quality import inspect_video

    qa = inspect_video(
        movie,
        project.fps,
        sum(s.frames for s in project.scenes),
        project.width,
        project.height,
        bool(project.audio),
    )
    (out / "review.json").write_text(json.dumps(qa, indent=2))
    print(movie, movie.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
