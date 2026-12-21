#!/usr/bin/env python3
"""Generate timestamped JPEG contact sheets from videos via FFmpeg (Windows/Linux/macOS)."""
from __future__ import annotations

import argparse
import os
import subprocess
from pathlib import Path

FONT_CANDIDATES = (
    r"C:\Windows\Fonts\consolab.ttf",
    r"C:\Windows\Fonts\arialbd.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/System/Library/Fonts/Menlo.ttc",
)


def find_font(custom: str | None = None) -> str | None:
    if custom and Path(custom).is_file():
        return custom
    for candidate in FONT_CANDIDATES:
        if Path(candidate).is_file():
            return candidate
    return None


def escape_ffmpeg_path(path_str: str) -> str:
    """Escape drive colons and backslashes for FFmpeg drawtext fontfile=... syntax."""
    return path_str.replace("\\", "/").replace(":", r"\:")


def build_filter(
    *,
    fps: float,
    width: int,
    cols: int,
    rows: int,
    padding: int,
    margin: int,
    bg_color: str,
    timestamp: bool,
    font_path: str | None,
) -> str:
    parts = [f"fps={fps}", f"scale={width}:-2"]
    if timestamp:
        opts = [
            r"text='%{pts\:hms}'",
            "x=8",
            "y=8",
            f"fontsize={max(14, width // 15)}",
            "fontcolor=white",
            "box=1",
            "boxcolor=black@0.65",
        ]
        if font_path:
            opts.insert(0, f"fontfile='{escape_ffmpeg_path(font_path)}'")
        parts.append("drawtext=" + ":".join(opts))
    parts.append(f"tile={cols}x{rows}:padding={padding}:margin={margin}:color={bg_color}")
    return ",".join(parts)


def generate_contact_sheet(
    input_video: Path,
    output_image: Path,
    *,
    fps: float = 1.0,
    cols: int = 5,
    rows: int = 5,
    width: int = 320,
    start: float = 0.0,
    duration: float | None = None,
    padding: int = 8,
    margin: int = 8,
    bg_color: str = "#11161D",
    timestamp: bool = True,
    font: str | None = None,
    ffmpeg: str = "ffmpeg",
) -> Path:
    if not input_video.is_file():
        raise FileNotFoundError(f"Video not found: {input_video}")
    if fps <= 0 or cols <= 0 or rows <= 0 or width <= 0:
        raise ValueError("fps, cols, rows, and width must be positive")

    output_image.parent.mkdir(parents=True, exist_ok=True)
    font_path = find_font(font) if timestamp else None
    vf = build_filter(
        fps=fps,
        width=width,
        cols=cols,
        rows=rows,
        padding=padding,
        margin=margin,
        bg_color=bg_color,
        timestamp=timestamp,
        font_path=font_path,
    )

    cmd = [ffmpeg, "-y", "-v", "error"]
    if start > 0:
        cmd += ["-ss", f"{start:.3f}"]
    if duration is not None and duration > 0:
        cmd += ["-t", f"{duration:.3f}"]
    cmd += ["-i", str(input_video), "-an", "-vf", vf, "-frames:v", "1", "-q:v", "2", str(output_image)]

    env = os.environ.copy()
    subprocess.run(cmd, check=True, env=env)
    return output_image


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input_video", type=Path, help="Input video file")
    p.add_argument("output_image", type=Path, help="Output JPEG/PNG path")
    p.add_argument("--fps", type=float, default=1.0, help="Sampling rate in frames per second (default: 1.0)")
    p.add_argument("--cols", type=int, default=5, help="Grid columns (default: 5)")
    p.add_argument("--rows", type=int, default=5, help="Grid rows (default: 5)")
    p.add_argument("--width", type=int, default=320, help="Tile width in pixels (default: 320)")
    p.add_argument("--start", type=float, default=0.0, help="Start offset in seconds (default: 0)")
    p.add_argument("--duration", type=float, default=None, help="Optional clip duration in seconds")
    p.add_argument("--padding", type=int, default=8, help="Gap between tiles in pixels")
    p.add_argument("--margin", type=int, default=8, help="Outer border margin in pixels")
    p.add_argument("--color", default="#11161D", help="Grid background color (default: #11161D)")
    p.add_argument("--no-timestamp", action="store_true", help="Disable timestamp overlay")
    p.add_argument("--font", default=None, help="Custom TTF font path for timestamps")
    p.add_argument("--ffmpeg", default="ffmpeg", help="FFmpeg binary path (default: ffmpeg)")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    out = generate_contact_sheet(
        args.input_video,
        args.output_image,
        fps=args.fps,
        cols=args.cols,
        rows=args.rows,
        width=args.width,
        start=args.start,
        duration=args.duration,
        padding=args.padding,
        margin=args.margin,
        bg_color=args.color,
        timestamp=not args.no_timestamp,
        font=args.font,
        ffmpeg=args.ffmpeg,
    )
    print(f"Contact sheet saved: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
