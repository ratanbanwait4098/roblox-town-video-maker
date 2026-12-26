"""Command-line interface for Roblox Town Video Maker."""

from __future__ import annotations

import argparse
from pathlib import Path

from .presets import TOWN_PRESETS, get_preset
from .sheets import save_cast_sheet, save_storyboard_sheet
from .storyboard import generate_storyboard
from .tts import DEFAULT_EDGE_VOICE, synthesize_speech
from .video import render_video


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="roblox-town-video",
        description="Generate viral 9:16 Roblox-style / blocky AI videos from a text prompt.",
    )
    parser.add_argument("prompt", nargs="?", help="Story prompt for the blocky town video")
    parser.add_argument("-o", "--output", default="output.mp4", help="Output MP4 path")
    parser.add_argument("--preset", help="Town & character preset name (see --list-presets)")
    parser.add_argument(
        "--list-presets", action="store_true", help="List available town & character presets"
    )
    parser.add_argument("--cast-sheet", help="Save Step 4 Cast & Town approval sheet PNG")
    parser.add_argument("--storyboard-sheet", help="Save Step 5 Storyboard approval sheet PNG")
    parser.add_argument("--voiceover", help="Path to user voiceover MP3/WAV (e.g. from inthistown.com)")
    parser.add_argument("--bgm", help="Optional background music MP3/WAV path")
    parser.add_argument("--scenes", type=int, default=4, help="Number of scenes")
    parser.add_argument(
        "--seconds-per-scene", type=float, default=3.0, help="Duration of each scene (s)"
    )
    parser.add_argument("--fps", type=int, default=24, help="Frames per second")
    parser.add_argument("--width", type=int, default=1080, help="Video width (default 9:16)")
    parser.add_argument("--height", type=int, default=1920, help="Video height (default 9:16)")
    parser.add_argument("--seed", type=int, default=42, help="Random seed")
    parser.add_argument("--no-audio", action="store_true", help="Disable built-in synth audio")
    parser.add_argument("--tts", help="Generate standalone MP3 speech from this text")
    parser.add_argument("--tts-out", default="narration.mp3", help="Output path for --tts MP3")
    parser.add_argument("--voice", default=DEFAULT_EDGE_VOICE, help="edge-tts voice name")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.list_presets:
        for name, preset in TOWN_PRESETS.items():
            print(f"{name:18s} - {preset.description}")
        return 0

    if args.tts:
        out_mp3 = synthesize_speech(args.tts, Path(args.tts_out), voice=args.voice)
        print(f"Created {out_mp3}")
        return 0

    if not args.prompt:
        parser.error("prompt is required unless --list-presets or --tts is used")

    preset = get_preset(args.preset)
    if args.preset and not preset:
        available = ", ".join(TOWN_PRESETS)
        parser.error(f"unknown preset {args.preset!r}. Available: {available}")

    scenes = generate_storyboard(
        args.prompt,
        num_scenes=args.scenes,
        seed=args.seed,
        default_time_of_day=preset.time_of_day if preset else None,
        default_action=preset.default_action if preset else None,
    )

    if args.cast_sheet:
        p = save_cast_sheet(scenes, Path(args.cast_sheet), preset=preset, seed=args.seed)
        print(f"Created cast sheet {p}")
        if not args.storyboard_sheet and args.output == "output.mp4":
            return 0

    if args.storyboard_sheet:
        p = save_storyboard_sheet(scenes, Path(args.storyboard_sheet), preset=preset, seed=args.seed)
        print(f"Created storyboard sheet {p}")
        if args.output == "output.mp4":
            return 0

    out = render_video(
        scenes=scenes,
        output_path=Path(args.output),
        seconds_per_scene=args.seconds_per_scene,
        fps=args.fps,
        width=args.width,
        height=args.height,
        seed=args.seed,
        include_audio=not args.no_audio,
        preset=preset,
        voiceover_path=Path(args.voiceover) if args.voiceover else None,
        bgm_path=Path(args.bgm) if args.bgm else None,
    )
    print(f"Created {out} ({len(scenes)} scenes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
