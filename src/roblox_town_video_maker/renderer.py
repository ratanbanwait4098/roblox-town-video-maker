"""Procedural Roblox-style / blocky town 2.5D renderer using Pillow."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass

from PIL import Image, ImageDraw, ImageFont

from .storyboard import Scene

SKY_PALETTES = {
    "day": ((90, 175, 255), (190, 230, 255)),
    "sunset": ((255, 110, 90), (255, 200, 120)),
    "night": ((18, 24, 58), (45, 55, 110)),
}

HOUSE_COLORS = [
    (220, 75, 75),
    (75, 150, 235),
    (240, 190, 65),
    (95, 195, 120),
    (185, 110, 225),
]


@dataclass
class Building:
    """A blocky 3D-extruded building in the town."""

    x: float
    width: int
    height: int
    color: tuple[int, int, int]
    roof_color: tuple[int, int, int]


def _shade(color: tuple[int, int, int], factor: float) -> tuple[int, int, int]:
    return (
        max(0, min(255, int(color[0] * factor))),
        max(0, min(255, int(color[1] * factor))),
        max(0, min(255, int(color[2] * factor))),
    )


def _draw_block_3d(
    draw: ImageDraw.ImageDraw,
    x: float,
    y: float,
    w: float,
    h: float,
    depth: float,
    color: tuple[int, int, int],
) -> None:
    """Draw a blocky 3D cuboid with front, top, and side faces."""
    dx = depth * 0.55
    dy = depth * 0.35

    # Front face
    draw.rectangle([x, y, x + w, y + h], fill=color, outline=_shade(color, 0.55), width=2)
    # Top face
    draw.polygon(
        [(x, y), (x + dx, y - dy), (x + w + dx, y - dy), (x + w, y)],
        fill=_shade(color, 1.15),
        outline=_shade(color, 0.55),
    )
    # Right side face
    draw.polygon(
        [(x + w, y), (x + w + dx, y - dy), (x + w + dx, y + h - dy), (x + w, y + h)],
        fill=_shade(color, 0.78),
        outline=_shade(color, 0.55),
    )


def _draw_blocky_character(
    draw: ImageDraw.ImageDraw,
    cx: float,
    ground_y: float,
    scale: float,
    phase: float,
    action: str,
    shirt_color: tuple[int, int, int],
) -> None:
    """Draw an animated Roblox-style blocky avatar."""
    jump_offset = abs(math.sin(phase * 2.0)) * 35 * scale if action == "jump" else 0.0
    base_y = ground_y - jump_offset

    leg_swing = math.sin(phase * 4.0) * 10 * scale if action == "walk" else 0.0
    arm_wave = (
        -35 * scale + math.sin(phase * 6.0) * 12 * scale
        if action == "wave"
        else math.sin(phase * 4.0) * 8 * scale
    )

    leg_w, leg_h = 14 * scale, 28 * scale
    torso_w, torso_h = 30 * scale, 34 * scale
    head_s = 22 * scale
    arm_w, arm_h = 11 * scale, 28 * scale

    # Legs
    _draw_block_3d(
        draw, cx - leg_w - 1, base_y - leg_h + leg_swing * 0.4, leg_w, leg_h, 12 * scale, (55, 95, 165)
    )
    _draw_block_3d(
        draw, cx + 1, base_y - leg_h - leg_swing * 0.4, leg_w, leg_h, 12 * scale, (55, 95, 165)
    )

    # Torso
    torso_y = base_y - leg_h - torso_h
    _draw_block_3d(draw, cx - torso_w / 2, torso_y, torso_w, torso_h, 14 * scale, shirt_color)

    # Arms
    _draw_block_3d(
        draw,
        cx - torso_w / 2 - arm_w - 2,
        torso_y + 2 - leg_swing * 0.3,
        arm_w,
        arm_h,
        10 * scale,
        (245, 205, 85),
    )
    _draw_block_3d(
        draw,
        cx + torso_w / 2 + 2,
        torso_y + 2 + arm_wave * 0.5,
        arm_w,
        arm_h,
        10 * scale,
        (245, 205, 85),
    )

    # Head
    head_y = torso_y - head_s - 3 * scale
    _draw_block_3d(draw, cx - head_s / 2, head_y, head_s, head_s, 14 * scale, (250, 215, 90))
    # Simple blocky face
    eye_y = head_y + head_s * 0.35
    draw.rectangle(
        [cx - 5 * scale, eye_y, cx - 2 * scale, eye_y + 4 * scale], fill=(25, 25, 30)
    )
    draw.rectangle(
        [cx + 2 * scale, eye_y, cx + 5 * scale, eye_y + 4 * scale], fill=(25, 25, 30)
    )
    draw.arc(
        [cx - 5 * scale, eye_y + 4 * scale, cx + 5 * scale, eye_y + 11 * scale],
        start=10,
        end=170,
        fill=(25, 25, 30),
        width=max(1, int(2 * scale)),
    )


def build_town_layout(
    seed: int,
    count: int = 8,
    palette: tuple[tuple[int, int, int], ...] | None = None,
) -> list[Building]:
    """Create a deterministic list of blocky town buildings."""
    rng = random.Random(seed)
    colors = palette or HOUSE_COLORS
    buildings: list[Building] = []
    x = -200.0
    for _ in range(count):
        w = rng.randint(110, 175)
        h = rng.randint(130, 240)
        color = rng.choice(colors)
        buildings.append(
            Building(
                x=x,
                width=w,
                height=h,
                color=color,
                roof_color=_shade(color, 0.72),
            )
        )
        x += w + rng.randint(45, 85)
    return buildings


def render_frame(
    scene: Scene,
    progress: float,
    width: int,
    height: int,
    buildings: list[Building],
    hero_shirt: tuple[int, int, int] = (230, 65, 65),
    costar_shirt: tuple[int, int, int] = (65, 160, 240),
) -> Image.Image:
    """Render a single frame for the given scene and normalized progress [0, 1]."""
    img = Image.new("RGB", (width, height))
    draw = ImageDraw.Draw(img)

    top_rgb, bot_rgb = SKY_PALETTES[scene.time_of_day]
    horizon_y = int(height * 0.68)

    # Sky gradient
    for y in range(horizon_y):
        t = y / max(1, horizon_y)
        c = tuple(int(top_rgb[i] * (1 - t) + bot_rgb[i] * t) for i in range(3))
        draw.line([(0, y), (width, y)], fill=c)

    # Grass & blocky road
    draw.rectangle([0, horizon_y, width, height], fill=(72, 165, 78))
    road_top = int(height * 0.76)
    road_bot = int(height * 0.92)
    draw.rectangle([0, road_top, width, road_bot], fill=(68, 72, 82))

    pan_offset = scene.camera_pan * progress * 140.0

    # Dashed road lines
    for rx in range(-120, width + 120, 90):
        sx = rx - (pan_offset % 90)
        draw.rectangle([sx, (road_top + road_bot) // 2 - 4, sx + 45, (road_top + road_bot) // 2 + 4], fill=(245, 220, 95))

    # Blocky clouds
    for i in range(4):
        cx = ((i * 340 + progress * 90) % (width + 200)) - 100
        cy = 65 + (i % 2) * 45
        _draw_block_3d(draw, cx, cy, 95, 32, 18, (245, 248, 255))

    # Buildings along the town street
    for b in buildings:
        bx = b.x - pan_offset
        if bx + b.width < -120 or bx > width + 120:
            continue
        by = horizon_y - b.height + 16
        _draw_block_3d(draw, bx, by, b.width, b.height, 45, b.color)
        _draw_block_3d(draw, bx - 8, by - 22, b.width + 16, 22, 50, b.roof_color)

        # Windows
        win_color = (255, 240, 140) if scene.time_of_day == "night" else (185, 230, 255)
        for row in range(2):
            for col in range(2):
                wx = bx + 20 + col * (b.width * 0.45)
                wy = by + 25 + row * 48
                if wy + 26 < horizon_y:
                    draw.rectangle([wx, wy, wx + 24, wy + 26], fill=win_color, outline=(50, 55, 65), width=2)

    # Blocky trees
    for tx_base in (140, 520, 940):
        tx = tx_base - pan_offset * 0.85
        _draw_block_3d(draw, tx, horizon_y - 45, 18, 50, 12, (125, 82, 48))
        _draw_block_3d(draw, tx - 22, horizon_y - 95, 62, 52, 26, (58, 155, 68))

    # Main blocky character & friend
    char_x = width * 0.35 + progress * 160
    _draw_blocky_character(
        draw,
        cx=char_x,
        ground_y=road_bot - 14,
        scale=1.35,
        phase=progress * math.pi * 2,
        action=scene.action,
        shirt_color=hero_shirt,
    )
    _draw_blocky_character(
        draw,
        cx=width * 0.72 - progress * 60,
        ground_y=road_top + 22,
        scale=1.15,
        phase=progress * math.pi * 2 + 1.1,
        action="wave",
        shirt_color=costar_shirt,
    )

    # Chunky outlined caption (9:16 Shorts style, no background box)
    font_size = max(24, int(width * 0.044))
    try:
        font = ImageFont.truetype("arialbd.ttf", font_size)
    except Exception:
        font = ImageFont.load_default()

    text = scene.caption.upper()
    stroke_w = max(2, font_size // 9)
    bbox = draw.textbbox((0, 0), text, font=font, stroke_width=stroke_w)
    tw = bbox[2] - bbox[0]
    tx = max(16, (width - tw) // 2 - bbox[0])
    ty = int(height * 0.78)
    draw.text(
        (tx, ty),
        text,
        fill=(255, 235, 55),
        font=font,
        stroke_width=stroke_w,
        stroke_fill=(0, 0, 0),
    )

    return img
