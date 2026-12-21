#!/usr/bin/env python3
"""Inspect decoded video frames and make labeled contact sheets."""

import argparse
import json
import re
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory

import av
from PIL import Image, ImageChops, ImageDraw


THUMB_SIZE = (224, 126)
LABEL_HEIGHT = 21
SHEET_COLOR = (24, 24, 24)


def load_groups(path):
    if path is None:
        return {}
    groups = json.loads(path.read_text())
    if not isinstance(groups, dict):
        raise ValueError("Expected a JSON object mapping group names to frame numbers")
    for name, frames in groups.items():
        if re.fullmatch(r"[A-Za-z0-9_-]+", name) is None:
            raise ValueError(
                f"Invalid group name {name!r}. Use letters, digits, dashes or underscores."
            )
        if not isinstance(frames, list) or any(
            type(n) is not int or n < 0 for n in frames
        ):
            raise ValueError(
                f"Group {name!r} needs a list of nonnegative, zero-based frame numbers"
            )
    return groups


def new_sheet(columns, rows, width, height):
    return Image.new(
        "RGB", (columns * width, rows * (height + LABEL_HEIGHT)), SHEET_COLOR
    )


def place_frame(sheet, image, number, position, columns, width, height):
    x = (position % columns) * width
    y = (position // columns) * (height + LABEL_HEIGHT)
    sheet.paste(
        image, (x + (width - image.width) // 2, y + (height - image.height) // 2)
    )
    ImageDraw.Draw(sheet).text((x + 6, y + height + 3), f"Frame {number}", fill="white")


def mean_rgb_difference(before, after):
    """Mean absolute channel difference per pixel on the 0–255 scale."""
    histogram = ImageChops.difference(before, after).histogram()
    return sum((index % 256) * count for index, count in enumerate(histogram)) / (
        3 * after.width * after.height
    )


def inspect(video, output, overview, wanted, spool):
    identical = []
    discontinuities = []
    missing_pts = []
    differences = []
    previous = previous_thumb = previous_pts = None
    count = 0
    overview_sheet = None
    pages = 0

    with av.open(str(video)) as source:
        if not source.streams.video:
            raise ValueError("The input contains no video stream")
        stream = source.streams.video[0]
        stream.thread_count = 1
        fps = stream.average_rate or stream.base_rate
        if not fps or fps <= 0:
            raise ValueError("No valid frame rate for the presentation timestamp check")

        period = Fraction(1) / fps
        for number, frame in enumerate(source.decode(stream)):
            count += 1
            pts = None
            if frame.pts is not None and frame.time_base is not None:
                pts = frame.pts * frame.time_base
                if previous_pts is not None:
                    interval = pts - previous_pts
                    if interval <= 0 or abs(interval - period) > frame.time_base:
                        discontinuities.append(
                            {
                                "frame": number,
                                "delta_seconds": float(interval),
                                "expected_seconds": float(period),
                            }
                        )
            else:
                missing_pts.append(number)
            previous_pts = pts

            image = frame.to_image()
            thumbnail = image.copy()
            thumbnail.thumbnail(THUMB_SIZE, Image.Resampling.BOX)
            if thumbnail.size != THUMB_SIZE:
                padded = Image.new("RGB", THUMB_SIZE)
                padded.paste(
                    thumbnail,
                    (
                        (THUMB_SIZE[0] - thumbnail.width) // 2,
                        (THUMB_SIZE[1] - thumbnail.height) // 2,
                    ),
                )
                thumbnail = padded
            difference = None
            if previous is not None:
                difference = mean_rgb_difference(previous_thumb, thumbnail)
                if (
                    image.size == previous.size
                    and ImageChops.difference(previous, image).getbbox() is None
                ):
                    identical.append(number)
            differences.append(difference)
            previous, previous_thumb = image, thumbnail

            if number in wanted:
                image.save(spool / f"{number}.png", compress_level=1)
            if overview:
                cell = number % 30
                if cell == 0:
                    overview_sheet = new_sheet(6, 5, *THUMB_SIZE)
                place_frame(overview_sheet, thumbnail, number, cell, 6, *THUMB_SIZE)
                if cell == 29:
                    pages += 1
                    overview_sheet.save(output / f"overview-{pages:03}.png")
                    overview_sheet.close()
                    overview_sheet = None

    if overview_sheet is not None:
        pages += 1
        overview_sheet.save(output / f"overview-{pages:03}.png")
        overview_sheet.close()

    if not count:
        raise ValueError("The video stream decoded no frames")
    return {
        "fps": float(fps),
        "fps_fraction": str(fps),
        "total_decoded_frames": count,
        "identical_consecutive_frames": identical,
        "identical_consecutive_frame_count": len(identical),
        "pts_discontinuities": discontinuities,
        "missing_pts_frames": missing_pts,
        "thumbnail_size": THUMB_SIZE,
        "thumbnail_mean_abs_rgb_diff": differences,
        "overview_pages": pages,
    }


def write_groups(output, groups, spool, count):
    missing = defaultdict(list)
    for name, numbers in groups.items():
        available = []
        for n in numbers:
            if n < count:
                available.append(n)
            else:
                missing[name].append(n)
        for first in range(0, len(available), 9):
            frames = available[first : first + 9]
            sizes = []
            for number in frames:
                with Image.open(spool / f"{number}.png") as image:
                    sizes.append(image.size)
            width, height = (max(dimension) for dimension in zip(*sizes))
            rows = (len(frames) + 2) // 3
            with new_sheet(3, rows, width, height) as sheet:
                for position, number in enumerate(frames):
                    with Image.open(spool / f"{number}.png") as image:
                        place_frame(sheet, image, number, position, 3, width, height)
                sheet.save(output / f"group-{name}-{first // 9 + 1:03}.png")
    return dict(missing)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument(
        "--groups",
        type=Path,
        help="JSON mapping group names to zero-based frame numbers",
    )
    parser.add_argument(
        "--all",
        action="store_true",
        dest="overview",
        help="Write overviews of every frame",
    )
    args = parser.parse_args()

    try:
        groups = load_groups(args.groups)
        wanted = {n for numbers in groups.values() for n in numbers}
        args.output.mkdir(parents=True, exist_ok=True)
        # Use the output volume for selected frames so groups can overlap without
        # retaining several full-resolution sheets or decoding the video again.
        with TemporaryDirectory(prefix=".frames-", dir=args.output) as directory:
            spool = Path(directory)
            report = inspect(args.video, args.output, args.overview, wanted, spool)
            report["missing_group_frames"] = write_groups(
                args.output, groups, spool, report["total_decoded_frames"]
            )
        report_path = args.output / "inspection.json"
        report_path.write_text(json.dumps(report, indent=2) + "\n")
        print(report_path)
    except (OSError, ValueError, av.error.FFmpegError) as error:
        parser.exit(2, f"{parser.prog}: {error}\n")


if __name__ == "__main__":
    main()
