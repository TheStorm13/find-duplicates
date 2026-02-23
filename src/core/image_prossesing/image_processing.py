import dataclasses
import logging
from concurrent.futures import ThreadPoolExecutor

import click
import imagehash
from PIL import Image
from PIL import ImageFile

from core.model.image_data import ImageData
from utils.utils import get_optimized_thread_count

# Allow loading truncated images to avoid errors during processing.
ImageFile.LOAD_TRUNCATED_IMAGES = True


class ImageProcessing:
    """Class for processing images, including hash calculation."""

    def calculate_image_hash(self, image: ImageData) -> ImageData:
        """
        Calculates the hash of a single image.

        Args:
            image (ImageData): The image data object containing the image path.

        Returns:
            ImageData: A new ImageData object with the calculated hash.
        """
        try:
            with Image.open(image.image_path) as image_file:
                # Optimize image for faster hash calculation.
                image_file.draft('L', (32, 32))
                logging.debug(f"Hash calculated for image: {image.image_path}")
                return dataclasses.replace(image, hash=imagehash.dhash(image_file))
        except Exception as e:
            logging.error("Error calculating hash for '%s': %s", image.image_path, e)
            return None

    def calculate_hashes_single_thread(self, images: list[ImageData]) -> list[ImageData]:
        """
        Calculates hashes for a list of images using a single thread.

        Args:
            images (list[ImageData]): A list of ImageData objects.

        Returns:
            list[ImageData]: A list of ImageData objects with calculated hashes.
        """
        logging.debug("Starting single-threaded hash calculation for images.")

        # Progress bar for tracking processing status.
        with click.progressbar(images, length=len(images), show_eta=True,
                               label='Обработка изображений') as bar:
            images_with_hash = []
            for image in bar:
                result = self.calculate_image_hash(image)
                images_with_hash.append(result)

        logging.debug("Single-threaded hash calculation completed.")
        return images_with_hash

    def calculate_hashes_multithreaded(self, images: list[ImageData]) -> list[ImageData]:
        """
        Calculates hashes for a list of images using multiple threads.

        Args:
            images (list[ImageData]): A list of ImageData objects.

        Returns:
            list[ImageData]: A list of ImageData objects with calculated hashes.
        """
        logging.debug("Starting multi-threaded hash calculation for images.")

        # Determine the optimal number of threads.
        max_workers = get_optimized_thread_count()
        logging.debug(f"Using {max_workers} threads for hash calculation.")

        with click.progressbar(images, length=len(images), show_eta=True,
                               label='Обработка изображений') as bar:
            with ThreadPoolExecutor(max_workers=max_workers) as pool:
                images_with_hash = []
                for result in pool.map(self.calculate_image_hash, images):
                    images_with_hash.append(result)
                    bar.update(1)

        logging.debug("Multi-threaded hash calculation completed.")
        return images_with_hash
