"""Command-line interface for Roblox Town Video Maker."""

from __future__ import annotations

import argparse
from pathlib import Path

from .storyboard import generate_storyboard
from .video import render_video


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="roblox-town-video",
        description="Generate Roblox-style / blocky AI videos from a text prompt.",
    )
    parser.add_argument("prompt", help="Story prompt for the blocky town video")
    parser.add_argument("-o", "--output", default="output.mp4", help="Output MP4 path")
    parser.add_argument("--scenes", type=int, default=4, help="Number of scenes")
    parser.add_argument(
        "--seconds-per-scene", type=float, default=3.0, help="Duration of each scene (s)"
    )
    parser.add_argument("--fps", type=int, default=24, help="Frames per second")
    parser.add_argument("--width", type=int, default=1280, help="Video width")
    parser.add_argument("--height", type=int, default=720, help="Video height")
    parser.add_argument("--seed", type=int, default=42, help="Random seed")
    parser.add_argument("--no-audio", action="store_true", help="Disable background audio")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    scenes = generate_storyboard(args.prompt, num_scenes=args.scenes, seed=args.seed)
    out = render_video(
        scenes=scenes,
        output_path=Path(args.output),
        seconds_per_scene=args.seconds_per_scene,
        fps=args.fps,
        width=args.width,
        height=args.height,
        seed=args.seed,
        include_audio=not args.no_audio,
    )
    print(f"Created {out} ({len(scenes)} scenes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
