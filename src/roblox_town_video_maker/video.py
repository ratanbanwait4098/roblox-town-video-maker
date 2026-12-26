"""FFmpeg video assembly and procedural chiptune audio generation."""

from __future__ import annotations

import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np

from .presets import TownPreset
from .renderer import build_town_layout, render_frame
from .storyboard import Scene


def _write_chiptune_wav(path: Path, duration_sec: float, sample_rate: int = 22050) -> None:
    """Generate a lightweight cheerful blocky-town chiptune loop as a WAV file."""
    t = np.linspace(0, duration_sec, int(sample_rate * duration_sec), endpoint=False)
    notes = [261.63, 329.63, 392.00, 523.25, 392.00, 329.63, 293.66, 392.00]
    beat_len = 0.35
    idx = (t / beat_len).astype(int) % len(notes)
    freqs = np.array(notes)[idx]

    phase = 2.0 * np.pi * np.cumsum(freqs) / sample_rate
    # Soft square-ish wave
    signal = np.tanh(2.5 * np.sin(phase)) * 0.18
    pcm = (signal * 32767).astype(np.int16)

    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm.tobytes())


def _probe_duration(media_path: Path) -> float | None:
    """Return media duration in seconds using ffprobe, or None if unavailable."""
    res = subprocess.run(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(media_path),
        ],
        capture_output=True, text=True,
    )
    try:
        return float(res.stdout.strip())
    except ValueError:
        return None


def render_video(
    scenes: list[Scene],
    output_path: Path,
    seconds_per_scene: float = 3.0,
    fps: int = 24,
    width: int = 1080,
    height: int = 1920,
    seed: int = 42,
    include_audio: bool = True,
    preset: TownPreset | None = None,
    voiceover_path: Path | None = None,
    bgm_path: Path | None = None,
) -> Path:
    """Render all scenes to PNG frames and encode them into an MP4 with FFmpeg."""
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    if voiceover_path and Path(voiceover_path).exists():
        vo_dur = _probe_duration(Path(voiceover_path))
        if vo_dur and len(scenes) > 0:
            seconds_per_scene = max(1.0, vo_dur / len(scenes))

    buildings = build_town_layout(
        seed=seed,
        palette=preset.building_palette if preset else None,
    )
    hero_shirt = preset.hero_shirt if preset else (230, 65, 65)
    costar_shirt = preset.costar_shirt if preset else (65, 160, 240)
    frames_per_scene = max(1, int(round(seconds_per_scene * fps)))
    total_duration = len(scenes) * frames_per_scene / fps

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        frame_idx = 0
        for scene in scenes:
            for f in range(frames_per_scene):
                progress = f / max(1, frames_per_scene - 1)
                img = render_frame(
                    scene,
                    progress,
                    width,
                    height,
                    buildings,
                    hero_shirt=hero_shirt,
                    costar_shirt=costar_shirt,
                )
                img.save(tmp / f"frame_{frame_idx:05d}.png")
                frame_idx += 1

        cmd = [
            "ffmpeg",
            "-y",
            "-framerate",
            str(fps),
            "-i",
            str(tmp / "frame_%05d.png"),
        ]

        has_vo = bool(voiceover_path and Path(voiceover_path).exists())
        has_bgm = bool(bgm_path and Path(bgm_path).exists())

        if has_vo and has_bgm:
            cmd.extend([
                "-i", str(voiceover_path),
                "-stream_loop", "-1", "-i", str(bgm_path),
                "-filter_complex", "[1:a]volume=1.0[vo];[2:a]volume=0.20[bg];[vo][bg]amix=inputs=2:duration=first:dropout_transition=2[aout]",
                "-map", "0:v", "-map", "[aout]", "-c:a", "aac", "-shortest",
            ])
        elif has_vo:
            cmd.extend(["-i", str(voiceover_path), "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-shortest"])
        elif has_bgm:
            cmd.extend(["-stream_loop", "-1", "-i", str(bgm_path), "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-shortest"])
        elif include_audio:
            wav_path = tmp / "bgm.wav"
            _write_chiptune_wav(wav_path, total_duration)
            cmd.extend(["-i", str(wav_path), "-c:a", "aac", "-shortest"])

        cmd.extend(
            [
                "-c:v",
                "libx264",
                "-pix_fmt",
                "yuv420p",
                "-movflags",
                "+faststart",
                str(output_path),
            ]
        )

        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)

    return output_path
