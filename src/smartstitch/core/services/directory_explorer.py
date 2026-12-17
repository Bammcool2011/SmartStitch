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
        if os.path.normcase(os.path.abspath(output_path)) == os.path.normcase(
            input_path
        ):
            raise DirectoryException(
                "Output folder can not be the same as the input folder"
            )
        return WorkDirectory(input_path, output_path, postprocess_path)

    @logFunc(inclass=True)
    def explore_directories(self, main_directory: WorkDirectory) -> list[WorkDirectory]:
        """Gets all the possible working directories from main paths"""
        work_directories = []
        output_root = os.path.normcase(os.path.abspath(main_directory.output_path))
        for dir_root, folders, files in os.walk(
            main_directory.input_path, topdown=True
        ):
            # The output tree may live inside the input tree (e.g. a re-run):
            # never treat stitched output files as raws.
            folders[:] = [
                folder
                for folder in folders
                if os.path.normcase(os.path.abspath(os.path.join(dir_root, folder)))
                != output_root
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
