import unittest

from smartstitch.gui.stylesheet import load_styling


class StylesheetTest(unittest.TestCase):
    def test_checkbox_icon_url_is_absolute(self):
        sheet = load_styling()
        self.assertNotIn("url(./assets/CheckboxHighlight.svg)", sheet)
        self.assertIn("CheckboxHighlight.svg", sheet)
        self.assertIn("file:///", sheet)


if __name__ == "__main__":
    unittest.main()
