"""Exercise the shot registry and camera paths without importing Blender."""

import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools.mc3d.previs_shots import SHOTS, camera_at  # noqa: E402


class PrevisShotsTest(unittest.TestCase):
    def test_registry_and_stills(self):
        self.assertEqual({key: shot["frame_end"] for key, shot in SHOTS.items()}, {
            "B-S1": 108, "B-S2": 96, "B-S3a": 108, "B-S3b": 108, "B-S3c": 108,
        })
        for shot in SHOTS.values():
            self.assertEqual(shot["stills"], (1, 34, 61, shot["frame_end"]))

    def test_camera_endpoints(self):
        cameras = {
            "B-S1": (40.0, (0.95, -4.95, 1.19), (0.62, -4.55, 1.21)),
            "B-S2": (45.0, (-1.70, -4.2, 1.35), (0.0, -4.2, 1.35)),
            "B-S3a": (35.0, (0.0, -5.2, 1.6), (0.0, -5.2, 1.6)),
            "B-S3b": (50.0, (0.0, -4.8, 1.25), (0.0, -4.8, 1.25)),
            "B-S3c": (24.0, (0.2, -3.4, 0.6), (0.2, -3.4, 0.6)),
        }
        for shot_id, (lens, start, end) in cameras.items():
            for frame, location in ((1, start), (SHOTS[shot_id]["frame_end"], end)):
                with self.subTest(shot=shot_id, frame=frame):
                    camera = camera_at(shot_id, frame, (-1.70, 0.55))
                    self.assertEqual(camera["lens"], lens)
                    self.assertEqual(camera["location"], location)
                    self.assertTrue(all(map(math.isfinite, (*location, *camera["target"], lens))))

    def test_dolly_is_linear(self):
        start = camera_at("B-S1", 1, (0, 0))["location"]
        end = camera_at("B-S1", 108, (0, 0))["location"]
        middle = camera_at("B-S1", 34, (0, 0))["location"]
        for a, b, value in zip(start, end, middle):
            self.assertAlmostEqual(value, a + (b - a) * 33 / 107)

    def test_tracking_moves_linearly_and_holds(self):
        xs = [camera_at("B-S2", frame, (0, 0))["location"][0] for frame in range(1, 97)]
        self.assertEqual(xs[:13], [-1.70] * 13)
        for index in range(13, 61):
            self.assertAlmostEqual(xs[index] - xs[index - 1], 1.70 / 48)
        self.assertEqual(xs[60:], [0.0] * 36)

    def test_targets(self):
        for shot_id, shot in SHOTS.items():
            for frame, (x, y) in ((1, (-1.70, 0.55)), (shot["frame_end"], (0, 0))):
                with self.subTest(shot=shot_id, frame=frame):
                    target = (0.0, 0.0, 1.0)
                    if shot_id == "B-S1":
                        target = (0.02, 0.05, 1.0)
                    elif shot_id == "B-S2":
                        target = (x, y, 0.88)
                    elif shot_id == "B-S3b":
                        target = (-0.85, 0.27, 0.9)
                    self.assertEqual(camera_at(shot_id, frame, (x, y))["target"], target)

    def test_out_of_range_frames(self):
        for shot_id, shot in SHOTS.items():
            for frame in (0, shot["frame_end"] + 1, math.nan, math.inf):
                with self.subTest(shot=shot_id, frame=frame), self.assertRaises(ValueError):
                    camera_at(shot_id, frame, (0, 0))

    def test_nonfinite_tracking_target(self):
        for root in ((math.nan, 0), (0, math.inf)):
            with self.subTest(root=root), self.assertRaises(ValueError):
                camera_at("B-S2", 1, root)


if __name__ == "__main__":
    unittest.main()
