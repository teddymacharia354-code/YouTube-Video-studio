"""Measure the release file, contact coordinates, and audio placement independently."""

from pathlib import Path
import hashlib
import json
import math
import subprocess
import sys
import av
import numpy as np
from PIL import Image, ImageDraw
from toonforge.render.ffmpeg import executable

out = Path(__file__).resolve().parent
home = out.parent
sys.path.insert(0, str(home.parents[1] / "scripts"))
from production import motion, quality  # noqa: E402

story = json.loads((home / "story.json").read_text())
rig = json.loads((home / "mox.json").read_text())
master = home / "master/video.mp4"
report = {
    "bytes": master.stat().st_size,
    "sha256": hashlib.sha256(master.read_bytes()).hexdigest(),
    "streams": quality.probe(master)["streams"],
}
report["decoded"] = quality.inspect_video(master, 24, 360, 1280, 720, True)


def pcm(path):
    data = subprocess.check_output(
        [
            executable(),
            "-loglevel",
            "error",
            "-threads",
            "1",
            "-i",
            str(path),
            "-vn",
            "-ac",
            "1",
            "-ar",
            "24000",
            "-f",
            "f32le",
            "-",
        ]
    )
    return np.frombuffer(data, dtype="<f4")


mix = pcm(master)
start = 0
report["dialogue"] = []
for shot in story["shots"]:
    for cue in shot["dialogue"]:
        voice = pcm(home / cue["file"])
        frame = start + cue["frame"]
        at = frame * 1000
        win = mix[at - 2000 : at + len(voice) + 2000]
        n = 1 << (len(win) + len(voice) - 2).bit_length()
        corr = np.fft.irfft(np.fft.rfft(win, n) * np.fft.rfft(voice[::-1], n), n)
        pos = int(corr[len(voice) - 1 : len(win)].argmax())
        fit = win[pos : pos + len(voice)]
        score = np.dot(fit, voice) / (np.linalg.norm(fit) * np.linalg.norm(voice))
        report["dialogue"].append(
            dict(frame=frame, offset_ms=(pos - 2000) / 24, correlation=float(score))
        )
        assert abs(pos - 2000) < 500 and score > 0.6
    start += shot["frames"]
distances = []
for f, view, nodes, values in motion.animate(rig, story["shots"][1], 24, {}):
    pin = story["shots"][1]["contacts"][0]
    if pin["start"] <= f <= pin["end"]:
        world = dict(motion.transforms(nodes))

        def screen(key, pt):
            return motion.point(motion.multiply(view, world[key][1]), pt)

        distances.append(
            math.dist(
                screen(pin["id"], pin["point"]), screen(pin["surface"], pin["at"])
            )
            * 1280
            / 768
        )
report["solved_button_max_error_px"] = max(distances)
report["contact_frames"] = len(distances)
assert max(distances) < 0.1 and len(distances) == 15
stands = []
for f, _, nodes, values in motion.animate(rig, story["shots"][0], 24, {}):
    if f >= 55:
        break
    world = dict(motion.transforms(nodes))
    near = (f // 11) % 2 == 0
    actual = motion.point(world["shoe" if near else "farShoe"][1], [0, 0])
    stands.append(math.dist(actual, [77 + 60 * (f // 11), 347]))
report["stance_max_error_design_units"] = max(stands)
assert max(stands) < 0.01


def samples(path, indices):
    with av.open(str(path)) as source:
        source.streams.video[0].thread_count = 1
        for i, f in enumerate(source.decode(video=0)):
            assert f.pts * f.time_base == i / source.streams.video[0].average_rate
            if i in indices:
                yield i, f.to_image()
        assert i + 1 == source.streams.video[0].frames


# Episode-specific pixel probe. Normalize both encodes to the same design grid.
# Dark outlines separate the two fills even when the drawn contours are touching.
report["press_pixels"] = {}
for label in ("first", "master"):
    distances, gaps = [], []
    for i, image in samples(home / label / "video.mp4", range(170, 190)):
        tile = np.asarray(image.resize((768, 432)).crop((358, 221, 526, 281)))
        r, g, b = tile.transpose(2, 0, 1)
        y, x = np.where((r > 218) & (g > 210) & (b > 182))
        row = y[x.argmax()]
        tip = x.max()
        button = np.where(
            (r[row] > 192) & (g[row] < 144) & (b[row] < 150) & (np.arange(168) > tip)
        )[0][0]
        distances.append(int(button - tip))
        gap = tile[row, tip:button]
        gaps.append(
            int(np.sum((gap[:, 1] > 88) & (gap[:, 2] > 90) & (gap[:, 0] < 110)))
        )
    report["press_pixels"][label] = dict(
        start=170, fill_separation=distances, visible_wall=gaps
    )
    if label == "master":
        assert max(gaps[2:17]) == 0 and gaps[0] > 0 and gaps[17] > 0
        assert max(distances[2:17]) - min(distances[2:17]) <= 1

faces = {
    22: (290, 300),
    60: (630, 337),
    79: (608, 305),
    112: (512, 302),
    145: (552, 325),
    176: (523, 328),
    191: (572, 298),
    211: (398, 249),
    252: (525, 392),
    282: (461, 310),
    312: (577, 309),
    342: (572, 295),
}
grid = Image.new("RGB", (4 * 304, 3 * 302), "#15162b")
for index, (i, im) in enumerate(samples(master, faces)):
    x, y = faces[i]
    tile = im.crop((x - 150, y - 140, x + 150, y + 140))
    left, top = index % 4 * 304, index // 4 * 302
    grid.paste(tile, (left, top))
    ImageDraw.Draw(grid).text((left + 8, top + 282), f"F{i:03d}", fill="white")
    if i in [22, 176, 211, 312]:
        im.save(out / f"f{i}.png")
grid.save(out / "expressions.png")
slate = Image.new("RGB", (3 * 384, 5 * 216))
for j, (path, frames) in enumerate(
    [
        ("performance", [10, 93, 185]),
        ("explainer", [0, 20, 45]),
        ("hybrid", [1, 23, 50]),
        ("gsap", [0, 20, 45, 49, 72, 99]),
    ]
):
    video = (
        home.parent / "orchard" / path / "video.mp4"
        if path != "gsap"
        else out / "modes/output/video.mp4"
    )
    report[path] = quality.probe(video)["format"]
    for k, (_, im) in enumerate(samples(video, frames)):
        slate.paste(im.resize((384, 216)), (k % 3 * 384, (j + k // 3) * 216))
slate.save(out / "modes.png")
(out / "verification.json").write_text(json.dumps(report, indent=2))
del report["decoded"]
print(json.dumps(report))
