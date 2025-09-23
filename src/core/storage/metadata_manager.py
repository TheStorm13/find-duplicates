import json
import logging
from dataclasses import asdict
from pathlib import Path

from core.model.replace_file import ReplaceFile


class MetadataManager:
    """
    Manages metadata for tracking file movements, including saving, loading, and cleaning metadata files.

    Attributes:
        metadata_path (Path): Path to the metadata file.
    """

    def __init__(self, metadata_path: Path):
        """
        Initializes the MetadataManager with the specified metadata file path.

        Args:
            metadata_path (Path): Path to the metadata file.
        """
        self.metadata_path = metadata_path

    def metadata_exists(self) -> bool:
        """
        Checks if the metadata file exists.

        Returns:
            bool: True if the metadata file exists, False otherwise.
        """
        return self.metadata_path.exists()

    def clean_metadata(self):
        """
        Deletes the metadata file if it exists.
        """
        if self.metadata_exists():
            try:
                self.metadata_path.unlink()
                logging.info(f"Metadata file '{self.metadata_path}' has been deleted.")
            except Exception as e:
                logging.error(f"Error while deleting metadata file '{self.metadata_path}': {e}")
        else:
            logging.info(f"Metadata file '{self.metadata_path}' does not exist. No cleanup required.")

    def save_metadata(self, replace_files: list[ReplaceFile]) -> None:
        """
        Saves metadata to a file.

        Args:
            replace_files (list[ReplaceFile]): A list of ReplaceFile objects to save.
        """
        try:
            # Serialize ReplaceFile objects to dictionaries with string paths
            def serialize_replace_file(rf: ReplaceFile):
                data = asdict(rf)
                data['old_file_path'] = str(data['old_file_path'])
                data['new_file_path'] = str(data['new_file_path'])
                return data

            data_to_save = [serialize_replace_file(rf) for rf in replace_files]

            with open(self.metadata_path, "w", encoding="utf-8") as file:
                json.dump(data_to_save, file, indent=4, ensure_ascii=False)
            logging.info(f"Metadata successfully saved to '{self.metadata_path}'.")
        except Exception as e:
            logging.error(f"Error while saving metadata to '{self.metadata_path}': {e}")

    def load_metadata(self) -> list[ReplaceFile]:
        """
        Loads metadata from a file.

        Returns:
            list[ReplaceFile]: A list of ReplaceFile objects loaded from the metadata file.
        """
        if not self.metadata_exists():
            logging.warning(f"Metadata file '{self.metadata_path}' not found.")
            return []

        try:
            with open(self.metadata_path, "r", encoding="utf-8") as file:
                data = json.load(file)
                replace_files = []
                for item in data:
                    # Convert string paths back to Path objects
                    item['old_file_path'] = Path(item['old_file_path'])
                    item['new_file_path'] = Path(item['new_file_path'])
                    replace_files.append(ReplaceFile(**item))
                logging.info(f"Metadata successfully loaded from '{self.metadata_path}'.")
                return replace_files
        except json.JSONDecodeError as e:
            logging.error(f"JSON decoding error in metadata file '{self.metadata_path}': {e}")
        except Exception as e:
            logging.error(f"Error while loading metadata from '{self.metadata_path}': {e}")

        return []
