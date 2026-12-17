import argparse
import unittest

from PIL import Image

from smartstitch.console.launcher import non_negative_int, positive_int
from smartstitch.core.services import ImageManipulator
from smartstitch.core.utils.constants import WIDTH_ENFORCEMENT


class ConsoleArgTypesTest(unittest.TestCase):
    def test_zero_ignorable_pixels_is_accepted(self):
        self.assertEqual(non_negative_int("0"), 0)

    def test_negative_ignorable_pixels_is_rejected(self):
        with self.assertRaises(argparse.ArgumentTypeError):
            non_negative_int("-1")

    def test_positive_int_rejects_zero(self):
        with self.assertRaises(argparse.ArgumentTypeError):
            positive_int("0")


class ResizeTest(unittest.TestCase):
    def test_very_wide_image_is_not_dropped(self):
        img = Image.new("RGB", (1000, 1))
        resized = ImageManipulator().resize([img], WIDTH_ENFORCEMENT.MANUAL, 10)
        self.assertEqual(len(resized), 1)
        self.assertEqual(resized[0].size, (10, 1))


if __name__ == "__main__":
    unittest.main()
