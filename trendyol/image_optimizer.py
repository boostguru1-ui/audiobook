"""Image optimizer script.

Usage:
    python image_optimizer.py --input-dir produkt_bilder --output-dir produkt_bilder_optimized

This will scan the input directory for image files (jpg, jpeg, png, webp) and optimize them.

Features:
- Optionally resize to a max width/height while keeping aspect ratio
- Optionally convert all images to a single output format (e.g. webp)
- Saves optimized images to an output directory (defaults to input_dir + "_optimized")
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path
from typing import Iterable, Optional

from PIL import Image


DEFAULT_EXTS = {"jpg", "jpeg", "png", "webp", "gif", "tiff", "bmp"}


def find_images(directory: Path, exts: Optional[set[str]] = None) -> Iterable[Path]:
    exts = exts or DEFAULT_EXTS
    for entry in directory.rglob("*"):
        if entry.is_file() and entry.suffix.lower().lstrip(".") in exts:
            yield entry


def optimize_image(
    src_path: Path,
    dst_path: Path,
    max_width: Optional[int] = None,
    max_height: Optional[int] = None,
    quality: int = 85,
    convert_format: Optional[str] = None,
    keep_exif: bool = False,
) -> None:
    dst_path.parent.mkdir(parents=True, exist_ok=True)

    with Image.open(src_path) as im:
        # Optionally resize while preserving aspect ratio
        if max_width or max_height:
            im.thumbnail((max_width or im.width, max_height or im.height), Image.LANCZOS)

        save_kwargs = {"optimize": True}

        if convert_format:
            fmt = convert_format.upper()
        else:
            fmt = im.format or "JPEG"

        if fmt in {"JPEG", "JPG"}:
            save_kwargs["quality"] = quality
            save_kwargs["subsampling"] = 0

        if keep_exif and hasattr(im, "info") and "exif" in im.info:
            save_kwargs["exif"] = im.info["exif"]

        # Ensure file extension matches format if provided
        if convert_format:
            dst_path = dst_path.with_suffix(f".{convert_format.lower()}")

        im.save(dst_path, fmt, **save_kwargs)


def main() -> int:
    parser = argparse.ArgumentParser(description="Optimize images in a directory.")
    parser.add_argument("--input-dir", required=True, type=Path, help="Directory with source images")
    parser.add_argument("--output-dir", type=Path, help="Output directory for optimized images")
    parser.add_argument("--max-width", type=int, help="Maximum width for resized images")
    parser.add_argument("--max-height", type=int, help="Maximum height for resized images")
    parser.add_argument("--quality", type=int, default=85, help="JPEG/WebP quality (1-100)")
    parser.add_argument(
        "--format",
        choices=["jpg", "jpeg", "png", "webp"],
        help="Convert all images to the given format",
    )
    parser.add_argument(
        "--keep-exif", action="store_true", help="Keep EXIF metadata (may increase file size)"
    )
    parser.add_argument("--dry-run", action="store_true", help="Show what would be done without writing files")
    args = parser.parse_args()

    input_dir = args.input_dir
    if not input_dir.exists() or not input_dir.is_dir():
        raise SystemExit(f"Input directory does not exist or is not a directory: {input_dir}")

    output_dir = args.output_dir or (input_dir.parent / f"{input_dir.name}_optimized")
    output_dir.mkdir(parents=True, exist_ok=True)

    images = list(find_images(input_dir))
    if not images:
        print(f"No images found in {input_dir}")
        return 0

    for src in images:
        rel = src.relative_to(input_dir)
        dst = output_dir / rel
        if args.dry_run:
            print(f"[dry-run] {src} -> {dst}")
        else:
            optimize_image(
                src,
                dst,
                max_width=args.max_width,
                max_height=args.max_height,
                quality=args.quality,
                convert_format=args.format,
                keep_exif=args.keep_exif,
            )
            print(f"Optimized: {src} -> {dst}")

    print(f"Done. Optimized {len(images)} images into {output_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
