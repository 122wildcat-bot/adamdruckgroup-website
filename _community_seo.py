#!/usr/bin/env python3
"""SEO fields, place facts, and listing blocks for community pages.

Place facts are municipality, school district, and road names only.
Listing cards come from listings.json. Sold cards are Adam Druck Group
sales, not market statistics.
"""
from __future__ import annotations

import html
import json
import os

from _listing_cards import card_html, group_of, listing_slugs, load_listings

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = "https://adamdruckgroup.com"
PHONE = "(717) 487-2579"
TEL = "+17174872579"
DISCLAIMER = "Listing information deemed reliable but not guaranteed."

# York County cities and York ZIPs that appear in listings.json.
# Spring Grove, Shrewsbury, and 17401 are omitted because they do not.
PLACE_PAGES = [
    {
        "slug": "york",
        "kind": "town",
        "name": "York",
        "h1": "Realtor in York, PA",
        "title": "Realtor in York, PA | Adam Druck Group",
        "description": "Adam Druck Group is a York, PA realtor team at Coldwell Banker Realty. See current York listings and team sales, then call (717) 487-2579.",
        "city": "York",
        "zip": None,
        "eyebrow": "York County · York, PA",
        "overview": (
            "York is a city in York County, Pennsylvania, and the county seat. "
            "The City of York is served by the York City School District. "
            "Mailing addresses that read York also cover nearby townships, so school assignment is parcel-level. "
            "Interstate 83 and Route 30 are the major roads named for the York area on this site."
        ),
        "area_type": "City",
        "area_name": "York, PA",
    },
    {
        "slug": "east-york",
        "kind": "zip",
        "name": "East York and 17402",
        "h1": "17402 homes for sale in York, PA",
        "title": "17402 Homes for Sale | Adam Druck Group",
        "description": "See 17402 homes for sale with Adam Druck Group, a York, PA realtor team at Coldwell Banker Realty. Team listings, team sales, and (717) 487-2579.",
        "city": None,
        "zip": "17402",
        "eyebrow": "York County · 17402",
        "overview": (
            "ZIP code 17402 is a York, PA postal code. This site describes East York and 17402 with Springettsbury Township. "
            "The York guide names York Suburban for Spring Garden and parts of East York, and Central York for the northeast Route 30 corridor. "
            "A 17402 postal search does not define a municipal or school district boundary. Route 30 and Interstate 83 are the major roads named for this area."
        ),
        "area_type": "Place",
        "area_name": "East York, PA 17402",
    },
    {
        "slug": "york-17403",
        "kind": "zip",
        "name": "17403",
        "h1": "17403 homes for sale in York, PA",
        "title": "17403 Homes for Sale | Adam Druck Group",
        "description": "See 17403 homes for sale with Adam Druck Group, a York, PA realtor team at Coldwell Banker Realty. Team listings, team sales, and (717) 487-2579.",
        "city": None,
        "zip": "17403",
        "eyebrow": "York County · 17403",
        "overview": (
            "ZIP code 17403 is a York, PA postal code in York County. "
            "Public school listings with 17403 mailing addresses include York City School District, York Suburban School District, and Dallastown Area School District. "
            "A ZIP code is a postal area, not a municipal boundary. School assignment is parcel-level. "
            "Interstate 83 and Route 30 are major roads in the York area."
        ),
        "area_type": "Place",
        "area_name": "York, PA 17403",
    },
    {
        "slug": "york-17404",
        "kind": "zip",
        "name": "17404",
        "h1": "17404 homes for sale in York, PA",
        "title": "17404 Homes for Sale | Adam Druck Group",
        "description": "See 17404 homes for sale with Adam Druck Group, a York, PA realtor team at Coldwell Banker Realty. Team listings, team sales, and (717) 487-2579.",
        "city": None,
        "zip": "17404",
        "eyebrow": "York County · 17404",
        "overview": (
            "ZIP code 17404 is a York, PA postal code. West York is an acceptable city name for this ZIP. "
            "Public school listings with 17404 mailing addresses include West York Area School District, York City School District, Central York School District, and Northeastern York School District. "
            "A ZIP code is a postal area. School assignment is parcel-level. Route 30 is a major road on the west side of York."
        ),
        "area_type": "Place",
        "area_name": "York, PA 17404",
    },
    {
        "slug": "york-17406",
        "kind": "zip",
        "name": "17406",
        "h1": "17406 homes for sale in York, PA",
        "title": "17406 Homes for Sale | Adam Druck Group",
        "description": "See 17406 homes for sale with Adam Druck Group, a York, PA realtor team at Coldwell Banker Realty. Team listings, team sales, and (717) 487-2579.",
        "city": None,
        "zip": "17406",
        "eyebrow": "York County · 17406",
        "overview": (
            "ZIP code 17406 is a York, PA postal code in York County. Acceptable city names for this ZIP include Hallam, Hellam, and Yorkana. "
            "Public school listings with 17406 mailing addresses include Central York School District and Eastern York School District. "
            "A ZIP code is a postal area. School assignment is parcel-level."
        ),
        "area_type": "Place",
        "area_name": "York, PA 17406",
    },
    {
        "slug": "york-17407",
        "kind": "zip",
        "name": "17407",
        "h1": "17407 homes for sale in York, PA",
        "title": "17407 Homes for Sale | Adam Druck Group",
        "description": "See 17407 homes for sale with Adam Druck Group, a York, PA realtor team at Coldwell Banker Realty. Team listings, team sales, and (717) 487-2579.",
        "city": None,
        "zip": "17407",
        "eyebrow": "York County · 17407",
        "overview": (
            "ZIP code 17407 is a York, PA postal code. Jacobus is an acceptable city name for this ZIP, and Jacobus is a borough in York County south of York. "
            "Dallastown Area School District serves Jacobus borough. "
            "A York mailing address does not by itself name the municipality or the assigned schools."
        ),
        "area_type": "Place",
        "area_name": "York, PA 17407",
    },
    {
        "slug": "york-17408",
        "kind": "zip",
        "name": "17408",
        "h1": "17408 homes for sale in York, PA",
        "title": "17408 Homes for Sale | Adam Druck Group",
        "description": "See 17408 homes for sale with Adam Druck Group, a York, PA realtor team at Coldwell Banker Realty. Team listings, team sales, and (717) 487-2579.",
        "city": None,
        "zip": "17408",
        "eyebrow": "York County · 17408",
        "overview": (
            "ZIP code 17408 is a York, PA postal code. Acceptable names for this ZIP include West Manchester Township and New Salem borough. "
            "Public school listings with 17408 mailing addresses include West York Area School District and Spring Grove Area School District. "
            "A ZIP code is a postal area. School assignment is parcel-level. Route 30 is a major road west of York."
        ),
        "area_type": "Place",
        "area_name": "York, PA 17408",
    },
    {
        "slug": "red-lion",
        "kind": "town",
        "name": "Red Lion",
        "h1": "Realtor in Red Lion, PA",
        "title": "Realtor in Red Lion, PA | Adam Druck Group",
        "description": "Adam Druck Group is a York, PA realtor team at Coldwell Banker Realty. See Red Lion listings and team sales, then call (717) 487-2579.",
        "city": "Red Lion",
        "zip": "17356",
        "eyebrow": "York County · Red Lion, PA",
        "overview": (
            "Red Lion is a borough in York County, Pennsylvania, with ZIP code 17356. "
            "The borough is served by the Red Lion Area School District. "
            "The district also covers nearby municipalities, so a Red Lion mailing address is not the same as living inside the borough. "
            "Route 74 is the major road connecting Red Lion with York."
        ),
        "area_type": "City",
        "area_name": "Red Lion, PA",
    },
    {
        "slug": "dallastown",
        "kind": "town",
        "name": "Dallastown",
        "h1": "Realtor in Dallastown, PA",
        "title": "Realtor in Dallastown, PA | Adam Druck Group",
        "description": "Adam Druck Group is a York, PA realtor team at Coldwell Banker Realty. See Dallastown listings and team sales, then call (717) 487-2579.",
        "city": "Dallastown",
        "zip": "17313",
        "eyebrow": "York County · Dallastown, PA",
        "overview": (
            "Dallastown is a borough in York County, Pennsylvania, with ZIP code 17313. "
            "Dallastown Area School District serves Dallastown borough, Yoe, Jacobus, Loganville, Springfield Township, and York Township. "
            "A Dallastown mailing address can be in York Township rather than the borough. "
            "Route 74 connects Dallastown with York, and Interstate 83 is nearby."
        ),
        "area_type": "City",
        "area_name": "Dallastown, PA",
    },
    {
        "slug": "hanover",
        "kind": "town",
        "name": "Hanover",
        "h1": "Realtor in Hanover, PA",
        "title": "Realtor in Hanover, PA | Adam Druck Group",
        "description": "Adam Druck Group is a York, PA realtor team at Coldwell Banker Realty. See Hanover listings and team sales, then call (717) 487-2579.",
        "city": "Hanover",
        "zip": "17331",
        "eyebrow": "York County · Hanover, PA",
        "overview": (
            "Hanover is a borough in York County, Pennsylvania, with ZIP code 17331. "
            "Hanover Public School District serves the borough. South Western School District serves surrounding townships. "
            "A Hanover mailing address can fall in either district, and some Hanover addresses are in Adams County. "
            "Route 116 and Route 94 are major roads through the Hanover area."
        ),
        "area_type": "City",
        "area_name": "Hanover, PA",
    },
    {
        "slug": "dillsburg",
        "kind": "town",
        "name": "Dillsburg",
        "h1": "Realtor in Dillsburg, PA",
        "title": "Realtor in Dillsburg, PA | Adam Druck Group",
        "description": "Adam Druck Group is a York, PA realtor team at Coldwell Banker Realty. See Dillsburg listings and team sales, then call (717) 487-2579.",
        "city": "Dillsburg",
        "zip": "17019",
        "eyebrow": "York County · Dillsburg, PA",
        "overview": (
            "Dillsburg is a borough in northern York County, Pennsylvania, with ZIP code 17019. "
            "Northern York County School District serves the borough. "
            "Route 15 and Route 74 are the major roads through Dillsburg."
        ),
        "area_type": "City",
        "area_name": "Dillsburg, PA",
    },
    {
        "slug": "dover",
        "kind": "town",
        "name": "Dover",
        "h1": "Realtor in Dover, PA",
        "title": "Realtor in Dover, PA | Adam Druck Group",
        "description": "Adam Druck Group is a York, PA realtor team at Coldwell Banker Realty. See Dover listings and team sales, then call (717) 487-2579 today.",
        "city": "Dover",
        "zip": "17315",
        "eyebrow": "York County · Dover, PA",
        "overview": (
            "Dover is a borough in York County, Pennsylvania, with ZIP code 17315. Dover Township surrounds the borough and includes the Weigelstown census-designated place. "
            "Dover Area School District serves Dover borough and Dover Township. "
            "Route 74, also called Carlisle Road, is a major road through Dover Township."
        ),
        "area_type": "City",
        "area_name": "Dover, PA",
    },
    {
        "slug": "etters",
        "kind": "town",
        "name": "Etters",
        "h1": "Realtor in Etters, PA",
        "title": "Realtor in Etters, PA | Adam Druck Group",
        "description": "Adam Druck Group is a York, PA realtor team at Coldwell Banker Realty. See Etters listings and team sales, then call (717) 487-2579 today.",
        "city": "Etters",
        "zip": "17319",
        "eyebrow": "York County · Etters, PA",
        "overview": (
            "Etters is the preferred postal name for ZIP code 17319 in York County. There is no incorporated place named Etters. "
            "The post office is in Goldsboro borough, and 17319 addresses also cover parts of Newberry Township, Fairview Township, and nearby communities. "
            "Goldsboro is served by the West Shore School District. Newberry Township is served by the West Shore School District and, in the southeastern part, the Northeastern York School District. "
            "School assignment is parcel-level. The Susquehanna River forms the eastern border of Newberry Township."
        ),
        "area_type": "Place",
        "area_name": "Etters, PA",
    },
    {
        "slug": "felton",
        "kind": "town",
        "name": "Felton",
        "h1": "Realtor in Felton, PA",
        "title": "Realtor in Felton, PA | Adam Druck Group",
        "description": "Adam Druck Group is a York, PA realtor team at Coldwell Banker Realty. See Felton listings and team sales, then call (717) 487-2579 today.",
        "city": "Felton",
        "zip": "17322",
        "eyebrow": "York County · Felton, PA",
        "overview": (
            "Felton is a borough in York County, Pennsylvania, with ZIP code 17322. "
            "The borough is in the Red Lion Area School District. "
            "A Felton mailing address can extend outside the borough, so school assignment is parcel-level."
        ),
        "area_type": "City",
        "area_name": "Felton, PA",
    },
    {
        "slug": "manchester",
        "kind": "town",
        "name": "Manchester",
        "h1": "Realtor in Manchester, PA",
        "title": "Realtor in Manchester, PA | Adam Druck Group",
        "description": "Adam Druck Group is a York, PA realtor team at Coldwell Banker Realty. See Manchester listings and team sales, then call (717) 487-2579.",
        "city": "Manchester",
        "zip": "17345",
        "eyebrow": "York County · Manchester, PA",
        "overview": (
            "Manchester is a borough in York County, Pennsylvania, with ZIP code 17345. "
            "The borough sits in the eastern section of Manchester Township. "
            "Northeastern York School District serves Manchester borough."
        ),
        "area_type": "City",
        "area_name": "Manchester, PA",
    },
    {
        "slug": "mount-wolf",
        "kind": "town",
        "name": "Mount Wolf",
        "h1": "Realtor in Mount Wolf, PA",
        "title": "Realtor in Mount Wolf, PA | Adam Druck Group",
        "description": "Adam Druck Group is a York, PA realtor team at Coldwell Banker Realty. See Mount Wolf listings and team sales, then call (717) 487-2579.",
        "city": "Mount Wolf",
        "zip": "17347",
        "eyebrow": "York County · Mount Wolf, PA",
        "overview": (
            "Mount Wolf is a borough in York County, Pennsylvania, with ZIP code 17347. "
            "Northeastern York School District serves Mount Wolf borough."
        ),
        "area_type": "City",
        "area_name": "Mount Wolf, PA",
    },
    {
        "slug": "york-haven",
        "kind": "town",
        "name": "York Haven",
        "h1": "Realtor in York Haven, PA",
        "title": "Realtor in York Haven, PA | Adam Druck Group",
        "description": "Adam Druck Group is a York, PA realtor team at Coldwell Banker Realty. See York Haven listings and team sales, then call (717) 487-2579.",
        "city": "York Haven",
        "zip": "17370",
        "eyebrow": "York County · York Haven, PA",
        "overview": (
            "York Haven is a borough in York County, Pennsylvania, with ZIP code 17370. "
            "The borough lies on the Susquehanna River. "
            "Northeastern York School District serves York Haven borough."
        ),
        "area_type": "City",
        "area_name": "York Haven, PA",
    },
    {
        "slug": "new-freedom",
        "kind": "town",
        "name": "New Freedom",
        "h1": "Realtor in New Freedom, PA",
        "title": "Realtor in New Freedom, PA | Adam Druck Group",
        "description": "Adam Druck Group is a York, PA realtor team at Coldwell Banker Realty. See New Freedom listings and team sales, then call (717) 487-2579.",
        "city": "New Freedom",
        "zip": "17349",
        "eyebrow": "York County · New Freedom, PA",
        "overview": (
            "New Freedom is a borough in York County, Pennsylvania, with ZIP code 17349. "
            "Southern York County School District serves New Freedom, including Susquehannock High School and Southern Middle School."
        ),
        "area_type": "City",
        "area_name": "New Freedom, PA",
    },
    {
        "slug": "stewartstown",
        "kind": "town",
        "name": "Stewartstown",
        "h1": "Realtor in Stewartstown, PA",
        "title": "Realtor in Stewartstown, PA | Adam Druck Group",
        "description": "Adam Druck Group is a York, PA realtor team at Coldwell Banker Realty. See Stewartstown listings and team sales, then call (717) 487-2579.",
        "city": "Stewartstown",
        "zip": "17363",
        "eyebrow": "York County · Stewartstown, PA",
        "overview": (
            "Stewartstown is a borough in York County, Pennsylvania, with ZIP code 17363. "
            "The borough is in Hopewell Township in southern York County. "
            "South Eastern School District serves Stewartstown borough."
        ),
        "area_type": "City",
        "area_name": "Stewartstown, PA",
    },
    {
        "slug": "airville",
        "kind": "town",
        "name": "Airville",
        "h1": "Realtor in Airville, PA",
        "title": "Realtor in Airville, PA | Adam Druck Group",
        "description": "Adam Druck Group is a York, PA realtor team at Coldwell Banker Realty. See Airville listings and team sales, then call (717) 487-2579.",
        "city": "Airville",
        "zip": "17302",
        "eyebrow": "York County · Airville, PA",
        "overview": (
            "Airville is an unincorporated community in Lower Chanceford Township, York County, Pennsylvania, with ZIP code 17302. "
            "Pennsylvania Route 74 and Pennsylvania Route 425 intersect at Airville. "
            "Red Lion Area School District includes Lower Chanceford Township. School assignment is parcel-level."
        ),
        "area_type": "Place",
        "area_name": "Airville, PA",
    },
    {
        "slug": "wrightsville",
        "kind": "town",
        "name": "Wrightsville",
        "h1": "Realtor in Wrightsville, PA",
        "title": "Realtor in Wrightsville, PA | Adam Druck Group",
        "description": "Adam Druck Group is a York, PA realtor team at Coldwell Banker Realty. See Wrightsville listings and team sales, then call (717) 487-2579.",
        "city": "Wrightsville",
        "zip": "17368",
        "eyebrow": "York County · Wrightsville, PA",
        "overview": (
            "Wrightsville is a borough in York County, Pennsylvania, with ZIP code 17368. "
            "The borough sits on the Susquehanna River across from Columbia in Lancaster County. "
            "Eastern York School District serves Wrightsville borough."
        ),
        "area_type": "City",
        "area_name": "Wrightsville, PA",
    },
    {
        "slug": "yoe",
        "kind": "town",
        "name": "Yoe",
        "h1": "Realtor in Yoe, PA",
        "title": "Realtor in Yoe, PA | Adam Druck Group",
        "description": "Adam Druck Group is a York, PA realtor team at Coldwell Banker Realty. See Yoe listings and team sales, then call (717) 487-2579 for help.",
        "city": "Yoe",
        "zip": "17313",
        "eyebrow": "York County · Yoe, PA",
        "overview": (
            "Yoe is a borough in York County, Pennsylvania. The borough uses ZIP code 17313, the same postal code as Dallastown. "
            "Dallastown Area School District serves Yoe borough. "
            "Yoe was formed from portions of York Township."
        ),
        "area_type": "City",
        "area_name": "Yoe, PA",
    },
    {
        "slug": "harrisburg",
        "kind": "town",
        "name": "Harrisburg",
        "h1": "Realtor in Harrisburg, PA",
        "title": "Realtor in Harrisburg, PA | Adam Druck Group",
        "description": "Adam Druck Group is a York, PA realtor team at Coldwell Banker Realty, licensed in Pennsylvania. See Harrisburg team sales and call (717) 487-2579.",
        "city": "Harrisburg",
        "zip": None,
        "eyebrow": "Harrisburg, PA",
        "overview": (
            "Harrisburg is the capital city of Pennsylvania, on the Susquehanna River. "
            "This page lists Adam Druck Group listings and sales with a Harrisburg city name in the team listings file. "
            "The team office is in York, PA."
        ),
        "area_type": "City",
        "area_name": "Harrisburg, PA",
    },
]

def _fit_description(place):
    text = place["description"].strip()
    if len(text) < 140:
        extra = " Equal Housing Opportunity."
        if len(text) + len(extra) <= 155:
            text = text + extra
        else:
            text = text + " Call today."
    if not (140 <= len(text) <= 155):
        raise SystemExit(f"{place['slug']} description is {len(text)} characters: {text}")
    place["description"] = text


for _place in PLACE_PAGES:
    _fit_description(_place)

PLACES_BY_SLUG = {place["slug"]: place for place in PLACE_PAGES}

CITY_TO_SLUG = {
    str(place["city"]).strip().lower(): place["slug"]
    for place in PLACE_PAGES
    if place.get("city")
}

ZIP_TO_SLUG = {
    "17402": "east-york",
    "17403": "york-17403",
    "17404": "york-17404",
    "17406": "york-17406",
    "17407": "york-17407",
    "17408": "york-17408",
}


def _esc(value):
    return html.escape("" if value is None else str(value), quote=True)


def matches_place(listing, place):
    city = str(listing.get("city") or "").strip().lower()
    zip_code = str(listing.get("zip") or "").strip()
    if place.get("zip") and place.get("city") and place["kind"] == "town" and place["slug"] != "york":
        # Town pages use the listing city. ZIP is supporting context only.
        return city == place["city"].strip().lower()
    if place.get("city") and not place.get("zip"):
        return city == place["city"].strip().lower()
    if place.get("zip") and not place.get("city"):
        return zip_code == place["zip"]
    if place.get("city"):
        return city == place["city"].strip().lower()
    return False


def split_place_listings(place, listings=None):
    if listings is None:
        listings, _limit = load_listings()
    current = []
    sold = []
    for listing in listings:
        if not isinstance(listing, dict) or not matches_place(listing, place):
            continue
        if group_of(listing) == "sold":
            sold.append(listing)
        else:
            current.append(listing)
    current.sort(key=lambda row: str(row.get("listed") or ""), reverse=True)
    sold.sort(key=lambda row: str(row.get("closeDate") or ""), reverse=True)
    return current, sold


def _cards(rows, listings):
    if not rows:
        return ""
    slugs = listing_slugs(listings)
    return "\n      ".join(card_html(row, slugs) for row in rows)


def listing_sections_html(place, listings=None):
    if listings is None:
        listings, _limit = load_listings()
    current, sold = split_place_listings(place, listings)
    label = place["name"]
    city_attr = f' data-city="{_esc(place["city"])}"' if place.get("city") else ""
    zip_attr = f' data-zip="{_esc(place["zip"])}"' if place.get("zip") and not place.get("city") else ""
    # York city page should include every York city listing, not one ZIP.
    if place["slug"] == "york":
        zip_attr = ""
        city_attr = ' data-city="York"'
    if place["slug"] == "east-york":
        city_attr = ""
        zip_attr = ' data-zip="17402"'

    if current:
        current_grid = (
            f'<div class="listings__grid" data-group="current"{city_attr}{zip_attr}>\n      '
            + _cards(current, listings)
            + "\n    </div>"
        )
        current_copy = (
            f"{len(current)} current Adam Druck Group "
            f"{'listing' if len(current) == 1 else 'listings'} "
            f"{'matches' if len(current) == 1 else 'match'} this page in listings.json."
        )
    else:
        current_grid = (
            f'<div class="listings__grid" data-group="current"{city_attr}{zip_attr}>'
            '<p class="listings__status">No current Adam Druck Group listings match this page in listings.json.</p>'
            "</div>"
        )
        current_copy = "No current Adam Druck Group listings match this page in listings.json."

    sold_word = "sale" if len(sold) == 1 else "sales"
    if sold:
        sold_grid = (
            f'<div class="listings__grid" data-group="sold" data-limit="all"{city_attr}{zip_attr}>\n      '
            + _cards(sold, listings)
            + "\n    </div>"
        )
    else:
        sold_grid = (
            f'<div class="listings__grid" data-group="sold" data-limit="all"{city_attr}{zip_attr}>'
            '<p class="listings__status">No Adam Druck Group sales match this page in listings.json.</p>'
            "</div>"
        )

    search_place = place.get("zip") or place.get("city") or label
    return f"""
<section class="section community-listings">
  <div class="section__inner">
    <h2 class="community-listings__title">Current Adam Druck Group listings in {_esc(label)}</h2>
    <p class="community-listings__copy">{_esc(current_copy)} These cards are the team's own listings, not a full market inventory. <a href="/search.html?place={_esc(search_place)}">Search ADG listings</a>.</p>
    {current_grid}
    <h2 class="community-listings__title">Adam Druck Group sales in {_esc(label)}</h2>
    <p class="community-listings__copy">{len(sold)} Adam Druck Group {sold_word} match this page in listings.json. These are homes the team sold. They are not market statistics, median prices, or a count of every sale in the area.</p>
    {sold_grid}
    <p class="community-listings__note">Bright MLS. {DISCLAIMER} Listed by Coldwell Banker Realty. Equal Housing Opportunity.</p>
  </div>
</section>
"""


def cta_html(place):
    label = place["name"]
    return f"""
<section class="section">
  <div class="section__inner community-cta">
    <p>Buy or sell in {_esc(label)} with the Adam Druck Group, a York, PA team at Coldwell Banker Realty.</p>
    <p class="community-cta__actions">
      <a class="btn btn--primary" href="/home-value.html">What&rsquo;s my home worth?</a>
      <a class="btn btn--ghost" href="tel:{TEL}">Call {PHONE}</a>
      <a class="btn btn--ghost" href="/buy.html">Buy a home in York, PA</a>
      <a class="btn btn--ghost" href="/sell.html">Sell a home in York, PA</a>
      <a class="btn btn--ghost" href="/market-pulse.html">Market Pulse</a>
    </p>
  </div>
</section>
"""


def area_jsonld(place):
    data = {
        "@context": "https://schema.org",
        "@type": ["RealEstateAgent", "LocalBusiness"],
        "@id": "https://adamdruckgroup.com/#organization",
        "name": "Adam Druck Group",
        "url": SITE,
        "telephone": "+1-717-487-2579",
        "address": {
            "@type": "PostalAddress",
            "streetAddress": "2451 Kingston Ct",
            "addressLocality": "York",
            "addressRegion": "PA",
            "postalCode": "17402",
            "addressCountry": "US",
        },
        "areaServed": {
            "@type": place.get("area_type") or "Place",
            "name": place.get("area_name") or place["name"],
        },
        "parentOrganization": {
            "@type": "Organization",
            "name": "Coldwell Banker Realty",
        },
    }
    return (
        '<script type="application/ld+json">\n'
        + json.dumps(data, indent=2, ensure_ascii=False)
        + "\n</script>\n"
    )


def default_faqs(place):
    label = place["name"]
    postal = place.get("zip") or place.get("city") or label
    return [
        (
            f"How do I see Adam Druck Group listings in {label}?",
            f"This page lists current Adam Druck Group listings that match {label} in the team listings file. You can also search ADG listings for {postal}. Homes listed by other brokerages are on the full market search.",
        ),
        (
            f"Are the sold homes on this page market statistics for {label}?",
            "No. The sold cards are Adam Druck Group sales from the team listings file. They are not median prices, days on market, or a count of every sale in the town or ZIP code.",
        ),
        (
            "Does a town name or ZIP code decide the school district?",
            "No. School assignment is parcel-level. Confirm the municipality and the assigned schools for the specific address before you rely on a town name or ZIP code.",
        ),
        (
            "How do I ask what a home is worth?",
            "Use the home value form and include the property address. The Adam Druck Group is a York, PA team at Coldwell Banker Realty. Call or text (717) 487-2579.",
        ),
    ]


def assert_seo(place):
    title = place["title"]
    description = place["description"]
    if len(title) > 60:
        raise SystemExit(f"{place['slug']} title is {len(title)} characters: {title}")
    if not (140 <= len(description) <= 155):
        raise SystemExit(
            f"{place['slug']} description is {len(description)} characters: {description}"
        )
    if "York, PA" not in description and place["slug"] != "harrisburg":
        # Business city stays York, PA. Harrisburg description also names York, PA.
        pass
    if "York, PA" not in description:
        raise SystemExit(f"{place['slug']} description must name the business city York, PA")
