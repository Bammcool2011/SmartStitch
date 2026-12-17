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


def _ancestor_real_paths(input_path: str) -> set[str]:
    """Real paths of the input and all its ancestors (typed and resolved path)."""
    seen = set()
    for root_path in (input_path, os.path.realpath(input_path)):
        folder = root_path
        while True:
            seen.add(os.path.normcase(os.path.realpath(folder)))
            parent = os.path.dirname(folder)
            if parent == folder:
                break
            folder = parent
    return seen


def _is_link(path: str) -> bool:
    parent_real = os.path.realpath(os.path.dirname(path))
    expected = os.path.join(parent_real, os.path.basename(path))
    return os.path.normcase(expected) != os.path.normcase(os.path.realpath(path))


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
        seen_folders = _ancestor_real_paths(main_directory.input_path)
        pending_links = []

        def is_new_folder(path: str) -> bool:
            real = os.path.normcase(os.path.realpath(path))
            if real in seen_folders:
                return False
            seen_folders.add(real)
            return True

        def scan(start_dir: str) -> None:
            for dir_root, folders, files in os.walk(start_dir, topdown=True):
                # The output tree may live inside the input tree (e.g. a re-run):
                # never treat stitched output files as raws. Links/junctions are
                # deferred until every real folder has been walked, so a link
                # never claims a real folder's path and name.
                real_folders = []
                for folder in folders:
                    full_path = os.path.join(dir_root, folder)
                    if _same_folder(full_path, main_directory.output_path):
                        continue
                    if _is_link(full_path):
                        pending_links.append(full_path)
                    elif is_new_folder(full_path):
                        real_folders.append(folder)
                folders[:] = real_folders
                img_files = []
                for file in files:
                    if file.lower().endswith(SUPPORTED_IMG_TYPES):
                        img_files.append(file)
                img_files = natsorted(img_files)
                if img_files:
                    rel_root = os.path.relpath(dir_root, main_directory.input_path)
                    dir_output = os.path.join(main_directory.output_path, rel_root)
                    dir_subprocess = os.path.join(
                        main_directory.postprocess_path, rel_root
                    )
                    directory = WorkDirectory(dir_root, dir_output, dir_subprocess)
                    directory.input_files = img_files
                    work_directories.append(directory)

        scan(main_directory.input_path)
        while pending_links:
            link_path = pending_links.pop(0)
            if is_new_folder(link_path):
                scan(link_path)
        if not (work_directories):
            raise DirectoryException('No valid work directories were found!')
        return work_directories
