"""Inspect the delivered frames and audio against the storyboard. No artwork generation."""

import argparse
import json
import sys
import subprocess
import wave
from pathlib import Path
import av
import numpy as np
from PIL import Image, ImageChops
from toonforge.render.ffmpeg import executable

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "scripts"))
from production.quality import inspect_video  # noqa: E402


def decode(path, wanted):
    with av.open(str(path)) as movie:
        movie.streams.video[0].thread_count = 1
        for i, f in enumerate(movie.decode(video=0)):
            if i in wanted:
                yield i, f.to_image()


def verify(earlier):
    folder = HERE / "master"
    movie = folder / "video.mp4"
    grid = Image.new("RGB", (3 * 384, 6 * 216))
    mouths = Image.new("RGB", (6 * 110, 2 * 110))
    marks = [
        4,
        24,
        49,
        59,
        75,
        87,
        116,
        134,
        156,
        162,
        169,
        175,
        182,
        222,
        243,
        281,
        315,
        345,
    ]
    story = json.loads((HERE / "story.json").read_text())
    dialogue = story["shots"][0]["dialogue"][0]
    cues = json.loads((HERE / dialogue["cues"]).read_text())["mouthCues"]
    speech = [dialogue["frame"] + int(24 * (c["start"] + c["end"]) / 2) for c in cues]
    hand = Image.new("RGB", (4 * 200, 3 * 126))
    wanted = set(marks + speech + list(range(151, 163)) + [14, 162])
    frames = dict(decode(movie, wanted))
    for i in marks:
        index = marks.index(i)
        grid.paste(
            frames[i].resize((384, 216)), (384 * (index % 3), 216 * (index // 3))
        )
    for index, i in enumerate(speech):
        mouths.paste(
            frames[i].crop((220, 88, 330, 198)), (110 * (index % 6), 110 * (index // 6))
        )
    for i in range(12):
        hand.paste(
            frames[i + 151].crop((284, 73, 484, 199)), (i % 4 * 200, i // 4 * 126)
        )
    grid.save(folder / "contact.png")
    mouths.save(folder / "speech.png")
    hand.save(folder / "reach.png")
    report = {"mouth_frames": speech}
    if earlier:
        prior = dict(decode(earlier, {14, 162}))
        sheet = Image.new("RGB", (3 * 200, 2 * 150))
        for row, (n, box) in enumerate(
            [(14, (0, 160, 200, 310)), (162, (126, 0, 326, 150))]
        ):
            a, b = prior[n].crop(box), frames[n].crop(box)
            diff = ImageChops.difference(a, b)
            report["pixels_changed_over_32_at_" + str(n)] = int(
                (np.asarray(diff).max(axis=2) > 32).sum()
            )
            for col, tile in enumerate((a, b, diff)):
                sheet.paste(tile, (200 * col, 150 * row))
        sheet.save(folder / "corrections.png")
    pcm = subprocess.check_output(
        [
            executable(),
            "-loglevel",
            "error",
            "-threads",
            "1",
            "-i",
            str(movie),
            "-vn",
            "-ar",
            "24000",
            "-ac",
            "1",
            "-f",
            "s16le",
            "pipe:1",
        ]
    )
    mix = np.frombuffer(pcm, dtype="<i2").astype(float)
    with wave.open(str(HERE / dialogue["file"])) as wav:
        line = np.frombuffer(wav.readframes(wav.getnframes()), dtype="<i2").astype(
            float
        )
    # AAC priming and delay check against the recorded take, independently of viseme metadata.
    start = dialogue["frame"] * 1000
    window = mix[start - 2000 : start + len(line) + 2000]
    length = 1 << int(np.ceil(np.log2(len(window) + len(line))))
    corr = np.fft.irfft(np.fft.rfft(window, length) * np.fft.rfft(line[::-1], length))
    lag = int(np.argmax(corr)) - len(line) + 1 - 2000
    score = np.max(corr) / np.sqrt(np.sum(line**2) * np.sum(window**2))
    report.update(
        audio_offset_samples=lag,
        audio_correlation=float(score),
        audio_sample_rate=24000,
    )
    if score < 0.8 or abs(lag) > 1000:
        raise ValueError("Voice take drifted by more than a frame or changed")
    (folder / "sync.json").write_text(json.dumps(report, indent=2))
    print(report)


def clips():
    for name, first, count in [
        ("performance", 0, 240),
        ("explainer", 240, 48),
        ("hybrid", 288, 60),
    ]:
        dest = HERE / name
        dest.mkdir(exist_ok=True)
        target = dest / "video.mp4"
        subprocess.run(
            [
                executable(),
                "-loglevel",
                "error",
                "-y",
                "-threads",
                "1",
                "-filter_threads",
                "1",
                "-ss",
                str(first / 24),
                "-i",
                str(HERE / "master/video.mp4"),
                "-t",
                str(count / 24),
                "-c:v",
                "libx264",
                "-threads",
                "1",
                "-preset",
                "veryfast",
                "-crf",
                "17",
                "-c:a",
                "aac",
                str(target),
            ],
            check=True,
        )
        (dest / "review.json").write_text(
            json.dumps(inspect_video(target, 24, count, 640, 360, True), indent=2)
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--before", type=Path)
    parser.add_argument("--clips", action="store_true")
    o = parser.parse_args()
    verify(o.before)
    if o.clips:
        clips()
