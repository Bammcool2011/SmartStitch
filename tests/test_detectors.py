import unittest

from PIL import Image

from smartstitch.core.detectors import DirectSlicingDetector, PixelComparisonDetector


class DirectSlicingDetectorTest(unittest.TestCase):
    def test_slices_at_fixed_intervals(self):
        img = Image.new("RGB", (10, 500))
        points = DirectSlicingDetector().run(img, 200)
        self.assertEqual(points, [0, 200, 400, 499])


class PixelComparisonDetectorTest(unittest.TestCase):
    def test_slice_point_moves_away_from_busy_rows(self):
        img = Image.new("L", (10, 300), 255)
        pixels = img.load()
        for y in range(145, 156):
            for x in range(10):
                pixels[x, y] = 0 if x % 2 else 255
        points = PixelComparisonDetector().run(
            img, 150, sensitivity=90, ignorable_pixels=0, scan_step=5
        )
        self.assertEqual(points, [0, 140, 290, 299])


if __name__ == "__main__":
    unittest.main()
