#!/usr/bin/env python3
"""Generate one static HTML page per listing in listings.json.

Pages live at listings/<slug>.html. Card facts come from listings.json.
Rich public details and photo galleries come from listing-details.json when
that file has a matching MLS entry. Sold listings fall back to the card
fields and keep the credited team agents.
"""
from __future__ import annotations

import html
import importlib.util
import json
import os
import re
from urllib.parse import quote_plus

from _images import GALLERY_WIDTHS, THUMB_WIDTHS, picture_html, webp_path, file_exists
from _listing_cards import (
    _agent_label,
    _agent_names,
    _baths_label,
    _can_show_photo,
    _esc,
    _format_date,
    _money,
    _safe_http_url,
    _safe_image,
    _side_label,
    card_html,
    group_of,
    listing_slugs,
    load_listings,
    status_class,
)

HERE = os.path.dirname(os.path.abspath(__file__))
LISTINGS_DIR = os.path.join(HERE, "listings")
DETAILS_PATH = os.path.join(HERE, "listing-details.json")
SITE = "https://adamdruckgroup.com"
OFFICE_PHONE = "(717) 487-2579"
OFFICE_TEL = "+17174872579"
BROKERAGE_LINE = "Adam Druck Group | Coldwell Banker Realty"
OFFICE_ADDRESS = "2451 Kingston Ct, York, PA 17402"
BRIGHT_DISCLAIMER = "Listing information deemed reliable but not guaranteed."
HERO_IMAGE = f"{SITE}/images/hero/york-hero.jpg"

from _community_seo import CITY_TO_SLUG, PLACES_BY_SLUG, ZIP_TO_SLUG

COMMUNITY_PAGES = {
    city: (f"/communities/{slug}.html", PLACES_BY_SLUG[slug]["name"] + (", PA" if not PLACES_BY_SLUG[slug]["name"].endswith("PA") else ""))
    for city, slug in CITY_TO_SLUG.items()
}

TEAM = {
    "Adam Druck": {
        "href": "/team/adam-druck.html",
        "phone": "(717) 487-2579",
        "tel": "+17174872579",
    },
    "Trevor Stuck": {
        "href": "/team/trevor-stuck.html",
        "phone": "(717) 599-2375",
        "tel": "+17175992375",
    },
    "Zach Keller": {
        "href": "/team/zach-keller.html",
        "phone": "(717) 487-2579",
        "tel": "+17174872579",
    },
    "Katie Kopp": {
        "href": "/team/katie-kopp.html",
        "phone": "(717) 578-4183",
        "tel": "+17175784183",
    },
    "Tyler Zeller": {
        "href": "/team/tyler-zeller.html",
        "phone": "(717) 891-6430",
        "tel": "+17178916430",
    },
    "Amanda Eisenhart": {
        "href": "/team/amanda-eisenhart.html",
        "phone": "(717) 659-4844",
        "tel": "+17176594844",
    },
}

_shell_spec = importlib.util.spec_from_file_location(
    "shell_mod", os.path.join(HERE, "_page-shell.py")
)
_shell_mod = importlib.util.module_from_spec(_shell_spec)
_shell_spec.loader.exec_module(_shell_mod)
shell = _shell_mod.shell
jsonld_script = _shell_mod.jsonld_script


def load_listing_details(path=None):
    details_path = path or DETAILS_PATH
    if not os.path.isfile(details_path):
        return {}
    with open(details_path, encoding="utf-8") as handle:
        data = json.load(handle)
    return data if isinstance(data, dict) else {}


def details_for(listing, details_map):
    mls = str(listing.get("mls") or "").strip()
    row = details_map.get(mls) if mls else None
    return row if isinstance(row, dict) else {}


def _clip(text, limit):
    value = re.sub(r"\s+", " ", str(text or "")).strip()
    if len(value) <= limit:
        return value
    cut = value[: max(0, limit - 1)].rsplit(" ", 1)[0].rstrip(" ,;:-")
    if not cut:
        cut = value[: max(0, limit - 1)]
    return cut + "…"


def full_address(listing):
    street = str(listing.get("address") or "Listing").strip()
    city = str(listing.get("city") or "").strip()
    state = str(listing.get("state") or "").strip()
    zip_code = str(listing.get("zip") or "").strip()
    place = ", ".join(part for part in (city, state) if part)
    tail = " ".join(part for part in (place, zip_code) if part)
    return ", ".join(part for part in (street, tail) if part)


def page_title(listing, used=None):
    street = str(listing.get("address") or "Listing").strip()
    city = str(listing.get("city") or "").strip()
    state = str(listing.get("state") or "").strip()
    sold = group_of(listing) == "sold"
    mls = str(listing.get("mls") or "").strip()
    candidates = []
    if sold:
        candidates.extend(
            [
                f"Sold: {street}, {city}, {state}",
                f"{street}, {city} | Sold",
                f"{street} | Sold",
            ]
        )
    candidates.extend(
        [
            f"{street}, {city}, {state}",
            f"{street}, {city}",
            f"{street} | ADG",
        ]
    )
    title = ""
    for candidate in candidates:
        if candidate and len(candidate) <= 60:
            title = candidate
            break
    if not title:
        title = _clip(f"{street}, {city}", 60)
    if used is not None:
        if title in used and mls:
            suffix = f" | {mls}"
            title = _clip(title, 60 - len(suffix)) + suffix
        used.add(title)
    return title


def page_description(listing, details=None):
    details = details or {}
    status = str(listing.get("status") or "Listing").strip()
    sold = group_of(listing) == "sold"
    amount = listing.get("soldPrice") if sold else listing.get("price")
    price = _money(amount) if amount not in (None, "") else ""
    facts = []
    if listing.get("beds") not in (None, ""):
        facts.append(f"{listing.get('beds')} bed")
    if listing.get("bathsFull") is not None or listing.get("bathsHalf") is not None:
        facts.append(f"{_baths_label(listing)} bath")
    sqft = details.get("sqftAboveGrade") or listing.get("sqft")
    if sqft:
        try:
            facts.append(f"{int(sqft):,} sq ft")
        except (TypeError, ValueError):
            pass
    mls = str(listing.get("mls") or "").strip()
    parts = [f"{status}: {full_address(listing)}."]
    if price:
        parts.append(f"{'Sold price' if sold else 'Price'} {price}.")
    if facts:
        parts.append(", ".join(facts) + ".")
    if mls:
        parts.append(f"MLS #{mls}.")
    parts.append("Adam Druck Group, York, PA.")
    text = " ".join(parts)
    if len(text) <= 160:
        return text
    short = " ".join(parts[:-1] + ["Adam Druck Group."])
    return short if len(short) <= 160 else _clip(short, 160)


def listing_lastmod(listing, fallback):
    for key in ("closeDate", "pendingDate", "listed"):
        value = listing.get(key)
        if isinstance(value, str) and re.match(r"^\d{4}-\d{2}-\d{2}$", value):
            return value
    return fallback


def _abs_image(src):
    path = _safe_image(src)
    if not path:
        return ""
    if path.startswith("http://") or path.startswith("https://"):
        return path
    return SITE + "/" + path.lstrip("/")


def _local_image(src):
    path = _safe_image(src)
    if not path:
        return ""
    if path.startswith("http://") or path.startswith("https://"):
        return path
    return "/" + path.lstrip("/")


def _file_ok(src):
    path = _safe_image(src)
    if not path:
        return False
    if path.startswith("http://") or path.startswith("https://"):
        return True
    return os.path.isfile(os.path.join(HERE, path.lstrip("/")))


def _photo_ok(listing):
    if not _can_show_photo(listing):
        return False
    src = _safe_image(listing.get("image"))
    if not src or src.startswith("http"):
        return bool(src)
    return os.path.isfile(os.path.join(HERE, src.lstrip("/")))


def _community_links(listing):
    city = str(listing.get("city") or "").strip().lower()
    zip_code = str(listing.get("zip") or "").strip()
    links = []
    match = COMMUNITY_PAGES.get(city)
    if match:
        links.append(match)
    zip_slug = ZIP_TO_SLUG.get(zip_code)
    if zip_slug:
        place = PLACES_BY_SLUG[zip_slug]
        href = f"/communities/{zip_slug}.html"
        if not any(existing == href for existing, _label in links):
            links.append((href, place["h1"]))
    return links


def _residence_type(listing):
    kind = str(listing.get("propertyType") or "").strip()
    if kind == "Residential":
        return "SingleFamilyResidence"
    return "Residence"


def _availability(status):
    text = str(status or "").strip().lower()
    if text == "active" or text == "new listing":
        return "https://schema.org/InStock"
    if "coming" in text:
        return "https://schema.org/PreOrder"
    if "pending" in text or "contract" in text:
        return "https://schema.org/LimitedAvailability"
    return ""


def _intish(value):
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return None


def _fmt_sqft(value):
    number = _intish(value)
    return f"{number:,}" if number is not None else ""


def _fmt_acres(value):
    try:
        number = float(value)
    except (TypeError, ValueError):
        return ""
    if number <= 0:
        return ""
    text = f"{number:.2f}".rstrip("0").rstrip(".")
    return f"{text} acres"


def _present(value):
    if value in (None, "", [], {}):
        return False
    if isinstance(value, str) and not value.strip():
        return False
    return True


def gallery_photos(listing, details):
    photos = []
    if listing.get("photoAllowed") is False:
        return photos
    gallery = details.get("gallery") if details else None
    if isinstance(gallery, list):
        for src in gallery:
            path = _safe_image(src)
            if path and path not in photos and _file_ok(path):
                photos.append(path)
    if photos:
        return photos
    if _photo_ok(listing):
        lead = _safe_image(listing.get("image"))
        if lead:
            photos.append(lead)
    extra = listing.get("gallery")
    if isinstance(extra, list) and listing.get("photoAllowed") is not False:
        for src in extra:
            path = _safe_image(src)
            if path and path not in photos and _file_ok(path):
                photos.append(path)
    return photos


def listing_jsonld(listing, slug, title, description, image_url, details=None, photos=None):
    details = details or {}
    photos = photos or []
    canonical = f"{SITE}/listings/{slug}.html"
    sold = group_of(listing) == "sold"
    address = {
        "@type": "PostalAddress",
        "streetAddress": listing.get("address") or "",
        "addressLocality": listing.get("city") or "",
        "addressRegion": listing.get("state") or "",
        "postalCode": listing.get("zip") or "",
        "addressCountry": "US",
    }
    residence = {
        "@type": _residence_type(listing),
        "name": full_address(listing),
        "address": address,
    }
    if listing.get("beds") not in (None, ""):
        residence["numberOfBedrooms"] = listing.get("beds")
    baths = None
    if listing.get("bathsFull") is not None or listing.get("bathsHalf") is not None:
        try:
            baths = float(_baths_label(listing))
        except (TypeError, ValueError):
            baths = None
    if baths is not None:
        residence["numberOfBathroomsTotal"] = baths
    sqft = details.get("sqftAboveGrade") or listing.get("sqft")
    if sqft:
        try:
            residence["floorSize"] = {
                "@type": "QuantitativeValue",
                "value": int(sqft),
                "unitCode": "FTK",
            }
        except (TypeError, ValueError):
            pass
    if details.get("yearBuilt"):
        residence["yearBuilt"] = details.get("yearBuilt")
    gallery_urls = [_abs_image(src) for src in photos[:8] if _abs_image(src)]
    if gallery_urls:
        residence["image"] = gallery_urls if len(gallery_urls) > 1 else gallery_urls[0]
    elif image_url:
        residence["image"] = image_url
    if details.get("latitude") not in (None, "") and details.get("longitude") not in (None, ""):
        residence["geo"] = {
            "@type": "GeoCoordinates",
            "latitude": details.get("latitude"),
            "longitude": details.get("longitude"),
        }

    public_description = details.get("remarks") or description
    listing_node = {
        "@type": "RealEstateListing",
        "@id": canonical + "#listing",
        "name": title,
        "url": canonical,
        "description": _clip(public_description, 5000),
        "about": residence,
        "broker": {"@id": f"{SITE}/#organization"},
    }
    if listing.get("listed"):
        listing_node["datePosted"] = listing.get("listed")
    if gallery_urls:
        listing_node["image"] = gallery_urls if len(gallery_urls) > 1 else gallery_urls[0]
    elif image_url:
        listing_node["image"] = image_url
    if listing.get("mls"):
        listing_node["identifier"] = str(listing.get("mls"))

    if not sold:
        price = listing.get("price")
        availability = _availability(listing.get("status"))
        if price not in (None, "") and availability:
            listing_node["offers"] = {
                "@type": "Offer",
                "price": price,
                "priceCurrency": "USD",
                "availability": availability,
                "url": canonical,
                "seller": {"@id": f"{SITE}/#organization"},
            }
    return jsonld_script({"@context": "https://schema.org", **listing_node})


def _baths_detail(listing):
    bits = []
    if listing.get("bathsFull") is not None:
        bits.append(f"{listing.get('bathsFull')} full")
    if listing.get("bathsHalf") is not None:
        bits.append(f"{listing.get('bathsHalf')} half")
    label = _baths_label(listing)
    if bits:
        return f"{label} ({', '.join(bits)})"
    return label


def _sqft_highlight(listing, details):
    above = details.get("sqftAboveGrade") or listing.get("sqft")
    total = details.get("sqftTotalFinished")
    below = details.get("sqftBelowGradeFinished")
    above_label = _fmt_sqft(above)
    total_label = _fmt_sqft(total)
    below_n = _intish(below) or 0
    if above_label and total_label and below_n > 0 and total_label != above_label:
        return f"{above_label} sq ft above grade · {total_label} sq ft total finished"
    if above_label:
        return f"{above_label} sq ft"
    if total_label:
        return f"{total_label} sq ft"
    return ""


def _lot_label(details):
    acres = _fmt_acres(details.get("lotAcres"))
    lot_sqft = _fmt_sqft(details.get("lotSqft"))
    if acres and lot_sqft:
        return f"{acres} · {lot_sqft} sq ft"
    return acres or (f"{lot_sqft} sq ft" if lot_sqft else "")


def _facts_rows(listing, details):
    sold = group_of(listing) == "sold"
    rows = [
        ("Status", listing.get("status") or ""),
        ("Address", listing.get("address") or ""),
        ("City", listing.get("city") or ""),
        ("State", listing.get("state") or ""),
        ("ZIP", listing.get("zip") or ""),
    ]
    if sold:
        if listing.get("soldPrice") not in (None, ""):
            rows.append(("Sold price", _money(listing.get("soldPrice"))))
        if listing.get("price") not in (None, ""):
            rows.append(("List price", _money(listing.get("price"))))
        if listing.get("closeDate"):
            rows.append(("Close date", _format_date(listing.get("closeDate")) or listing.get("closeDate")))
    else:
        if listing.get("price") not in (None, ""):
            rows.append(("Price", _money(listing.get("price"))))
        if listing.get("listed"):
            rows.append(("Listed", _format_date(listing.get("listed")) or listing.get("listed")))
        if listing.get("pendingDate"):
            rows.append(("Pending date", _format_date(listing.get("pendingDate")) or listing.get("pendingDate")))
    if listing.get("propertyType"):
        rows.append(("Property type", listing.get("propertyType")))
    if listing.get("beds") not in (None, ""):
        rows.append(("Bedrooms", listing.get("beds")))
    if listing.get("bathsFull") is not None or listing.get("bathsHalf") is not None:
        rows.append(("Bathrooms", _baths_detail(listing)))
    sqft_label = _sqft_highlight(listing, details)
    if sqft_label:
        rows.append(("Square feet", sqft_label.replace(" sq ft", "")))
    if listing.get("mls"):
        rows.append(("MLS #", listing.get("mls")))
    if listing.get("brokerage"):
        rows.append(("Brokerage", listing.get("brokerage")))
    names = _agent_names(listing)
    if names:
        rows.append(("Credited agents", ", ".join(names)))
    side = _side_label(listing)
    if side:
        rows.append(("Team role", side))
    return [(label, value) for label, value in rows if value not in (None, "")]


def _agent_block(listing):
    names = _agent_names(listing)
    if not names:
        return ""
    items = []
    for name in names:
        info = TEAM.get(name)
        if info:
            items.append(
                "<li>"
                f'<a href="{_esc(info["href"])}">{_esc(name)}</a>'
                f' · <a href="tel:{_esc(info["tel"])}">{_esc(info["phone"])}</a>'
                "</li>"
            )
        else:
            items.append(f"<li>{_esc(name)}</li>")
    credit = _agent_label(listing) or ("Credited agents: " + ", ".join(names))
    return (
        '<section class="listing-detail__agents">'
        f"<h2>Team credit</h2><p>{_esc(credit)}</p>"
        f"<ul>{''.join(items)}</ul></section>"
    )


def _remarks_html(remarks):
    text = str(remarks or "").strip()
    if not text:
        return ""
    blocks = [part.strip() for part in re.split(r"\n\s*\n", text) if part.strip()]
    if len(blocks) == 1 and len(blocks[0]) > 420:
        sentences = re.split(r"(?<=[.!?])\s+", blocks[0])
        grouped = []
        current = []
        for sentence in sentences:
            current.append(sentence)
            if len(current) >= 3:
                grouped.append(" ".join(current))
                current = []
        if current:
            grouped.append(" ".join(current))
        blocks = grouped or blocks
    paragraphs = "".join(f"<p>{_esc(block)}</p>" for block in blocks)
    return (
        '<section class="listing-copy">'
        "<h2>About this home</h2>"
        f'<div class="listing-copy__remarks">{paragraphs}</div>'
        "</section>"
    )


def _detail_grid(title, rows):
    items = [(label, value) for label, value in rows if _present(value)]
    if not items:
        return ""
    cells = "".join(
        "<div class='listing-specs__item'>"
        f"<dt>{_esc(label)}</dt><dd>{_esc(value)}</dd>"
        "</div>"
        for label, value in items
    )
    return (
        f'<section class="listing-specs"><h2>{_esc(title)}</h2>'
        f'<dl class="listing-specs__grid">{cells}</dl></section>'
    )


def _hoa_label(details):
    fee = details.get("hoaFee")
    includes = details.get("hoaIncludes")
    money = _money(fee) if fee not in (None, "") else ""
    if money and includes:
        return f"{money}/month · {includes}"
    if money:
        return f"{money}/month"
    return includes or ""


def _structured_details(listing, details):
    sold = group_of(listing) == "sold"
    overview = [
        ("Status", listing.get("status") or ""),
        ("Property type", listing.get("propertyType") or ""),
        ("Style", details.get("style") or ""),
        ("Stories / levels", details.get("stories") or ""),
        ("Year built", details.get("yearBuilt") or ""),
        ("Subdivision", details.get("subdivision") or ""),
        ("County", details.get("county") or ""),
        ("Listed date", _format_date(listing.get("listed")) or listing.get("listed") or ""),
        ("MLS #", listing.get("mls") or ""),
    ]
    if sold:
        overview = [row for row in overview if row[0] != "Listed date"]
        if listing.get("closeDate"):
            overview.append(("Close date", _format_date(listing.get("closeDate")) or listing.get("closeDate")))
    interior = [
        ("Above-grade sq ft", _fmt_sqft(details.get("sqftAboveGrade") or listing.get("sqft"))),
        ("Below-grade finished sq ft", _fmt_sqft(details.get("sqftBelowGradeFinished")) if (_intish(details.get("sqftBelowGradeFinished")) or 0) > 0 else ""),
        ("Total finished sq ft", _fmt_sqft(details.get("sqftTotalFinished"))),
        ("Bedrooms", listing.get("beds") if listing.get("beds") not in (None, "") else ""),
        ("Bathrooms", _baths_detail(listing) if listing.get("bathsFull") is not None or listing.get("bathsHalf") is not None else ""),
        ("Basement", details.get("basement") or ""),
        ("Heating", details.get("heating") or ""),
        ("Cooling", details.get("cooling") or ""),
        ("Fuel", details.get("fuel") or ""),
        ("Flooring", details.get("flooring") or ""),
        ("Fireplace", details.get("fireplace") or ""),
        ("Appliances", details.get("appliances") or ""),
        ("Rooms", details.get("rooms") or ""),
    ]
    exterior = [
        ("Lot size", _lot_label(details)),
        ("Exterior", details.get("exterior") or ""),
        ("Roof", details.get("roof") or ""),
        ("Garage and parking", details.get("garage") or details.get("parking") or ""),
        ("Water", details.get("water") or ""),
        ("Sewer", details.get("sewer") or ""),
    ]
    taxes = details.get("annualTaxes")
    schools = [
        ("Annual taxes", _money(taxes) if taxes not in (None, "") else ""),
        ("HOA / condo fee", _hoa_label(details)),
        ("School district", details.get("schoolDistrict") or ""),
        ("Elementary school", details.get("elementarySchool") or ""),
        ("Middle school", details.get("middleSchool") or ""),
        ("High school", details.get("highSchool") or ""),
    ]
    blocks = [
        _detail_grid("Property overview", overview),
        _detail_grid("Interior and systems", interior),
        _detail_grid("Exterior, lot, and utilities", exterior),
        _detail_grid("Taxes, HOA, and schools", schools),
    ]
    html_blocks = "".join(block for block in blocks if block)
    if html_blocks:
        return html_blocks
    facts = "".join(
        f"<tr><th scope='row'>{_esc(label)}</th><td>{_esc(value)}</td></tr>"
        for label, value in _facts_rows(listing, details)
    )
    return (
        "<section class='listing-specs'><h2>Property facts</h2>"
        "<table class='listing-detail__facts'><tbody>"
        f"{facts}</tbody></table></section>"
    )


NEARBY_CITIES = {
    "york": {"dallastown", "red lion", "dover", "manchester", "york haven", "mount wolf", "wrightsville", "spring grove", "etters", "jacobus", "windsor", "yorkana"},
    "hanover": {"abbottstown", "east berlin", "littlestown", "new oxford", "gettysburg", "spring grove", "mcknightstown"},
    "dallastown": {"york", "red lion", "yoe", "jacobus", "loganville"},
    "red lion": {"york", "dallastown", "felton", "windsor", "yoe"},
    "dover": {"york", "manchester", "dillsburg"},
    "felton": {"red lion", "york", "airville", "windsor"},
    "etters": {"york", "manchester", "york haven", "lewisberry"},
    "gettysburg": {"hanover", "east berlin", "new oxford", "littlestown"},
    "east berlin": {"hanover", "gettysburg", "abbottstown", "new oxford"},
    "abbottstown": {"hanover", "east berlin", "new oxford", "york"},
    "harrisburg": {"camp hill", "mechanicsburg", "new cumberland", "middletown", "marysville", "lemoyne"},
}


def _city_key(listing):
    return str(listing.get("city") or "").strip().lower()


def _price_of(listing):
    sold = group_of(listing) == "sold"
    amount = listing.get("soldPrice") if sold else listing.get("price")
    try:
        return float(amount)
    except (TypeError, ValueError):
        return None


def _city_rank(home, other):
    city = _city_key(home)
    other_city = _city_key(other)
    if city and city == other_city:
        return 0
    nearby = NEARBY_CITIES.get(city) or set()
    if other_city and other_city in nearby:
        return 1
    if city and city in (NEARBY_CITIES.get(other_city) or set()):
        return 1
    return 2


def similar_listings(listing, listings, limit=4):
    """Pick 3-4 other current listings by city proximity, then nearest price.

    Recently sold listings fill in only when fewer than 3 current homes remain.
    """
    mls = str(listing.get("mls") or "").strip()
    price = _price_of(listing)

    def sort_key(row):
        other_price = _price_of(row)
        delta = abs((other_price or 0) - (price or 0)) if price is not None else 10**12
        recency = str(row.get("listed") or row.get("pendingDate") or row.get("closeDate") or "")
        return (_city_rank(listing, row), delta, recency)

    current = []
    sold = []
    for row in listings:
        if not isinstance(row, dict):
            continue
        other = str(row.get("mls") or "").strip()
        if not other or other == mls:
            continue
        if group_of(row) == "sold":
            sold.append(row)
        else:
            current.append(row)
    current.sort(key=sort_key)
    picked = current[:limit]
    if len(picked) < 3:
        sold.sort(
            key=lambda row: (
                _city_rank(listing, row),
                str(row.get("closeDate") or ""),
            ),
            reverse=False,
        )
        sold.sort(key=lambda row: str(row.get("closeDate") or ""), reverse=True)
        sold.sort(key=lambda row: _city_rank(listing, row))
        for row in sold:
            picked.append(row)
            if len(picked) >= 3:
                break
        if len(picked) < limit:
            for row in sold:
                if row in picked:
                    continue
                picked.append(row)
                if len(picked) >= limit:
                    break
    return picked[:limit]


def similar_html(listing, listings, slugs):
    rows = similar_listings(listing, listings)
    if not rows:
        return ""
    cards = "\n      ".join(card_html(row, slugs) for row in rows)
    return f"""
<section class="section listing-similar">
  <div class="section__inner">
    <h2>Similar homes</h2>
    <div class="listings__grid">
      {cards}
    </div>
  </div>
</section>
"""


def home_value_cta_html():
    return """
<aside class="home-value-cta">
  <p class="home-value-cta__text">What's my home worth?</p>
  <a class="btn btn--primary" href="/home-value.html">What's my home worth?</a>
</aside>
"""


def _hero_html(listing, photos):
    street = listing.get("address") or "this property"
    count = len(photos)
    if not photos:
        sold = group_of(listing) == "sold"
        label = "Adam Druck Group" if sold else "Photo coming soon"
        return (
            '<div class="listing-hero listing-hero--empty">'
            f'<div class="listing-detail__placeholder"><span>{_esc(label)}</span></div>'
            "</div>"
        )

    def img_tag(src, index, *, thumb=False):
        alt = listing.get("imageAlt") if index == 0 else f"Photo {index + 1} of {street}"
        local = _local_image(src)
        if thumb:
            return picture_html(
                local,
                alt or f"Photo of {street}",
                width=240,
                height=160,
                loading="lazy",
                sizes="84px",
                widths=THUMB_WIDTHS,
                root_slash=True,
            )
        lcp = index == 0
        return picture_html(
            local,
            alt or f"Photo of {street}",
            width=1200,
            height=800,
            loading="" if lcp else "lazy",
            fetchpriority="high" if lcp else None,
            sizes="(max-width: 860px) 100vw, 720px",
            widths=GALLERY_WIDTHS,
            root_slash=True,
        )

    layout = (
        "is-one" if count == 1
        else "is-two" if count == 2
        else "is-three" if count == 3
        else "is-four" if count == 4
        else "is-many"
    )
    tiles = []
    preview = photos[:5] if count >= 5 else photos
    for index, src in enumerate(preview):
        role = "listing-hero__main" if index == 0 else "listing-hero__tile"
        tiles.append(
            f'<button type="button" class="{role}" data-gallery-open="{index}" '
            f'aria-label="Open photo {index + 1} of {count}">'
            f"{img_tag(src, index)}</button>"
        )
    thumbs = []
    if count > 1:
        for index, src in enumerate(photos):
            thumbs.append(
                f'<button type="button" class="listing-hero__thumb" data-gallery-open="{index}" '
                f'aria-label="Show photo {index + 1}">'
                f"{img_tag(src, index, thumb=True)}</button>"
            )
    see_all = ""
    if count > 1:
        see_all = (
            f'<button type="button" class="listing-hero__all" data-gallery-open="0">'
            f"See all {count} photos</button>"
        )
    thumbs_html = (
        f'<div class="listing-hero__thumbs" aria-label="Listing photos">{"".join(thumbs)}</div>'
        if thumbs
        else ""
    )
    payload = html.escape(json.dumps([_local_image(src) for src in photos]), quote=True)
    return f"""
<div class="listing-hero {layout}" data-listing-gallery data-gallery="{payload}">
  <div class="listing-hero__stage">
    {''.join(tiles)}
    <span class="listing-hero__count">1 / {count}</span>
    {see_all}
  </div>
  {thumbs_html}
</div>
<div class="listing-lightbox" id="listingLightbox" hidden>
  <div class="listing-lightbox__dialog" role="dialog" aria-modal="true" aria-label="Listing photo gallery">
    <button type="button" class="listing-lightbox__close" data-gallery-close aria-label="Close gallery">Close</button>
    <button type="button" class="listing-lightbox__nav listing-lightbox__nav--prev" data-gallery-prev aria-label="Previous photo">Prev</button>
    <img class="listing-lightbox__image" alt="" />
    <button type="button" class="listing-lightbox__nav listing-lightbox__nav--next" data-gallery-next aria-label="Next photo">Next</button>
    <p class="listing-lightbox__count" data-gallery-count></p>
  </div>
</div>
"""


def _highlights_html(listing, details):
    sold = group_of(listing) == "sold"
    status = str(listing.get("status") or "Listing")
    amount = listing.get("soldPrice") if sold else listing.get("price")
    price = _money(amount) if amount not in (None, "") else ""
    items = []
    if price:
        items.append(("Price", price))
    items.append(("Status", status))
    if listing.get("beds") not in (None, ""):
        items.append(("Beds", listing.get("beds")))
    if listing.get("bathsFull") is not None or listing.get("bathsHalf") is not None:
        items.append(("Baths", _baths_detail(listing)))
    sqft = _sqft_highlight(listing, details)
    if sqft:
        items.append(("Sq ft", sqft))
    lot = _lot_label(details)
    if lot:
        items.append(("Lot", lot))
    if details.get("yearBuilt"):
        items.append(("Year built", details.get("yearBuilt")))
    if listing.get("mls"):
        items.append(("MLS #", listing.get("mls")))
    cells = []
    for label, value in items:
        extra = ""
        if label == "Status":
            extra = f' <span class="listing-card__status {status_class(status)}">{_esc(value)}</span>'
            cells.append(
                f'<div class="listing-highlights__item"><span>{_esc(label)}</span>{extra}</div>'
            )
        else:
            cells.append(
                f'<div class="listing-highlights__item"><span>{_esc(label)}</span><strong>{_esc(value)}</strong></div>'
            )
    return f'<div class="listing-highlights">{"".join(cells)}</div>'


def _tour_map_html(listing, details):
    buttons = []
    tour = _safe_http_url(details.get("virtualTourUrl") or "")
    if tour:
        buttons.append(
            f'<a class="btn btn--primary" href="{_esc(tour)}" target="_blank" rel="noopener">3D / Virtual Tour</a>'
        )
    lat = details.get("latitude")
    lng = details.get("longitude")
    if lat not in (None, "") and lng not in (None, ""):
        maps = f"https://www.google.com/maps/search/?api=1&query={lat},{lng}"
    else:
        maps = "https://www.google.com/maps/search/?api=1&query=" + quote_plus(full_address(listing))
    buttons.append(
        f'<a class="btn btn--ghost" href="{_esc(maps)}" target="_blank" rel="noopener">View on Google Maps</a>'
    )
    return (
        '<section class="listing-tour">'
        "<h2>Tour and map</h2>"
        f'<div class="page-lead__cta listing-tour__cta">{"".join(buttons)}</div>'
        "</section>"
    )


def listing_body(listing, slug, details=None, listings=None, slugs=None):
    details = details or {}
    listings = listings or []
    slugs = slugs or {}
    sold = group_of(listing) == "sold"
    status = str(listing.get("status") or "Listing")
    street = listing.get("address") or "Listing"
    address = full_address(listing)
    amount = listing.get("soldPrice") if sold else listing.get("price")
    price = _money(amount) if amount not in (None, "") else ""
    parent_href = "/sales.html" if sold else "/homes-for-sale-york-pa.html"
    parent_label = "Recent Sales" if sold else "Homes for Sale"
    moxi = _safe_http_url(listing.get("url") or "")
    community = _community_links(listing)
    photos = gallery_photos(listing, details)

    notice = ""
    if sold:
        closed = _format_date(listing.get("closeDate")) if listing.get("closeDate") else ""
        notice = (
            '<p class="listing-detail__notice listing-detail__notice--sold">'
            "This property is sold and is not currently offered for sale."
            + (f" Closed {_esc(closed)}." if closed else "")
            + "</p>"
        )
    elif status in ("Pending", "Under Contract"):
        pending = _format_date(listing.get("pendingDate")) if listing.get("pendingDate") else ""
        notice = (
            '<p class="listing-detail__notice">'
            f"This listing is {_esc(status)} and is not currently offered as an active listing."
            + (f" Status date {_esc(pending)}." if pending else "")
            + "</p>"
        )
    elif status == "Coming Soon":
        notice = (
            '<p class="listing-detail__notice">'
            "This listing is Coming Soon."
            "</p>"
        )

    cta = []
    if moxi:
        label = (
            "View full Coldwell Banker / MLS listing"
            if "/listing/" in moxi
            else "Search Coldwell Banker / MLS listings"
        )
        cta.append(
            f'<a class="btn btn--primary" href="{_esc(moxi)}" target="_blank" rel="noopener">'
            f"{label}</a>"
        )
    cta.append('<a class="btn btn--ghost" href="/contact.html">Contact the team</a>')
    cta.append(f'<a class="btn btn--ghost" href="tel:{OFFICE_TEL}">{OFFICE_PHONE}</a>')

    related = [f'<a href="{parent_href}">{parent_label}</a>']
    for href, label in community:
        related.append(f'<a href="{_esc(href)}">{_esc(label)}</a>')
    if parent_href != "/homes-for-sale-york-pa.html":
        related.append('<a href="/homes-for-sale-york-pa.html">Homes for sale in York, PA</a>')
    if parent_href != "/sales.html":
        related.append('<a href="/sales.html">Recent sales</a>')
    related.extend(
        [
            '<a href="/buy.html">Buy</a>',
            '<a href="/sell.html">Sell</a>',
            '<a href="/contact.html">Contact</a>',
            '<a href="/home-value.html">Home value</a>',
        ]
    )

    date_bits = []
    if listing.get("listed"):
        date_bits.append(f"Listed {_format_date(listing.get('listed')) or listing.get('listed')}")
    if listing.get("pendingDate"):
        date_bits.append(
            f"{status} {_format_date(listing.get('pendingDate')) or listing.get('pendingDate')}"
        )
    if listing.get("closeDate"):
        date_bits.append(f"Closed {_format_date(listing.get('closeDate')) or listing.get('closeDate')}")
    date_context = " · ".join(date_bits)
    credit = details.get("listingCredit") or ""
    credit_html = f"<p>{_esc(credit)}</p>" if credit else ""

    return f"""
<nav class="listing-detail__crumb" aria-label="Breadcrumb">
  <ol>
    <li><a href="/">Home</a></li>
    <li><a href="{parent_href}">{parent_label}</a></li>
    <li aria-current="page">{_esc(street)}</li>
  </ol>
</nav>

<section class="page-lead listing-detail">
  <div class="page-lead__inner">
    <p class="eyebrow page-lead__eyebrow">
      <span class="listing-card__status {status_class(status)}">{_esc(status)}</span>
      · MLS #{_esc(listing.get("mls") or "")}
    </p>
    <h1 class="page-lead__title">{_esc(address)}</h1>
    {f'<p class="listing-detail__price">{_esc(price)}</p>' if price else ""}
    {notice}
    {_highlights_html(listing, details)}
    <p class="page-lead__lede">{_esc(BROKERAGE_LINE)} · {OFFICE_ADDRESS} · {OFFICE_PHONE}</p>
    <div class="page-lead__cta">{"".join(cta)}</div>
  </div>
</section>

<section class="section listing-detail">
  <div class="section__inner">
    {_hero_html(listing, photos)}
    {_remarks_html(details.get("remarks"))}
    {_structured_details(listing, details)}
    {_tour_map_html(listing, details)}
    {_agent_block(listing)}
    {home_value_cta_html()}
    <div class="page-lead__cta listing-detail__cta-bottom">{"".join(cta)}</div>
  </div>
</section>

{similar_html(listing, listings, slugs)}

<section class="section section--cream">
  <div class="section__inner">
    <h2>More from Adam Druck Group</h2>
    <p class="listing-detail__links">{" · ".join(related)}</p>
    <div class="listing-detail__compliance">
      <p><strong>{_esc(BROKERAGE_LINE)}</strong></p>
      {credit_html}
      <p>{_esc(OFFICE_ADDRESS)}</p>
      <p>Public business phone: <a href="tel:{OFFICE_TEL}">{OFFICE_PHONE}</a></p>
      <p>Equal Housing Opportunity</p>
      <p>Bright MLS. {_esc(BRIGHT_DISCLAIMER)} MLS #{_esc(listing.get("mls") or "")}. Status: {_esc(status)}.{(" " + _esc(date_context) + ".") if date_context else ""}</p>
      <p>Listing details on this page come from the team's listing file. Confirm current information with the brokerage or the MLS listing.</p>
    </div>
  </div>
</section>
"""


def render_listing_page(listing, slug, title, description, details=None, listings=None, slugs=None):
    details = details or {}
    sold = group_of(listing) == "sold"
    parent_name = "Recent Sales" if sold else "Homes for Sale"
    parent_url = f"{SITE}/sales.html" if sold else f"{SITE}/homes-for-sale-york-pa.html"
    canonical_slug = f"listings/{slug}.html"
    canonical = f"{SITE}/{canonical_slug}"
    photos = gallery_photos(listing, details)
    image_url = _abs_image(photos[0]) if photos else (_abs_image(listing.get("image")) if _photo_ok(listing) else HERO_IMAGE)
    photos_for_preload = photos
    preload = ""
    if photos_for_preload:
        lead = _local_image(photos_for_preload[0])
        webp = webp_path(lead, 800)
        href = webp if file_exists(webp) else lead.lstrip("/")
        mime = ' type="image/webp"' if href.endswith(".webp") else ""
        preload = f'<link rel="preload" as="image" href="/{href.lstrip("/")}"{mime} fetchpriority="high" />\n'
    extra = listing_jsonld(
        listing,
        slug,
        title,
        description,
        image_url if photos or _photo_ok(listing) else "",
        details,
        photos,
    )
    return shell(
        html.escape(title, quote=True),
        html.escape(description, quote=True),
        canonical_slug,
        listing_body(listing, slug, details, listings, slugs),
        preload + extra,
        breadcrumbs=[
            ("Home", f"{SITE}/"),
            (parent_name, parent_url),
            (str(listing.get("address") or "Listing"), canonical),
        ],
        og_image=image_url,
        og_image_width="1200" if photos or _photo_ok(listing) else "2560",
        og_image_height="800" if photos or _photo_ok(listing) else "1707",
    )


def write_slug_map(mapping):
    os.makedirs(LISTINGS_DIR, exist_ok=True)
    path = os.path.join(LISTINGS_DIR, "slugs.json")
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(mapping, handle, indent=2, sort_keys=True)
        handle.write("\n")
    return path


def build_listing_pages():
    listings, _limit = load_listings()
    details_map = load_listing_details()
    mapping = listing_slugs(listings)
    os.makedirs(LISTINGS_DIR, exist_ok=True)
    used_titles = set()
    written = set()
    pages = []
    for listing in listings:
        if not isinstance(listing, dict):
            continue
        mls = str(listing.get("mls") or "").strip()
        slug = mapping.get(mls)
        if not slug:
            continue
        details = details_for(listing, details_map)
        title = page_title(listing, used_titles)
        description = page_description(listing, details)
        html_out = render_listing_page(
            listing, slug, title, description, details, listings, mapping
        )
        filename = f"{slug}.html"
        path = os.path.join(LISTINGS_DIR, filename)
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(html_out)
        written.add(filename)
        pages.append(
            {
                "mls": mls,
                "slug": slug,
                "path": path,
                "lastmod": listing_lastmod(listing, ""),
                "title": title,
                "description": description,
            }
        )

    for name in os.listdir(LISTINGS_DIR):
        if name.endswith(".html") and name not in written:
            os.remove(os.path.join(LISTINGS_DIR, name))

    write_slug_map(mapping)
    return pages


def main():
    pages = build_listing_pages()
    print(f"✓ {len(pages)} listing pages in listings/")


if __name__ == "__main__":
    main()
