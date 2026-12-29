#!/usr/bin/env python3
"""Local-intent copy for buy, sell, and homes-for-sale pages.

Facts below are already stated on the site: York County team at Coldwell
Banker Realty, licensed in PA/MD/DE, complimentary valuation from comparable
sales usually within one business day, and the existing buyer and seller steps.
No prices, market statistics, or promised timelines are added here.
"""
import html
import importlib.util
import os

from _listing_cards import grid_html

HERE = os.path.dirname(os.path.abspath(__file__))
_snap_spec = importlib.util.spec_from_file_location(
    "market_snapshot", os.path.join(HERE, "_market_snapshot.py")
)
_snap = importlib.util.module_from_spec(_snap_spec)
_snap_spec.loader.exec_module(_snap)
snapshot_html = _snap.snapshot_html
_spec = importlib.util.spec_from_file_location("shell_mod", os.path.join(HERE, "_page-shell.py"))
_shell = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_shell)
faq_jsonld = _shell.faq_jsonld
shell = _shell.shell

SELL_TITLE = "Sell Your Home in York, PA | Adam Druck Group"
SELL_DESC = (
    "Sell your home in York, PA with the Adam Druck Group at Coldwell Banker Realty. "
    "Compare a listing and a cash offer, then ask for a complimentary valuation."
)

BUY_TITLE = "Buy a Home in York, PA | Adam Druck Group"
BUY_DESC = (
    "Buy a home in York, PA with the Adam Druck Group at Coldwell Banker Realty. "
    "Search listings, compare lenders, and read the neighborhood guides."
)

HOMES_TITLE = "Homes for Sale in York, PA | Adam Druck Group"
HOMES_DESC = (
    "Homes for sale in York, PA with the Adam Druck Group at Coldwell Banker Realty. "
    "Search current listings, browse neighborhoods, or ask what a home is worth."
)

ABOUT_TITLE = "York, PA Real Estate Agent | Adam Druck Group"
ABOUT_DESC = (
    "Adam Druck is a York, PA real estate agent at Coldwell Banker Realty. "
    "York County roots, 500+ transactions, licensed in PA, MD, and DE."
)

HOME_TITLE = "York PA Realtor | Adam Druck Group, Coldwell Banker Realty"
HOME_DESC = (
    "A York, PA realtor and team at Coldwell Banker Realty. "
    "The Adam Druck Group helps buyers and sellers in York County and is licensed in PA, MD, and DE."
)

SELL_FAQS = [
    (
        "How do I start if I want to sell my house in York, PA?",
        "Request a complimentary valuation from the Adam Druck Group. We look at recent comparable sales and send a realistic range, usually within one business day. Then we can talk through listing the home or comparing a cash offer.",
    ),
    (
        "Should I list with an agent or take a cash offer?",
        "Neither one is automatically better. Listing puts the home on the market with pricing, preparation, and marketing. A cash offer is a buyer who can purchase without a mortgage. We compare what you would net, the terms, the contingencies, and the buyer. You choose. We do not promise which path will bring more money, or when a sale will close.",
    ),
    (
        "What happens when I list with your team?",
        "We price from comparable sales, talk through preparation, photograph and film the home, plan the launch, compare offers side by side, and stay with you through inspection, appraisal, and closing.",
    ),
    (
        "Will you tell me what my home is worth before I decide?",
        "Yes. The valuation is complimentary and based on comparable sales, not an online estimate. The range is a starting point, not a guaranteed sale price.",
    ),
    (
        "Do you sell outside the city of York?",
        "Yes. We work across York County and are licensed in Pennsylvania, Maryland, and Delaware. Neighborhood guides are on our communities page.",
    ),
]

BUY_FAQS = [
    (
        "I want to buy a house in York, PA. Where do I start?",
        "Search the homes our team has listed, or use the full market search for listings from other brokerages. When you are ready, we learn what you need and introduce you to local lenders so you can compare financing before you write an offer.",
    ),
    (
        "Do I have to be pre-approved first?",
        "You can look at homes before you have a pre-approval. Before you make an offer, we connect you with local lenders so you can compare rates and see what you can afford. You choose the lender.",
    ),
    (
        "What should I expect during the purchase?",
        "We tour homes with you and point out condition issues, help you write the offer, negotiate after the inspection, and attend closing with you. A purchase has many moving pieces. We keep them in order so you can focus on the house.",
    ),
    (
        "Which York County areas can I read about?",
        "We have guides for York, East York and 17402, other York ZIP codes in the team listings file, Dallastown, Red Lion, Hanover, Dover, Etters, Dillsburg, and Harrisburg. We are also licensed in Maryland and Delaware if your search crosses a state line.",
    ),
    (
        "What if I need to sell a home too?",
        "We can coordinate the sale and the purchase. If you want a range on the home you would leave, ask for a complimentary valuation.",
    ),
]


def _esc(value):
    return html.escape(value, quote=False)


H2 = (
    "font-family: var(--serif); color: var(--ink); font-weight: 400; "
    "font-size: clamp(1.8rem, 3vw, 2.4rem); line-height: 1.15; margin: 0 0 1rem;"
)


def render_faqs(pairs, heading):
    parts = [
        f'<h2 style="{H2} margin-top: 2.6rem;">{_esc(heading)}</h2>'
    ]
    for question, answer in pairs:
        parts.append(
            '<h3 style="font-family: var(--serif); color: var(--ink); font-size: 1.25rem; margin: 1.6rem 0 0.45rem;">'
            f"{_esc(question)}</h3>"
            f'<p style="color: var(--slate); line-height: 1.7; margin: 0;">{_esc(answer)}</p>'
        )
    return "\n".join(parts)


def _links():
    return """
    <p style="margin-top: 1.6rem;">
      <a href="/homes-for-sale-york-pa.html" style="color: var(--cb-blue);">Homes for sale in York, PA</a>
      · <a href="/buy.html" style="color: var(--cb-blue);">Buy a home</a>
      · <a href="/sell.html" style="color: var(--cb-blue);">Sell a home</a>
      · <a href="/home-value.html" style="color: var(--cb-blue);">What's my home worth</a>
      · <a href="/communities.html" style="color: var(--cb-blue);">Communities</a>
      · <a href="/communities/york.html" style="color: var(--cb-blue);">York, PA</a>
      · <a href="/contact.html" style="color: var(--cb-blue);">Contact the team</a>
    </p>
"""


SELL_SECTION = f"""
<section class="section" id="sell-my-house">
  <div class="section__inner" style="max-width: 740px;">
    <p class="eyebrow">Sell my house in York, PA</p>
    <h2 style="font-family: var(--serif); color: var(--ink); font-weight: 400; font-size: clamp(1.8rem, 3vw, 2.4rem); line-height: 1.15; margin: 0 0 1rem;">List it, or compare a cash offer.</h2>
    <p style="color: var(--slate); font-size: 1.05rem; line-height: 1.75;">
      If you are selling real estate in York, PA, two paths are worth comparing: list the home with
      a real estate agent, or accept a cash offer. The Adam Druck Group at Coldwell Banker Realty
      will walk through both. One is not automatically the better deal. It depends on
      the house, what you need to net, and how you want the sale to go.
    </p>
    <h3 style="font-family: var(--serif); color: var(--ink); font-size: 1.35rem; margin: 2rem 0 0.6rem;">Listing with an agent</h3>
    <p style="color: var(--slate); font-size: 1.05rem; line-height: 1.75;">
      Listing means we prepare the home, price it from comparable sales, market it, and
      negotiate the offers that come in. A complimentary valuation is the place to start.
      We usually send a range within one business day. That range is a starting point, not
      a promise of the price a buyer will pay.
    </p>
    <ol style="color: var(--slate); font-size: 1.05rem; line-height: 1.7; padding-left: 1.2rem;">
      <li style="margin-bottom: 0.7rem;"><strong style="color: var(--ink);">Pricing.</strong> Recent comparable sales and the homes buyers will see next to yours, not an online estimate.</li>
      <li style="margin-bottom: 0.7rem;"><strong style="color: var(--ink);">Preparation.</strong> A stager's view, paint and repair ideas, and contractor referrals if you want them.</li>
      <li style="margin-bottom: 0.7rem;"><strong style="color: var(--ink);">Marketing.</strong> HDR photos, drone, a walkthrough video, and 3D tours, plus social and search aimed at buyers in your price range and area.</li>
      <li style="margin-bottom: 0.7rem;"><strong style="color: var(--ink);">Launch.</strong> A coming-soon notice, outreach to other agents, and open houses timed so interest shows up together.</li>
      <li style="margin-bottom: 0.7rem;"><strong style="color: var(--ink);">Offers.</strong> We lay out net proceeds, terms, contingencies, and buyer strength so you can choose.</li>
      <li style="margin-bottom: 0.7rem;"><strong style="color: var(--ink);">Closing.</strong> We stay with you through inspection, appraisal, and the rest of the contract. We do not quote a closing date up front, because that depends on the offer you accept.</li>
    </ol>
    <h3 style="font-family: var(--serif); color: var(--ink); font-size: 1.35rem; margin: 2rem 0 0.6rem;">A cash offer</h3>
    <p style="color: var(--slate); font-size: 1.05rem; line-height: 1.75;">
      A cash offer is a buyer who can purchase without a mortgage. Sometimes that buyer is
      an investor, and sometimes it is not. Cash, by itself, does not tell you whether the
      price is fair. We look at it the same way we look at any offer: what you would net,
      the terms, the contingencies, and who the buyer is. We will not tell you a cash offer
      is higher or lower than listing until we have compared them for your address, and we
      will not promise a closing date.
    </p>
    <p style="color: var(--slate); font-size: 1.05rem; line-height: 1.75;">
      Countywide context is on the
      <a href="/insights/york-county-market-indicators.html" style="color: var(--cb-blue);">York County market indicators</a>
      page. Pricing from comparable sales is covered in
      <a href="/insights/pricing-strategy-list-high-costs-money.html" style="color: var(--cb-blue);">why listing high can cost money</a>.
      The <a href="/communities/york.html" style="color: var(--cb-blue);">York, PA guide</a> is the neighborhood read.
    </p>
    <p style="color: var(--slate); font-size: 1.05rem; line-height: 1.75;">
      Specialized seller guides:
      <a href="/york-county-expired-listing-guide.html" style="color: var(--cb-blue);">Selling an expired or withdrawn home in York County</a>
      · <a href="/york-county-inherited-estate-home-guide.html" style="color: var(--cb-blue);">Selling an inherited or estate home in York County</a>.
    </p>
    {snapshot_html()}
    {render_faqs(SELL_FAQS, "Questions sellers ask")}
    {_links()}
  </div>
</section>
"""

BUY_SECTION = f"""
<section class="section" id="buying-in-york">
  <div class="section__inner" style="max-width: 740px;">
    <p class="eyebrow">I want to buy a house in York, PA</p>
    <h2 style="font-family: var(--serif); color: var(--ink); font-weight: 400; font-size: clamp(1.8rem, 3vw, 2.4rem); line-height: 1.15; margin: 0 0 1rem;">What to expect.</h2>
    <p style="color: var(--slate); font-size: 1.05rem; line-height: 1.75;">
      Buying real estate in York, PA starts with a search and a conversation, not a stack of paperwork.
      Search the homes our team has listed, or the full market if you want listings from
      other brokerages. Read the neighborhood guides. If you also need a sense of what
      your current home could sell for, ask for a valuation.
    </p>
    <ul style="color: var(--slate); font-size: 1.05rem; line-height: 1.7; padding-left: 1.2rem;">
      <li style="margin-bottom: 0.45rem;"><a href="/search.html" style="color: var(--cb-blue);">Search ADG listings</a></li>
      <li style="margin-bottom: 0.45rem;"><a href="https://adamdruck.sites.cbmoxi.com/search" style="color: var(--cb-blue);" target="_blank" rel="noopener">Full market search</a></li>
      <li style="margin-bottom: 0.45rem;"><a href="/homes-for-sale-york-pa.html" style="color: var(--cb-blue);">Homes for sale in York, PA</a></li>
      <li style="margin-bottom: 0.45rem;"><a href="/communities.html" style="color: var(--cb-blue);">Communities we serve</a></li>
      <li style="margin-bottom: 0.45rem;"><a href="/communities/york.html" style="color: var(--cb-blue);">York, PA guide</a></li>
      <li style="margin-bottom: 0.45rem;"><a href="/insights/york-county-market-indicators.html" style="color: var(--cb-blue);">York County market indicators</a></li>
      <li style="margin-bottom: 0.45rem;"><a href="/insights/pa-first-time-buyer-programs.html" style="color: var(--cb-blue);">Pennsylvania first-time buyer programs</a></li>
      <li style="margin-bottom: 0.45rem;"><a href="/home-value.html" style="color: var(--cb-blue);">What's my home worth</a></li>
      <li style="margin-bottom: 0.45rem;"><a href="/sell.html" style="color: var(--cb-blue);">Selling a home in York, PA</a></li>
    </ul>
    <p style="color: var(--slate); font-size: 1.05rem; line-height: 1.75;">
      When you are ready to tour, the order we use is the one above: a lender introduction
      so you can compare financing, a short list of homes, honest walkthroughs, an offer,
      inspection negotiations, and closing. We come to closing with you.
    </p>
    {render_faqs(BUY_FAQS, "Questions buyers ask")}
    {_links()}
  </div>
</section>
"""

def homes_body():
    newest = grid_html("newest")
    pending = grid_html("pending")
    return f"""
<section class="page-lead">
  <div class="page-lead__inner">
    <p class="eyebrow page-lead__eyebrow">York, PA</p>
    <h1 class="page-lead__title">Homes for sale in <span class="italic">York, PA.</span></h1>
    <p class="page-lead__lede">
      The Adam Druck Group is a York, PA real estate team at Coldwell Banker Realty.
      Adam Druck is a real estate agent serving buyers and sellers in York, PA.
      If you want to buy a house in York, PA, start with the listings, the neighborhoods,
      or a conversation. We are licensed in Pennsylvania, Maryland, and Delaware.
    </p>
    <div class="page-lead__cta">
      <a href="/search.html" class="btn btn--primary">Search ADG listings</a>
      <a href="https://adamdruck.sites.cbmoxi.com/search" class="btn btn--ghost" target="_blank" rel="noopener">Full market search</a>
      <a href="/buy.html" class="btn btn--ghost">How buying works</a>
    </div>
  </div>
</section>

<section class="listings" id="listings" data-listing-section="newest" aria-labelledby="listings-title">
  <div class="listings__inner">
    <div class="listings__header">
      <div>
        <p class="eyebrow">On the market</p>
        <h2 class="section-title" id="listings-title">
          <span class="serif">Current listings.</span>
          <span class="serif italic">Active and coming soon.</span>
        </h2>
      </div>
      <a href="/search.html" class="btn btn--primary">Search ADG listings</a>
    </div>
    <div class="listings__grid" id="listings-grid" data-group="newest" aria-live="polite">
      {newest}
    </div>
    <p class="listings__compliance">
      Equal Housing Opportunity. Listed by Coldwell Banker Realty. Each office is independently owned and operated.
    </p>
  </div>
</section>

<section class="listings listings--plain" id="pending" data-listing-section="pending" aria-labelledby="pending-title">
  <div class="listings__inner">
    <div class="listings__header">
      <div>
        <p class="eyebrow">Under contract</p>
        <h2 class="section-title" id="pending-title">
          <span class="serif">Pending.</span>
          <span class="serif italic">On the way to closing.</span>
        </h2>
      </div>
    </div>
    <div class="listings__grid" id="pending-grid" data-group="pending" aria-live="polite">
      {pending}
    </div>
    <p class="listings__compliance">
      Equal Housing Opportunity. Listed by Coldwell Banker Realty. Each office is independently owned and operated.
    </p>
  </div>
</section>

<section class="section">
  <div class="section__inner" style="max-width: 740px;">
    <p class="eyebrow">Where to look</p>
    <h2 style="font-family: var(--serif); color: var(--ink); font-weight: 400; font-size: clamp(1.8rem, 3vw, 2.4rem); line-height: 1.15; margin: 0 0 1rem;">Listings and neighborhoods.</h2>
    <p style="color: var(--slate); font-size: 1.05rem; line-height: 1.75;">
      Our own listings are on the team search. Homes listed by other brokerages are on the
      full market search. Neither page is a promise of what is available today. Inventory
      changes, and the live search is the current list.
    </p>
    <p style="color: var(--slate); font-size: 1.05rem; line-height: 1.75;">
      York is not one market. The city, East York, and the boroughs around it have different
      schools, housing, and commutes. These guides are the ones we publish:
    </p>
    <ul style="color: var(--slate); font-size: 1.05rem; line-height: 1.7; padding-left: 1.2rem;">
      <li style="margin-bottom: 0.4rem;"><a href="/communities/york.html" style="color: var(--cb-blue);">York, PA</a></li>
      <li style="margin-bottom: 0.4rem;"><a href="/communities/east-york.html" style="color: var(--cb-blue);">East York and 17402</a></li>
      <li style="margin-bottom: 0.4rem;"><a href="/communities/york-17403.html" style="color: var(--cb-blue);">17403 homes for sale</a></li>
      <li style="margin-bottom: 0.4rem;"><a href="/communities/york-17404.html" style="color: var(--cb-blue);">17404 homes for sale</a></li>
      <li style="margin-bottom: 0.4rem;"><a href="/communities/york-17406.html" style="color: var(--cb-blue);">17406 homes for sale</a></li>
      <li style="margin-bottom: 0.4rem;"><a href="/communities/york-17408.html" style="color: var(--cb-blue);">17408 homes for sale</a></li>
      <li style="margin-bottom: 0.4rem;"><a href="/communities/dallastown.html" style="color: var(--cb-blue);">Dallastown, PA</a></li>
      <li style="margin-bottom: 0.4rem;"><a href="/communities/red-lion.html" style="color: var(--cb-blue);">Red Lion, PA</a></li>
      <li style="margin-bottom: 0.4rem;"><a href="/communities/hanover.html" style="color: var(--cb-blue);">Hanover, PA</a></li>
      <li style="margin-bottom: 0.4rem;"><a href="/communities/dover.html" style="color: var(--cb-blue);">Dover, PA</a></li>
      <li style="margin-bottom: 0.4rem;"><a href="/communities/etters.html" style="color: var(--cb-blue);">Etters, PA</a></li>
      <li style="margin-bottom: 0.4rem;"><a href="/communities/dillsburg.html" style="color: var(--cb-blue);">Dillsburg, PA</a></li>
      <li style="margin-bottom: 0.4rem;"><a href="/communities/harrisburg.html" style="color: var(--cb-blue);">Harrisburg, PA</a></li>
      <li style="margin-bottom: 0.4rem;"><a href="/communities.html" style="color: var(--cb-blue);">All communities</a></li>
    </ul>
    <h2 style="font-family: var(--serif); color: var(--ink); font-weight: 400; font-size: clamp(1.8rem, 3vw, 2.4rem); line-height: 1.15; margin: 2.4rem 0 1rem;">If you are buying with us</h2>
    <p style="color: var(--slate); font-size: 1.05rem; line-height: 1.75;">
      We introduce you to local lenders so you can compare financing before you fall in love
      with a house you cannot buy. We tour with you and point out roof age, electrical
      concerns, moisture, and resale before you are under contract. We help write the offer,
      negotiate after the inspection, and attend closing in person.
      <a href="/buy.html" style="color: var(--cb-blue);">The buyer page</a> walks through that
      in order. If you are selling as well,
      <a href="/sell.html" style="color: var(--cb-blue);">selling in York, PA</a> and
      <a href="/home-value.html" style="color: var(--cb-blue);">a home valuation</a> are the
      other place to start.
    </p>
    {snapshot_html()}
    {render_faqs(BUY_FAQS, "Questions buyers ask")}
    {_links()}
  </div>
</section>
"""


# Kept for callers that still read a module-level body. Prefer homes_body().
HOMES_BODY = None


def write_homes_page(path=None):
    """Write the buyer landing page. Safe to call from the page builder."""
    html_out = shell(
        HOMES_TITLE,
        HOMES_DESC,
        "homes-for-sale-york-pa.html",
        homes_body(),
        faq_jsonld(BUY_FAQS),
        breadcrumbs=[
            ("Home", "https://adamdruckgroup.com/"),
            ("Homes for sale", "https://adamdruckgroup.com/homes-for-sale-york-pa.html"),
        ],
    )
    dest = path or os.path.join(HERE, "homes-for-sale-york-pa.html")
    with open(dest, "w", encoding="utf-8") as handle:
        handle.write(html_out)
    return dest
