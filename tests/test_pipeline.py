"""Basic tests for storyboard generation and blocky frame rendering."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from roblox_town_video_maker.presets import TOWN_PRESETS, get_preset
from roblox_town_video_maker.renderer import build_town_layout, render_frame
from roblox_town_video_maker.storyboard import generate_storyboard


class PipelineTests(unittest.TestCase):
    def test_storyboard_count(self) -> None:
        scenes = generate_storyboard("Pizza delivery in Blocky Town", num_scenes=3, seed=7)
        self.assertEqual(len(scenes), 3)
        self.assertTrue(all(s.caption for s in scenes))

    def test_render_frame_size(self) -> None:
        scenes = generate_storyboard("Sunset skatepark", num_scenes=1, seed=1)
        buildings = build_town_layout(seed=1)
        img = render_frame(scenes[0], progress=0.5, width=640, height=360, buildings=buildings)
        self.assertEqual(img.size, (640, 360))

    def test_presets_available(self) -> None:
        self.assertGreaterEqual(len(TOWN_PRESETS), 9)
        preset = get_preset("siren-town")
        self.assertIsNotNone(preset)
        assert preset is not None
        buildings = build_town_layout(seed=2, palette=preset.building_palette)
        self.assertTrue(len(buildings) > 0)


if __name__ == "__main__":
    unittest.main()
