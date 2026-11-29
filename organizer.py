# -*- coding: utf-8 -*-
"""
Created on Tue Nov 24 16:43:34 2026

@author: bhoomika
"""

import os
import shutil
from pathlib import Path



# File extension mapping
FILE_CATEGORIES = {
    "Documents": [
        ".pdf", ".doc", ".docx", ".txt",
        ".ppt", ".pptx", ".xls", ".xlsx",
        ".csv", ".rtf"
    ],

    "Images": [
        ".jpg", ".jpeg", ".png", ".gif",
        ".bmp", ".svg", ".webp", ".ico"
    ],

    "Videos": [
        ".mp4", ".mkv", ".avi", ".mov",
        ".wmv", ".flv", ".webm"
    ],

    "Archives": [
        ".zip", ".rar", ".7z", ".tar",
        ".gz"
    ],

    "Code": [
        ".py", ".java", ".c", ".cpp",
        ".html", ".css", ".js", ".php",
        ".sql", ".json", ".xml"
    ]
}


def get_category(file_name):
    """Identify category using file extension."""

    extension = Path(file_name).suffix.lower()

    for category, extensions in FILE_CATEGORIES.items():
        if extension in extensions:
            return category

    return "Others"


def get_unique_path(destination):
    """Generate a unique filename if a file already exists."""

    if not destination.exists():
        return destination

    folder = destination.parent
    name = destination.stem
    extension = destination.suffix

    counter = 1

    while True:
        new_name = f"{name}_{counter}{extension}"
        new_path = folder / new_name

        if not new_path.exists():
            return new_path

        counter += 1


def organize_files(folder_path):

    source_folder = Path(folder_path)

    # Validate source directory
    if not source_folder.exists():
        print("\nError: Folder does not exist!")
        return

    if not source_folder.is_dir():
        print("\nError: The given path is not a directory!")
        return

    moved = 0
    skipped = 0
    failed = 0

    # Scan files in the selected directory
    try:
        with os.scandir(source_folder) as entries:
            files = []

            for entry in entries:
                try:
                    if entry.is_file(follow_symlinks=False):
                        files.append(Path(entry.path))
                except PermissionError:
                    print("Permission denied:", entry.name)
                    failed += 1

    except PermissionError:
        print("\nError: Permission denied while accessing folder.")
        return

    except OSError as error:
        print("\nUnable to scan folder:", error)
        return

    if not files:
        print("\nNo files found to organize.")
        return

    # Display files before organizing
    print("\nFiles found:", len(files))
    print("\nFiles will be organized into:")

    for file in files:
        category = get_category(file.name)
        print(f"{file.name}  ->  {category}")

    # Ask for confirmation
    choice = input("\nDo you want to organize these files? (y/n): ")
    if choice.lower().strip() != "y":
        print("\nOperation cancelled.")
        return

    # Create category folders dynamically
    for category in list(FILE_CATEGORIES.keys()) + ["Others"]:
        category_path = source_folder / category

        try:
            category_path.mkdir(exist_ok=True)

        except PermissionError:
            print("Permission denied creating:", category)
            failed += 1

        except OSError as error:
            print("Folder creation failed:", category, error)
            failed += 1

    # Move files into their respective folders
    for file in files:

        category = get_category(file.name)
        destination_folder = source_folder / category

        if not destination_folder.is_dir():
            skipped += 1
            continue

        destination = get_unique_path(
            destination_folder / file.name
        )

        try:
            shutil.move(str(file), str(destination))
            print(f"Moved: {file.name} -> {category}/{destination.name}")
            moved += 1

        except PermissionError:
            print("Permission denied:", file.name)
            failed += 1

        except FileExistsError:
            print("File already exists:", file.name)
            failed += 1

        except OSError as error:
            print("Unable to move:", file.name, "-", error)
            failed += 1

        except shutil.Error as error:
            print("Movement error:", file.name, "-", error)
            failed += 1

    # Final execution summary
    print("\n" + "=" * 40)
    print("       ORGANIZATION SUMMARY")
    print("=" * 40)

    print("Total files scanned :", len(files))
    print("Files moved         :", moved)
    print("Files skipped      :", skipped)
    print("Files failed       :", failed)

    print("=" * 40)
    print("File organization completed!")


# Main program
if __name__ == "__main__":

    
    print("   AUTOMATED FILE ORGANIZER")
  

    default_folder = str(Path.home() / "Downloads")

    print("\nDefault folder:", default_folder)

    folder = input(
        "\nEnter folder path (press Enter for Downloads): "
    ).strip()

    if not folder:
        folder = default_folder

    organize_files(folder)
    