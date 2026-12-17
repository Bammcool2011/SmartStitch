import os

from natsort import natsorted

from smartstitch.core.models import WorkDirectory
from smartstitch.core.services.global_logger import logFunc
from smartstitch.core.utils.constants import (
    OUTPUT_SUFFIX,
    POSTPROCESS_SUFFIX,
    SUPPORTED_IMG_TYPES,
)
from smartstitch.core.utils.errors import DirectoryException


def _same_folder(path_a: str, path_b: str) -> bool:
    """True when both paths point at the same folder (links and case included)."""
    try:
        if os.path.exists(path_a) and os.path.exists(path_b):
            return os.path.samefile(path_a, path_b)
    except OSError:
        pass
    return os.path.normcase(os.path.realpath(path_a)) == os.path.normcase(
        os.path.realpath(path_b)
    )


class DirectoryExplorer:
    def run(self, input, **kwargs):
        main_directory = self.get_main_directory(input, **kwargs)
        working_directories = self.explore_directories(main_directory)
        return working_directories

    @logFunc(inclass=True)
    def get_main_directory(self, input: str, **kwargs: str) -> WorkDirectory:
        """Gets the main working directory for a given input path"""
        if not input:
            raise DirectoryException("Missing Input Directory")
        input_path = os.path.abspath(input)
        output_path = kwargs.get('output') or (input_path + OUTPUT_SUFFIX)
        postprocess_path = kwargs.get('postprocess') or (
            input_path + POSTPROCESS_SUFFIX
        )
        if _same_folder(output_path, input_path):
            raise DirectoryException(
                "Output folder can not be the same as the input folder"
            )
        return WorkDirectory(input_path, output_path, postprocess_path)

    @logFunc(inclass=True)
    def explore_directories(self, main_directory: WorkDirectory) -> list[WorkDirectory]:
        """Gets all the possible working directories from main paths"""
        work_directories = []
        seen_folders = set()
        for root_path in (
            main_directory.input_path,
            os.path.realpath(main_directory.input_path),
        ):
            folder = root_path
            while True:
                # Seed with the input and its ancestors (both the typed path and
                # the resolved path), so a junction to any of them is pruned
                # instead of walking folders outside the input.
                seen_folders.add(os.path.normcase(os.path.realpath(folder)))
                parent = os.path.dirname(folder)
                if parent == folder:
                    break
                folder = parent

        def is_new_folder(path: str) -> bool:
            real = os.path.normcase(os.path.realpath(path))
            if real in seen_folders:
                return False
            seen_folders.add(real)
            return True

        def is_link(path: str) -> bool:
            parent_real = os.path.realpath(os.path.dirname(path))
            expected = os.path.join(parent_real, os.path.basename(path))
            return os.path.normcase(expected) != os.path.normcase(
                os.path.realpath(path)
            )

        for dir_root, folders, files in os.walk(
            main_directory.input_path, topdown=True
        ):
            # The output tree may live inside the input tree (e.g. a re-run):
            # never treat stitched output files as raws.
            # Also skip links/junctions that point at a folder already walked
            # (or an ancestor of the input) and prefer real folders over links
            # when both point at the same place, so the real folder keeps its
            # name in the output tree.
            folders[:] = sorted(
                folders, key=lambda name: is_link(os.path.join(dir_root, name))
            )
            folders[:] = [
                folder
                for folder in folders
                if not _same_folder(
                    os.path.join(dir_root, folder), main_directory.output_path
                )
                and is_new_folder(os.path.join(dir_root, folder))
            ]
            img_files = []
            for file in files:
                if file.lower().endswith(SUPPORTED_IMG_TYPES):
                    img_files.append(file)
            img_files = natsorted(img_files)
            if img_files:
                rel_root = os.path.relpath(dir_root, main_directory.input_path)
                dir_output = os.path.join(main_directory.output_path, rel_root)
                dir_subprocess = os.path.join(main_directory.postprocess_path, rel_root)
                directory = WorkDirectory(dir_root, dir_output, dir_subprocess)
                directory.input_files = img_files
                work_directories.append(directory)
        if not (work_directories):
            raise DirectoryException('No valid work directories were found!')
        return work_directories
