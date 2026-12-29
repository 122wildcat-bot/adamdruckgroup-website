#!/usr/bin/env python3
"""Save public MLS details and photo galleries for current listings.

Reads each on-market listing-side row in listings.json. When the row has a
Moxi listing page, this script pulls Wx.data.listing_detail, writes the
public fields into listing-details.json, and saves every gallery photo under
images/listings/<mls>/.

It does not change price, status, dates, beds, baths, or square footage in
listings.json. It never copies private remarks, showing instructions, or
buyer-side sold photos.

Usage:
  python3 scripts/sync_listing_details.py
  python3 scripts/sync_listing_details.py --skip-photos
  python3 scripts/sync_listing_details.py --mls PAYK2116172
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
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
DETAILS_PATH = ROOT / "listing-details.json"
USER_AGENT = "Mozilla/5.0 (compatible; adamdruckgroup-listing-sync/1.0)"
MAX_WIDTH = 1200
JPEG_QUALITY = 74
WORKERS = 8

COOLING_MARKERS = ("a/c", "air condition", "central air", "cooling")
APPLIANCE_MARKERS = (
    "dishwasher",
    "refrigerator",
    "stove",
    "oven",
    "range",
    "microwave",
    "disposal",
    "washer",
    "dryer",
    "stainless",
    "vacuum",
    "cooktop",
    "freezer",
)
ROOM_MARKERS = (
    "dining",
    "family room",
    "living",
    "kitchen",
    "bedroom",
    "office",
    "laundry",
    "bonus",
    "sunroom",
    "breakfast",
    "storage",
    "attic",
    "loft",
    "den",
    "library",
    "recreation",
)
PRIVATE_REMARK_MARKERS = (
    "lockbox",
    "showing instruction",
    "agent remark",
    "do not disturb occupant",
    "gate code",
    "alarm code",
)

# Public Bright MLS facts for the one current listing that does not yet have
# a Moxi page. Keep this block limited to published listing details.
WINNERS_CIRCLE = {
    "mls": "PAYK2116208",
    "source": "bright-public",
    "remarks": (
        "Welcome to 180 Winners Circle in the highly sought after Equine Meadows, "
        "a 55+ condominium community in Red Lion. A covered front porch welcomes "
        "you to an open main-level floor plan that connects the living, dining, "
        "and kitchen areas, making it easy to live and entertain. The main level "
        "also features two spacious bedrooms and two full bathrooms with the added "
        "convenience of having the laundry room off the main bath. Enjoy new carpet "
        "throughout, newer stainless steel kitchen appliances, central air, dual-fuel "
        "96% efficient gas/electric heat, and an attached one-car garage.\n\n"
        "The partially finished basement features a large room that can serve as a "
        "family room, hobby area, or guest space. A full bathroom and partial "
        "kitchenette make the lower level convenient for movie nights and overnight "
        "visits, while a large storage area offers room for seasonal décor and hobby "
        "supplies.\n\n"
        "Enjoy the Equine Meadows clubhouse with its indoor pool, hot tub, fitness "
        "center, game room, and gathering spaces. Outdoor amenities include walking "
        "paths, picnic areas, and shuffleboard. The association handles lawn care, "
        "snow removal, exterior maintenance, and trash."
    ),
    "yearBuilt": 2001,
    "style": "Ranch/Rambler",
    "stories": "2",
    "subdivision": "Equine Meadows",
    "county": "York County",
    "sqftAboveGrade": 1222,
    "sqftBelowGradeFinished": 306,
    "sqftTotalFinished": 1528,
    "basement": "Yes — Full, Partially Finished, Walkout Level",
    "heating": "Forced Air, Heat Pump - Gas BackUp",
    "cooling": "Central A/C",
    "fuel": "Natural Gas",
    "garage": "1 attached garage space",
    "parking": "Attached Garage, Driveway, Parking Lot",
    "appliances": (
        "Central Vacuum, Built-In Range, Dishwasher, Disposal, Dryer - Gas, "
        "Built-In Microwave, Refrigerator, Stainless Steel Appliances, Washer - Front Loading"
    ),
    "rooms": "Family Room, Storage Room",
    "flooring": "Carpet, Vinyl, Concrete",
    "exterior": "Block, Vinyl Siding, Stick Built",
    "roof": "Architectural Shingle",
    "water": "Public",
    "sewer": "Public Sewer",
    "annualTaxes": 4605,
    "hoaFee": 295,
    "hoaIncludes": (
        "Common Area Maintenance, Lawn Maintenance, Snow Removal, Ext Bldg Maint, Trash"
    ),
    "schoolDistrict": "Dallastown Area",
    "listingAgent": 'Zachery "Zach" Keller',
    "listingCredit": 'Listing courtesy of Zachery "Zach" Keller, Coldwell Banker Realty',
    "latitude": None,
    "longitude": None,
}


def on_market(listing: dict) -> bool:
    return "sold" not in str(listing.get("status") or "").lower()


def is_current_listing(listing: dict) -> bool:
    if not on_market(listing):
        return False
    if str(listing.get("side") or "").lower() == "buyer":
        return False
    if listing.get("photoAllowed") is False:
        return False
    return True


def is_moxi_listing(url: str) -> bool:
    return isinstance(url, str) and "/listing/" in url and "cbmoxi.com" in url


def gallery_dir(mls: str) -> Path:
    return ROOT / "images" / "listings" / mls.lower()


def fetch(url: str, timeout: int = 40) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    last_error = None
    for attempt in range(4):
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                return response.read()
        except (urllib.error.URLError, TimeoutError, OSError) as error:
            last_error = error
            time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"download failed for {url}: {last_error}")


def listing_detail_from_html(html: str) -> dict:
    marker = "listing_detail:"
    start = html.find(marker)
    if start < 0:
        raise RuntimeError("Moxi page has no listing_detail object")
    obj_start = html.find("{", start)
    detail, _end = json.JSONDecoder().raw_decode(html[obj_start:])
    if not isinstance(detail, dict):
        raise RuntimeError("listing_detail is not an object")
    return detail


def feature_map(detail: dict) -> dict[str, list[str]]:
    mapped: dict[str, list[str]] = {}
    for feature in detail.get("features") or []:
        if not isinstance(feature, dict):
            continue
        name = str(feature.get("feature_name") or "").strip()
        values = []
        for sub in feature.get("subfeatures") or []:
            if isinstance(sub, dict):
                label = str(sub.get("subfeature_name") or "").strip()
                if label:
                    values.append(label)
        if name and values:
            mapped[name] = values
    return mapped


def join_values(values) -> str:
    if not values:
        return ""
    if isinstance(values, str):
        return values.strip()
    cleaned = [str(item).strip() for item in values if str(item or "").strip()]
    return ", ".join(cleaned)


def split_heat(values: list[str]) -> tuple[str, str]:
    heating = []
    cooling = []
    for item in values or []:
        low = item.lower()
        if any(marker in low for marker in COOLING_MARKERS):
            cooling.append(item)
        elif low not in ("none",):
            heating.append(item)
    return join_values(heating), join_values(cooling)


def split_interior(values: list[str]) -> tuple[str, str]:
    appliances = []
    rooms = []
    for item in values or []:
        low = item.lower()
        if any(marker in low for marker in APPLIANCE_MARKERS):
            appliances.append(item)
        elif any(marker in low for marker in ROOM_MARKERS):
            rooms.append(item)
    return join_values(appliances), join_values(rooms)


def water_from_features(features: dict[str, list[str]], remarks: str) -> str:
    utilities = features.get("Utilities") or []
    water_bits = [item for item in utilities if "water" in item.lower()]
    if water_bits:
        return join_values(water_bits)
    low = remarks.lower()
    if "private well" in low:
        return "Private well"
    if "public water" in low:
        return "Public"
    return ""


def clean_remarks(text: str) -> str:
    value = str(text or "").replace("\r\n", "\n").replace("\r", "\n")
    value = re.sub(r"<[^>]+>", " ", value)
    value = re.sub(
        r"\*{0,2}Professional pictures will be uploaded[^*]*\*{0,2}\s*",
        "",
        value,
        flags=re.I,
    )
    value = re.sub(r"([.!?])([A-Z])", r"\1 \2", value)
    value = re.sub(r"[ \t]+", " ", value)
    value = re.sub(r"\n{3,}", "\n\n", value).strip()
    low = value.lower()
    if any(marker in low for marker in PRIVATE_REMARK_MARKERS):
        # Public remarks sometimes mention scheduling a showing. Drop only
        # lines that look like operational showing instructions.
        kept = []
        for line in value.split("\n"):
            line_low = line.lower()
            if any(marker in line_low for marker in PRIVATE_REMARK_MARKERS):
                continue
            kept.append(line)
        value = "\n".join(kept).strip()
    return value


def listing_credit(detail: dict) -> tuple[str, str]:
    credit = str(detail.get("credit") or "")
    agent = ""
    if "Listed By:" in credit:
        agent = credit.split("Listed By:", 1)[1].strip()
        agent = re.sub(r",\s*York\s*$", "", agent).strip()
        agent = agent.replace("; Adam Druck, York", " and Adam Druck")
        agent = agent.replace("; Adam Druck", " and Adam Druck")
    fallback = str(detail.get("listing_agentname") or "").strip()
    co_name = str((detail.get("co_agent") or {}).get("name") or "").strip()
    if not agent or agent.lower() in {"coldwell banker realty", "coldwell banker"}:
        agent = fallback
    if co_name and co_name not in agent and co_name.lower() not in {"coldwell banker realty"}:
        agent = f"{agent} and {co_name}" if agent else co_name
    if not agent:
        return "", ""
    agent = re.sub(r",\s*Coldwell Banker Realty", "", agent).strip(" ,")
    credit_line = f"Listing courtesy of {agent}, Coldwell Banker Realty"
    return agent, credit_line


def number_or_none(value):
    if value in (None, ""):
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    if number == int(number):
        return int(number)
    return number


def public_details_from_moxi(detail: dict, listing: dict) -> dict:
    features = feature_map(detail)
    remarks = clean_remarks(detail.get("comments") or "")
    heating, cooling = split_heat(features.get("Heat") or [])
    appliances, rooms = split_interior(features.get("Interior") or [])
    location = detail.get("location") if isinstance(detail.get("location"), dict) else {}
    garage_spaces = number_or_none(detail.get("garage_spaces"))
    parking = join_values(features.get("Parkingdesc") or [])
    garage = ""
    if garage_spaces:
        garage = f"{garage_spaces} garage space" + ("s" if garage_spaces != 1 else "")
        if parking:
            garage = f"{garage}; {parking}"
    elif parking:
        garage = parking
    agent, credit = listing_credit(detail)
    hoa = number_or_none(detail.get("hoa_fees") or detail.get("maintenance_fee"))
    tour = detail.get("virtual_tour_url") or detail.get("virtual_tour_url_manual") or ""
    if not isinstance(tour, str):
        tour = ""
    record = {
        "mls": listing.get("mls"),
        "source": "moxi",
        "remarks": remarks,
        "yearBuilt": number_or_none(detail.get("year_build")),
        "lotAcres": number_or_none(detail.get("acreage")),
        "lotSqft": number_or_none(detail.get("lot_sqr_footage")),
        "sqftAboveGrade": number_or_none(detail.get("above_grade_finished_area"))
        or number_or_none(listing.get("sqft")),
        "sqftBelowGradeFinished": number_or_none(detail.get("below_grade_finished_area")),
        "sqftTotalFinished": number_or_none(
            detail.get("sqr_footage") or detail.get("living_area") or detail.get("approx_living_area")
        ),
        "style": join_values(features.get("Style") or features.get("Architecture") or []),
        "stories": join_values(features.get("Stories") or []),
        "garage": garage,
        "parking": parking,
        "basement": join_values(features.get("Basement") or []),
        "heating": heating,
        "cooling": cooling,
        "fuel": join_values(features.get("Fuel") or []),
        "water": water_from_features(features, remarks),
        "sewer": join_values(features.get("Sewer") or []),
        "exterior": join_values(features.get("Exterior") or []),
        "roof": join_values(features.get("Roof") or []),
        "flooring": join_values(features.get("Flooring") or []),
        "fireplace": join_values(features.get("Fireplace") or []),
        "appliances": appliances,
        "rooms": rooms,
        "annualTaxes": number_or_none(detail.get("property_tax")),
        "hoaFee": hoa,
        "hoaIncludes": "",
        "schoolDistrict": str(detail.get("school_district") or "").strip(),
        "elementarySchool": str(detail.get("elementary_school") or "").strip(),
        "middleSchool": str(detail.get("middle_school") or "").strip(),
        "highSchool": str(detail.get("high_school") or "").strip(),
        "subdivision": str(detail.get("subdivision") or "").strip(),
        "county": str(location.get("county") or "").strip(),
        "latitude": number_or_none(location.get("latitude")),
        "longitude": number_or_none(location.get("longitude")),
        "virtualTourUrl": tour.strip(),
        "listingAgent": agent,
        "listingCredit": credit,
        "photoCount": len(detail.get("images") or []),
    }
    return {key: value for key, value in record.items() if value not in (None, "", [])}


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


def fit_max_width(image: Image.Image) -> Image.Image:
    width, height = image.size
    if width <= MAX_WIDTH:
        return image
    scale = MAX_WIDTH / width
    return image.resize(
        (MAX_WIDTH, max(1, round(height * scale))),
        Image.Resampling.LANCZOS,
    )


def save_webp_variants(dest: Path) -> None:
    try:
        from _optimize_images import optimize_file
    except ImportError:
        return
    optimize_file(dest)


def save_gallery_jpeg(image: Image.Image, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    prepared = fit_max_width(crop_bright_mark(image))
    quality = JPEG_QUALITY
    while True:
        prepared.save(
            dest,
            "JPEG",
            quality=quality,
            optimize=True,
            progressive=True,
        )
        size = dest.stat().st_size
        if size <= 100_000 or quality <= 58:
            break
        quality -= 4
    if dest.stat().st_size > 105_000 and prepared.size[0] > 960:
        scale = 960 / prepared.size[0]
        prepared = prepared.resize(
            (960, max(1, round(prepared.size[1] * scale))),
            Image.Resampling.LANCZOS,
        )
        prepared.save(dest, "JPEG", quality=62, optimize=True, progressive=True)
    save_webp_variants(dest)


def photo_urls(detail: dict) -> list[str]:
    urls = []
    for item in detail.get("images") or []:
        if not isinstance(item, dict):
            continue
        url = item.get("gallery_url") or item.get("raw_url") or item.get("full_url")
        if isinstance(url, str) and "/brx/" in url:
            urls.append(url)
    return urls


def download_one(url: str, dest: Path) -> str:
    raw = fetch(url)
    image = Image.open(BytesIO(raw))
    image.load()
    save_gallery_jpeg(image, dest)
    return "saved"


def sync_photos(mls: str, urls: list[str], skip_photos: bool) -> list[str]:
    folder = gallery_dir(mls)
    folder.mkdir(parents=True, exist_ok=True)
    paths = []
    jobs = []
    for index, url in enumerate(urls, start=1):
        dest = folder / f"{index:02d}.jpg"
        rel = dest.relative_to(ROOT).as_posix()
        paths.append(rel)
        if skip_photos:
            continue
        jobs.append((url, dest))
    if skip_photos:
        return [path for path in paths if (ROOT / path).is_file()]
    errors = []
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        future_map = {pool.submit(download_one, url, dest): dest for url, dest in jobs}
        for future in as_completed(future_map):
            dest = future_map[future]
            try:
                future.result()
            except Exception as error:
                errors.append(f"{dest.name}: {error}")
    if errors:
        raise RuntimeError(f"{mls} photo download failed: {'; '.join(errors[:6])}")
    missing = [path for path in paths if not (ROOT / path).is_file()]
    if missing:
        raise RuntimeError(f"{mls} missing gallery files: {', '.join(missing[:6])}")
    return paths


def existing_gallery(listing: dict) -> list[str]:
    photos = []
    image = listing.get("image")
    if isinstance(image, str) and image and (ROOT / image).is_file():
        photos.append(image)
    gallery = listing.get("gallery")
    if isinstance(gallery, list):
        for src in gallery:
            if isinstance(src, str) and src not in photos and (ROOT / src).is_file():
                photos.append(src)
    folder = gallery_dir(str(listing.get("mls") or ""))
    if folder.is_dir():
        for path in sorted(folder.glob("[0-9][0-9].jpg")):
            rel = path.relative_to(ROOT).as_posix()
            if rel not in photos:
                photos.append(rel)
    return photos


def winners_record(listing: dict) -> dict:
    record = dict(WINNERS_CIRCLE)
    gallery = existing_gallery(listing)
    record["gallery"] = gallery
    record["photoCount"] = len(gallery)
    return record


def load_json(path: Path, fallback):
    if not path.is_file():
        return fallback
    return json.loads(path.read_text())


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skip-photos", action="store_true")
    parser.add_argument("--mls", action="append", default=[])
    args = parser.parse_args()
    wanted = {item.upper() for item in args.mls}

    listings = json.loads(LISTINGS_PATH.read_text()).get("listings") or []
    details = load_json(DETAILS_PATH, {})
    if not isinstance(details, dict):
        details = {}

    synced = []
    skipped = []
    for listing in listings:
        if not isinstance(listing, dict) or not is_current_listing(listing):
            continue
        mls = str(listing.get("mls") or "").strip()
        if not mls:
            continue
        if wanted and mls.upper() not in wanted:
            continue
        try:
            if mls == "PAYK2116208":
                record = winners_record(listing)
            elif is_moxi_listing(listing.get("url") or ""):
                html = fetch(listing["url"]).decode("utf-8", "replace")
                detail = listing_detail_from_html(html)
                page_mls = str(detail.get("mlsnumber") or "").strip()
                if page_mls and page_mls != mls:
                    raise RuntimeError(f"Moxi page MLS {page_mls} does not match {mls}")
                record = public_details_from_moxi(detail, listing)
                urls = photo_urls(detail)
                if not urls:
                    raise RuntimeError("no gallery photos on the Moxi page")
                record["gallery"] = sync_photos(mls, urls, args.skip_photos)
                record["photoCount"] = len(record["gallery"])
            else:
                skipped.append(f"{mls} {listing.get('address')} has no Moxi listing page")
                continue
        except Exception as error:
            skipped.append(f"{mls} {listing.get('address')}: {error}")
            continue
        details[mls] = record
        synced.append(f"{mls} {listing.get('address')} photos={record.get('photoCount')}")

    DETAILS_PATH.write_text(json.dumps(details, indent=2, ensure_ascii=False) + "\n")
    print(f"Synced {len(synced)}")
    for line in synced:
        print(" ", line)
    if skipped:
        print(f"Skipped {len(skipped)}")
        for line in skipped:
            print(" ", line)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
