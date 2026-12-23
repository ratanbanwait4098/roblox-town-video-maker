"""Storyboard generation from a text prompt (offline procedural or AI-assisted)."""

from __future__ import annotations

import json
import os
import random
import urllib.request
from dataclasses import dataclass


@dataclass
class Scene:
    """A single scene in a blocky town video."""

    title: str
    caption: str
    time_of_day: str  # "day", "sunset", "night"
    action: str  # "walk", "wave", "jump"
    camera_pan: float  # -1.0 to 1.0


def _detect_time_of_day(prompt: str, index: int) -> str:
    lower = prompt.lower()
    if any(word in lower for word in ("night", "midnight", "neon", "moon", "dark")):
        return "night"
    if any(word in lower for word in ("sunset", "dusk", "evening", "golden")):
        return "sunset"
    return ("day", "day", "sunset", "night")[index % 4]


def _procedural_storyboard(
    prompt: str,
    num_scenes: int,
    seed: int,
    default_time_of_day: str | None = None,
    default_action: str | None = None,
) -> list[Scene]:
    rng = random.Random(seed)
    clean_prompt = " ".join(prompt.strip().split()) or "Blocky Town Adventure"
    actions = ["walk", "wave", "jump", "walk"]
    beats = [
        f"Welcome to Blocky Town: {clean_prompt}",
        "Exploring the colorful main street...",
        "Meeting friendly blocky neighbors!",
        "Mission complete — see you next episode!",
    ]

    scenes: list[Scene] = []
    for i in range(num_scenes):
        caption = beats[i] if i < len(beats) else f"Scene {i + 1}: {clean_prompt}"
        scenes.append(
            Scene(
                title=f"Scene {i + 1}",
                caption=caption,
                time_of_day=default_time_of_day or _detect_time_of_day(clean_prompt, i),
                action=default_action if (i == 0 and default_action) else actions[i % len(actions)],
                camera_pan=rng.uniform(-0.6, 0.6),
            )
        )
    return scenes


def _try_gemini_storyboard(prompt: str, num_scenes: int) -> list[Scene] | None:
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        return None

    instruction = (
        f"Create a {num_scenes}-scene storyboard for a blocky Roblox-style town video "
        f"about: {prompt!r}. Return ONLY a JSON array of objects with keys: "
        'title, caption (max 70 chars), time_of_day ("day"|"sunset"|"night"), '
        'action ("walk"|"wave"|"jump"), camera_pan (number -1 to 1).'
    )
    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"gemini-2.0-flash:generateContent?key={api_key}"
    )
    payload = json.dumps(
        {
            "contents": [{"parts": [{"text": instruction}]}],
            "generationConfig": {"responseMimeType": "application/json"},
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        url, data=payload, headers={"Content-Type": "application/json"}, method="POST"
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        text = data["candidates"][0]["content"]["parts"][0]["text"]
        items = json.loads(text)
        return [
            Scene(
                title=str(item.get("title", f"Scene {i + 1}")),
                caption=str(item.get("caption", prompt))[:80],
                time_of_day=item.get("time_of_day", "day")
                if item.get("time_of_day") in ("day", "sunset", "night")
                else "day",
                action=item.get("action", "walk")
                if item.get("action") in ("walk", "wave", "jump")
                else "walk",
                camera_pan=max(-1.0, min(1.0, float(item.get("camera_pan", 0.0)))),
            )
            for i, item in enumerate(items[:num_scenes])
        ]
    except Exception:
        return None


def _try_openai_storyboard(prompt: str, num_scenes: int) -> list[Scene] | None:
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        return None

    instruction = (
        f"Create a {num_scenes}-scene storyboard for a blocky Roblox-style town video "
        f"about: {prompt!r}. Return ONLY a JSON object with a 'scenes' array of objects "
        'having keys: title, caption (max 70 chars), time_of_day ("day"|"sunset"|"night"), '
        'action ("walk"|"wave"|"jump"), camera_pan (number -1 to 1).'
    )
    payload = json.dumps(
        {
            "model": "gpt-4o-mini",
            "response_format": {"type": "json_object"},
            "messages": [{"role": "user", "content": instruction}],
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        "https://api.openai.com/v1/chat/completions",
        data=payload,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        parsed = json.loads(data["choices"][0]["message"]["content"])
        items = parsed.get("scenes", [])
        if not items:
            return None
        return [
            Scene(
                title=str(item.get("title", f"Scene {i + 1}")),
                caption=str(item.get("caption", prompt))[:80],
                time_of_day=item.get("time_of_day", "day")
                if item.get("time_of_day") in ("day", "sunset", "night")
                else "day",
                action=item.get("action", "walk")
                if item.get("action") in ("walk", "wave", "jump")
                else "walk",
                camera_pan=max(-1.0, min(1.0, float(item.get("camera_pan", 0.0)))),
            )
            for i, item in enumerate(items[:num_scenes])
        ]
    except Exception:
        return None


def generate_storyboard(
    prompt: str,
    num_scenes: int = 4,
    seed: int = 42,
    default_time_of_day: str | None = None,
    default_action: str | None = None,
) -> list[Scene]:
    """Generate a list of scenes using Gemini/OpenAI if configured, else procedurally."""
    for provider in (_try_gemini_storyboard, _try_openai_storyboard):
        scenes = provider(prompt, num_scenes)
        if scenes:
            return scenes
    return _procedural_storyboard(
        prompt,
        num_scenes,
        seed,
        default_time_of_day=default_time_of_day,
        default_action=default_action,
    )
