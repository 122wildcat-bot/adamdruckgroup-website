#!/usr/bin/env python3
"""Save a missing card photo from that listing's own Moxi page.

The home page loads images/listings/<mls>/front.jpg. It does not hotlink
MLS image URLs. Those links expire, and some CDNs refuse a request that
does not come from their own site.

This script fills rows whose image is null and whose url is a Moxi listing
page. It saves the lead property photo, crops the Bright MLS mark off the
bottom edge, and resizes the long side to about 1280 pixels. It does not
change price, status, dates, beds, baths, square footage, or address.

It leaves these rows alone:

- a front.jpg that is already saved
- photoAllowed false, including buyer-side sales with no saved photo
- a row whose url is not a Moxi listing page

A twilight lead frame is still that listing's photo. When the same page has
a daytime front, pass --index with that frame (1 is the lead) instead of
keeping the twilight shot. 1120 Millcreek Rd is frame 2 for that reason.

Usage:
  python3 scripts/attach_card_photos.py
  python3 scripts/attach_card_photos.py --dry-run
  python3 scripts/attach_card_photos.py --index PAYK2115120=2
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.request
from io import BytesIO
from pathlib import Path

try:
    from PIL import Image
except ImportError:
    sys.exit("Pillow is required: python3 -m pip install pillow")

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
LISTINGS_PATH = ROOT / "listings.json"
USER_AGENT = "Mozilla/5.0 (compatible; adamdruckgroup-card-photo/1.0)"
LONG_SIDE = 1280
JPEG_QUALITY = 70


def card_path(mls: str) -> Path:
    return ROOT / "images" / "listings" / mls.lower() / "front.jpg"


def is_moxi_listing(url: str) -> bool:
    return isinstance(url, str) and "/listing/" in url and "cbmoxi.com" in url


def on_market(listing: dict) -> bool:
    status = str(listing.get("status") or "").lower()
    return "sold" not in status


def should_fill(listing: dict) -> bool:
    if listing.get("photoAllowed") is False:
        return False
    if str(listing.get("side") or "").lower() == "buyer":
        return False
    return True


def crop_bright_mark(image: Image.Image) -> Image.Image:
    """Cut the flat gray Bright MLS badge when it sits on the bottom edge."""
    rgb = image.convert("RGB")
    width, height = rgb.size
    pixels = rgb.load()

    def is_badge(r: int, g: int, b: int) -> bool:
        return abs(r - 96) <= 14 and abs(g - 96) <= 14 and abs(b - 96) <= 14

    if width < 8 or height < 8 or not is_badge(*pixels[2, height - 2]):
        return rgb
    y = height - 1
    floor = int(height * 0.75)
    while y > floor and is_badge(*pixels[2, y]):
        y -= 1
    cut = height - 1 - y
    if cut < 8 or cut > int(height * 0.12):
        return rgb
    return rgb.crop((0, 0, width, height - cut))


def fit_long_side(image: Image.Image) -> Image.Image:
    width, height = image.size
    long_side = max(width, height)
    # Leave a tiny source alone. A photo already near card size is scaled to 1280.
    if long_side < 700 or long_side == LONG_SIDE:
        return image
    scale = LONG_SIDE / long_side
    return image.resize(
        (max(1, round(width * scale)), max(1, round(height * scale))),
        Image.Resampling.LANCZOS,
    )


def save_card_jpeg(image: Image.Image, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    prepared = fit_long_side(crop_bright_mark(image))
    prepared.save(dest, "JPEG", quality=JPEG_QUALITY, optimize=True)
    try:
        from _optimize_images import optimize_file
        optimize_file(dest)
    except ImportError:
        pass


def fetch(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=40) as response:
        return response.read()


def property_photo_urls(html: str) -> list[str]:
    key = '"images":[{"full_url"'
    start = html.find(key)
    if start < 0:
        return []
    arr_start = html.find("[", start)
    depth = 0
    end = None
    for index, char in enumerate(html[arr_start:], arr_start):
        if char == "[":
            depth += 1
        elif char == "]":
            depth -= 1
            if depth == 0:
                end = index + 1
                break
    if end is None:
        return []
    photos = []
    for item in json.loads(html[arr_start:end]):
        url = item.get("raw_url") or item.get("gallery_url") or item.get("full_url")
        if isinstance(url, str) and "/brx/" in url:
            photos.append(url)
    return photos


def set_image_field(text: str, mls: str, rel: str, alt: str) -> str:
    marker = f'"mls": "{mls}"'
    start = text.find(marker)
    if start < 0:
        raise SystemExit(f"MLS {mls} is not in listings.json")
    nxt = text.find('"mls":', start + len(marker))
    end = nxt if nxt > 0 else len(text)
    block = text[start:end]
    if '"image": null' in block:
        block = block.replace('"image": null', f'"image": "{rel}"', 1)
    elif f'"image": "{rel}"' not in block:
        raise SystemExit(f"{mls} already has a different image path")
    if '"imageAlt": null' in block:
        block = block.replace('"imageAlt": null', f'"imageAlt": "{alt}"', 1)
    return text[:start] + block + text[end:]


def alt_text(listing: dict) -> str:
    current = listing.get("imageAlt")
    if isinstance(current, str) and current.strip():
        return current.strip()
    place = ", ".join(
        part for part in (listing.get("address"), listing.get("city"), listing.get("state")) if part
    )
    return f"Front of {place}" if place else "Front of the property"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument(
        "--index",
        action="append",
        default=[],
        metavar="MLS=N",
        help="1-based gallery frame to save instead of the lead photo",
    )
    args = parser.parse_args()
    indexes = {}
    for item in args.index:
        mls, _, number = item.partition("=")
        if not mls or not number.isdigit() or int(number) < 1:
            sys.exit(f"Bad --index {item!r}. Use MLS=2")
        indexes[mls.upper()] = int(number)

    data = json.loads(LISTINGS_PATH.read_text())
    text = LISTINGS_PATH.read_text()
    filled = []
    skipped = []
    for listing in data["listings"]:
        mls = str(listing.get("mls") or "")
        if not mls or not should_fill(listing):
            continue
        dest = card_path(mls)
        rel = dest.relative_to(ROOT).as_posix()
        if dest.is_file() and dest.stat().st_size > 0:
            if listing.get("image") != rel:
                text = set_image_field(text, mls, rel, alt_text(listing))
                filled.append(f"{mls} pointed image at the file already on disk")
            continue
        url = listing.get("url") or ""
        if not is_moxi_listing(url):
            if on_market(listing) and not listing.get("image"):
                skipped.append(f"{mls} {listing.get('address')} has no Moxi listing page")
            continue
        frame = indexes.get(mls.upper(), 1)
        try:
            html = fetch(url).decode("utf-8", "replace")
            photos = property_photo_urls(html)
            if frame > len(photos):
                skipped.append(f"{mls} {listing.get('address')} has no gallery frame {frame}")
                continue
            raw = fetch(photos[frame - 1])
            image = Image.open(BytesIO(raw))
            image.load()
        except Exception as error:
            skipped.append(f"{mls} {listing.get('address')} photo download failed: {error}")
            continue
        if args.dry_run:
            filled.append(f"{mls} would save frame {frame} from {url}")
            continue
        save_card_jpeg(image, dest)
        text = set_image_field(text, mls, rel, alt_text(listing))
        filled.append(f"{mls} saved {rel} from frame {frame}")

    if not args.dry_run and text != LISTINGS_PATH.read_text():
        LISTINGS_PATH.write_text(text)
    print(f"Filled {len(filled)}")
    for line in filled:
        print(" ", line)
    if skipped:
        print(f"Still without a card photo: {len(skipped)}")
        for line in skipped:
            print(" ", line)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
