import logging
from pathlib import Path

from config import METADATA_FILE_NAME, DUPLICATE_FOLDER
from core.model.replace_file import ReplaceFile
from core.storage.metadata_manager import MetadataManager


class FileManager:
    """
    Handles file operations such as moving files, creating directories, and managing duplicates.

    Attributes:
        root_directory (Path): The root directory where operations are performed.
    """

    def __init__(self, root_directory: Path):
        """
        Initializes the FileManager with the specified root directory.

        Args:
            root_directory (Path): The base directory for file operations.
        """
        self.root_directory = root_directory

    @staticmethod
    def check_directory(directory: Path) -> bool:
        """
        Checks if a directory exists and is accessible.

        Args:
            directory (Path): The directory to check.

        Returns:
            bool: True if the directory exists and is accessible, False otherwise.
        """
        if not directory.exists() or not directory.is_dir():
            logging.error(f"Directory does not exist: {directory}")
            return False
        logging.info(f"Directory found: {directory}")
        return True

    @staticmethod
    def create_directory(directory_path: Path, directory_name: str) -> Path:
        """
        Creates a directory if it does not already exist.

        Args:
            directory_path (Path): The base directory where the new directory will be created.
            directory_name (str): The name of the directory to create.

        Returns:
            Path: The path to the created or existing directory.
        """
        duplicate_dir = directory_path / directory_name
        duplicate_dir.mkdir(parents=True, exist_ok=True)
        logging.info(f"Directory created: {duplicate_dir}")
        return duplicate_dir

    def _move_file(self, replace_file: ReplaceFile) -> None:
        """
        Moves a file from its current location to a new location.

        Args:
            replace_file (ReplaceFile): The file to move, with its source and destination paths.
        """
        src = replace_file.old_file_path / replace_file.file_name
        dst = replace_file.new_file_path / replace_file.file_name
        try:
            if dst.exists():
                logging.error(f"File already exists at destination: {dst}")
                raise FileExistsError

            src.replace(dst)
            logging.debug(
                f"File moved: {replace_file.file_name} from {replace_file.old_file_path} to {replace_file.new_file_path}"
            )
        except Exception as e:
            logging.error(
                f"Error moving file {replace_file.file_name} from {replace_file.old_file_path} to {replace_file.new_file_path}: {e}"
            )

    def move_files(self, list_replaces: list[ReplaceFile]) -> None:
        """
        Moves multiple files to a new directory and saves metadata.

        Args:
            list_replaces (list[ReplaceFile]): A list of ReplaceFile objects representing files to move.
        """
        duplicate_dir = self.root_directory / DUPLICATE_FOLDER
        metadata_path = duplicate_dir / METADATA_FILE_NAME
        metadata_manager = MetadataManager(metadata_path)

        for replace_file in list_replaces:
            self._move_file(replace_file)

        metadata_manager.save_metadata(list_replaces)
        logging.info(f"Metadata saved for {len(list_replaces)} files.")

    def return_duplicates(self) -> None:
        """
        Returns all duplicate files from the duplicates folder back to their original locations.
        """
        duplicate_dir = self.root_directory / DUPLICATE_FOLDER
        metadata_path = duplicate_dir / METADATA_FILE_NAME
        metadata_manager = MetadataManager(metadata_path)

        # Check if metadata exists
        if not metadata_manager.metadata_exists():
            logging.error(f"Metadata file not found in directory: {duplicate_dir}")
            return

        # Load metadata
        replace_files: list[ReplaceFile] = metadata_manager.load_metadata()
        logging.info(f"{len(replace_files)} files will be returned to their original locations.")

        # Create new ReplaceFile objects with reversed paths
        return_files = []
        for replace_file in replace_files:
            return_file = ReplaceFile(
                old_file_path=replace_file.new_file_path,  # current location (duplicates folder)
                new_file_path=replace_file.old_file_path,  # original location
                file_name=replace_file.file_name
            )
            return_files.append(return_file)

        # Move files back to their original locations
        for replace_file in return_files:
            self._move_file(replace_file)

        logging.info("All duplicates have been returned to their original locations.")

        # Clean up metadata after returning files
        metadata_manager.clean_metadata()
        logging.info("Metadata file removed after returning duplicates.")
