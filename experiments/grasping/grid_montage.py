"""Assemble eight to ten episode clips into a synchronized 2× preview."""

import argparse
import re
from collections.abc import Sequence
from math import ceil
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw

from .montage import BACKGROUND, _ffmpeg, _font, _video_timing


COLUMNS_BY_COUNT = {8: 4, 9: 3, 10: 5}
GRID_WIDTH = 1280
HEADER_HEIGHT = 56
GIF_LIMIT = 6 * 1024 * 1024
GIF_PROFILES = ((900, 10, 160), (850, 8, 120), (850, 6, 80), (850, 5, 56))


def _header_overlay(
    path: Path, labels: Sequence[str], columns: int, width: int, height: int,
) -> None:
    rows = len(labels) // columns
    overlay = Image.new("RGBA", (columns * width, rows * height))
    draw = ImageDraw.Draw(overlay)
    font = _font(29)
    for index, label in enumerate(labels):
        x = (index % columns) * width
        y = (index // columns) * height
        draw.rectangle((x + 4, y + 4, x + width - 5, y + height - 5), outline="#334253")
        draw.rectangle((x + 5, y + HEADER_HEIGHT - 1, x + width - 6, y + HEADER_HEIGHT), fill="#334253")
        lines = [label]
        words = label.split()
        if draw.textlength(label, font=font) > width - 26 and len(words) > 1:
            candidates = [
                [" ".join(words[:index]), " ".join(words[index:])]
                for index in range(1, len(words))
            ]
            lines = min(candidates, key=lambda pair: max(draw.textlength(line, font=font) for line in pair))
        longest = max(draw.textlength(line, font=font) for line in lines)
        size = min(29, int(29 * (width - 26) / longest))
        label_font = font if size == 29 else _font(max(size, 1))
        spacing = size * 0.96
        center_y = y + (HEADER_HEIGHT + 4) / 2
        for line_index, line in enumerate(lines):
            line_y = center_y + (line_index - (len(lines) - 1) / 2) * spacing
            draw.text((x + width / 2, line_y), line, anchor="mm", font=label_font, fill="#F4F7FB")
    overlay.save(path)


def _write_grid_video(
    output: Path, videos: Sequence[Path], overlay: Path,
    columns: int, width: int, height: int, fps: int, frames: int,
) -> None:
    inputs = [argument for path in videos for argument in ("-threads", "1", "-i", str(path))]
    color = f"0x{BACKGROUND[1:]}"
    filters = []
    for i in range(len(videos)):
        filters.append(
            f"[{i}:v:0]settb=AVTB,setpts=(PTS-STARTPTS)/2:strip_fps=1,"
            f"fps={fps}:start_time=0:eof_action=pass,"
            f"scale={width - 12}:{height - HEADER_HEIGHT - 8}:force_original_aspect_ratio=decrease:"
            f"force_divisible_by=2:flags=lanczos,setsar=1,"
            f"pad={width}:{height}:(ow-iw)/2:{HEADER_HEIGHT}+(oh-{HEADER_HEIGHT}-ih)/2:color={color},"
            f"tpad=stop_mode=clone:stop=-1,trim=end_frame={frames}[panel{i}]"
        )
    panels = "".join(f"[panel{i}]" for i in range(len(videos)))
    layout = "|".join(f"{i % columns * width}_{i // columns * height}" for i in range(len(videos)))
    filters.append(f"{panels}xstack=inputs={len(videos)}:layout={layout}:shortest=1[grid]")
    filters.append(f"[grid][{len(videos)}:v:0]overlay=eof_action=repeat,format=yuv420p[out]")
    _ffmpeg([
        *inputs, "-threads", "1", "-i", str(overlay), "-filter_complex", ";".join(filters),
        "-map", "[out]", "-frames:v", str(frames), "-map_metadata", "-1",
        "-c:v", "libx264", "-threads:v", "2", "-preset", "fast", "-crf", "19",
        "-movflags", "+faststart", str(output),
    ])


def _write_grid_gif(output: Path, video: Path, max_bytes: int) -> None:
    # Render the palette separately to avoid buffering an entire clip in a split filter.
    palette = output.parent / "palette.png"
    for width, fps, colors in GIF_PROFILES:
        transform = (
            f"tpad=stop_mode=clone:stop_duration=0.2,fps={fps}:eof_action=pass,"
            f"scale={width}:-1:flags=lanczos,format=rgb24"
        )
        _ffmpeg([
            "-y", "-threads", "1", "-i", str(video),
            "-vf", f"{transform},palettegen=max_colors={colors}:stats_mode=diff",
            "-frames:v", "1", "-update", "1", str(palette),
        ])
        _ffmpeg([
            "-y", "-threads", "1", "-i", str(video), "-i", str(palette),
            "-filter_complex",
            f"[0:v:0]{transform}[frames];[frames][1:v:0]paletteuse="
            "dither=bayer:bayer_scale=4:diff_mode=rectangle[out]",
            "-map", "[out]", "-map_metadata", "-1", "-loop", "0", str(output),
        ])
        if output.stat().st_size <= max_bytes:
            return
    raise RuntimeError(f"GIF is {output.stat().st_size} bytes after tuning, above the {max_bytes}-byte limit.")


def assemble_grid(
    category: str,
    output_dir: Path,
    clips: Sequence[tuple[str, Path]],
) -> tuple[Path, Path]:
    """Write a 2× MP4 and looping GIF from row-major labels and episode paths.

    For a camera crop or a shorter episode, give this function a preprocessed clip.
    """
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", category):
        raise ValueError(f"Invalid montage category {category!r}")
    if len(clips) not in COLUMNS_BY_COUNT:
        raise ValueError("Provide exactly eight, nine, or ten episode clips")
    labels = [" ".join(label.split()) for label, _ in clips]
    if not all(labels):
        raise ValueError("Provide a label for each episode clip")
    videos = [Path(path).resolve(strict=True) for _, path in clips]
    output_dir = Path(output_dir)
    mp4, gif = (output_dir / f"{category}.{suffix}" for suffix in ("mp4", "gif"))
    if mp4.resolve() in videos or gif.resolve() in videos:
        raise ValueError("A montage output would overwrite an episode clip")

    timings = [_video_timing(video) for video in videos]
    fps = ceil(2 * max(rate for _, rate in timings))
    frames = ceil(max(duration for duration, _ in timings) * fps / 2)
    columns = COLUMNS_BY_COUNT[len(clips)]
    width = (GRID_WIDTH // columns) & ~1
    video_height = width * 3 // 4 if columns == 3 else width
    height = HEADER_HEIGHT + (video_height & ~1)
    output_dir.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".grid-", dir=output_dir) as temporary:
        work = Path(temporary)
        header = work / "labels.png"
        staged_mp4, staged_gif = work / mp4.name, work / gif.name
        _header_overlay(header, labels, columns, width, height)
        _write_grid_video(staged_mp4, videos, header, columns, width, height, fps, frames)
        _write_grid_gif(staged_gif, staged_mp4, GIF_LIMIT)
        staged_mp4.replace(mp4)
        staged_gif.replace(gif)
    return mp4, gif


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("category")
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--clip", action="append", nargs=2, required=True, metavar=("LABEL", "PATH"))
    args = parser.parse_args()
    clips = [(label, Path(path)) for label, path in args.clip]
    print(*assemble_grid(args.category, args.output_dir, clips), sep="\n")


if __name__ == "__main__":
    main()
