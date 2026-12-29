#!/usr/bin/env python3
"""Write WebP versions of listing, hero, and community photos.

Keeps the original JPEG files. Safe to re-run: existing WebP files that are
newer than the source JPEG are left alone.

Usage:
  python3 _optimize_images.py
  python3 _optimize_images.py --force
"""
from __future__ import annotations

import argparse
import os
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

try:
    from PIL import Image
except ImportError as error:
    raise SystemExit("Pillow is required: python3 -m pip install pillow") from error

ROOT = Path(__file__).resolve().parent
LISTING_WIDTHS = (240, 480, 800, 1280)
HERO_WIDTHS = (800, 1280, 1920)
COMMUNITY_WIDTHS = (480, 800, 1280)
WEBP_QUALITY = 72
WORKERS = 8


def _needs_write(src: Path, dest: Path, force: bool) -> bool:
    if force or not dest.is_file():
        return True
    return dest.stat().st_mtime < src.stat().st_mtime


def _save_webp(image: Image.Image, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    rgb = image.convert("RGB")
    rgb.save(dest, "WEBP", quality=WEBP_QUALITY, method=4)


def optimize_jpeg(src: Path, widths: tuple[int, ...], force: bool = False) -> int:
    written = 0
    with Image.open(src) as image:
        image.load()
        rgb = image.convert("RGB")
        full = src.with_suffix(".webp")
        if _needs_write(src, full, force):
            _save_webp(rgb, full)
            written += 1
        width, height = rgb.size
        for target in widths:
            if width <= target:
                continue
            dest = src.with_name(f"{src.stem}-{target}.webp")
            if not _needs_write(src, dest, force):
                continue
            scale = target / width
            resized = rgb.resize(
                (target, max(1, round(height * scale))),
                Image.Resampling.LANCZOS,
            )
            _save_webp(resized, dest)
            written += 1
    return written


def iter_jpegs():
    listing_root = ROOT / "images" / "listings"
    if listing_root.is_dir():
        for path in sorted(listing_root.rglob("*")):
            if path.suffix.lower() in {".jpg", ".jpeg"}:
                yield path, LISTING_WIDTHS
    hero = ROOT / "images" / "hero" / "york-hero.jpg"
    if hero.is_file():
        yield hero, HERO_WIDTHS
    communities = ROOT / "images" / "communities"
    if communities.is_dir():
        for path in sorted(communities.glob("*.jpg")):
            yield path, COMMUNITY_WIDTHS
    for extra in (
        ROOT / "images" / "hero" / "york-downtown.jpg",
        ROOT / "images" / "hero" / "pa-farmhouse.jpg",
    ):
        if extra.is_file():
            yield extra, HERO_WIDTHS


def optimize_all(force: bool = False) -> tuple[int, int]:
    jobs = list(iter_jpegs())
    written = 0
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        futures = {
            pool.submit(optimize_jpeg, path, widths, force): path
            for path, widths in jobs
        }
        for future in as_completed(futures):
            written += future.result()
    return len(jobs), written


def optimize_file(path, force: bool = False) -> int:
    src = Path(path)
    if not src.is_file():
        return 0
    widths = LISTING_WIDTHS
    if "images/hero" in src.as_posix():
        widths = HERO_WIDTHS
    elif "images/communities" in src.as_posix():
        widths = COMMUNITY_WIDTHS
    return optimize_jpeg(src, widths, force)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    count, written = optimize_all(force=args.force)
    print(f"✓ optimized {count} JPEG files, wrote {written} WebP files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
