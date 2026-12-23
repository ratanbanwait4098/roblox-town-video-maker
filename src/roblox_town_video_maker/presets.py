"""Built-in Town & Character presets inspired by the Roblox Town Cast Sheet."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class TownPreset:
    """Visual & story preset for a Roblox-style town and its characters."""

    name: str
    description: str
    time_of_day: str  # "day", "sunset", "night"
    hero_shirt: tuple[int, int, int]
    costar_shirt: tuple[int, int, int]
    building_palette: tuple[tuple[int, int, int], ...]
    default_action: str  # "walk", "wave", "jump"


TOWN_PRESETS: dict[str, TownPreset] = {
    "siren-town": TownPreset(
        name="siren-town",
        description="Red-lit dusk street where you shouldn't be outside when the siren goes off",
        time_of_day="sunset",
        hero_shirt=(45, 70, 115),
        costar_shirt=(225, 200, 120),
        building_palette=((145, 60, 55), (110, 55, 65), (175, 85, 60)),
        default_action="walk",
    ),
    "portal-town": TownPreset(
        name="portal-town",
        description="Sunny cobblestone town with a glowing purple portal",
        time_of_day="day",
        hero_shirt=(175, 65, 55),
        costar_shirt=(160, 115, 70),
        building_palette=((215, 165, 110), (195, 125, 85), (135, 165, 210)),
        default_action="wave",
    ),
    "sandman-town": TownPreset(
        name="sandman-town",
        description="Snowy night town with a glowing clock tower",
        time_of_day="night",
        hero_shirt=(35, 35, 45),
        costar_shirt=(135, 75, 175),
        building_palette=((75, 90, 145), (95, 85, 130), (135, 105, 85)),
        default_action="walk",
    ),
    "red-button-town": TownPreset(
        name="red-button-town",
        description="Night plaza with a mysterious red & green button desk",
        time_of_day="night",
        hero_shirt=(55, 125, 85),
        costar_shirt=(205, 75, 65),
        building_palette=((70, 80, 95), (110, 85, 70), (65, 100, 110)),
        default_action="jump",
    ),
    "never-blink-town": TownPreset(
        name="never-blink-town",
        description="Bright suburban town with colorful houses and a clock tower",
        time_of_day="day",
        hero_shirt=(235, 195, 55),
        costar_shirt=(140, 105, 75),
        building_palette=((220, 85, 85), (85, 165, 235), (240, 195, 75), (95, 195, 125)),
        default_action="wave",
    ),
    "huss-town": TownPreset(
        name="huss-town",
        description="Sunny city street & stadium where every name mention earns $1",
        time_of_day="day",
        hero_shirt=(215, 45, 45),
        costar_shirt=(125, 75, 200),
        building_palette=((215, 90, 75), (85, 145, 225), (235, 200, 80)),
        default_action="jump",
    ),
    "untouchable-town": TownPreset(
        name="untouchable-town",
        description="Quiet suburban road with power lines and giant shadow creatures",
        time_of_day="day",
        hero_shirt=(235, 200, 45),
        costar_shirt=(185, 130, 155),
        building_palette=((185, 170, 145), (155, 165, 175), (195, 155, 125)),
        default_action="walk",
    ),
    "seek-hide-town": TownPreset(
        name="seek-hide-town",
        description="Misty town yard and cornfield hide-and-seek",
        time_of_day="sunset",
        hero_shirt=(50, 75, 195),
        costar_shirt=(195, 65, 65),
        building_palette=((130, 120, 110), (155, 105, 85), (95, 110, 125)),
        default_action="walk",
    ),
    "forget-12-town": TownPreset(
        name="forget-12-town",
        description="Colorful neighborhood where kids forget everything at age 12",
        time_of_day="day",
        hero_shirt=(240, 185, 50),
        costar_shirt=(60, 135, 210),
        building_palette=((225, 95, 95), (95, 180, 235), (245, 205, 85)),
        default_action="wave",
    ),
}


def get_preset(name: str | None) -> TownPreset | None:
    """Return a TownPreset by name (case-insensitive), or None."""
    if not name:
        return None
    return TOWN_PRESETS.get(name.strip().lower())
