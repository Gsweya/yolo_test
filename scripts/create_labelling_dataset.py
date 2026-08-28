"""Create rotated fingerprint-image batches for the labelling team.

For every source folder, the script chooses a fixed number of images (10 by
default), assigns those images evenly across the labellers, and saves rotations
at 0, 30, ..., 330 degrees under one folder per labeller.
"""

from __future__ import annotations

import argparse
import csv
import shutil
from pathlib import Path

import cv2
import numpy as np


LABELLERS = ["Galanda", "Clemence", "Ernest", "Mulega", "Jamila", "George", "Allen"]
SOURCE_FOLDERS = ("object_detection", "segmentation_pick")
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff"}
ROTATION_ANGLES = range(0, 360, 30)  # 360 is identical to 0, so omit it.


def image_files(folder: Path) -> list[Path]:
    return sorted(
        path for path in folder.iterdir() if path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS
    )


def rotate_and_save(source: Path, destination: Path, angle: int) -> None:
    """Use OpenCV to rotate an image without clipping its corners."""
    image = cv2.imread(str(source), cv2.IMREAD_UNCHANGED)
    if image is None:
        raise ValueError(f"OpenCV could not read image: {source}")

    height, width = image.shape[:2]
    centre = (width / 2, height / 2)
    matrix = cv2.getRotationMatrix2D(centre, angle, 1.0)
    cosine, sine = abs(matrix[0, 0]), abs(matrix[0, 1])
    rotated_width = int(np.ceil(height * sine + width * cosine))
    rotated_height = int(np.ceil(height * cosine + width * sine))
    matrix[0, 2] += (rotated_width / 2) - centre[0]
    matrix[1, 2] += (rotated_height / 2) - centre[1]

    rotated = cv2.warpAffine(
        image,
        matrix,
        (rotated_width, rotated_height),
        flags=cv2.INTER_LINEAR,
        borderMode=cv2.BORDER_CONSTANT,
        borderValue=(0, 0, 0, 0) if image.ndim == 3 and image.shape[2] == 4 else (0, 0, 0),
    )
    destination.parent.mkdir(parents=True, exist_ok=True)
    if not cv2.imwrite(str(destination), rotated):
        raise OSError(f"OpenCV could not save image: {destination}")


def main() -> None:
    project_root = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(description="Create rotated, per-labeller image batches.")
    parser.add_argument("--input", type=Path, default=project_root / "dataset_", help="Folder containing the two source folders.")
    parser.add_argument("--output", type=Path, default=project_root / "outputs", help="Destination folder to create.")
    parser.add_argument("--images-per-folder", type=int, default=10, help="Number of source images to use from each source folder.")
    parser.add_argument("--overwrite", action="store_true", help="Replace an existing output folder.")
    args = parser.parse_args()

    if args.images_per_folder < 1:
        parser.error("--images-per-folder must be at least 1")
    if args.output.exists():
        if not args.overwrite:
            parser.error(f"{args.output} already exists. Use --overwrite to replace it.")
        shutil.rmtree(args.output)

    assignments: list[dict[str, str | int]] = []
    for source_type in SOURCE_FOLDERS:
        source_folder = args.input / source_type
        if not source_folder.is_dir():
            parser.error(f"Missing source folder: {source_folder}")

        selected = image_files(source_folder)[: args.images_per_folder]
        if len(selected) < args.images_per_folder:
            parser.error(f"{source_folder} has only {len(selected)} supported images; {args.images_per_folder} requested.")

        for index, source in enumerate(selected):
            labeller = LABELLERS[index % len(LABELLERS)]
            for angle in ROTATION_ANGLES:
                filename = f"{source.stem}__rot_{angle:03d}{source.suffix.lower()}"
                rotate_and_save(source, args.output / labeller / source_type / filename, angle)
                assignments.append(
                    {"labeller": labeller, "source_type": source_type, "source_file": source.name, "rotation_degrees": angle}
                )

    with (args.output / "manifest.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=["labeller", "source_type", "source_file", "rotation_degrees"])
        writer.writeheader()
        writer.writerows(assignments)

    print(f"Created {len(assignments)} rotated images in {args.output.resolve()}")
    print("Images are assigned round-robin. With 10 source images, the first three labellers receive two images and the other four receive one.")


if __name__ == "__main__":
    main()
