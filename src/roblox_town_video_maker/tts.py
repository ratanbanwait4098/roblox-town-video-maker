"""Text-to-speech narration using edge-tts (default) or ElevenLabs voice cloning."""

from __future__ import annotations

import asyncio
import json
import os
import urllib.request
from pathlib import Path

DEFAULT_EDGE_VOICE = "en-US-AndrewNeural"


async def _edge_tts_async(text: str, output_path: Path, voice: str, rate: str) -> None:
    import edge_tts

    communicate = edge_tts.Communicate(text=text, voice=voice, rate=rate)
    await communicate.save(str(output_path))


def _try_elevenlabs_tts(text: str, output_path: Path, voice_id: str | None) -> bool:
    api_key = os.environ.get("ELEVENLABS_API_KEY")
    target_voice = voice_id or os.environ.get("ELEVENLABS_VOICE_ID")
    if not api_key or not target_voice:
        return False

    url = f"https://api.elevenlabs.io/v1/text-to-speech/{target_voice}"
    payload = json.dumps(
        {
            "text": text,
            "model_id": "eleven_multilingual_v2",
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=payload,
        headers={
            "Content-Type": "application/json",
            "xi-api-key": api_key,
            "Accept": "audio/mpeg",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            output_path.write_bytes(resp.read())
        return True
    except Exception:
        return False


def synthesize_speech(
    text: str,
    output_path: Path,
    voice: str = DEFAULT_EDGE_VOICE,
    rate: str = "+0%",
    elevenlabs_voice_id: str | None = None,
) -> Path:
    """Generate an MP3 speech file from text using ElevenLabs (if configured) or edge-tts."""
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    if _try_elevenlabs_tts(text, output_path, elevenlabs_voice_id):
        return output_path

    asyncio.run(_edge_tts_async(text, output_path, voice, rate))
    return output_path
