"""Validate the rendered video and measure motion in decoded frames."""

import av
from toonforge.render.ffmpeg import executable
import math
import subprocess
import tempfile
from fractions import Fraction
from pathlib import Path


SAMPLE_WIDTH = 160
SAMPLE_HEIGHT = 90
FRAME_BYTES = SAMPLE_WIDTH * SAMPLE_HEIGHT * 3
HOLD_THRESHOLD = 0.1 / 255


def probe(video):
    with av.open(str(video)) as source:
        streams = []
        for stream in source.streams:
            info = dict(
                codec_type=stream.type,
                index=stream.index,
                codec_name=stream.codec_context.name,
            )
            if stream.duration is not None:
                info["duration"] = float(stream.duration * stream.time_base)
            if stream.type == "video":
                info.update(
                    width=stream.width,
                    height=stream.height,
                    avg_frame_rate=str(stream.average_rate),
                    r_frame_rate=f"{stream.average_rate.numerator}/{stream.average_rate.denominator}"
                    if stream.average_rate
                    else "0/1",
                    pix_fmt=stream.codec_context.pix_fmt,
                )
            streams.append(info)
        return dict(
            streams=streams,
            format=dict(
                duration=source.duration / av.time_base
                if source.duration is not None
                else None
            ),
        )


def _measure(video, stream_index, expected_frames):
    command = [
        executable(),
        "-nostdin",
        "-v",
        "error",
        "-xerror",
        "-threads",
        "1",
        "-filter_threads",
        "1",
        "-noautorotate",
        "-i",
        str(video),
        "-map",
        f"0:{stream_index}",
        "-an",
        "-sn",
        "-dn",
        "-vf",
        f"scale={SAMPLE_WIDTH}:{SAMPLE_HEIGHT}:flags=area",
        "-vsync",
        "0",
        "-pix_fmt",
        "rgb24",
        "-threads",
        "1",
        "-f",
        "rawvideo",
        "pipe:1",
    ]
    frame_count = 0
    previous = None
    total_change = 0.0
    hold_start = 0
    longest_start = 0
    longest_count = 1
    try:
        with tempfile.TemporaryFile() as errors:
            with subprocess.Popen(
                command, stdout=subprocess.PIPE, stderr=errors
            ) as decoder:
                try:
                    while frame := decoder.stdout.read(FRAME_BYTES):
                        if len(frame) != FRAME_BYTES:
                            raise ValueError(
                                "ffmpeg returned an incomplete decoded frame"
                            )
                        if frame_count >= expected_frames:
                            raise ValueError(
                                f"Decoded more than {expected_frames} frames"
                            )

                        if previous is not None:
                            if frame == previous:
                                change = 0.0
                            else:
                                absolute = sum(
                                    abs(new - old) for new, old in zip(frame, previous)
                                )
                                change = absolute / (FRAME_BYTES * 255)
                            total_change += change
                            if change > HOLD_THRESHOLD:
                                hold_start = frame_count
                            length = frame_count - hold_start + 1
                            if length > longest_count:
                                longest_start, longest_count = hold_start, length
                        previous = frame
                        frame_count += 1

                    if decoder.wait(timeout=30):
                        errors.seek(0)
                        detail = errors.read(4000).decode(errors="replace").strip()
                        raise ValueError(
                            f"ffmpeg could not decode {video.name}: {detail}"
                        )
                finally:
                    if decoder.poll() is None:
                        decoder.kill()
    except (OSError, subprocess.TimeoutExpired) as error:
        raise ValueError(f"ffmpeg could not decode {video.name}: {error}") from error

    if frame_count != expected_frames:
        raise ValueError(f"Expected {expected_frames} frames, decoded {frame_count}")
    return {
        "frames": frame_count,
        "sample_width": SAMPLE_WIDTH,
        "sample_height": SAMPLE_HEIGHT,
        "mean_pixel_change": total_change / max(1, frame_count - 1),
        "hold_threshold": HOLD_THRESHOLD,
        "longest_hold_start_frame": longest_start,
        "longest_hold_end_frame": longest_start + longest_count - 1,
        "longest_hold_frames": longest_count,
    }


def inspect_video(path, fps, frames, width, height, audio: bool) -> dict:
    """Check decoded frame count, geometry, rate, duration and required audio.

    Motion is mean absolute RGB-channel change, normalized to 0–1, across
    consecutive 160×90 frames. Hold indices are zero-based and inclusive.
    An average change of at most one tenth of a channel value counts as a hold.
    """
    video = Path(path).resolve()
    if not video.is_file():
        raise ValueError(f"Missing video file: {video}")
    if any(type(value) is not int or value < 1 for value in (frames, width, height)):
        raise ValueError(
            "Expected frame count, width, and height must be positive integers"
        )
    try:
        expected_rate = float(Fraction(str(fps)))
    except (ValueError, ZeroDivisionError, OverflowError) as error:
        raise ValueError("Expected frame rate must be positive") from error
    if not math.isfinite(expected_rate) or expected_rate <= 0:
        raise ValueError("Expected frame rate must be positive")

    metadata = probe(video)
    streams = metadata.get("streams", [])
    picture = next(
        (
            stream
            for stream in streams
            if stream.get("codec_type") == "video"
            and not stream.get("disposition", {}).get("attached_pic")
        ),
        None,
    )
    if picture is None:
        raise ValueError("Rendered file contains no video stream")
    has_audio = any(stream.get("codec_type") == "audio" for stream in streams)
    if audio and not has_audio:
        raise ValueError("Rendered file is missing the required audio stream")

    actual_width, actual_height = picture.get("width"), picture.get("height")
    if (actual_width, actual_height) != (width, height):
        raise ValueError(
            f"Expected {width}×{height}, found {actual_width}×{actual_height}"
        )

    try:
        actual_rate = float(Fraction(picture.get("avg_frame_rate", "0/0")))
    except (ValueError, ZeroDivisionError, OverflowError) as error:
        raise ValueError("Rendered video has no valid average frame rate") from error
    if not math.isclose(actual_rate, expected_rate, rel_tol=1e-5):
        raise ValueError(f"Expected {expected_rate:g} FPS, found {actual_rate:g}")

    expected_duration = frames / expected_rate
    tolerance = max(0.1, 2 / expected_rate)
    durations = {}
    for label, source in (
        ("video", picture),
        ("container", metadata.get("format", {})),
    ):
        value = source.get("duration")
        if value in (None, "N/A"):
            continue
        try:
            duration = float(value)
        except (TypeError, ValueError) as error:
            raise ValueError(f"Invalid {label} duration: {value}") from error
        if not math.isfinite(duration) or duration <= 0:
            raise ValueError(f"Invalid {label} duration: {value}")
        if abs(duration - expected_duration) > tolerance:
            raise ValueError(
                f"Expected {expected_duration:.3f}s, found {duration:.3f}s in {label} metadata"
            )
        durations[label] = duration

    if audio:
        sound = next(s for s in streams if s["codec_type"] == "audio")
        if abs(sound.get("duration", 0) - expected_duration) > tolerance:
            raise ValueError("Audio and picture durations differ")
        durations["audio"] = sound["duration"]
    report = _measure(video, picture["index"], frames)
    report.update(
        width=actual_width,
        height=actual_height,
        fps=actual_rate,
        duration_seconds=durations.get(
            "video", durations.get("container", expected_duration)
        ),
        duration_source=next(iter(durations), "decoded_frames"),
        has_audio=has_audio,
        audio_duration=durations.get("audio"),
        video_codec=picture.get("codec_name"),
        longest_hold_seconds=report["longest_hold_frames"] / actual_rate,
    )
    return report
