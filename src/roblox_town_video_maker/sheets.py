"""Step 4 Cast & Town Sheet and Step 5 Storyboard Sheet generators."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from .presets import TownPreset
from .renderer import build_town_layout, render_frame
from .storyboard import Scene


def _load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    names = ("arialbd.ttf", "arial.ttf") if bold else ("arial.ttf", "arialbd.ttf")
    for name in names:
        try:
            return ImageFont.truetype(name, size)
        except Exception:
            continue
    return ImageFont.load_default()


def save_cast_sheet(
    scenes: list[Scene],
    output_path: Path,
    preset: TownPreset | None = None,
    seed: int = 42,
) -> Path:
    """Generate Step 4 Cast & Town Preview Sheet for user approval."""
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    buildings = build_town_layout(seed=seed, palette=preset.building_palette if preset else None)
    hero_shirt = preset.hero_shirt if preset else (230, 65, 65)
    costar_shirt = preset.costar_shirt if preset else (65, 160, 240)
    town_name = preset.name if preset else "custom-town"
    town_desc = preset.description if preset else "Procedural Roblox-style town"

    sample_scene = scenes[0] if scenes else Scene("Preview", "Town & Cast Preview", "day", "walk", 0.0)
    town_frame = render_frame(
        sample_scene, 0.25, 540, 960, buildings, hero_shirt=hero_shirt, costar_shirt=costar_shirt
    )
    hero_frame = render_frame(
        Scene("Hero", "Main Character", sample_scene.time_of_day, "wave", 0.0),
        0.5,
        540,
        960,
        buildings,
        hero_shirt=hero_shirt,
        costar_shirt=costar_shirt,
    )

    pad = 24
    header_h = 100
    card_w, card_h = 420, 746
    w = 2 * card_w + 3 * pad
    h = header_h + card_h + 70

    sheet = Image.new("RGB", (w, h), (16, 18, 24))
    draw = ImageDraw.Draw(sheet)
    f_title = _load_font(28, bold=True)
    f_sub = _load_font(17)
    f_label = _load_font(20, bold=True)

    draw.rectangle([0, 0, w, header_h], fill=(26, 30, 42))
    draw.text((24, 18), f"STEP 4: CAST & TOWN SHEET ({town_name})", fill=(255, 215, 70), font=f_title)
    draw.text((24, 58), town_desc[:95], fill=(200, 210, 230), font=f_sub)

    for idx, (label, img) in enumerate([("SELECTED TOWN", town_frame), ("SELECTED CHARACTERS", hero_frame)]):
        x = pad + idx * (card_w + pad)
        y = header_h + 16
        resized = img.resize((card_w, card_h), Image.Resampling.LANCZOS)
        sheet.paste(resized, (x, y))
        draw.rectangle([x, y, x + card_w, y + card_h], outline=(95, 110, 145), width=2)
        draw.text((x + 8, y + card_h + 10), label, fill=(255, 225, 110), font=f_label)

    sheet.save(output_path)
    return output_path


def save_storyboard_sheet(
    scenes: list[Scene],
    output_path: Path,
    preset: TownPreset | None = None,
    seed: int = 42,
) -> Path:
    """Generate Step 5 Storyboard Sheet showing every frame with its script below it."""
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    buildings = build_town_layout(seed=seed, palette=preset.building_palette if preset else None)
    hero_shirt = preset.hero_shirt if preset else (230, 65, 65)
    costar_shirt = preset.costar_shirt if preset else (65, 160, 240)

    cols = min(4, max(1, len(scenes)))
    rows = (len(scenes) + cols - 1) // cols
    card_w, card_h = 300, 533
    script_h = 84
    pad = 20
    header_h = 90

    w = cols * card_w + (cols + 1) * pad
    h = header_h + rows * (card_h + script_h + pad) + pad

    sheet = Image.new("RGB", (w, h), (16, 18, 24))
    draw = ImageDraw.Draw(sheet)
    f_title = _load_font(28, bold=True)
    f_sub = _load_font(17)
    f_frame = _load_font(16, bold=True)
    f_script = _load_font(15)

    draw.rectangle([0, 0, w, header_h], fill=(26, 30, 42))
    draw.text((24, 16), "STEP 5: STORYBOARD APPROVAL SHEET", fill=(255, 215, 70), font=f_title)
    draw.text((24, 54), f"{len(scenes)} frames in sequence — review each frame & script before rendering", fill=(200, 210, 230), font=f_sub)

    for idx, scene in enumerate(scenes):
        r, c = divmod(idx, cols)
        x = pad + c * (card_w + pad)
        y = header_h + pad + r * (card_h + script_h + pad)

        frame_img = render_frame(
            scene, 0.5, 540, 960, buildings, hero_shirt=hero_shirt, costar_shirt=costar_shirt
        ).resize((card_w, card_h), Image.Resampling.LANCZOS)

        sheet.paste(frame_img, (x, y))
        draw.rectangle([x, y + card_h, x + card_w, y + card_h + script_h], fill=(24, 27, 36), outline=(85, 95, 125), width=2)
        draw.rectangle([x, y, x + card_w, y + card_h], outline=(85, 95, 125), width=2)

        draw.text((x + 10, y + card_h + 8), f"Frame {idx + 1} ({scene.time_of_day}, {scene.action})", fill=(255, 215, 70), font=f_frame)
        # Wrap script cleanly into 2 lines
        text = scene.caption
        line1, line2 = text[:34], text[34:68]
        draw.text((x + 10, y + card_h + 32), line1, fill=(240, 244, 250), font=f_script)
        if line2:
            draw.text((x + 10, y + card_h + 52), line2, fill=(240, 244, 250), font=f_script)

    sheet.save(output_path)
    return output_path
