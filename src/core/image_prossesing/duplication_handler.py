import logging
from collections import defaultdict
from pathlib import Path

import click
import imagehash
from PIL import ImageFile

from core.model.image_data import ImageData

ImageFile.LOAD_TRUNCATED_IMAGES = True


class DuplicationHandler:
    @staticmethod
    def are_hashes_equal(hash_1: imagehash.ImageHash, hash_2: imagehash.ImageHash) -> bool:
        """
        Checks if two image hashes are equal.

        Args:
            hash_1 (imagehash.ImageHash): The first image hash.
            hash_2 (imagehash.ImageHash): The second image hash.

        Returns:
            bool: True if the hashes are equal, False otherwise.
        """
        result = hash_1 == hash_2
        logging.debug(f"Comparing hashes: {hash_1} and {hash_2} - Result: {result}")
        return result
        # Note: Uncomment the following line if a tolerance threshold is needed.
        # return (hash_1 - hash_2) < 10

    def find_duplicates(self, images: list[ImageData]) -> list[Path]:
        """
        Finds duplicate images based on their hashes.

        Args:
            images (list[ImageData]): A list of ImageData objects containing image paths and their hashes.

        Returns:
            list[Path]: A list of paths to duplicate images (excluding the first original path for each group).
        """
        # Group image paths by their hash values
        duplicates = defaultdict(list)

        for image in images:
            duplicates[image.hash].append(image.image_path)
            logging.debug(f"Adding path {image.image_path} for hash {image.hash}")

        # Collect all duplicate paths, excluding the first path in each group
        duplicate_paths = []

        for paths in duplicates.values():
            if len(paths) > 1:
                # Sort paths in each group to ensure consistent order
                paths.sort(key=lambda p: (not str(p)[0].isdigit(), str(p)))

                # Log and display the original and duplicate paths
                click.echo(
                    f"Оригинал: {paths[0]}\n"
                    f"Дубликаты:\n"
                    f"{chr(10).join(f'          {dup}' for dup in paths[1:])}\n"
                    f"{'-' * 40}"
                )

                # Add duplicate paths (excluding the first path)
                duplicate_paths.extend(paths[1:])

        # Display the total number of duplicates found
        click.echo(f"Найдено {len(duplicate_paths)} дубликатов")

        return duplicate_paths
