"""Basic tests for storyboard generation and blocky frame rendering."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import tempfile
from roblox_town_video_maker.presets import TOWN_PRESETS, get_preset
from roblox_town_video_maker.renderer import build_town_layout, render_frame
from roblox_town_video_maker.sheets import save_cast_sheet, save_storyboard_sheet
from roblox_town_video_maker.storyboard import generate_storyboard


class PipelineTests(unittest.TestCase):
    def test_storyboard_count(self) -> None:
        scenes = generate_storyboard("Pizza delivery in Blocky Town", num_scenes=3, seed=7)
        self.assertEqual(len(scenes), 3)
        self.assertTrue(all(s.caption for s in scenes))

    def test_render_frame_size(self) -> None:
        scenes = generate_storyboard("Sunset skatepark", num_scenes=1, seed=1)
        buildings = build_town_layout(seed=1)
        img = render_frame(scenes[0], progress=0.5, width=540, height=960, buildings=buildings)
        self.assertEqual(img.size, (540, 960))

    def test_presets_available(self) -> None:
        self.assertGreaterEqual(len(TOWN_PRESETS), 9)
        preset = get_preset("siren-town")
        self.assertIsNotNone(preset)
        assert preset is not None
        buildings = build_town_layout(seed=2, palette=preset.building_palette)
        self.assertTrue(len(buildings) > 0)

    def test_cast_and_storyboard_sheets(self) -> None:
        scenes = generate_storyboard("Cricket town mystery", num_scenes=3, seed=5)
        with tempfile.TemporaryDirectory() as tmp:
            cast_p = save_cast_sheet(scenes, Path(tmp) / "cast.png", preset=get_preset("huss-town"))
            sb_p = save_storyboard_sheet(scenes, Path(tmp) / "sb.png", preset=get_preset("huss-town"))
            self.assertTrue(cast_p.exists() and cast_p.stat().st_size > 1000)
            self.assertTrue(sb_p.exists() and sb_p.stat().st_size > 1000)


if __name__ == "__main__":
    unittest.main()
