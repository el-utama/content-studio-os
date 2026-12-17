import json
from pathlib import Path
import tempfile
import unittest
from xml.etree import ElementTree

from engine.design.carousel import export_carousel
from engine.design.svg import scene_svg
from engine.design.tokens import DARK, LIGHT, contrast
from engine.motion.animation import animation_js
from engine.motion.timeline import timeline
from engine.production.canva import prepare_canva
from engine.production.hyperframes import build_source

ROOT = Path(__file__).resolve().parents[2]


def fixture(kind):
    return json.loads((ROOT / f"tests/fixtures/m3/{kind}.json").read_text("utf-8"))


class ProductionTests(unittest.TestCase):
    def test_palette_contrast(self):
        for theme in (LIGHT, DARK):
            for color in (theme.foreground, theme.muted, theme.accent):
                self.assertGreaterEqual(contrast(theme.background, color), 4.5)

    def test_svg_pages_and_escaping(self):
        scenes = fixture("carousel")["scenes"]
        scenes[0]["headline"] = "A < B & C"
        scenes[0]["accents"] = ["B"]
        svg = scene_svg(scenes[0], 0, len(scenes))
        ElementTree.fromstring(svg)
        self.assertIn("&lt;", svg)
        with tempfile.TemporaryDirectory() as folder:
            pages = export_carousel(scenes, Path(folder))
            self.assertEqual(len(pages), 8)
            self.assertTrue((Path(folder) / "index.html").exists())

    def test_overflow_is_rejected(self):
        scene = fixture("carousel")["scenes"][0]
        scene["headline"] = "W" * 100
        with self.assertRaises(ValueError):
            scene_svg(scene, 0, 1)

    def test_timeline_and_cues(self):
        scenes = fixture("video")["scenes"]
        segments = timeline(scenes)
        self.assertEqual(segments[-1].end, 72)
        self.assertIn("strokeDashoffset", animation_js(segments))
        cues = {s["id"]: [{"word": w, "start": i * 0.3, "end": i * 0.3 + 0.2}
                         for i, w in enumerate(s["headline"].split())] for s in scenes}
        self.assertTrue(timeline(scenes, cues)[0].cues)
        cues["s1"][0]["end"] = 99
        with self.assertRaises(ValueError):
            timeline(scenes, cues)
        scenes[1]["start"] = 8
        with self.assertRaises(ValueError):
            timeline(scenes)

    def test_canva_is_opt_in(self):
        scenes = fixture("carousel")["scenes"]
        with tempfile.TemporaryDirectory() as folder:
            dest = Path(folder) / "handoff"
            with self.assertRaises(PermissionError):
                prepare_canva(scenes, dest, explicit_request=False)
            self.assertFalse(dest.exists())
            result = prepare_canva(scenes, dest, explicit_request=True)
            self.assertEqual(result["status"], "awaiting_authorized_connection")

    def test_audio_requires_cues(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(ValueError):
                build_source(fixture("video"), Path(folder) / "source", cues={})
