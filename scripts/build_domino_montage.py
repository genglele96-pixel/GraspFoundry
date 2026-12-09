#!/usr/bin/env python3
"""Render 16 DOMINO rollout videos as a labeled 4×4 MP4 and GIF.

Requires Python 3.10+, Pillow, FFmpeg with libx264, and a Chinese font.
Input CSV columns are video,title,model,result in display order. Video paths
are relative to the CSV unless absolute. Use result codes such as success,
out_of_bounds, and step_limit, or supply a short Chinese result label.
"""

import argparse
import csv
from contextlib import ExitStack, contextmanager
from dataclasses import dataclass
from pathlib import Path
import shutil
import subprocess
import tempfile

from PIL import Image, ImageDraw, ImageFont


GRID_SIZE = 4
VIDEO_WIDTH, VIDEO_HEIGHT = 240, 180
HEADER_HEIGHT, FOOTER_HEIGHT = 32, 28
CELL_HEIGHT = HEADER_HEIGHT + VIDEO_HEIGHT + FOOTER_HEIGHT
MARGIN, GAP = 8, 8
WIDTH = 2 * MARGIN + GRID_SIZE * VIDEO_WIDTH + (GRID_SIZE - 1) * GAP
HEIGHT = 2 * MARGIN + GRID_SIZE * CELL_HEIGHT + (GRID_SIZE - 1) * GAP
SPEED, FPS, HOLD_SECONDS = 2, 20, 1.5
FRAME_BYTES = VIDEO_WIDTH * VIDEO_HEIGHT * 3
GIF_LIMIT_BYTES = 10_000_000
RESULT_LABELS = {
    "success": "成功",
    "out_of_bounds": "目标出界",
    "step_limit": "达到步数上限",
    "timeout": "达到步数上限",
    "object_not_lifted": "未达到抬升阈值",
    "eval_fail": "环境判定失败",
    "failed": "失败",
    "failure": "失败",
}


@dataclass(frozen=True)
class Clip:
    video: Path
    title: str
    model: str
    result: str


def read_clips(manifest):
    with manifest.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        columns = {"video", "title", "model", "result"}
        if not columns <= set(reader.fieldnames or ()):
            raise ValueError("CSV must contain video,title,model,result columns")
        clips = []
        for row in reader:
            if not all((row[column] or "").strip() for column in columns):
                raise ValueError(f"Empty CSV field on line {reader.line_num}")
            video = (manifest.parent / row["video"].strip()).resolve()
            if not video.is_file():
                raise ValueError(f"Video does not exist on line {reader.line_num}: {video}")
            result = row["result"].strip()
            clips.append(Clip(
                video, row["title"].strip(), row["model"].strip(),
                RESULT_LABELS.get(result.lower(), result),
            ))
    if len(clips) != GRID_SIZE ** 2:
        raise ValueError(f"Expected 16 video rows, found {len(clips)}")
    return clips


def font_location(explicit_path, explicit_index):
    if explicit_path:
        return explicit_path, explicit_index
    if shutil.which("fc-match"):
        match = subprocess.check_output(
            ["fc-match", "-f", "%{file}\n%{index}\n", "Noto Sans CJK SC:lang=zh-cn"],
            text=True,
        ).splitlines()
        if match and Path(match[0]).is_file():
            return match[0], int(match[1])
    raise ValueError("Chinese font not found. Install Noto Sans CJK SC or pass --font")


def draw_fit(draw, position, text, font_path, index, size, width, color):
    font = ImageFont.truetype(font_path, size, index=index)
    while draw.textlength(text, font=font) > width and size > 12:
        size -= 1
        font = ImageFont.truetype(font_path, size, index=index)
    if draw.textlength(text, font=font) > width:
        raise ValueError(f"Label is too long for its tile: {text!r}")
    draw.text(position, text, font=font, anchor="lm", fill=color)


def backgrounds(clips, font_path, font_index):
    bg = Image.new("RGB", (WIDTH, HEIGHT), "#0b1420")
    draw = ImageDraw.Draw(bg)
    footers = []
    font = ImageFont.truetype(font_path, 16, index=font_index)
    if bytes(font.getmask("专")) == bytes(font.getmask("家")):
        raise ValueError("Font has no Chinese glyphs. Pass --font and, for TTC files, --font-index")
    for index, clip in enumerate(clips):
        column, row = index % GRID_SIZE, index // GRID_SIZE
        x = MARGIN + column * (VIDEO_WIDTH + GAP)
        y = MARGIN + row * (CELL_HEIGHT + GAP)
        draw.rectangle((x, y, x + VIDEO_WIDTH - 1, y + CELL_HEIGHT - 1), fill="#192633")
        draw_fit(draw, (x + 10, y + HEADER_HEIGHT // 2), clip.title,
                 font_path, font_index, 19, VIDEO_WIDTH - 20, "#f6f8f9")
        footer = Image.new("RGB", (VIDEO_WIDTH, FOOTER_HEIGHT), "#192633")
        footer_draw = ImageDraw.Draw(footer)
        footer_draw.text((10, FOOTER_HEIGHT // 2), clip.model, font=font, anchor="lm",
                         fill="#dce8ef")
        model_width = footer_draw.textlength(clip.model, font=font)
        status_x = max(112, 10 + int(model_width) + 18)
        draw_fit(footer_draw, (status_x, FOOTER_HEIGHT // 2), "运行中",
                 font_path, font_index, 15, VIDEO_WIDTH - status_x - 8, "#b8cbd9")
        bg.paste(footer, (x, y + HEADER_HEIGHT + VIDEO_HEIGHT))
        final_footer = footer.copy()
        final_draw = ImageDraw.Draw(final_footer)
        succeeded = clip.result == "成功"
        final_draw.rectangle((status_x - 7, 3, VIDEO_WIDTH - 5, FOOTER_HEIGHT - 4),
                             fill="#174137" if succeeded else "#573033")
        draw_fit(final_draw, (status_x, FOOTER_HEIGHT // 2), clip.result,
                 font_path, font_index, 15, VIDEO_WIDTH - status_x - 8,
                 "#adf4ca" if succeeded else "#ffccca")
        footers.append(((x, y + HEADER_HEIGHT), final_footer))
    return bg, footers


@contextmanager
def decoder(path):
    video_filter = (
        f"setpts=(PTS-STARTPTS)/{SPEED},fps={FPS}:round=up,"
        f"scale={VIDEO_WIDTH}:{VIDEO_HEIGHT}:force_original_aspect_ratio=decrease:"
        f"force_divisible_by=2:flags=lanczos,pad={VIDEO_WIDTH}:{VIDEO_HEIGHT}:"
        "(ow-iw)/2:(oh-ih)/2:color=0x0b1420,setsar=1"
    )
    process = subprocess.Popen(
        [
            "ffmpeg", "-v", "error", "-xerror", "-nostdin", "-threads", "1",
            "-filter_threads", "1", "-i", str(path), "-map", "0:v:0",
            "-an", "-sn", "-vf", video_filter, "-threads", "1", "-pix_fmt", "rgb24",
            "-f", "rawvideo", "pipe:1",
        ],
        stdout=subprocess.PIPE,
    )
    try:
        yield process
    finally:
        if process.poll() is None:
            process.terminate()
        process.stdout.close()
        process.wait()


def read_frame(process, path):
    frame = process.stdout.read(FRAME_BYTES)
    if len(frame) == FRAME_BYTES:
        return Image.frombytes("RGB", (VIDEO_WIDTH, VIDEO_HEIGHT), frame)
    if frame or process.wait():
        raise ValueError(f"Could not decode complete frames from {path}")
    return None


def build_mp4(clips, font_path, font_index, target):
    canvas, cells = backgrounds(clips, font_path, font_index)
    encoder = subprocess.Popen(
        [
            "ffmpeg", "-v", "error", "-xerror", "-nostdin", "-f", "rawvideo",
            "-pix_fmt", "rgb24", "-s", f"{WIDTH}x{HEIGHT}", "-framerate", str(FPS),
            "-i", "pipe:0", "-an", "-c:v", "libx264", "-threads", "6", "-preset", "medium",
            "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-y", str(target),
        ],
        stdin=subprocess.PIPE,
    )
    try:
        with ExitStack() as stack:
            streams = [stack.enter_context(decoder(clip.video)) for clip in clips]
            frames = [read_frame(stream, clip.video) for stream, clip in zip(streams, clips)]
            if any(frame is None for frame in frames):
                raise ValueError("Each input video must contain at least one decoded frame")
            remaining = sum(frame is not None for frame in frames)
            while remaining:
                for index, (frame, stream, clip, cell) in enumerate(zip(frames, streams, clips, cells)):
                    if frame is None:
                        continue
                    position, final_footer = cell
                    canvas.paste(frame, position)
                    next_frame = read_frame(stream, clip.video)
                    frames[index] = next_frame
                    if next_frame is None:
                        # The last rendered image stays in place for all remaining frames.
                        canvas.paste(final_footer, (position[0], position[1] + VIDEO_HEIGHT))
                        remaining -= 1
                encoder.stdin.write(canvas.tobytes())
            final_frame = canvas.tobytes()
            for _ in range(round(FPS * HOLD_SECONDS)):
                encoder.stdin.write(final_frame)
    finally:
        encoder.stdin.close()
        status = encoder.wait()
    if status:
        raise ValueError(f"MP4 encoding failed with FFmpeg exit code {status}")


def build_gif(mp4, target):
    # Generate a global palette, then encode only changes between adjacent frames.
    # Try the most readable preview first and keep the complete run at every size.
    for width, fps, colors in ((800, 10, 96), (704, 8, 80), (608, 8, 80), (512, 6, 64), (416, 5, 48), (320, 4, 48)):
        filters = (
            f"fps={fps},scale={width}:-2:flags=lanczos,split[frames][palette];"
            f"[palette]palettegen=max_colors={colors}[colors];"
            "[frames][colors]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle"
        )
        subprocess.run(
            [
                "ffmpeg", "-v", "error", "-nostdin", "-threads", "2", "-i", str(mp4),
                "-filter_complex_threads", "2", "-filter_complex", filters,
                "-gifflags", "+offsetting+transdiff", "-loop", "0", "-y", str(target),
            ],
            check=True,
        )
        if target.stat().st_size < GIF_LIMIT_BYTES:
            return
    raise ValueError("The GIF is still over 10 MB after reducing its dimensions and frame rate")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path, help="16-row montage CSV")
    parser.add_argument("--mp4", required=True, type=Path, help="output H.264 montage")
    parser.add_argument("--gif", required=True, type=Path, help="output GitHub preview")
    parser.add_argument("--font", type=Path, help="override the auto-detected Chinese font")
    parser.add_argument("--font-index", type=int, default=0, help="face index for --font TTC")
    args = parser.parse_args()
    try:
        clips = read_clips(args.manifest)
        mp4, gif = args.mp4.resolve(), args.gif.resolve()
        if mp4.suffix.lower() != ".mp4" or gif.suffix.lower() != ".gif":
            raise ValueError("Output filenames must end with .mp4 and .gif")
        inputs = {args.manifest.resolve(), *(clip.video for clip in clips)}
        if {mp4, gif} & inputs:
            raise ValueError("Output paths must be separate from the source videos and CSV")
        font_path, font_index = font_location(args.font, args.font_index)
        for parent in {mp4.parent, gif.parent}:
            parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=mp4.parent) as mp4_tmp, \
             tempfile.TemporaryDirectory(dir=gif.parent) as gif_tmp:
            temp_mp4 = Path(mp4_tmp) / "montage.mp4"
            temp_gif = Path(gif_tmp) / "preview.gif"
            build_mp4(clips, font_path, font_index, temp_mp4)
            build_gif(temp_mp4, temp_gif)
            temp_mp4.replace(mp4)
            temp_gif.replace(gif)
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"Montage failed: {exc}\n")
    print(f"MP4 ({WIDTH}×{HEIGHT}, {FPS} fps): {mp4}")
    print(f"GIF ({gif.stat().st_size / 1_000_000:.2f} MB): {gif}")


if __name__ == "__main__":
    main()
