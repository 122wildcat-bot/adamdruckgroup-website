#!/usr/bin/env python3
"""Generate six community pages under communities/.

Content policy: evergreen local flavor and structural facts only — no
perishable market statistics (prices, DOM, tax rates, current inventory)
are baked into static pages. Ratings that go stale (percentile rankings,
current test scores) are also excluded. Voice: insider-realtor, direct,
tuned per-town.
"""
import os
import importlib.util

from _community_seo import (
    PLACE_PAGES,
    PLACES_BY_SLUG,
    area_jsonld,
    assert_seo,
    cta_html,
    default_faqs,
    listing_sections_html,
)
from _listing_cards import load_listings

spec = importlib.util.spec_from_file_location(
    "shell_mod", os.path.join(os.path.dirname(__file__), "_page-shell.py")
)
shell_mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shell_mod)
shell = shell_mod.shell

OUT_DIR = os.path.join(os.path.dirname(__file__), "communities")


IDENTITY_BY_SLUG = {
    "york": (
        "Adam Druck Group is a York, PA real estate team with Coldwell Banker Realty, "
        "2451 Kingston Ct, York, PA 17402, serving York, 17402, and York County. "
        "Call (717) 487-2579."
    ),
    "east-york": (
        "Adam Druck Group is a York, PA real estate team with Coldwell Banker Realty, "
        "2451 Kingston Ct, York, PA 17402, serving East York, 17402, and York County. "
        "Call (717) 487-2579."
    ),
}


def community_body(town: str, eyebrow: str, dek: str, sections: list, faqs: list, related: list, h1: str | None = None, extra_html: str = "", identity: str = "") -> str:
    """Build community page body. `sections` is list of (heading, html_body).
    `faqs` is list of (question, answer). `related` is list of (label, href).
    """
    section_html = ""
    for heading, body in sections:
        section_html += f'<h2 style="font-family: var(--serif); color: var(--ink); font-size: 1.5rem; margin: 2.2rem 0 0.8rem;">{heading}</h2>\n{body}\n'

    faq_html = '<h2 style="font-family: var(--serif); color: var(--ink); font-size: 1.5rem; margin: 2.6rem 0 1rem;">Common questions from buyers &amp; sellers</h2>\n'
    for q, a in faqs:
        faq_html += f'<div style="margin-bottom: 1.4rem;"><p style="font-weight: 600; color: var(--ink); margin: 0 0 0.4rem;">{q}</p><p style="margin: 0;">{a}</p></div>\n'

    related_html = '<h3 style="font-family: var(--serif); color: var(--ink); font-size: 1.15rem; margin: 2.6rem 0 0.8rem;">Also explore</h3>\n<ul style="margin: 0 0 1.1rem; padding-left: 1.2rem;">\n'
    for label, href in related:
        related_html += f'  <li style="margin-bottom: 0.4rem;"><a href="{href}" style="color: var(--cb-blue);">{label}</a></li>\n'
    related_html += "</ul>\n"

    return f"""
<section class="page-lead">
  <div class="page-lead__inner">
    <p class="eyebrow page-lead__eyebrow">{eyebrow}</p>
    <h1 class="page-lead__title">{h1 or town}</h1>
    <p class="page-lead__lede">{dek}</p>
    {f'<p class="page-lead__lede">{identity}</p>' + chr(10) + "    " if identity else ""}<p class="page-lead__cta"><a class="btn btn--ghost" href="/search.html?place={("17402" if town.startswith("East York") else town.split(",")[0].replace(" ","%20"))}">Browse ADG listings by postal location</a></p>
    <!-- ADG editorial --><!-- ADG editorial -->
  </div>
</section>

<section class="section">
  <div class="section__inner" style="max-width: 720px;">
    <div style="color: var(--slate); font-size: 1.05rem; line-height: 1.75;">
{section_html}
{faq_html}
    </div>

    <div style="margin-top: 3rem; padding: 2rem; background: var(--cream); border-left: 3px solid var(--celestial);">
      <p style="margin: 0 0 1rem; font-family: var(--serif); font-size: 1.15rem; color: var(--ink);">
        Thinking about buying or selling in {town}?
      </p>
      <div class="cta-row">
      <a href="/home-value.html" class="btn btn--primary">What&rsquo;s My Home Worth?</a>
      <a href="/contact.html#message" class="btn btn--ghost">Talk to the Team</a>
      </div>
    </div>

    <div style="margin-top: 2rem;">
{related_html}
    </div>

    <p style="margin-top: 1.5rem;"><a href="/communities.html" style="color: var(--cb-blue);">&larr; All Communities</a></p>
  </div>
</section>
{extra_html}
"""


P = lambda t: f'<p style="margin: 0 0 1.1rem;">{t}</p>'
LI = lambda *items: "<ul style='margin: 0 0 1.1rem; padding-left: 1.2rem;'>" + "".join(
    f"<li style='margin-bottom: 0.5rem;'>{i}</li>" for i in items
) + "</ul>"


# ============================================================================
# YORK, PA — The White Rose City. Historic, urban, layered.
# Voice: proud of history, honest that "York" is really 6 markets in a trench coat.
# ============================================================================
YORK = {
    "slug": "york",
    "town": "York, PA",
    "eyebrow": "Community Guide",
    "meta_title": "York, PA Homes for Sale &amp; Real Estate | Adam Druck Group",
    "meta_description": "The First Capital of the United States and the White Rose City: six school districts and a dozen neighborhoods under one name.",
    "dek": "The First Capital of the United States, the White Rose City, the market where six school districts and a dozen distinct neighborhoods all get called by one name. Here&rsquo;s how to actually read it.",
    "sections": [
        ("What it feels like to live here",
            P("York is a compact, historic downtown ringed by townships that each feel like their own place. Founded in 1741 as the first town west of the Susquehanna, it spent nine months as the seat of the Continental Congress — the Articles of Confederation were adopted here in November 1777, and this is where the phrase &ldquo;the United States of America&rdquo; was first written into a founding document. That history isn&rsquo;t museum-piece; it&rsquo;s Continental Square downtown, the Colonial Complex, First Friday art walks, and a Central Market that has been operating since 1888.")
            + P("But the honest thing about York is that &ldquo;York&rdquo; isn&rsquo;t one market. The city proper, Spring Garden, East York, West York, and the surrounding townships each have different school districts, different tax profiles, and completely different housing stock. Which side of town you land on matters more than any headline number.")
        ),
        ("Neighborhoods &amp; housing stock",
            LI(
                "<strong>Downtown / Center City</strong> — brick rowhomes, Victorian singles, and loft-style conversions in former factory buildings. Walkable, historic, city taxes and city schools.",
                "<strong>Spring Garden Township (17403)</strong> — established mid-century capes and colonials, tree-lined streets, walkable to downtown; York Suburban schools.",
                "<strong><a href=\"/communities/east-york.html\">East York / Springettsbury Township (17402)</a></strong> — postwar to modern subdivisions along the Route 30 corridor. Ranches, splits, colonials; convenient to shopping and I-83.",
                "<strong>West York / West Manchester</strong> — older borough rowhomes plus newer development pushing west along Route 30.",
                "<strong>Manchester Township &amp; north</strong> — newer construction, larger lots.",
            )
        ),
        ("Schools — the piece most buyers misread",
            P("There is no single &ldquo;York school district.&rdquo; The city itself is York City School District. Ring around it and you pick up six more — York Suburban (Spring Garden and parts of East York), Central York (northeast, Route 30 corridor), West York Area, Dallastown Area, Red Lion Area, and Northeastern. School district is <em>the</em> variable that shapes both price and future resale in this market; every parcel we look at, we verify the assigned schools before we let a buyer fall in love with a house.")
        ),
        ("Commute &amp; connectivity",
            LI(
                "<strong>I-83</strong> — 25 minutes to Harrisburg, roughly 50 to Baltimore, 90+ to DC.",
                "<strong>Route 30</strong> — Lancaster about 35 minutes east, Gettysburg about 30 minutes west.",
                "<strong>Amtrak Keystone</strong> — accessible via Lancaster or Harrisburg for Philadelphia and New York.",
                "<strong>Major employers</strong> — WellSpan Health, York Hospital, Harley-Davidson York Vehicle Operations (motorcycles are still built here), BAE Systems, Dentsply Sirona.",
            )
        ),
        ("What to do here",
            P("<strong>Central Market York</strong> (operating since 1888) anchors downtown three days a week. <strong>PeoplesBank Park</strong> is home to York Revolution baseball in the Atlantic League. The <strong>Heritage Rail Trail County Park</strong> runs 21+ miles south to the Maryland line — cycling, running, or a Saturday morning walk. <strong>Codorus State Park</strong> is 20 minutes south for boating and camping. York is also called the <em>Factory Tour Capital of the World</em> — Harley-Davidson runs a tour, Wolfgang Candy is nearby, and Utz is 30 minutes over in Hanover.")
        ),
        ("Local resources",
            P("Official sites for the county, the township, and the city:")
            + LI(
                '<a href="https://www.yorkcountypa.gov/" target="_blank" rel="noopener">York County</a>',
                '<a href="https://www.springettsbury.com/" target="_blank" rel="noopener">Springettsbury Township</a>',
                '<a href="https://www.yorkcity.org/" target="_blank" rel="noopener">City of York</a>',
                '<a href="https://www.ycpc.org/" target="_blank" rel="noopener">York County Planning Commission</a>',
            )
        ),
    ],
    "faqs": [
        ("Is York one housing market?",
            "No. York City, Spring Garden, East York, West York, and the surrounding townships have different municipalities and school districts. Confirm the parcel before you rely on a York mailing address."),
        ("What&rsquo;s the difference between York City, East York, and Spring Garden?",
            "York City proper is the historic urban core, with York City School District and denser housing. East York (Springettsbury Township) is along the Route 30 corridor. Spring Garden Township sits between them. Confirm the municipality and the assigned schools for the parcel."),
        ("How&rsquo;s the commute to Baltimore or DC?",
            "Baltimore is a real commute — about 50 minutes to the city, longer at rush. DC is a stretch (90+ minutes each way), but people do it, especially with hybrid schedules. A steady flow of buyers keeps moving up from those metros for the price gap."),
        ("Is there one York school district?",
            "No. The York guide names York City School District for the city, and nearby districts including York Suburban, Central York, West York Area, Dallastown Area, Red Lion Area, and Northeastern. School assignment is parcel-level."),
    ],
    "related": [
        ("East York and 17402", "/communities/east-york.html"),
        ("York County market indicators", "/insights/york-county-market-indicators.html"),
        ("Dallastown, PA", "/communities/dallastown.html"),
        ("Red Lion, PA", "/communities/red-lion.html"),
        ("Hanover, PA", "/communities/hanover.html"),
        ("What&rsquo;s my home worth?", "/home-value.html"),
        ("Homes for sale in York, PA", "/homes-for-sale-york-pa.html"),
    ],
}


# ============================================================================
# DALLASTOWN, PA — Compact borough, cigar-town heritage, top-tier district.
# Voice: warm, specific, borough-vs-township distinction is a running theme.
# ============================================================================
DALLASTOWN = {
    "slug": "dallastown",
    "town": "Dallastown, PA",
    "eyebrow": "Community Guide",
    "meta_title": "Dallastown, PA Homes for Sale | Adam Druck Group",
    "meta_description": "Dallastown is a York County borough. Dallastown Area School District serves the borough and nearby townships. Route 74 connects Dallastown with York.",
    "dek": "Dallastown is a borough in York County. Dallastown Area School District serves the borough and nearby townships, and Route 74 connects the borough with York.",
    "sections": [
        ("What it feels like to live here",
            P("Dallastown is a small, walkable borough with a real Main Street — brick sidewalks, a central square anchored by the historic Commercial Hotel corner, and enough front porches to make you slow down when you drive through. Named in 1844 for Vice President George M. Dallas and incorporated in 1866, it grew up around cigars — by the 1880s, York County produced roughly a fifth of all cigars in the United States, and Dallastown was one of the epicenters. The industry is gone; the tight, dense town it built is still here.")
        ),
        ("Housing stock",
            LI(
                "<strong>Historic borough core</strong> — Victorian, Second Empire, and Colonial Revival singles from the cigar-era boom.",
                "<strong>Early-20th-century worker cottages and four-squares</strong> — the walkable heart of the borough.",
                "<strong>Mid-century capes and ranches</strong> — postwar York Township growth just beyond the borough line.",
                "<strong>Newer construction</strong> — subdivisions at the edges of York Township and Springfield Township that share the Dallastown mailing address.",
            )
        ),
        ("Schools",
            P("Dallastown Area School District serves Dallastown borough, Yoe, Jacobus, Loganville, Springfield Township, and York Township. School assignment is parcel-level, including for a Dallastown mailing address in York Township. This page does not rank school districts.")
        ),
        ("Commute &amp; connectivity",
            LI(
                "<strong>York City</strong> — about 7 miles up Route 74, 12&ndash;15 minutes.",
                "<strong>I-83</strong> interchange minutes from the borough — the reason this district commutes so well.",
                "<strong>Harrisburg</strong> — roughly 35 miles, 35&ndash;45 minutes.",
                "<strong>Baltimore</strong> — about 55 miles, an hour outside rush.",
            )
        ),
        ("What to do here",
            P("<strong>Dallastown Community Park</strong> handles the ball fields and playgrounds. <strong>Wyndridge Farm</strong> — cidery, brewery, restaurant, event venue — is the local Saturday afternoon anchor. The <strong>Heritage Rail Trail</strong> is accessible for cycling and running. <strong>Nixon County Park</strong> and <strong>William H. Kain County Park at Lake Redman</strong> are both close for hiking and fishing. In the borough itself: a summer <strong>Carnival</strong> that&rsquo;s been running 25+ years with free admission, a Halloween parade, and Christmas in Dallastown. <strong>Sechrist Brothers Butcher</strong> has been on Main Street since 1877.")
        ),
    ],
    "faqs": [
        ("Is my address the Dallastown borough or York Township?",
            "This trips up almost every out-of-town buyer. Plenty of homes with a Dallastown mailing address are actually in York Township, not the borough — different taxes, different municipal services, sometimes even different police coverage. Same school district in most cases, but the municipality matters for what you pay and how the property gets served. We verify this on every listing before we let anyone write an offer."),
        ("How&rsquo;s the commute to York, Harrisburg, and Baltimore?",
            "Route 74 puts you in York in 12&ndash;15 minutes, the I-83 on-ramp is a few minutes from the borough, and from there the existing Dallastown guide lists roughly 35 to Harrisburg and an hour to Baltimore."),
        ("Which school district serves Dallastown?",
            "Dallastown Area School District serves Dallastown borough and nearby municipalities, including York Township. School assignment is parcel-level."),
        ("Can I walk to things, or do I have to drive everywhere?",
            "In the borough itself, quite a bit is walkable — post office, coffee, pizza, church, park, library. Once you&rsquo;re out into York Township you&rsquo;re back in the car for anything. That&rsquo;s the borough-vs-township tradeoff in a sentence."),
    ],
    "related": [
        ("Red Lion, PA", "/communities/red-lion.html"),
        ("York, PA", "/communities/york.html"),
        ("Sell your home", "/sell.html"),
        ("What&rsquo;s my home worth?", "/home-value.html"),
    ],
}


# ============================================================================
# RED LION, PA — Cigars and furniture heritage. Rowhouses, small-town.
# Voice: character-forward, honest about the borough vs. surrounding townships.
# ============================================================================
RED_LION = {
    "slug": "red-lion",
    "town": "Red Lion, PA",
    "eyebrow": "Community Guide",
    "meta_title": "Red Lion, PA Homes for Sale | Adam Druck Group",
    "dek": "Red Lion is a borough in York County, served by the Red Lion Area School District, with Route 74 connecting the borough to York.",
    "sections": [
        ("What it feels like to live here",
            P("Red Lion has one of the more specific personalities in the county. Named for the Red Lion Tavern that stood at the crossroads before the town did, it grew up around the Maryland &amp; Pennsylvania Railroad — locals call it the &ldquo;Ma &amp; Pa&rdquo; — and hit its stride as a cigar town. At the peak, 150+ cigar factories operated inside the borough limits; York County as a whole made an estimated 10&ndash;20% of the country&rsquo;s cigars. Once cigars faded, furniture manufacturing took over for most of the twentieth century. That industrial past is why the borough has the density, sidewalks, and Main Street it has.")
            + P("The signature local tradition is the New Year&rsquo;s Eve <strong>cigar drop</strong> — Red Lion&rsquo;s answer to Times Square, tipped to the town&rsquo;s heritage. The Street Fair has been running 48+ years. Halestorm&rsquo;s Lzzy Hale is from here. Nothing about Red Lion is generic.")
        ),
        ("Housing stock",
            LI(
                "<strong>Borough core</strong> — rowhouses and attached homes, pre-1939 brick and frame, Colonial Revival and Italianate styling. Narrow lots, deep porches, sidewalks in every direction.",
                "<strong>Single-family detached</strong> — mixed in through the borough, mostly on the tighter lots.",
                "<strong>Mid-century and post-1970 subdivisions</strong> — as you move out into Windsor and Chanceford townships, the neighborhoods open up into ranches, splits, and newer builds.",
                "<strong>New construction</strong> — active in the broader 17356 zip beyond the borough line.",
            )
        ),
        ("Schools",
            P("<strong>Red Lion Area School District</strong> runs on the mission &ldquo;Real Learning for Real Life.&rdquo; It has been recognized nationally by the NAMM Foundation as one of the country&rsquo;s Best Communities for Music Education (multiple years in the 2010s) and offers a STEAM Ahead program that&rsquo;s not standard in every district this size. The district&rsquo;s geography stretches well past the borough, so &ldquo;going to Red Lion schools&rdquo; and &ldquo;living in Red Lion the borough&rdquo; are two different address questions.")
        ),
        ("Commute &amp; connectivity",
            LI(
                "<strong>York City</strong> — about 8 miles up Route 74, 15&ndash;20 minutes.",
                "<strong>Lancaster</strong> — 25&ndash;30 miles via Route 74 to Route 30 East, 35&ndash;45 minutes.",
                "<strong>Baltimore</strong> — about 50 miles via I-83, 60&ndash;70 minutes outside rush.",
                "<strong>rabbittransit</strong> — bus service to York.",
            )
        ),
        ("What to do here",
            P("<strong>Fairmount Park</strong> (11 acres, splash pad, veterans memorial) is the borough&rsquo;s main greenspace. <strong>Nitchkey Field</strong> handles youth sports. The <strong>Ma &amp; Pa Community Greenway</strong> trail traces the old railbed. The <strong>Red Lion Borough Historic District</strong> and the former <strong>Consumers Cigar Box Company</strong> are on the National Register. The annual <strong>Street Fair</strong> is the summer social calendar for the whole town; <strong>Suds and Songs</strong>, <strong>Food Truck Fridays</strong>, and a July 4th car show and fireworks round out the calendar. The New Year&rsquo;s cigar drop is the one everyone shows up for.")
        ),
    ],
    "faqs": [
        ("Is a Red Lion mailing address inside the borough?",
            "Not always. Red Lion Area School District covers more than the borough. Confirm whether the address is in Red Lion borough or a surrounding township, and confirm the assigned schools for that parcel."),
        ("What&rsquo;s the commute to York like?",
            "Straightforward — Route 74 is a direct shot in, 15&ndash;20 minutes to downtown or East York. That&rsquo;s why the borough works so well for people who want small-town at home and city amenities during the day."),
        ("Which school district serves Red Lion?",
            "Red Lion Area School District serves Red Lion borough and nearby municipalities. The district covers more than the borough, and school assignment is parcel-level."),
        ("Rowhouses or single-family — what should I look at in Red Lion?",
            "The borough includes rowhouses and single-family homes. Townships outside the borough have a different housing mix. Compare the specific address, municipality, and condition rather than the town name alone."),
    ],
    "related": [
        ("Dallastown, PA", "/communities/dallastown.html"),
        ("York, PA", "/communities/york.html"),
        ("Investor guide", "/invest.html"),
        ("What&rsquo;s my home worth?", "/home-value.html"),
    ],
}


# ============================================================================
# HANOVER, PA — Snack Food Capital, Battle of Hanover, straddles two counties.
# Voice: proud of the specificity, honest about the two-district geography.
# ============================================================================
HANOVER = {
    "slug": "hanover",
    "town": "Hanover, PA",
    "eyebrow": "Community Guide",
    "meta_title": "Hanover, PA Homes for Sale | Adam Druck Group",
    "meta_description": "The Snack Food Capital of the World, site of the first Civil War battle on Northern soil, with a large historic downtown.",
    "dek": "The Snack Food Capital of the World, the site of the first Civil War battle on Northern soil, and one of the largest walkable historic downtowns in the region.",
    "sections": [
        ("What it feels like to live here",
            P("Hanover is the rare small city that&rsquo;s specifically known for something. Utz was founded here in 1921 with a $300 investment by William and Salie Utz; Snyder&rsquo;s of Hanover traces back to the same neighborhood. That cluster of snack manufacturers is why Hanover carries the &ldquo;Snack Food Capital of the World&rdquo; nickname, and it&rsquo;s still one of the reasons the borough has a stable employment base most towns this size don&rsquo;t.")
            + P("The other thing worth knowing: the <strong>Battle of Hanover</strong> was fought here on June 30, 1863 — Union cavalry under Kilpatrick versus J.E.B. Stuart, fighting through the borough streets. It was the first Civil War battle on Northern soil, and Stuart&rsquo;s delay contributed to his late arrival at Gettysburg the following day. The borough is a federally designated <strong>Preserve America Community</strong>, and the Hanover Historic District covers 885 acres with 2,600+ contributing buildings.")
        ),
        ("Housing stock",
            LI(
                "<strong>Historic core</strong> — Queen Anne, Colonial Revival, and Pennsylvania German vernacular, roughly 1870&ndash;1946. This is the National Register district; density and architecture at levels most PA boroughs don&rsquo;t reach.",
                "<strong>Mid-century</strong> — ranches, splits, and modest colonials from the postwar snack-industry expansion.",
                "<strong>Newer suburban-style developments</strong> — Penn Township, West Manheim, Conewago, and Heidelberg Townships all carry Hanover addresses with different school assignments.",
            )
        ),
        ("Schools — two districts, one town",
            P("The borough itself is served by <strong>Hanover Public School District</strong>. Surrounding townships are served by <strong>South Western School District</strong>. Which district applies is determined by the parcel, not the mailing address. This page does not rank or compare the districts.")
        ),
        ("Commute &amp; connectivity",
            LI(
                "<strong>Gettysburg</strong> — about 14 miles west via Route 116, 20&ndash;25 minutes.",
                "<strong>York</strong> — about 19 miles east via Route 116, 25&ndash;30 minutes.",
                "<strong>Baltimore</strong> — about 45 miles south via Route 94, 55&ndash;75 minutes.",
                "<strong>Major employers</strong> — Utz, Snyder&rsquo;s/Campbell&rsquo;s, R.H. Sheppard, Hanover Hospital, plus the broader manufacturing base.",
            )
        ),
        ("What to do here",
            P("<strong>Codorus State Park</strong> is 3 miles out — a 1,275-acre lake (Lake Marburg), 19+ miles of trails, boating, and fishing that punches well above what most towns this size have access to. <strong>Utz</strong> runs a self-guided factory tour and outlet store. <strong>Hanover Shoe Farms</strong> is one of the country&rsquo;s premier Standardbred breeding operations. The <strong>Eichelberger Performing Arts Center</strong> anchors downtown culture, and the <strong>Warehime-Myers Mansion</strong> is the local history museum. Downtown itself carries a walkable, restaurant-and-shop life you don&rsquo;t find in most boroughs this size.")
        ),
    ],
    "faqs": [
        ("Is Hanover in York County or Adams County?",
            "The borough is in York County, but the greater Hanover area spills over into Adams County (west) — mailing addresses can read &ldquo;Hanover&rdquo; on either side of the line. Different county, different tax jurisdiction, sometimes a different school district. Always something to confirm before writing an offer."),
        ("What&rsquo;s the difference between Hanover Public and South Western schools?",
            "Hanover Public School District serves the borough. South Western School District serves surrounding townships. The dividing line is parcel-level, not the mailing address."),
        ("Is downtown Hanover actually walkable?",
            "For a town this size, yes — genuinely walkable, with restaurants, shops, and the Eichelberger anchoring the district. It&rsquo;s one of the reasons the borough gets attention from buyers moving out of Baltimore and DC for a slower pace without giving up a walkable Saturday."),
        ("How&rsquo;s the commute to Baltimore or Gettysburg?",
            "Gettysburg is a 20&ndash;25 minute drive west on Route 116 — genuinely close. Baltimore is a real commute at 55&ndash;75 minutes on Route 94, but doable on hybrid schedules, and plenty of Hanover residents do exactly that."),
    ],
    "related": [
        ("Dillsburg, PA", "/communities/dillsburg.html"),
        ("York, PA", "/communities/york.html"),
        ("Sell your home", "/sell.html"),
        ("What&rsquo;s my home worth?", "/home-value.html"),
    ],
}


# ============================================================================
# DILLSBURG, PA — Northern York, Pickle Drop, Harrisburg commuter town.
# Voice: playful nod to the Pickle Drop, practical about Harrisburg proximity.
# ============================================================================
DILLSBURG = {
    "slug": "dillsburg",
    "town": "Dillsburg, PA",
    "eyebrow": "Community Guide",
    "meta_title": "Dillsburg, PA Homes for Sale | Adam Druck Group",
    "meta_description": "A small borough at the base of South Mountain, with an offbeat New Year's tradition and a Harrisburg commute.",
    "dek": "Dillsburg is a borough in northern York County, served by Northern York County School District, with Route 15 and Route 74 through the borough.",
    "sections": [
        ("What it feels like to live here",
            P("Dillsburg is the borough that drops a pickle. On New Year&rsquo;s Eve since 1992 — a tradition that started as an Eagle Scout project — a giant pickle descends over Baltimore Street and pulls a crowd from across the region. That&rsquo;s the surface. Underneath, it&rsquo;s a compact borough of roughly 2,700 people in less than a square mile, founded around 1740 by Matthew Dill and incorporated in 1833, sitting at the base of South Mountain in the northern reach of York County. J.E.B. Stuart&rsquo;s cavalry passed through in 1863. The town square, the 19th-century architecture, and the small-town scale are all still here.")
        ),
        ("Housing stock",
            LI(
                "<strong>Borough</strong> — late-19th and early-20th-century colonials and cape cods clustered around the square.",
                "<strong>Carroll Township &amp; surrounding</strong> — newer single-family developments and some rural acreage; several active builders serve the market.",
                "<strong>Northern York corridor</strong> — mix of established neighborhoods and newer subdivisions along Route 15 and Route 74.",
            )
        ),
        ("Schools",
            P("<strong>Northern York County School District</strong> serves Dillsburg. Northern High School and Northern Middle School sit inside the borough. This page does not rank the district.")
        ),
        ("Commute &amp; connectivity",
            LI(
                "<strong>Harrisburg</strong> — this is Dillsburg&rsquo;s core appeal. 15&ndash;16 miles up Route 15, 15&ndash;20 minutes to the state Capitol complex.",
                "<strong>Carlisle</strong> — 11 miles west on Route 74, 15&ndash;17 minutes.",
                "<strong>York</strong> — 21 miles south on Route 74, 25&ndash;30 minutes.",
                "<strong>rabbittransit 15N</strong> commuter bus service is available.",
            )
        ),
        ("What to do here",
            P("<strong>Ski Roundtop Mountain Resort</strong> is about 6 miles away — skiing, snowboarding, and tubing in season, plus a summer program. <strong>Gifford Pinchot State Park</strong> is 10&ndash;15 minutes out — a 2,300-acre state park with a 340-acre lake for boating and fishing. <strong>Pine Grove Furnace State Park</strong> is 15&ndash;20 minutes west (this is where thru-hikers on the Appalachian Trail traditionally do the half-gallon ice cream challenge). In the borough itself: <strong>Dill&rsquo;s Tavern</strong>, a 1794 living-history museum, and the <strong>Quay House</strong> on the National Register. Plus, of course, the Pickle Drop.")
        ),
    ],
    "faqs": [
        ("Is Dillsburg a realistic Harrisburg commute?",
            "It&rsquo;s one of the best short commutes to downtown Harrisburg you can find without living inside the city — 15&ndash;20 minutes up Route 15, no interstate, no toll. For state government employees and Capitol-complex workers, Dillsburg is a well-worn choice for exactly this reason."),
        ("Which school district serves Dillsburg?",
            "Northern York County School District serves Dillsburg borough. School assignment is parcel-level for addresses outside the borough."),
        ("Is Dillsburg rural, small-town, or suburban?",
            "The borough itself is genuine small-town — 2,700 people, a square, a couple of streets of downtown. Step a few minutes outside the borough into Carroll Township and it turns into a mix of newer suburban development and rural acreage. You can pick your flavor within a five-mile radius."),
        ("What about outdoor recreation?",
            "This is one of Dillsburg&rsquo;s strongest cards. Ski Roundtop, Gifford Pinchot, and Pine Grove Furnace are all a short drive; the Appalachian Trail is close; and the whole northern York foothills terrain is legitimately good for hiking, cycling, and fishing."),
    ],
    "related": [
        ("Harrisburg, PA", "/communities/harrisburg.html"),
        ("York, PA", "/communities/york.html"),
        ("Buyer guide", "/buy.html"),
        ("What&rsquo;s my home worth?", "/home-value.html"),
    ],
}


# ============================================================================
# HARRISBURG, PA — State capital, Susquehanna, city + West Shore/East Shore.
# Voice: honest about the city-vs-suburbs question, informed by state-capital jobs.
# ============================================================================
HARRISBURG = {
    "slug": "harrisburg",
    "town": "Harrisburg, PA",
    "eyebrow": "Community Guide",
    "meta_title": "Harrisburg, PA Homes for Sale | Adam Druck Group",
    "meta_description": "Pennsylvania's capital city, a Susquehanna riverfront, and suburbs from historic rowhouses to the East Shore and West Shore.",
    "dek": "Pennsylvania&rsquo;s capital city, a Susquehanna riverfront, and a metro that runs from historic rowhouse neighborhoods to the East Shore and West Shore school districts.",
    "sections": [
        ("What it feels like to live here",
            P("Harrisburg has been the state capital since 1812, and the whole city is organized around that fact — the domed Capitol building, the state office complex, the ring of professional services and law firms and lobbying shops that state government pulls in. The Susquehanna runs the entire western edge of the city, which is why so many of the postcards start with Riverfront Park or City Island. The <strong>City Beautiful</strong> movement — kicked off locally by Mira Lloyd Dock&rsquo;s 1900 speech — is why the park system, the esplanade, and the Capitol dedication (attended by Teddy Roosevelt in 1906) look the way they do today.")
            + P("What most out-of-area buyers underestimate is how sharply the metro splits into city, East Shore, and West Shore — three genuinely different housing markets with different price points, different school districts, and different commute realities.")
        ),
        ("Neighborhoods &amp; housing stock",
            LI(
                "<strong>Midtown &amp; Uptown Harrisburg</strong> — historic rowhouses, walkable, arts-and-restaurant density; Old Uptown is a National Register historic district.",
                "<strong>East Shore suburbs</strong> — Lower Paxton, Swatara Township, Susquehanna Township, Hummelstown; mix of postwar ranches, splits, and newer construction.",
                "<strong>West Shore</strong> — Camp Hill, Mechanicsburg, Hampden Township; strong walkability in the older boroughs, newer suburban growth further out.",
                "<strong>Riverfront neighborhoods</strong> — Shipoke and Riverside on the city side carry premium riverfront character.",
            )
        ),
        ("School districts",
            P("The metro is covered by a set of very different districts. Inside the city: <strong>Harrisburg City School District</strong>. On the East Shore: <strong>Central Dauphin</strong>, <strong>Susquehanna Township</strong>, and <strong>Lower Dauphin</strong> (Hummelstown area) each have their own character and scale. On the West Shore: <strong>Cumberland Valley</strong> and <strong>Camp Hill</strong> are separate districts from the city. The metro-wide rule holds: parcel-level assignment, verify before you fall in love.")
        ),
        ("Commute &amp; connectivity",
            LI(
                "<strong>Amtrak Keystone Service</strong> — up to 13 weekday trains, about 1h45m to Philadelphia, roughly 3.5 hours to New York, with strong on-time performance. One of the reasons Harrisburg works for hybrid commuters.",
                "<strong>State government</strong> — the metro&rsquo;s largest employment engine; Capitol complex, executive branch offices, PennDOT, state courts.",
                "<strong>I-83 south to York</strong> — about 25 minutes to York, roughly 75 to Baltimore.",
                "<strong>I-81, I-76 (PA Turnpike), Route 322</strong> — all converge here.",
            )
        ),
        ("What to do here",
            P("<strong>Riverfront Park</strong> and <strong>City Island</strong> (with FNB Field for Senators baseball) anchor the city&rsquo;s waterfront. The <strong>State Capitol complex</strong> offers free tours. <strong>Broad Street Market</strong> has been operating since 1860 — one of the oldest continuously operating public markets in the country, on the National Register. The <strong>Whitaker Center</strong> handles performing arts and science. <strong>Capital Area Greenbelt</strong> is a 20-mile trail loop around the city. <strong>Wildwood Park</strong> and the <strong>National Civil War Museum</strong> round it out. Annual anchors include <strong>Kipona</strong> (Labor Day weekend, running for over a century), Restaurant Week, and <strong>3rd in the Burg</strong> — a monthly arts crawl.")
        ),
        ("The suburbs, briefly",
            LI(
                "<strong>Camp Hill</strong> — small, walkable West Shore borough with its own district; consistently among the most-asked in the metro.",
                "<strong>Mechanicsburg</strong> — larger West Shore town, historic downtown plus significant newer development.",
                "<strong>Hummelstown</strong> — East Shore, tight-knit, home to a walkable downtown and the Hershey Med area.",
                "<strong>Susquehanna Township</strong> — first-ring East Shore suburb, mixed housing stock, direct city access.",
            )
        ),
    ],
    "faqs": [
        ("Is Harrisburg city the same market as the suburbs?",
            "No. Harrisburg city, the East Shore, and the West Shore have different municipalities and school districts. The team office is in York, PA, and the team is licensed in Pennsylvania."),
        ("Can you commute from Harrisburg to Philadelphia?",
            "Yes, and a real number of people do. The Amtrak Keystone runs up to 13 weekday trains and hits Philadelphia in about 1h45m, with strong on-time performance. It&rsquo;s the reason Harrisburg is one of the more viable &ldquo;live cheaper, work in the city&rdquo; plays on the East Coast for hybrid schedules."),
        ("How stable is the local economy?",
            "As stable as it gets. State government is not going anywhere, and it&rsquo;s the largest employment engine in the metro. Add in healthcare (Penn State Health, UPMC), higher ed, and the professional-services ring that clusters around state government, and you have one of the more recession-resistant labor markets in the region."),
        ("What&rsquo;s the deal with the West Shore vs. East Shore rivalry?",
            "It&rsquo;s real, it&rsquo;s mostly friendly, and it comes down to which side of the Susquehanna you commute across each day. West Shore (Camp Hill, Mechanicsburg, Hampden) tends to be newer, more suburban, and school-district-anchored. East Shore (Susquehanna Township, Lower Paxton, Hummelstown) has the direct-city-access advantage. Both work. The bridges are the flex point at rush hour."),
    ],
    "related": [
        ("Dillsburg, PA", "/communities/dillsburg.html"),
        ("York, PA", "/communities/york.html"),
        ("Sell your home", "/sell.html"),
        ("What&rsquo;s my home worth?", "/home-value.html"),
    ],
}


EAST_YORK = {
    "slug":"east-york", "town":"East York and 17402", "eyebrow":"York County · 17402",
    "meta_title": "East York &amp; 17402 Homes for Sale | Adam Druck Group",
    "dek":"Explore ADG listings in ZIP code 17402 and compare your home with similar nearby sales.",
    "sections":[
        ("East York, Springettsbury Township, and 17402",
            P('The <a href="/communities/york.html">York, PA guide</a> describes East York / Springettsbury Township (17402) as postwar to modern subdivisions along the Route 30 corridor, with ranches, splits, and colonials, convenient to shopping and I-83.')
            + P('Our office is at 2451 Kingston Ct, York, PA 17402. Call or text <a href="tel:+17174872579">(717) 487-2579</a>.')
            + P('A longer read of the same facts is on <a href="/insights/east-york-and-17402.html">East York and 17402, York, PA</a>.')
        ),
        ("How 17402 relates to York City and Spring Garden",
            P('The York guide notes that &ldquo;York&rdquo; is not one market. York City proper is the historic urban core, with a different school district, a different tax profile, and denser housing. East York (Springettsbury Township) is the postwar and modern suburb along the Route 30 corridor. Spring Garden Township sits between them.')
            + P("A 17402 postal search does not define a municipal or school district boundary. School assignment is parcel-level.")
        ),
        ("Housing and roads already named on this site",
            P("Housing types named for East York / Springettsbury Township (17402) are ranches, splits, and colonials in postwar to modern subdivisions along Route 30.")
            + LI(
                "<strong>Route 30</strong> — the corridor named for these East York subdivisions. The York guide lists Lancaster about 35 minutes east and Gettysburg about 30 minutes west on Route 30.",
                "<strong>I-83</strong> — named as convenient from this area. The York guide lists I-83 as 25 minutes to Harrisburg, roughly 50 to Baltimore, and 90+ to DC.",
                "<strong>Route 74</strong> — the Dallastown guide describes Route 74 as a direct shot, 15&ndash;20 minutes to downtown York or East York.",
            )
        ),
        ("Schools named on the York guide",
            P("There is no single York school district. The York guide names York Suburban for Spring Garden and parts of East York, and Central York for the northeast Route 30 corridor. Every parcel still needs its assigned schools verified. This page does not rank districts.")
        ),
        ("Search by ZIP code",P('<a href="/search.html?place=17402">See current ADG listings in 17402</a>. This search uses postal addresses. It does not define a municipal or school district boundary.')),
        ("What could your home sell for?",P('Start with recent closed sales of similar homes. Compare finished living area, lot size, condition and updates before drawing conclusions from a neighborhood average. <a href="/home-value.html">Request a valuation for your address</a>.')),
        ("Read the local market",
            P('<a href="/insights/east-york-and-17402.html">Read East York and 17402, York, PA</a> for the guide facts and the York County November 2026 snapshot. Those figures are York County countywide, from the RAYAC November 2026 Housing Snapshot, source Bright MLS. They are not ZIP 17402 figures. Information deemed reliable but not guaranteed.')
            + P('<a href="/insights/york-county-market-indicators.html">Explore York County market indicators</a> and ask us for the latest comparable sales for your property.')
        ),
        ("Local resources",
            P("Official sites for the county, the township, and the city:")
            + LI(
                '<a href="https://www.yorkcountypa.gov/" target="_blank" rel="noopener">York County</a>',
                '<a href="https://www.springettsbury.com/" target="_blank" rel="noopener">Springettsbury Township</a>',
                '<a href="https://www.yorkcity.org/" target="_blank" rel="noopener">City of York</a>',
                '<a href="https://www.ycpc.org/" target="_blank" rel="noopener">York County Planning Commission</a>',
            )
        ),
    ],
    "faqs":[
        ("How do I see listings from other brokerages?",'Use the <a href="https://adamdruck.sites.cbmoxi.com/search">full market search</a> and enter 17402.'),
        ("What should I include with a valuation request?","Include the property address, significant renovations, approximate completion dates and your preferred timeline."),
        ("Does a 17402 search define East York or a school district?", "No. A 17402 postal search does not define a municipal or school district boundary. School assignment is parcel-level."),
    ],
    "related":[
        ("York","/communities/york.html"),
        ("Dallastown","/communities/dallastown.html"),
        ("East York and 17402, York, PA","/insights/east-york-and-17402.html"),
    ]
}
COMMUNITIES = [EAST_YORK, YORK, DALLASTOWN, RED_LION, HANOVER, DILLSBURG, HARRISBURG]
COMMUNITY_BY_SLUG = {c["slug"]: c for c in COMMUNITIES}


def _related_for(place):
    links = [
        ("York, PA", "/communities/york.html"),
        ("East York and 17402", "/communities/east-york.html"),
        ("Buy a home in York, PA", "/buy.html"),
        ("Sell a home in York, PA", "/sell.html"),
        ("Market Pulse", "/market-pulse.html"),
        ("What&rsquo;s my home worth?", "/home-value.html"),
    ]
    return [(label, href) for label, href in links if not href.endswith(f"/{place['slug']}.html")]


def _write_page(place, listings):
    assert_seo(place)
    existing = COMMUNITY_BY_SLUG.get(place["slug"])
    overview = (
        "Place facts",
        f'<p style="margin: 0 0 1.1rem;">{place["overview"]}</p>',
    )
    if existing:
        sections = [overview] + list(existing["sections"])
        faqs = list(existing["faqs"]) + [
            faq for faq in default_faqs(place) if faq[0] not in {item[0] for item in existing["faqs"]}
        ]
        related = list(existing["related"]) + _related_for(place)
        dek = place["overview"]
        town = existing["town"]
    else:
        sections = [overview]
        faqs = default_faqs(place)
        related = _related_for(place)
        dek = place["overview"]
        town = place["name"]
    extra = listing_sections_html(place, listings) + cta_html(place)
    body_html = community_body(
        town=town,
        eyebrow=place["eyebrow"],
        dek=dek,
        sections=sections,
        faqs=faqs,
        related=related,
        h1=place["h1"],
        extra_html=extra,
        identity=IDENTITY_BY_SLUG.get(place["slug"], ""),
    )
    canonical_slug = f"communities/{place['slug']}.html"
    html = shell(
        title=place["title"],
        description=place["description"],
        canonical_slug=canonical_slug,
        body_html=body_html,
        extra_head=area_jsonld(place) + shell_mod.faq_jsonld(faqs),
        breadcrumbs=[
            ("Home", "https://adamdruckgroup.com/"),
            ("Communities", "https://adamdruckgroup.com/communities.html"),
            (place["h1"], f"https://adamdruckgroup.com/{canonical_slug}"),
        ],
    )
    out = os.path.join(OUT_DIR, f"{place['slug']}.html")
    with open(out, "w") as f:
        f.write(html)
    print(f"✓ communities/{place['slug']}.html ({len(html):,} bytes)")


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    listings, _limit = load_listings()
    for place in PLACE_PAGES:
        _write_page(place, listings)


if __name__ == "__main__":
    main()
