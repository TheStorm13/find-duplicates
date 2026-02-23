from dataclasses import dataclass
from pathlib import Path


@dataclass
class ReplaceFile:
    """
    Represents a file that needs to be moved or replaced.

    Attributes:
        old_file_path (Path): The directory containing the original file.
        new_file_path (Path): The target directory for the file.
        file_name (str): The name of the file.
    """
    old_file_path: Path
    new_file_path: Path
    file_name: str

    @property
    def old_full_path(self) -> Path:
        """
        Constructs the full path to the original file.

        Returns:
            Path: The full path to the original file.
        """
        return self.old_file_path / self.file_name

    @property
    def new_full_path(self) -> Path:
        """
        Constructs the full path to the new file location.

        Returns:
            Path: The full path to the new file location.
        """
        return self.new_file_path / self.file_name
