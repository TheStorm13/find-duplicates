import logging
from pathlib import Path

from config import DUPLICATE_FOLDER
from core.image_prossesing.duplication_handler import DuplicationHandler
from core.image_prossesing.image_processing import ImageProcessing
from core.model.image_data import ImageData
from core.model.replace_file import ReplaceFile
from core.storage.file_manager import FileManager
from core.storage.image_collector import ImageCollector


class DuplicateService:
    """Service for processing images and managing business logic."""

    def __init__(self, base_directory: Path):
        """
        Initializes the DuplicateService with the given base directory.

        Args:
            base_directory (Path): The base directory to operate on.
        """
        self.base_directory = base_directory
        self.image_collector = ImageCollector()
        self.image_processing = ImageProcessing()
        self.duplication_handler = DuplicationHandler()
        self.file_manager = FileManager(base_directory)
        logging.info(f"DuplicateService initialized with base directory: {base_directory}")

    def scan_directory(self, base_directory: Path) -> list[ImageData] | None:
        """
        Scans the directory and collects image data.

        Args:
            base_directory (Path): The directory to scan.

        Returns:
            list[ImageData] | None: A list of ImageData objects if images are found, otherwise None.
        """
        if not FileManager.check_directory(base_directory):
            logging.warning(f"Directory does not exist or is inaccessible: {base_directory}")
            return None

        logging.info(f"Scanning directory for images: {base_directory}")
        return self.image_collector.collect_images(self.base_directory)

    def calculate_hashes(self, images: list[ImageData]) -> list[ImageData]:
        """
        Calculates hashes for the given list of images.

        Args:
            images (list[ImageData]): A list of ImageData objects.

        Returns:
            list[ImageData]: A list of ImageData objects with calculated hashes.
        """
        logging.info(f"Calculating hashes for {len(images)} images.")
        return self.image_processing.calculate_hashes_multithreaded(images)

    def find_duplicates(self, images: list[ImageData]) -> list[Path]:
        """
        Finds duplicate images based on their hashes.

        Args:
            images (list[ImageData]): A list of ImageData objects.

        Returns:
            list[Path]: A list of paths to duplicate images.
        """
        logging.info("Finding duplicates among the provided images.")
        duplicates = self.duplication_handler.find_duplicates(images)
        logging.info(f"Found {len(duplicates)} duplicates.")
        return duplicates

    def move_duplicates(self, duplicate_paths: list[Path]) -> None:
        """
        Moves duplicate images to a separate directory.

        Args:
            duplicate_paths (list[Path]): A list of paths to duplicate images.
        """
        logging.info(f"Moving {len(duplicate_paths)} duplicates to the duplicate folder.")
        duplicate_dir = FileManager.create_directory(self.base_directory, DUPLICATE_FOLDER)
        replace_files = [
            ReplaceFile(
                old_file_path=path.parent,
                file_name=path.name,
                new_file_path=duplicate_dir
            )
            for path in duplicate_paths
        ]

        self.file_manager.move_files(replace_files)
        logging.info(f"Duplicates moved to: {duplicate_dir}")

    def return_duplicates(self) -> None:
        """
        Returns duplicate images to their original locations.
        """
        logging.info("Returning duplicates to their original locations.")
        self.file_manager.return_duplicates()
        logging.info("Duplicates successfully returned.")
