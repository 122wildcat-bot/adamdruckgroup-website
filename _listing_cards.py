#!/usr/bin/env python3
"""Server-render listing cards from listings.json.

The browser still hydrates the same grids from listings.json. These cards
exist so a crawler that does not run JavaScript can read address, status,
price, and facts in the HTML. script.js replaces the grid contents when it
loads, so visitors do not see two copies.
"""
from __future__ import annotations

import html
import json
import os
import re
from datetime import datetime
from urllib.parse import urlparse

from _images import picture_html

HERE = os.path.dirname(os.path.abspath(__file__))
LISTINGS_PATH = os.path.join(HERE, "listings.json")
SEARCH_URL = "https://adamdruck.sites.cbmoxi.com/search"
BROKERAGE = "Coldwell Banker Realty"
DETAIL_STATUSES = ("Active", "Coming Soon", "Pending", "Under Contract")
MLS_RE = re.compile(r"^[A-Z0-9-]{3,32}$")
SLUG_RE = re.compile(r"[^a-z0-9]+")

PLACEHOLDER = (
    '<div class="listing-card__placeholder">'
    '<svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true">'
    '<path d="M6 20 L24 7 L42 20 V40 H6 Z"/><path d="M19 40 V28 H29 V40"/></svg>'
    "<span>Photo coming soon</span></div>"
)
BRAND_PLACEHOLDER = (
    '<div class="listing-card__placeholder listing-card__placeholder--brand" aria-hidden="true">'
    '<span class="listing-card__brand-mark"><span>A</span><span>D</span>'
    '<span class="is-g">G</span></span>'
    '<span class="listing-card__brand-rule"></span>'
    '<span class="listing-card__brand-name">Adam Druck Group</span></div>'
)


def load_listings(path=None):
    with open(path or LISTINGS_PATH, encoding="utf-8") as handle:
        data = json.load(handle)
    listings = data.get("listings") if isinstance(data, dict) else None
    if not isinstance(listings, list):
        listings = []
    limit = 6
    if isinstance(data, dict):
        try:
            limit = int(data.get("homepageSoldLimit") or 6)
        except (TypeError, ValueError):
            limit = 6
    return listings, max(1, limit)


def group_of(listing):
    status = str(listing.get("status") or "").lower()
    if "sold" in status:
        return "sold"
    if "pending" in status or "contract" in status:
        return "pending"
    return "newest"


def status_class(status):
    text = str(status or "").lower()
    if "sold" in text:
        return "is-sold"
    if "coming" in text:
        return "is-soon"
    if "contract" in text or "pending" in text:
        return "is-pending"
    if "new" in text:
        return "is-new"
    return "is-active"


def sort_key(listing, group):
    if group == "sold":
        return str(listing.get("closeDate") or "")
    if group == "pending":
        return str(listing.get("pendingDate") or listing.get("listed") or "")
    return str(listing.get("listed") or "")


def slugify_part(value):
    text = SLUG_RE.sub("-", str(value or "").lower()).strip("-")
    return text


def listing_base_slug(listing):
    parts = [
        slugify_part(listing.get("address")),
        slugify_part(listing.get("city")),
        slugify_part(listing.get("state")),
        slugify_part(listing.get("zip")),
    ]
    slug = "-".join(part for part in parts if part)
    return slug or slugify_part(listing.get("mls") or "listing")


def listing_slugs(listings):
    """Map MLS number to a unique /listings/<slug>.html slug."""
    rows = [row for row in listings if isinstance(row, dict)]
    bases = {}
    for listing in rows:
        mls = str(listing.get("mls") or "").strip()
        if not mls:
            continue
        bases.setdefault(listing_base_slug(listing), []).append(mls)

    mapping = {}
    used = set()
    for listing in rows:
        mls = str(listing.get("mls") or "").strip()
        if not mls:
            continue
        base = listing_base_slug(listing)
        slug = base
        if len(bases.get(base) or []) > 1:
            suffix = slugify_part(mls)
            slug = f"{base}-{suffix}" if suffix else base
        if slug in used:
            suffix = slugify_part(mls) or "listing"
            slug = f"{base}-{suffix}"
            n = 2
            while slug in used:
                slug = f"{base}-{suffix}-{n}"
                n += 1
        used.add(slug)
        mapping[mls] = slug
    return mapping


def listing_page_path(listing, slugs=None):
    mls = str(listing.get("mls") or "").strip()
    if not mls:
        return ""
    if slugs is None:
        loaded, _limit = load_listings()
        slugs = listing_slugs(loaded)
    slug = slugs.get(mls)
    return f"/listings/{slug}.html" if slug else ""


def grouped_listings(listings):
    grouped = {"newest": [], "pending": [], "sold": []}
    for listing in listings:
        if not isinstance(listing, dict):
            continue
        grouped[group_of(listing)].append(listing)
    for group, rows in grouped.items():
        rows.sort(key=lambda row: sort_key(row, group), reverse=True)
    return grouped


def _esc(value):
    return html.escape("" if value is None else str(value), quote=True)


def _safe_http_url(url):
    if not isinstance(url, str) or not url.strip():
        return ""
    parsed = urlparse(url.strip())
    if parsed.scheme in ("http", "https") and parsed.netloc:
        return url.strip()
    return ""


def _safe_image(src):
    if not isinstance(src, str):
        return ""
    value = src.strip()
    if not value or value.startswith("//") or re.match(r"^\s*javascript:", value, re.I):
        return ""
    return value


def _can_show_photo(listing):
    if listing.get("photoAllowed") is False:
        return False
    return bool(_safe_image(listing.get("image")))


def _money(amount):
    try:
        number = float(amount)
    except (TypeError, ValueError):
        return ""
    return f"${number:,.0f}"


def _baths_label(listing):
    try:
        full = float(listing.get("bathsFull") if listing.get("bathsFull") is not None else listing.get("baths") or 0)
    except (TypeError, ValueError):
        full = 0
    try:
        half = float(listing.get("bathsHalf") or 0)
    except (TypeError, ValueError):
        half = 0
    total = full + half * 0.5
    if total == int(total):
        return str(int(total))
    return str(total)


def _format_date(iso):
    if not isinstance(iso, str) or not iso:
        return ""
    try:
        year, month, day = [int(part) for part in iso.split("-")[:3]]
        return datetime(year, month, day).strftime("%b %-d, %Y")
    except (TypeError, ValueError):
        return ""


def _agent_names(listing):
    names = listing.get("agents")
    if not isinstance(names, list):
        return []
    return [str(name).strip() for name in names if str(name or "").strip()]


def _agent_label(listing):
    names = _agent_names(listing)
    if not names:
        return ""
    if len(names) == 1:
        return f"Sold by {names[0]}"
    if len(names) == 2:
        return f"Sold by {names[0]} and {names[1]}"
    return f"Sold by {', '.join(names[:-1])}, and {names[-1]}"


def _side_label(listing):
    side = str(listing.get("side") or "").lower()
    if side == "buyer":
        return "Represented the Buyer"
    if side in ("listing", "both"):
        return "Listed by Adam Druck Group"
    return ""


def card_html(listing, slugs=None):
    sold = group_of(listing) == "sold"
    street = listing.get("address") or "Listing"
    place = ", ".join(part for part in (listing.get("city"), listing.get("state")) if part)
    place_line = " ".join(part for part in (place, listing.get("zip")) if part)
    href = _safe_http_url(listing.get("url") or "")
    linked = bool(href) and (not sold or "/listing/" in href)
    mls = str(listing.get("mls") or "")
    page = listing_page_path(listing, slugs)
    internal = bool(page)
    if page:
        destination = page
    elif linked:
        destination = href
    elif sold:
        destination = ""
    else:
        destination = SEARCH_URL

    names = _agent_names(listing)
    agents_attr = f' data-agents="{_esc("|".join(names))}"' if names else ""

    if _can_show_photo(listing):
        alt = listing.get("imageAlt") or f"Photo of {street}"
        image_src = _safe_image(listing.get("image"))
        if image_src and not image_src.startswith(("http://", "https://", "/")):
            image_src = "/" + image_src
        media_inner = picture_html(
            image_src,
            alt,
            width=1280,
            height=854,
            loading="lazy",
            sizes="(max-width: 640px) 92vw, 360px",
            root_slash=True,
        )
    elif sold:
        media_inner = BRAND_PLACEHOLDER
    else:
        media_inner = PLACEHOLDER

    status = listing.get("status") or "Listing"
    media = (
        f'<div class="listing-card__media">{media_inner}'
        f'<span class="listing-card__status {status_class(status)}">{_esc(status)}</span></div>'
    )

    body_parts = []
    amount = listing.get("soldPrice") if sold else listing.get("price")
    price = _money(amount) if amount not in (None, "") else ""
    if price:
        body_parts.append(f'<p class="listing-card__price">{_esc(price)}</p>')
    body_parts.append(f'<h3 class="listing-card__address">{_esc(street)}</h3>')
    if place_line:
        body_parts.append(f'<p class="listing-card__place">{_esc(place_line)}</p>')
    if sold and listing.get("propertyType"):
        body_parts.append(
            f'<p class="listing-card__type listing-card__type--inline">{_esc(listing.get("propertyType"))}</p>'
        )

    facts = []
    if listing.get("beds") not in (None, ""):
        facts.append(f'{listing.get("beds")} bd')
    if listing.get("bathsFull") is not None or listing.get("bathsHalf") is not None:
        facts.append(f"{_baths_label(listing)} ba")
    if listing.get("sqft"):
        try:
            facts.append(f'{int(listing.get("sqft")):,} sq ft')
        except (TypeError, ValueError):
            pass
    if facts:
        body_parts.append(f'<p class="listing-card__facts">{_esc(" · ".join(facts))}</p>')

    if sold and listing.get("closeDate"):
        closed = _format_date(listing.get("closeDate"))
        if closed:
            body_parts.append(f'<p class="listing-card__closed">Closed {_esc(closed)}</p>')
    if sold:
        credit = _agent_label(listing)
        if credit:
            body_parts.append(f'<p class="listing-card__agent">{_esc(credit)}</p>')
        side = _side_label(listing)
        if side:
            body_parts.append(f'<p class="listing-card__side">{_esc(side)}</p>')

    brokerage = str(listing.get("brokerage") or BROKERAGE).strip() or BROKERAGE
    body_parts.append(f'<p class="listing-card__broker">{_esc(brokerage)}</p>')
    if mls:
        body_parts.append(f'<p class="listing-card__mls">MLS #{_esc(mls)}</p>')
    if destination:
        if internal:
            cta = "View listing"
        elif "/listing/" in destination:
            cta = "View listing"
        else:
            cta = "Search listings"
        body_parts.append(f'<p class="listing-card__cta">{cta}</p>')

    body = f'<div class="listing-card__body">{"".join(body_parts)}</div>'
    if destination:
        extra = "" if internal else ' target="_blank" rel="noopener"'
        shell = (
            f'<a class="listing-card__link" href="{_esc(destination)}"{extra}>'
            f"{media}{body}</a>"
        )
    else:
        shell = f'<div class="listing-card__link">{media}{body}</div>'
    return f'<article class="listing-card"{agents_attr}>{shell}</article>'


def grid_html(group, listings=None, limit=None):
    if listings is None:
        listings, homepage_limit = load_listings()
    else:
        homepage_limit = 6
    rows = grouped_listings(listings).get(group) or []
    if group == "sold" and limit != "all":
        cap = homepage_limit if limit is None else int(limit)
        rows = rows[:cap]
    if not rows:
        message = "No listings to show right now." if group == "newest" else "Nothing to show yet."
        return f'<p class="listings__status">{message}</p>'
    slugs = listing_slugs(listings)
    return "\n      ".join(card_html(row, slugs) for row in rows)


def _find_grid_open(page_html, group, limit_attr=None):
    needle = f'data-group="{group}"'
    start = 0
    while True:
        pos = page_html.find(needle, start)
        if pos == -1:
            return None
        open_start = page_html.rfind("<div", 0, pos)
        open_end = page_html.find(">", pos)
        if open_start == -1 or open_end == -1:
            return None
        tag = page_html[open_start:open_end + 1]
        if needle in tag and (limit_attr is None or f'data-limit="{limit_attr}"' in tag):
            return open_start, open_end + 1
        start = pos + len(needle)


def _replace_grid(page_html, group, inner_html, limit_attr=None):
    found = _find_grid_open(page_html, group, limit_attr)
    if found is None:
        raise RuntimeError(f"Could not find listings grid for data-group={group}")
    start, open_end = found
    depth = 1
    index = open_end
    while index < len(page_html) and depth:
        next_open = page_html.find("<div", index)
        next_close = page_html.find("</div>", index)
        if next_close == -1:
            raise RuntimeError(f"Unclosed listings grid for data-group={group}")
        if next_open != -1 and next_open < next_close:
            depth += 1
            index = next_open + 4
            continue
        depth -= 1
        if depth == 0:
            close_start = next_close
            close_end = next_close + len("</div>")
            replacement = (
                page_html[start:open_end]
                + "\n      "
                + inner_html
                + "\n    "
                + page_html[close_start:close_end]
            )
            return page_html[:start] + replacement + page_html[close_end:]
        index = next_close + len("</div>")
    raise RuntimeError(f"Could not replace listings grid for data-group={group}")


def current_grid_html(listings=None):
    """Cards for every non-sold listing, newest first, then pending."""
    if listings is None:
        listings, _limit = load_listings()
    grouped = grouped_listings(listings)
    rows = (grouped.get("newest") or []) + (grouped.get("pending") or [])
    if not rows:
        return '<p class="listings__status">No listings to show right now.</p>'
    slugs = listing_slugs(listings)
    return "\n      ".join(card_html(row, slugs) for row in rows)


def _replace_results_grid(page_html, inner_html):
    needle = 'id="results"'
    pos = page_html.find(needle)
    if pos == -1:
        raise RuntimeError("Could not find search results grid")
    open_start = page_html.rfind("<div", 0, pos)
    open_end = page_html.find(">", pos)
    if open_start == -1 or open_end == -1:
        raise RuntimeError("Could not find search results grid")
    start = open_start
    open_end = open_end + 1
    depth = 1
    index = open_end
    while index < len(page_html) and depth:
        next_open = page_html.find("<div", index)
        next_close = page_html.find("</div>", index)
        if next_close == -1:
            raise RuntimeError("Unclosed search results grid")
        if next_open != -1 and next_open < next_close:
            depth += 1
            index = next_open + 4
            continue
        depth -= 1
        if depth == 0:
            close_start = next_close
            close_end = next_close + len("</div>")
            replacement = (
                page_html[start:open_end]
                + "\n      "
                + inner_html
                + "\n    "
                + page_html[close_start:close_end]
            )
            return page_html[:start] + replacement + page_html[close_end:]
        index = next_close + len("</div>")
    raise RuntimeError("Could not replace search results grid")


def inject_search_file(path):
    """Write current non-sold listing cards into search.html #results."""
    listings, _limit = load_listings()
    with open(path, encoding="utf-8") as handle:
        page_html = handle.read()
    page_html = _replace_results_grid(page_html, current_grid_html(listings))
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(page_html)
    return path


def inject_file(path, groups):
    """groups is a list of (group, limit) where limit is None, an int, or 'all'."""
    listings, homepage_limit = load_listings()
    with open(path, encoding="utf-8") as handle:
        page_html = handle.read()
    for group, limit in groups:
        if group == "sold" and limit is None:
            inner = grid_html(group, listings, homepage_limit)
            attr = None
        elif limit == "all":
            inner = grid_html(group, listings, "all")
            attr = "all"
        else:
            inner = grid_html(group, listings, limit)
            attr = None
        page_html = _replace_grid(page_html, group, inner, attr)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(page_html)
    return path
