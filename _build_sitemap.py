#!/usr/bin/env python3
"""Keep sitemap.xml in sync with the public pages and generated listing URLs."""
from __future__ import annotations

import os
import xml.etree.ElementTree as ET
from datetime import date

from _listing_cards import listing_slugs, load_listings

HERE = os.path.dirname(os.path.abspath(__file__))
SITEMAP_PATH = os.path.join(HERE, "sitemap.xml")
SITE = "https://adamdruckgroup.com"
NS = "http://www.sitemaps.org/schemas/sitemap/0.9"
ET.register_namespace("", NS)

# Public pages that are not generated from listings.json.
# /property.html is a JS shell and is excluded on purpose.
STATIC_PAGES = [
    ("https://adamdruckgroup.com/", "weekly", "1.0"),
    ("https://adamdruckgroup.com/buy.html", "weekly", "0.9"),
    ("https://adamdruckgroup.com/sell.html", "weekly", "0.9"),
    ("https://adamdruckgroup.com/invest.html", "weekly", "0.9"),
    ("https://adamdruckgroup.com/home-value.html", "weekly", "0.9"),
    ("https://adamdruckgroup.com/market-pulse.html", "weekly", "0.8"),
    ("https://adamdruckgroup.com/communities.html", "weekly", "0.8"),
    ("https://adamdruckgroup.com/insights.html", "weekly", "0.8"),
    ("https://adamdruckgroup.com/about.html", "monthly", "0.7"),
    ("https://adamdruckgroup.com/sales.html", "weekly", "0.8"),
    ("https://adamdruckgroup.com/contact.html", "monthly", "0.7"),
    ("https://adamdruckgroup.com/review.html", "monthly", "0.7"),
    ("https://adamdruckgroup.com/search.html", "weekly", "0.6"),
    ("https://adamdruckgroup.com/deal-list.html", "monthly", "0.5"),
    ("https://adamdruckgroup.com/insights/east-york-and-17402.html", "monthly", "0.6"),
    ("https://adamdruckgroup.com/insights/york-county-market-indicators.html", "monthly", "0.6"),
    ("https://adamdruckgroup.com/insights/seventy-percent-rule-reconsidered.html", "monthly", "0.6"),
    ("https://adamdruckgroup.com/insights/pa-first-time-buyer-programs.html", "monthly", "0.6"),
    ("https://adamdruckgroup.com/insights/pricing-strategy-list-high-costs-money.html", "monthly", "0.6"),
    ("https://adamdruckgroup.com/insights/brrrr-york-county-walkthrough.html", "monthly", "0.6"),
    ("https://adamdruckgroup.com/insights/dover-township-second-look.html", "monthly", "0.6"),
    ("https://adamdruckgroup.com/communities/york.html", "monthly", "0.8"),
    ("https://adamdruckgroup.com/communities/dallastown.html", "monthly", "0.8"),
    ("https://adamdruckgroup.com/communities/red-lion.html", "monthly", "0.8"),
    ("https://adamdruckgroup.com/communities/hanover.html", "monthly", "0.8"),
    ("https://adamdruckgroup.com/communities/dillsburg.html", "monthly", "0.8"),
    ("https://adamdruckgroup.com/communities/harrisburg.html", "monthly", "0.8"),
    ("https://adamdruckgroup.com/communities/east-york.html", "monthly", "0.8"),
    ("https://adamdruckgroup.com/communities/york-17403.html", "monthly", "0.8"),
    ("https://adamdruckgroup.com/communities/york-17404.html", "monthly", "0.8"),
    ("https://adamdruckgroup.com/communities/york-17406.html", "monthly", "0.8"),
    ("https://adamdruckgroup.com/communities/york-17407.html", "monthly", "0.8"),
    ("https://adamdruckgroup.com/communities/york-17408.html", "monthly", "0.8"),
    ("https://adamdruckgroup.com/communities/dover.html", "monthly", "0.8"),
    ("https://adamdruckgroup.com/communities/etters.html", "monthly", "0.8"),
    ("https://adamdruckgroup.com/communities/felton.html", "monthly", "0.8"),
    ("https://adamdruckgroup.com/communities/manchester.html", "monthly", "0.8"),
    ("https://adamdruckgroup.com/communities/mount-wolf.html", "monthly", "0.8"),
    ("https://adamdruckgroup.com/communities/york-haven.html", "monthly", "0.8"),
    ("https://adamdruckgroup.com/communities/new-freedom.html", "monthly", "0.8"),
    ("https://adamdruckgroup.com/communities/stewartstown.html", "monthly", "0.8"),
    ("https://adamdruckgroup.com/communities/airville.html", "monthly", "0.8"),
    ("https://adamdruckgroup.com/communities/wrightsville.html", "monthly", "0.8"),
    ("https://adamdruckgroup.com/communities/yoe.html", "monthly", "0.8"),
    ("https://adamdruckgroup.com/team/", "monthly", "0.9"),
    ("https://adamdruckgroup.com/team/adam-druck.html", "monthly", "0.9"),
    ("https://adamdruckgroup.com/team/trevor-stuck.html", "monthly", "0.8"),
    ("https://adamdruckgroup.com/team/tyler-zeller.html", "monthly", "0.8"),
    ("https://adamdruckgroup.com/team/katie-kopp.html", "monthly", "0.8"),
    ("https://adamdruckgroup.com/team/amanda-eisenhart.html", "monthly", "0.8"),
    ("https://adamdruckgroup.com/team/zach-keller.html", "monthly", "0.8"),
    ("https://adamdruckgroup.com/katiekopp/", "monthly", "0.7"),
    ("https://adamdruckgroup.com/homes-for-sale-york-pa.html", "weekly", "0.9"),
    ("https://adamdruckgroup.com/how-to-choose-a-listing-agent-york-county-pa.html", "monthly", "0.8"),
    ("https://adamdruckgroup.com/york-county-expired-listing-guide.html", "monthly", "0.8"),
    ("https://adamdruckgroup.com/york-county-inherited-estate-home-guide.html", "monthly", "0.8"),
    ("https://adamdruckgroup.com/privacy.html", "yearly", "0.3"),
]


def _existing_lastmods():
    lastmods = {}
    if not os.path.isfile(SITEMAP_PATH):
        return lastmods
    try:
        tree = ET.parse(SITEMAP_PATH)
    except ET.ParseError:
        return lastmods
    root = tree.getroot()
    for url in root.findall(f"{{{NS}}}url"):
        loc = url.findtext(f"{{{NS}}}loc")
        lastmod = url.findtext(f"{{{NS}}}lastmod")
        if loc and lastmod:
            lastmods[loc] = lastmod
    return lastmods


def _listing_lastmod(listing, fallback):
    for key in ("closeDate", "pendingDate", "listed"):
        value = listing.get(key)
        if isinstance(value, str) and len(value) >= 10:
            return value[:10]
    return fallback


def _add_url(parent, loc, lastmod, changefreq, priority):
    node = ET.SubElement(parent, f"{{{NS}}}url")
    ET.SubElement(node, f"{{{NS}}}loc").text = loc
    ET.SubElement(node, f"{{{NS}}}lastmod").text = lastmod
    ET.SubElement(node, f"{{{NS}}}changefreq").text = changefreq
    ET.SubElement(node, f"{{{NS}}}priority").text = priority


def build_sitemap():
    listings, _limit = load_listings()
    slugs = listing_slugs(listings)
    previous = _existing_lastmods()
    today = date.today().isoformat()
    fallback = today
    try:
        import json

        with open(os.path.join(HERE, "listings.json"), encoding="utf-8") as handle:
            payload = json.load(handle)
        if isinstance(payload, dict) and payload.get("updated"):
            fallback = str(payload.get("updated"))
    except (OSError, ValueError):
        pass

    root = ET.Element(f"{{{NS}}}urlset")
    pulse_updated = None
    try:
        import json as _json

        with open(os.path.join(HERE, "market-pulse.json"), encoding="utf-8") as handle:
            pulse_payload = _json.load(handle)
        if isinstance(pulse_payload, dict) and pulse_payload.get("updated"):
            pulse_updated = str(pulse_payload.get("updated"))
    except (OSError, ValueError):
        pulse_updated = None

    for loc, changefreq, priority in STATIC_PAGES:
        lastmod = previous.get(loc) or fallback
        if loc.endswith("/market-pulse.html") and pulse_updated:
            lastmod = pulse_updated
        _add_url(root, loc, lastmod, changefreq, priority)

    listing_rows = []
    for listing in listings:
        if not isinstance(listing, dict):
            continue
        mls = str(listing.get("mls") or "").strip()
        slug = slugs.get(mls)
        if not slug:
            continue
        listing_rows.append((slug, listing))
    listing_rows.sort(key=lambda item: item[0])
    for slug, listing in listing_rows:
        loc = f"{SITE}/listings/{slug}.html"
        sold = "sold" in str(listing.get("status") or "").lower()
        _add_url(
            root,
            loc,
            _listing_lastmod(listing, fallback),
            "monthly" if sold else "weekly",
            "0.5" if sold else "0.7",
        )

    tree = ET.ElementTree(root)
    ET.indent(tree, space="  ")
    tree.write(SITEMAP_PATH, encoding="utf-8", xml_declaration=True)
    with open(SITEMAP_PATH, "a", encoding="utf-8") as handle:
        handle.write("\n")
    return SITEMAP_PATH


def main():
    path = build_sitemap()
    print(f"✓ {os.path.basename(path)}")


if __name__ == "__main__":
    main()
