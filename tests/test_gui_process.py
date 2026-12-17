import os
import tempfile
import unittest

from PIL import Image

from smartstitch.gui.process import GuiStitchProcess


class GuiStitchProcessOutputPathTest(unittest.TestCase):
    def setUp(self):
        self._cwd = os.getcwd()
        self._tmp = tempfile.TemporaryDirectory()
        self.root = self._tmp.name
        os.chdir(self.root)  # SettingsHandler writes to __settings__ in the cwd
        self.input = os.path.join(self.root, "raw")
        os.makedirs(self.input)
        for index in range(2):
            Image.new("RGB", (20, 30), (index * 100, 50, 50)).save(
                os.path.join(self.input, "{:02d}.png".format(index))
            )

    def tearDown(self):
        os.chdir(self._cwd)
        self._tmp.cleanup()

    def test_output_field_is_honoured(self):
        out = os.path.join(self.root, "custom out")
        GuiStitchProcess().run_with_error_msgs(
            input_path=self.input,
            output_path=out,
            status_func=lambda *_: None,
            console_func=lambda *_: None,
        )
        self.assertEqual(os.listdir(out), ["01.png"])
        self.assertFalse(os.path.exists(self.input + " [stitched]"))

    def test_empty_output_falls_back_to_default_suffix(self):
        GuiStitchProcess().run_with_error_msgs(
            input_path=self.input,
            output_path="",
            status_func=lambda *_: None,
            console_func=lambda *_: None,
        )
        self.assertEqual(os.listdir(self.input + " [stitched]"), ["01.png"])

    def test_output_equal_to_input_is_rejected_without_touching_raws(self):
        raws_before = {
            name: open(os.path.join(self.input, name), "rb").read()
            for name in os.listdir(self.input)
        }
        messages = []
        with self.assertRaises(Exception) as caught:
            GuiStitchProcess().run_with_error_msgs(
                input_path=self.input,
                output_path=self.input,
                status_func=lambda _pct, msg: messages.append(msg),
                console_func=lambda *_: None,
            )
        self.assertIn("can not be the same", str(caught.exception))
        self.assertTrue(any("Idle - " in m for m in messages))
        raws_after = {
            name: open(os.path.join(self.input, name), "rb").read()
            for name in os.listdir(self.input)
        }
        self.assertEqual(raws_after, raws_before)


if __name__ == "__main__":
    unittest.main()
