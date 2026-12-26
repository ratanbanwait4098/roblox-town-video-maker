"""True 3D Roblox-style town and character scene renderer."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass

from PIL import Image, ImageDraw, ImageFont

from .renderer3d import Face3D, add_3d_character, make_box, render_3d_scene
from .storyboard import Scene

SKY_PALETTES = {
    "day": ((75, 165, 255), (190, 232, 255)),
    "sunset": ((255, 100, 85), (255, 200, 120)),
    "night": ((16, 22, 54), (45, 58, 118)),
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
    """A 3D building along the Roblox town street."""

    x: float
    z: float
    width: float
    height: float
    depth: float
    color: tuple[int, int, int]
    roof_color: tuple[int, int, int]


def _shade(color: tuple[int, int, int], factor: float) -> tuple[int, int, int]:
    return (
        max(0, min(255, int(color[0] * factor))),
        max(0, min(255, int(color[1] * factor))),
        max(0, min(255, int(color[2] * factor))),
    )


def build_town_layout(
    seed: int,
    count: int = 8,
    palette: tuple[tuple[int, int, int], ...] | None = None,
) -> list[Building]:
    """Create a deterministic 3D town street layout with buildings on both sides."""
    rng = random.Random(seed)
    colors = palette or HOUSE_COLORS
    buildings: list[Building] = []
    for i in range(count):
        side = -1.0 if i % 2 == 0 else 1.0
        z = -4.0 + (i // 2) * 7.5
        w = rng.uniform(3.6, 5.2)
        h = rng.uniform(4.0, 7.5)
        d = rng.uniform(3.6, 5.0)
        x = side * (6.2 + w * 0.5)
        color = rng.choice(colors)
        buildings.append(
            Building(
                x=x,
                z=z,
                width=w,
                height=h,
                depth=d,
                color=color,
                roof_color=_shade(color, 0.72),
            )
        )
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
    """Render a true 3D perspective frame for the given scene and progress [0, 1]."""
    img = Image.new("RGB", (width, height))
    draw = ImageDraw.Draw(img)

    top_rgb, bot_rgb = SKY_PALETTES[scene.time_of_day]
    horizon_y = int(height * 0.55)

    # Sky gradient
    for y in range(horizon_y):
        t = y / max(1, horizon_y)
        c = tuple(int(top_rgb[i] * (1 - t) + bot_rgb[i] * t) for i in range(3))
        draw.line([(0, y), (width, y)], fill=c)
    draw.rectangle([0, horizon_y, width, height], fill=(68, 155, 74))

    faces: list[Face3D] = []

    # 3D Ground, road, and dashed lines (drawn as z-slices so road never gets occluded by grass)
    for dz in range(-6, 34, 4):
        faces.extend(make_box((-12.0, -0.25, float(dz)), (17.5, 0.5, 4.0), (74, 165, 80), outline=False))
        faces.extend(make_box((12.0, -0.25, float(dz)), (17.5, 0.5, 4.0), (74, 165, 80), outline=False))
        faces.extend(make_box((0.0, -0.24, float(dz)), (6.5, 0.52, 4.0), (65, 70, 80), outline=False))
        faces.extend(make_box((0.0, -0.21, float(dz)), (0.28, 0.54, 1.8), (245, 220, 95), outline=False))

    # 3D Buildings with roofs and windows
    win_color = (255, 240, 140) if scene.time_of_day == "night" else (185, 230, 255)
    for b in buildings:
        faces.extend(make_box((b.x, b.height * 0.5, b.z), (b.width, b.height, b.depth), b.color))
        faces.extend(make_box((b.x, b.height + 0.35, b.z), (b.width + 0.5, 0.7, b.depth + 0.5), b.roof_color))
        # Street-facing windows
        face_x = b.x - math.copysign(b.width * 0.5 + 0.04, b.x)
        for wy in (1.8, 3.6):
            if wy + 0.6 < b.height:
                faces.extend(make_box((face_x, wy, b.z - 0.8), (0.08, 0.85, 0.85), win_color))
                faces.extend(make_box((face_x, wy, b.z + 0.8), (0.08, 0.85, 0.85), win_color))

    # 3D Blocky Trees
    for tx, tz in ((-4.6, 2.0), (4.6, 6.0), (-4.6, 11.0), (4.6, 15.5)):
        faces.extend(make_box((tx, 1.1, tz), (0.65, 2.2, 0.65), (125, 82, 48)))
        faces.extend(make_box((tx, 2.9, tz), (2.2, 1.9, 2.2), (55, 155, 65)))

    # 3D Clouds
    for cx, cz in ((-7.0, 18.0), (6.5, 24.0), (0.0, 30.0)):
        faces.extend(make_box((cx + progress * 2.0, 11.5, cz), (4.5, 1.1, 2.2), (245, 248, 255), outline=False))

    # 3D Articulated Roblox R6 Characters facing the camera
    hero_z = 4.6 + progress * 2.0
    add_3d_character(
        faces,
        pos=(-1.25, 0.0, hero_z),
        yaw=math.pi - 0.28,
        phase=progress * math.pi * 2,
        action=scene.action,
        shirt_color=hero_shirt,
        hair_color=(95, 52, 26),
        stripe_color=(245, 210, 65),
    )
    add_3d_character(
        faces,
        pos=(1.35, 0.0, 7.2 - progress * 0.8),
        yaw=math.pi + 0.25,
        phase=progress * math.pi * 2 + 1.0,
        action="wave",
        shirt_color=costar_shirt,
        hair_color=(35, 35, 45),
    )

    # Orbiting / tracking 3D camera
    cam_x = math.sin(scene.camera_pan * 0.9 + progress * 0.6) * 2.2
    cam_z = -3.2 + progress * 2.8
    cam_yaw = -cam_x * 0.08
    render_3d_scene(
        faces,
        cam_pos=(cam_x, 2.7, cam_z),
        cam_yaw=cam_yaw,
        cam_pitch=-0.09,
        fov_deg=55.0,
        img=img,
    )

    # Chunky outlined caption (9:16 Shorts style, wrapped to fit width)
    font_size = max(22, int(width * 0.042))
    try:
        font = ImageFont.truetype("arialbd.ttf", font_size)
    except Exception:
        font = ImageFont.load_default()

    words = scene.caption.upper().split()
    lines: list[str] = []
    cur = ""
    stroke_w = max(2, font_size // 9)
    for w_tok in words:
        cand = f"{cur} {w_tok}".strip()
        if draw.textbbox((0, 0), cand, font=font, stroke_width=stroke_w)[2] <= width - 36:
            cur = cand
        else:
            if cur:
                lines.append(cur)
            cur = w_tok
    if cur:
        lines.append(cur)

    ty = int(height * 0.76)
    for line in lines[:3]:
        bbox = draw.textbbox((0, 0), line, font=font, stroke_width=stroke_w)
        tw = bbox[2] - bbox[0]
        tx = max(16, (width - tw) // 2 - bbox[0])
        draw.text((tx, ty), line, fill=(255, 235, 55), font=font, stroke_width=stroke_w, stroke_fill=(0, 0, 0))
        ty += int(font_size * 1.25)

    return img
