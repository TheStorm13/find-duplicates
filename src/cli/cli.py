import logging
import pathlib
from pathlib import Path
from typing import Optional

import click
from PIL import ImageFile

from config import LOG_FILE_PATH
from core.controller.duplicate_service import DuplicateService
from core.model.image_data import ImageData

# Allow loading truncated images to avoid errors during processing.
ImageFile.LOAD_TRUNCATED_IMAGES = True

# Configure logging to log both to a file and the console.
logging.basicConfig(
    level=logging.INFO,
    force=True,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE_PATH, mode='w', encoding="utf-8"),
        logging.StreamHandler()
    ]
)


@click.group()
@click.version_option("1.0.0")
def cli():
    """Main CLI group for managing the project."""
    # This is the entry point for all CLI commands.
    pass


@cli.command()
@click.argument('path',
                required=False,
                type=click.Path(exists=True,
                                dir_okay=True,
                                path_type=pathlib.Path,
                                resolve_path=True))
@click.option("-y", "--yes", is_flag=True, help="Автоматически подтверждать все запросы")
def find_duplicates(path: Optional[Path], yes: bool):
    """
    Find and move duplicate images.

    Args:
        path (Optional[Path]): Directory path to search for duplicates. Defaults to the current working directory.
        yes (bool): If True, automatically confirm all prompts.
    """
    if path is not None:
        path = path.expanduser()

    # Set the default directory to the current working directory if no path is provided.
    path = path or Path.cwd()
    click.secho(f"Поиск дубликатов в директории: {path}", fg="blue")

    # Initialize the duplicate service with the specified path.
    image_service = DuplicateService(path)

    # Scan the directory for images.
    path_images: list[ImageData] = image_service.scan_directory(path)
    if not path_images:
        click.secho("В указанной директории не найдено изображений.", fg="yellow")
        return

    # Calculate hashes for the scanned images.
    image_hashes = image_service.calculate_hashes(path_images)

    # Find duplicate images based on their hashes.
    duplicates = image_service.find_duplicates(image_hashes)
    if not duplicates:
        return

    # Confirm before moving duplicates.
    if yes or click.confirm(f"Найдено {len(duplicates)} дубликатов. Хотите их переместить?"):
        image_service.move_duplicates(duplicates)
        click.echo("Дубликаты успешно перемещены.")
    else:
        click.echo("Операция отменена. Дубликаты не были перемещены.")


@cli.command()
@click.argument('path',
                required=False,
                type=click.Path(exists=True,
                                dir_okay=True,
                                path_type=pathlib.Path,
                                resolve_path=True))
def return_duplicates(path):
    """
    Return duplicate images to their original location.

    Args:
        path (Optional[Path]): Directory path where duplicates are stored. Defaults to the current working directory.
    """
    # Set the default directory to the current working directory if no path is provided.
    path = path or Path.cwd()

    # Initialize the duplicate service with the specified path.
    image_service = DuplicateService(path)

    # Move duplicates back to their original locations.
    image_service.return_duplicates()


if __name__ == "__main__":
    # Entry point for the CLI application.
    cli()
