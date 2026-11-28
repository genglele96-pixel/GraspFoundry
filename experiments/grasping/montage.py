"""Build a synchronized side-by-side comparison from grasping episode videos."""

import json
import re
import subprocess
from collections.abc import Sequence
from fractions import Fraction
from math import ceil
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw, ImageFont


VIDEO_SIZE = 512
TILE_SIZE = 520
HEADER_HEIGHT = 54
BACKGROUND = "#111822"
GIF_WIDTH = 700
GIF_FPS = 12


def _video_timing(path: Path) -> tuple[Fraction, Fraction]:
    result = subprocess.run(
        [
            "ffprobe", "-v", "error", "-select_streams", "v:0", "-of", "json",
            "-show_entries", "stream=avg_frame_rate,r_frame_rate,duration_ts,time_base,duration:format=duration",
            str(path),
        ],
        check=True, capture_output=True, text=True,
    )
    info = json.loads(result.stdout)
    try:
        stream = info["streams"][0]
        average = stream.get("avg_frame_rate", "0/0")
        rate = Fraction(stream["r_frame_rate"] if average == "0/0" else average)
        if "duration_ts" in stream:
            duration = Fraction(stream["duration_ts"]) * Fraction(stream["time_base"])
        else:
            duration = Fraction(stream.get("duration") or info["format"]["duration"])
    except (IndexError, KeyError, ValueError, ZeroDivisionError) as error:
        raise ValueError(f"Could not read video timing for {path}") from error
    if duration <= 0 or rate <= 0:
        raise ValueError(f"Expected a positive video duration and frame rate for {path}")
    return duration, rate


def _font(size: int):
    try:
        return ImageFont.truetype("DejaVuSans-Bold.ttf", size)
    except OSError:
        return ImageFont.load_default(size=size)


def _write_labels(path: Path, labels: Sequence[str]) -> None:
    header = Image.new("RGB", (TILE_SIZE * len(labels), HEADER_HEIGHT), BACKGROUND)
    draw = ImageDraw.Draw(header)
    label_size = 26
    default_font = _font(label_size)
    for index, label in enumerate(labels):
        if index:
            x = index * TILE_SIZE
            draw.line((x, 12, x, HEADER_HEIGHT - 12), fill="#35404D", width=1)
        width = draw.textlength(label, font=default_font)
        font = default_font
        if width > TILE_SIZE - 28:
            font = _font(max(1, int(label_size * (TILE_SIZE - 28) / width)))
        draw.text(
            ((index + 0.5) * TILE_SIZE, HEADER_HEIGHT / 2),
            label, anchor="mm", fill="#F4F7FB", font=font,
        )
    header.save(path)


def _ffmpeg(arguments: list[str]) -> None:
    subprocess.run(
        ["ffmpeg", "-v", "error", "-nostdin", "-filter_complex_threads", "1", *arguments],
        check=True,
    )


def _write_mp4(path: Path, videos: Sequence[Path], labels: Path, fps: int, frames: int) -> None:
    inputs = [argument for video in videos for argument in ("-i", str(video))]
    background = f"0x{BACKGROUND[1:]}"
    filters = [
        (
            f"[{index}:v:0]setpts=PTS-STARTPTS,fps={fps}:start_time=0:eof_action=pass,"
            f"scale={VIDEO_SIZE}:{VIDEO_SIZE}:force_original_aspect_ratio=decrease:force_divisible_by=2,"
            f"setsar=1,pad={TILE_SIZE}:{TILE_SIZE}:(ow-iw)/2:(oh-ih)/2:color={background},"
            f"tpad=stop_mode=clone:stop=-1,trim=end_frame={frames}[panel{index}]"
        )
        for index in range(len(videos))
    ]
    panels = "".join(f"[panel{index}]" for index in range(len(videos)))
    stack = f"hstack=inputs={len(videos)}:shortest=1" if len(videos) > 1 else "null"
    filters.append(f"{panels}{stack},pad=iw:ih+{HEADER_HEIGHT}:0:{HEADER_HEIGHT}:color={background}[base]")
    filters.append(f"[base][{len(videos)}:v:0]overlay=eof_action=repeat,format=yuv420p[out]")
    _ffmpeg([
        *inputs, "-i", str(labels), "-filter_complex", ";".join(filters), "-map", "[out]",
        "-frames:v", str(frames), "-map_metadata", "-1", "-c:v", "libx264",
        "-preset", "fast", "-crf", "19", "-movflags", "+faststart", str(path),
    ])


def _write_gif(path: Path, video: Path) -> None:
    # The brief final hold preserves the last video frame after downsampling.
    filters = (
        f"[0:v:0]tpad=stop_mode=clone:stop_duration=0.1,fps={GIF_FPS}:eof_action=pass,"
        f"scale={GIF_WIDTH}:-1:flags=lanczos,format=rgb24,split[image][colors];"
        "[colors]palettegen=stats_mode=full[palette];"
        "[image][palette]paletteuse=dither=bayer:bayer_scale=3:diff_mode=rectangle[out]"
    )
    _ffmpeg([
        "-i", str(video), "-filter_complex", filters, "-map", "[out]",
        "-map_metadata", "-1", "-loop", "0", str(path),
    ])


def assemble_category(
    category: str, output_dir: Path, clips: Sequence[tuple[str, Path]],
) -> tuple[Path, Path]:
    """Write a labeled MP4 and looping GIF from ordered label and episode pairs."""
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", category):
        raise ValueError(f"Invalid montage category {category!r}")
    if not clips:
        raise ValueError("Provide at least one episode clip")
    labels = [" ".join(label.split()) for label, _ in clips]
    if not all(labels):
        raise ValueError("Provide a label for each episode clip")

    videos = [Path(video).resolve(strict=True) for _, video in clips]
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    mp4 = output_dir / f"{category}.mp4"
    gif = output_dir / f"{category}.gif"
    if mp4.resolve() in videos or gif.resolve() in videos:
        raise ValueError("A montage output would overwrite an episode clip")

    timings = [_video_timing(video) for video in videos]
    fps = ceil(max(rate for _, rate in timings))
    frames = ceil(max(duration for duration, _ in timings) * fps)
    with TemporaryDirectory(prefix=".montage-", dir=output_dir) as temporary:
        work = Path(temporary)
        label_image = work / "labels.png"
        temporary_mp4 = work / mp4.name
        temporary_gif = work / gif.name
        _write_labels(label_image, labels)
        _write_mp4(temporary_mp4, videos, label_image, fps, frames)
        _write_gif(temporary_gif, temporary_mp4)
        temporary_mp4.replace(mp4)
        temporary_gif.replace(gif)
    return mp4, gif
