from dataclasses import dataclass
from pathlib import Path

import imagehash


@dataclass
class ImageData:
    """
    Represents metadata for an image, including its file path and hash.

    Attributes:
        image_path (Path): The file path to the image.
        hash (imagehash.ImageHash): The hash of the image, used for duplicate detection.
    """
    image_path: Path = None
    hash: imagehash.ImageHash = None
