#!/usr/bin/env python3
"""Generate one static HTML page per listing in listings.json.

Pages live at listings/<slug>.html. Facts come only from listings.json.
Sold listings stay labeled Sold and keep the credited team agents.
"""
from __future__ import annotations

import html
import importlib.util
import json
import os
import re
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
    group_of,
    listing_slugs,
    load_listings,
    status_class,
)

HERE = os.path.dirname(os.path.abspath(__file__))
LISTINGS_DIR = os.path.join(HERE, "listings")
SITE = "https://adamdruckgroup.com"
OFFICE_PHONE = "(717) 487-2579"
OFFICE_TEL = "+17174872579"
BROKERAGE_LINE = "Adam Druck Group | Coldwell Banker Realty"
OFFICE_ADDRESS = "2451 Kingston Ct, York, PA 17402"
BRIGHT_DISCLAIMER = "Listing information deemed reliable but not guaranteed."
HERO_IMAGE = f"{SITE}/images/hero/york-hero.jpg"

COMMUNITY_PAGES = {
    "york": ("/communities/york.html", "York, PA"),
    "dallastown": ("/communities/dallastown.html", "Dallastown, PA"),
    "red lion": ("/communities/red-lion.html", "Red Lion, PA"),
    "hanover": ("/communities/hanover.html", "Hanover, PA"),
    "dillsburg": ("/communities/dillsburg.html", "Dillsburg, PA"),
    "harrisburg": ("/communities/harrisburg.html", "Harrisburg, PA"),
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


def page_description(listing):
    status = str(listing.get("status") or "Listing").strip()
    sold = group_of(listing) == "sold"
    amount = listing.get("soldPrice") if sold else listing.get("price")
    price = _money(amount) if amount not in (None, "") else ""
    facts = []
    if listing.get("beds") not in (None, ""):
        facts.append(f"{listing.get('beds')} bed")
    if listing.get("bathsFull") is not None or listing.get("bathsHalf") is not None:
        facts.append(f"{_baths_label(listing)} bath")
    if listing.get("sqft"):
        try:
            facts.append(f"{int(listing.get('sqft')):,} sq ft")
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
    # Keep the MLS number when the full sentence is too long.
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
    if zip_code == "17402":
        links.append(("/communities/east-york.html", "East York and 17402"))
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


def listing_jsonld(listing, slug, title, description, image_url):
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
    if listing.get("sqft"):
        try:
            residence["floorSize"] = {
                "@type": "QuantitativeValue",
                "value": int(listing.get("sqft")),
                "unitCode": "FTK",
            }
        except (TypeError, ValueError):
            pass
    if image_url:
        residence["image"] = image_url

    listing_node = {
        "@type": "RealEstateListing",
        "@id": canonical + "#listing",
        "name": title,
        "url": canonical,
        "description": description,
        "about": residence,
        "broker": {"@id": f"{SITE}/#organization"},
    }
    if listing.get("listed"):
        listing_node["datePosted"] = listing.get("listed")
    if image_url:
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


def _facts_rows(listing):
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
        bath_bits = []
        if listing.get("bathsFull") is not None:
            bath_bits.append(f"{listing.get('bathsFull')} full")
        if listing.get("bathsHalf") is not None:
            bath_bits.append(f"{listing.get('bathsHalf')} half")
        rows.append(("Bathrooms", f"{_baths_label(listing)} ({', '.join(bath_bits)})" if bath_bits else _baths_label(listing)))
    if listing.get("sqft"):
        try:
            rows.append(("Square feet", f"{int(listing.get('sqft')):,}"))
        except (TypeError, ValueError):
            pass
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


def _gallery_html(listing):
    photos = []
    if _photo_ok(listing):
        photos.append(_safe_image(listing.get("image")))
    gallery = listing.get("gallery")
    if isinstance(gallery, list) and listing.get("photoAllowed") is not False:
        for src in gallery:
            path = _safe_image(src)
            if path and path not in photos:
                local = path.lstrip("/")
                if path.startswith("http") or os.path.isfile(os.path.join(HERE, local)):
                    photos.append(path)
    street = listing.get("address") or "this property"
    if not photos:
        sold = group_of(listing) == "sold"
        label = "Adam Druck Group" if sold else "Photo coming soon"
        return (
            '<div class="listing-detail__placeholder">'
            f"<span>{_esc(label)}</span></div>"
        )
    figures = []
    for index, src in enumerate(photos):
        alt = listing.get("imageAlt") if index == 0 else f"Photo of {street}"
        figures.append(
            "<figure>"
            f'<img src="{_esc(_local_image(src))}" alt="{_esc(alt or f"Photo of {street}")}" '
            'width="1280" height="854" decoding="async"'
            + (' loading="lazy"' if index else "")
            + " /></figure>"
        )
    return f'<div class="listing-detail__gallery">{"".join(figures)}</div>'


def listing_body(listing, slug):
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

    facts = "".join(
        f"<tr><th scope='row'>{_esc(label)}</th><td>{_esc(value)}</td></tr>"
        for label, value in _facts_rows(listing)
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
    <p class="page-lead__lede">{_esc(BROKERAGE_LINE)} · {OFFICE_ADDRESS} · {OFFICE_PHONE}</p>
    <div class="page-lead__cta">{"".join(cta)}</div>
  </div>
</section>

<section class="section">
  <div class="section__inner listing-detail__layout">
    {_gallery_html(listing)}
    <div>
      <h2>Property facts</h2>
      <table class="listing-detail__facts">
        <tbody>
          {facts}
        </tbody>
      </table>
      {_agent_block(listing)}
    </div>
  </div>
</section>

<section class="section section--cream">
  <div class="section__inner">
    <h2>More from Adam Druck Group</h2>
    <p class="listing-detail__links">{" · ".join(related)}</p>
    <div class="listing-detail__compliance">
      <p><strong>{_esc(BROKERAGE_LINE)}</strong></p>
      <p>{_esc(OFFICE_ADDRESS)}</p>
      <p>Public business phone: <a href="tel:{OFFICE_TEL}">{OFFICE_PHONE}</a></p>
      <p>Equal Housing Opportunity</p>
      <p>Bright MLS. {_esc(BRIGHT_DISCLAIMER)} MLS #{_esc(listing.get("mls") or "")}. Status: {_esc(status)}.{(" " + _esc(date_context) + ".") if date_context else ""}</p>
      <p>Listing details on this page come from the team's listing file. Confirm current information with the brokerage or the MLS listing.</p>
    </div>
  </div>
</section>
"""


def render_listing_page(listing, slug, title, description):
    sold = group_of(listing) == "sold"
    parent_name = "Recent Sales" if sold else "Homes for Sale"
    parent_url = f"{SITE}/sales.html" if sold else f"{SITE}/homes-for-sale-york-pa.html"
    canonical_slug = f"listings/{slug}.html"
    canonical = f"{SITE}/{canonical_slug}"
    image_url = _abs_image(listing.get("image")) if _photo_ok(listing) else HERO_IMAGE
    extra = listing_jsonld(listing, slug, title, description, image_url if _photo_ok(listing) else "")
    return shell(
        html.escape(title, quote=True),
        html.escape(description, quote=True),
        canonical_slug,
        listing_body(listing, slug),
        extra,
        breadcrumbs=[
            ("Home", f"{SITE}/"),
            (parent_name, parent_url),
            (str(listing.get("address") or "Listing"), canonical),
        ],
        og_image=image_url,
        og_image_width="1280" if _photo_ok(listing) else "2560",
        og_image_height="854" if _photo_ok(listing) else "1707",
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
        title = page_title(listing, used_titles)
        description = page_description(listing)
        html_out = render_listing_page(listing, slug, title, description)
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
