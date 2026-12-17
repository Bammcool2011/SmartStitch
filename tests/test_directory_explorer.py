import os
import tempfile
import unittest

from PIL import Image

from smartstitch.core.services import DirectoryExplorer
from smartstitch.core.utils.errors import DirectoryException


class DirectoryExplorerTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = self._tmp.name
        self.input = os.path.join(self.root, "raw")
        os.makedirs(os.path.join(self.input, "chapter 1"))
        Image.new("RGB", (10, 10)).save(os.path.join(self.input, "chapter 1", "01.png"))

    def tearDown(self):
        self._tmp.cleanup()

    def test_output_argument_is_used(self):
        out = os.path.join(self.root, "custom out")
        main = DirectoryExplorer().get_main_directory(self.input, output=out)
        self.assertEqual(main.output_path, out)

    def test_empty_output_falls_back_to_default_suffix(self):
        main = DirectoryExplorer().get_main_directory(self.input, output="")
        self.assertEqual(main.output_path, self.input + " [stitched]")

    def test_output_folder_inside_input_is_not_scanned_as_input(self):
        out = os.path.join(self.input, "out")
        os.makedirs(out)
        Image.new("RGB", (10, 10)).save(os.path.join(out, "old.png"))
        dirs = DirectoryExplorer().run(input=self.input, output=out)
        self.assertEqual(
            [d.input_path for d in dirs], [os.path.join(self.input, "chapter 1")]
        )

    def test_output_same_as_input_is_rejected(self):
        explorer = DirectoryExplorer()
        with self.assertRaises(DirectoryException):
            explorer.get_main_directory(self.input, output=self.input)

    @unittest.skipUnless(os.name == "nt", "case-insensitive paths are Windows-only")
    def test_output_same_as_input_with_other_case_is_rejected(self):
        explorer = DirectoryExplorer()
        with self.assertRaises(DirectoryException):
            explorer.get_main_directory(self.input, output=self.input.upper())

    @unittest.skipUnless(os.name == "nt", "case-insensitive paths are Windows-only")
    def test_output_inside_input_with_other_case_is_not_scanned(self):
        out = os.path.join(self.input, "out")
        os.makedirs(out)
        Image.new("RGB", (10, 10)).save(os.path.join(out, "old.png"))
        dirs = DirectoryExplorer().run(
            input=self.input, output=os.path.join(self.input, "OUT")
        )
        self.assertEqual(
            [d.input_path for d in dirs], [os.path.join(self.input, "chapter 1")]
        )

    @unittest.skipUnless(os.name == "nt", "folder junctions are Windows-only")
    def test_output_junction_to_input_is_rejected(self):
        import _winapi

        link = os.path.join(self.root, "link to raw")
        _winapi.CreateJunction(self.input, link)
        with self.assertRaises(DirectoryException):
            DirectoryExplorer().get_main_directory(self.input, output=link)

    @unittest.skipUnless(os.name == "nt", "folder junctions are Windows-only")
    def test_junction_to_output_inside_input_is_not_scanned(self):
        import _winapi

        out = os.path.join(self.input, "out")
        os.makedirs(out)
        Image.new("RGB", (10, 10)).save(os.path.join(out, "old.png"))
        _winapi.CreateJunction(out, os.path.join(self.input, "linked out"))
        dirs = DirectoryExplorer().run(input=self.input, output=out)
        self.assertEqual(
            [d.input_path for d in dirs], [os.path.join(self.input, "chapter 1")]
        )

    @unittest.skipUnless(os.name == "nt", "folder junctions are Windows-only")
    def test_junction_loop_in_input_does_not_duplicate_directories(self):
        import _winapi

        _winapi.CreateJunction(self.input, os.path.join(self.input, "loop"))
        dirs = DirectoryExplorer().run(input=self.input)
        self.assertEqual(
            [d.input_path for d in dirs], [os.path.join(self.input, "chapter 1")]
        )

    @unittest.skipUnless(os.name == "nt", "folder junctions are Windows-only")
    def test_junction_to_already_walked_subfolder_is_skipped(self):
        import _winapi

        chapter = os.path.join(self.input, "chapter 1")
        _winapi.CreateJunction(chapter, os.path.join(self.input, "chapter 1 copy"))
        dirs = DirectoryExplorer().run(input=self.input)
        self.assertEqual([d.input_path for d in dirs], [chapter])

    @unittest.skipUnless(os.name == "nt", "folder junctions are Windows-only")
    def test_junction_to_input_parent_does_not_scan_siblings(self):
        import _winapi

        sibling = os.path.join(self.root, "other series")
        os.makedirs(sibling)
        Image.new("RGB", (10, 10)).save(os.path.join(sibling, "01.png"))
        _winapi.CreateJunction(self.root, os.path.join(self.input, "all"))
        dirs = DirectoryExplorer().run(input=self.input)
        self.assertEqual(
            [d.input_path for d in dirs], [os.path.join(self.input, "chapter 1")]
        )

    @unittest.skipUnless(os.name == "nt", "folder junctions are Windows-only")
    def test_junction_to_real_parent_when_input_is_opened_through_junction(self):
        import _winapi

        real_raw = os.path.join(self.root, "real", "raw")
        os.makedirs(os.path.join(real_raw, "chapter 1"))
        Image.new("RGB", (10, 10)).save(os.path.join(real_raw, "chapter 1", "01.png"))
        sibling = os.path.join(self.root, "real", "other series")
        os.makedirs(sibling)
        Image.new("RGB", (10, 10)).save(os.path.join(sibling, "01.png"))
        _winapi.CreateJunction(
            os.path.join(self.root, "real"), os.path.join(real_raw, "up")
        )
        link = os.path.join(self.root, "rawlink")
        _winapi.CreateJunction(real_raw, link)
        dirs = DirectoryExplorer().run(input=link)
        self.assertEqual(
            [d.input_path for d in dirs], [os.path.join(link, "chapter 1")]
        )

    @unittest.skipUnless(os.name == "nt", "folder junctions are Windows-only")
    def test_alias_sorting_before_real_folder_keeps_real_folder(self):
        import _winapi

        chapter = os.path.join(self.input, "chapter 1")
        _winapi.CreateJunction(chapter, os.path.join(self.input, "aa alias"))
        dirs = DirectoryExplorer().run(input=self.input)
        self.assertEqual([d.input_path for d in dirs], [chapter])

    @unittest.skipUnless(os.name == "nt", "folder junctions are Windows-only")
    def test_link_in_earlier_branch_does_not_shadow_real_folder(self):
        import _winapi

        nested = os.path.join(self.input, "z", "nested")
        os.makedirs(nested)
        Image.new("RGB", (10, 10)).save(os.path.join(nested, "01.png"))
        deep = os.path.join(self.input, "a", "deep")
        os.makedirs(deep)
        _winapi.CreateJunction(nested, os.path.join(deep, "alias"))
        dirs = DirectoryExplorer().run(input=self.input)
        self.assertEqual(
            {d.input_path for d in dirs},
            {os.path.join(self.input, "chapter 1"), nested},
        )

    @unittest.skipUnless(os.name == "nt", "folder junctions are Windows-only")
    def test_junction_to_external_folder_is_still_scanned(self):
        import _winapi

        external = os.path.join(self.root, "external series")
        os.makedirs(external)
        Image.new("RGB", (10, 10)).save(os.path.join(external, "01.png"))
        _winapi.CreateJunction(external, os.path.join(self.input, "ext"))
        dirs = DirectoryExplorer().run(input=self.input)
        self.assertIn(os.path.join(self.input, "ext"), {d.input_path for d in dirs})


if __name__ == "__main__":
    unittest.main()
