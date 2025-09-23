import logging
from pathlib import Path

from config import DUPLICATE_FOLDER, IMAGE_EXTENSIONS
from core.model.image_data import ImageData

ImageData.LOAD_TRUNCATED_IMAGES = True


class ImageCollector:
    """
    Collects images from a specified directory, excluding certain folders and files.

    Methods:
        collect_images(root_directory): Collects all valid images from the directory.
    """

    def collect_images(self, root_directory: Path) -> list[ImageData]:
        """
        Collects all images from the specified directory and its subdirectories.

        Args:
            root_directory (Path): The root directory to search for images.

        Returns:
            list[ImageData]: A list of ImageData objects representing the collected images.
        """
        images: list[ImageData] = []

        for path in root_directory.rglob('*'):
            # Skip files in the duplicate folder.
            if DUPLICATE_FOLDER in path.parts:
                logging.debug(f"Skipping file in duplicate folder: {path}")
                continue

            # Skip files in folders starting with '!' (e.g., hidden or excluded folders).
            if any(part.startswith('!') for part in path.parts):
                logging.debug(f"Skipping file in excluded folder: {path}")
                continue

            # Collect files with valid image extensions.
            if path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS:
                image = ImageData(image_path=path)
                images.append(image)

        logging.info(f"Total images found: {len(images)}")
        return images
