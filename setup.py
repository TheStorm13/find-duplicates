from setuptools import setup, find_packages

# Setup script for the "find-duplicate" package.
# This script defines the package metadata, dependencies, and entry points.

setup(
    name="find-duplicate",  # The name of the package.
    version="1.0",  # The version of the package.
    packages=find_packages(where="src"),  # Search for packages only in the "src" directory.
    package_dir={"": "src"},  # Specify that the root of the packages is the "src" directory.
    py_modules=["config"],
    install_requires=[
        "click",
        "Pillow",
        "imagehash",
        "psutil",
    ],
    entry_points={
        # Define the CLI entry point for the package.
        "console_scripts": [
            "find-duplicate=cli.cli:cli",  # Maps the "find-duplicate" command to the CLI function.
        ],
    },
    include_package_data=True,  # Include additional files specified in MANIFEST.in.
)
