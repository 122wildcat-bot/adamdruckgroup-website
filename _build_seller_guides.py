#!/usr/bin/env python3
"""Build York County seller SEO guides using the shared _page-shell.py chrome."""
from __future__ import annotations

import html
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("shell_mod", os.path.join(HERE, "_page-shell.py"))
_shell = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_shell)

shell = _shell.shell
faq_jsonld = _shell.faq_jsonld
jsonld_script = _shell.jsonld_script

PUBLISHED_DATE = "2026-12-24"


def article_jsonld(
    headline: str,
    canonical: str,
    description: str,
    published: str = PUBLISHED_DATE,
) -> str:
    return jsonld_script({
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": headline,
        "description": description,
        "author": {
            "@type": "Person",
            "name": "Adam Druck",
            "@id": "https://adamdruckgroup.com/team/adam-druck.html#person",
        },
        "publisher": {"@id": "https://adamdruckgroup.com/#organization"},
        "mainEntityOfPage": {
            "@type": "WebPage",
            "@id": canonical,
        },
        "image": "https://adamdruckgroup.com/images/hero/york-hero.jpg",
        "datePublished": published,
        "dateModified": published,
        "inLanguage": "en-US",
    })


def render_faq_details(pairs: list[tuple[str, str]]) -> str:
    items = []
    for question, answer in pairs:
        items.append(
            f'      <details>\n'
            f'        <summary>{html.escape(question)}</summary>\n'
            f'        <p>{html.escape(answer)}</p>\n'
            f'      </details>'
        )
    return '<div class="faq">\n' + "\n".join(items) + "\n    </div>"


# ---------------------------------------------------------------------------
# Page 1: York County Expired & Withdrawn Listing Guide (2027)
# ---------------------------------------------------------------------------
EXPIRED_SLUG = "york-county-expired-listing-guide.html"
EXPIRED_CANONICAL = f"https://adamdruckgroup.com/{EXPIRED_SLUG}"
EXPIRED_TITLE = "York County Expired Listing Guide | Adam Druck Group"
EXPIRED_DESC = (
    "Your York County home expired or was withdrawn from the MLS? Learn why listings stall, "
    "5 concrete reset steps before relisting, and local school-district buyer dynamics."
)

EXPIRED_FAQS: list[tuple[str, str]] = [
    (
        "Why did my York County house not sell before the listing expired?",
        "Most expired or withdrawn listings in York County come down to a mismatch between asking price, property presentation, and buyer expectations in that specific school district. When a home enters the market above settled comparables or launches with weak photos, buyers skip it in the first two weeks and assume something is wrong once days on market pile up.",
    ),
    (
        "Should I relist my home right away or wait?",
        "Relisting immediately with the same price, same photos, and same description rarely changes the outcome because local agents and active buyers already recognize the property on Bright MLS. Taking a short pause to reset pricing against recent settled sales, refresh photography, and address the top buyer objections usually produces a much stronger relaunch.",
    ),
    (
        "Do I have to make major renovations before relisting an expired listing?",
        "No. Most sellers do not need a full remodel. Focus on high-friction items that kill first impressions or financing: deferred safety/roof/mechanical issues, strong odors, clutter, lighting, and curb appeal. If the home needs heavier work, we can price it honestly for condition or compare an as-is cash offer against an MLS relaunch.",
    ),
    (
        "How does the school district affect relisting strategy in York County?",
        "York County buyers often filter their search by school district before anything else. Buyer pools, property tax expectations, and price ceilings behave differently across Dallastown, Central York, York Suburban, West York, Red Lion, Spring Grove, and Hanover, so your comparables and search-bracket pricing should stay tightly matched to your district and township.",
    ),
    (
        "Can I compare a traditional MLS relaunch with a direct cash offer?",
        "Yes. We can walk through a fresh comparable-sales valuation for a full MLS relaunch alongside what an as-is cash sale would likely net, including closing terms, repair expectations, and timing, so you can choose the path that fits your goals.",
    ),
]

EXPIRED_BODY = f"""
<section class="page-lead">
  <div class="page-lead__inner">
    <p class="eyebrow page-lead__eyebrow">2027 York County Seller Guide</p>
    <h1 class="page-lead__title">
      Selling an Expired or Withdrawn Home in <span class="italic">York County, PA</span>
    </h1>
    <p class="page-lead__lede">
      Having a listing expire or pulling it off the market is frustrating — especially after
      keeping the house show-ready for months. The good news: most stalled York County listings
      do not have an unsellable house. They have a fixable pricing, presentation, or launch problem.
    </p>
    <div class="page-lead__cta">
      <a href="/home-value.html" class="btn btn--primary">What's my home worth?</a>
      <a href="tel:+17174872579" class="btn btn--ghost">Call (717) 487-2579</a>
    </div>
  </div>
</section>

<section class="section" id="why-listings-expire">
  <div class="section__inner" style="max-width: 820px;">
    <p class="eyebrow">Diagnosis First</p>
    <h2 class="section-title">Why York County homes sit, <span class="italic">expire, or get withdrawn.</span></h2>
    <p style="color: var(--slate); font-size: 1.05rem; line-height: 1.75; margin-top: 1.25rem;">
      Before you sign another listing agreement, you need an honest read on what actually happened
      during your first run on Bright MLS. Almost every stalled listing falls into one of three buckets
      — or a combination of them:
    </p>
    <ul class="feature-list">
      <li><div class="ico">1</div><div>
        <h3>Pricing ahead of settled comparables</h3>
        <p>
          Buyers compare your home against what actually closed in the same school district and
          condition tier, not what a neighbor hopes to get. Listing even a bracket too high pushes
          qualified buyers out of search filters, forces late price cuts, and trains buyers to wait
          for another reduction. See our breakdown on
          <a href="/insights/pricing-strategy-list-high-costs-money.html" style="color: var(--cb-blue); text-decoration: underline;">why listing high costs money</a>.
        </p>
      </div></li>
      <li><div class="ico">2</div><div>
        <h3>Condition and showing friction</h3>
        <p>
          If you had steady showings but no offers, the market was telling you the price did not
          match what buyers saw in person. Common culprits in York County homes include dated
          mechanicals or roofs without disclosure context, cramped rooms, dim lighting, pet or
          smoke odors, and tight showing windows that made touring difficult for commuter buyers.
        </p>
      </div></li>
      <li><div class="ico">3</div><div>
        <h3>Passive marketing and weak first impressions</h3>
        <p>
          A handful of phone photos and an MLS upload is not a launch. Buyers decide in seconds on
          Zillow and Realtor.com whether to book a showing. Poor lighting, missing floor-plan flow,
          vague remarks, and zero follow-up with buyer agents leave qualified buyers scrolling past.
        </p>
      </div></li>
    </ul>
  </div>
</section>

<section class="section section--cream" id="reset-steps">
  <div class="section__inner" style="max-width: 820px;">
    <p class="eyebrow">The Relist Playbook</p>
    <h2 class="section-title">5 concrete reset steps <span class="italic">before you relist.</span></h2>
    <p style="color: var(--slate); font-size: 1.05rem; line-height: 1.75; margin-top: 1.25rem;">
      Simply putting the same listing back online at the same number rarely works. Here is the
      five-step reset we walk York County sellers through before going back live:
    </p>
    <ul class="feature-list">
      <li><div class="ico">01</div><div>
        <h3>Pull a fresh, appraiser-style pricing reset</h3>
        <p>
          Throw out the old list price and look only at recent settled sales, current active
          competition, and buyer search-bracket cutoffs (for example, $250k, $300k, $350k, $400k).
          Pricing right at or just inside the strongest search band puts your home back in front of
          buyers who never saw it the first time.
        </p>
      </div></li>
      <li><div class="ico">02</div><div>
        <h3>Audit showing feedback and fix the top 2–3 objections</h3>
        <p>
          Review every agent note from the prior listing. Separate cosmetic wishes (ignore) from
          deal-breakers (address or disclose upfront). Often a deep clean, neutral paint touch-ups,
          brighter bulbs, yard cleanup, or pre-listing repair receipts remove 80% of buyer hesitation
          without a major remodel.
        </p>
      </div></li>
      <li><div class="ico">03</div><div>
        <h3>Replace every photo and rewrite the positioning</h3>
        <p>
          Buyers who saw your old listing will spot recycled photos immediately. Relaunch with
          fresh HDR interior/exterior photography, drone context where lot or location is a
          strength, and clear remarks that highlight upgrades, mechanical ages, township taxes,
          and commuter access.
        </p>
      </div></li>
      <li><div class="ico">04</div><div>
        <h3>Coordinate a real launch window</h3>
        <p>
          Instead of quietly drifting back onto the MLS on a Tuesday night, time the relaunch for
          peak weekend traffic, open up showing availability, notify active local buyer agents
          directly, and pair it with targeted digital reach so the first 10 days generate real momentum.
        </p>
      </div></li>
      <li><div class="ico">05</div><div>
        <h3>Compare a full MLS relaunch against an as-is option</h3>
        <p>
          If you are burned out on showings, dealing with a tight moving deadline, or facing
          repairs you do not want to fund, we will lay out your estimated net from a traditional
          relaunch right next to an as-is cash offer so you can make a clear business decision.
        </p>
      </div></li>
    </ul>
  </div>
</section>

<section class="section" id="york-county-dynamics">
  <div class="section__inner" style="max-width: 820px;">
    <p class="eyebrow">Local Market Context</p>
    <h2 class="section-title">York County township &amp; school-district <span class="italic">buyer dynamics.</span></h2>
    <p style="color: var(--slate); font-size: 1.05rem; line-height: 1.75; margin-top: 1.25rem;">
      York County is not one uniform market. A relist strategy that works in East York can miss
      the mark in Hanover or Spring Grove because buyer pools, commute patterns, and property
      tax structures shift across district lines:
    </p>
    <div style="display: grid; gap: 1.15rem; margin-top: 1.75rem;">
      <div style="padding: 1.35rem 1.5rem; background: var(--cream); border-left: 3px solid var(--celestial);">
        <h3 style="font-family: var(--serif); font-size: 1.2rem; color: var(--ink); margin: 0 0 0.45rem;">Dallastown &amp; Red Lion</h3>
        <p style="color: var(--slate); line-height: 1.7; margin: 0;">
          Strong draw for I-83 commuters heading toward Maryland and families comparing suburban
          subdivisions against older borough homes. Buyers here pay close attention to finished
          space, garage/parking, and how a home compares to nearby newer construction.
          Explore our <a href="/communities/dallastown.html" style="color: var(--cb-blue); text-decoration: underline;">Dallastown</a> and
          <a href="/communities/red-lion.html" style="color: var(--cb-blue); text-decoration: underline;">Red Lion</a> guides.
        </p>
      </div>
      <div style="padding: 1.35rem 1.5rem; background: var(--cream); border-left: 3px solid var(--celestial);">
        <h3 style="font-family: var(--serif); font-size: 1.2rem; color: var(--ink); margin: 0 0 0.45rem;">Central York &amp; York Suburban</h3>
        <p style="color: var(--slate); line-height: 1.7; margin: 0;">
          High-visibility East York and Route 30 / I-83 corridors where move-in-ready presentation
          matters most. Buyers have plenty of comparables within a few miles, so overpricing or
          dated photography gets punished quickly. See our
          <a href="/communities/east-york.html" style="color: var(--cb-blue); text-decoration: underline;">East York</a> and
          <a href="/communities/york.html" style="color: var(--cb-blue); text-decoration: underline;">York, PA</a> area pages.
        </p>
      </div>
      <div style="padding: 1.35rem 1.5rem; background: var(--cream); border-left: 3px solid var(--celestial);">
        <h3 style="font-family: var(--serif); font-size: 1.2rem; color: var(--ink); margin: 0 0 0.45rem;">West York &amp; Spring Grove</h3>
        <p style="color: var(--slate); line-height: 1.7; margin: 0;">
          Value-conscious local buyers and Route 30 commuters who watch monthly payment closely.
          Here, hitting the right search bracket, showing clean inspection-ready mechanicals, and
          making FHA/VA financing straightforward can be the difference between sitting and selling.
        </p>
      </div>
      <div style="padding: 1.35rem 1.5rem; background: var(--cream); border-left: 3px solid var(--celestial);">
        <h3 style="font-family: var(--serif); font-size: 1.2rem; color: var(--ink); margin: 0 0 0.45rem;">Hanover Area</h3>
        <p style="color: var(--slate); line-height: 1.7; margin: 0;">
          A distinct southwestern York County sub-market with a heavy mix of Maryland commuters,
          first-time buyers, and downsizers. Comps should stay tight to the Hanover / South Western
          corridor rather than borrowing values from central York townships. See our
          <a href="/communities/hanover.html" style="color: var(--cb-blue); text-decoration: underline;">Hanover guide</a>.
        </p>
      </div>
    </div>
  </div>
</section>

<section class="section section--cream" id="faq">
  <div class="section__inner" style="max-width: 820px;">
    <p class="eyebrow">Common Questions</p>
    <h2 class="section-title" style="margin-bottom: 1.75rem;">Expired &amp; withdrawn listing <span class="italic">FAQ.</span></h2>
    {render_faq_details(EXPIRED_FAQS)}
  </div>
</section>

<section class="section section--ink" id="next-step">
  <div class="section__inner" style="max-width: 820px;">
    <p class="eyebrow">No-Pressure Second Opinion</p>
    <h2 class="section-title" style="color: var(--paper);">Want an honest look at why it didn&rsquo;t sell?</h2>
    <p style="color: rgba(253,252,248,0.82); font-size: 1.05rem; line-height: 1.75; margin: 1.25rem 0 2rem; max-width: 60ch;">
      Request a complimentary valuation from the Adam Druck Group at Coldwell Banker Realty.
      We will review your previous listing, recent settled sales in your school district, and
      give you a straight answer — usually within one business day.
    </p>
    <div style="display: flex; flex-wrap: wrap; gap: 0.85rem;">
      <a href="/home-value.html" class="btn btn--primary">Request a Free Home Valuation</a>
      <a href="tel:+17174872579" class="btn btn--ghost">Call Adam Druck Group: (717) 487-2579</a>
    </div>
    <p style="margin-top: 2rem; font-size: 0.92rem; color: rgba(253,252,248,0.72);">
      Related guides:
      <a href="/york-county-inherited-estate-home-guide.html" style="color: var(--celestial-light); text-decoration: underline;">Selling an Inherited or Estate Home in York County</a>
      · <a href="/sell.html" style="color: var(--celestial-light); text-decoration: underline;">Sell Your Home in York, PA</a>
      · <a href="/market-pulse.html" style="color: var(--celestial-light); text-decoration: underline;">York County Market Pulse</a>
    </p>
  </div>
</section>
"""

# ---------------------------------------------------------------------------
# Page 2: York County Inherited & Estate Home Guide
# ---------------------------------------------------------------------------
ESTATE_SLUG = "york-county-inherited-estate-home-guide.html"
ESTATE_CANONICAL = f"https://adamdruckgroup.com/{ESTATE_SLUG}"
ESTATE_TITLE = "York County Inherited Home Guide | Adam Druck Group"
ESTATE_DESC = (
    "Executors and heirs selling an inherited or probate home in York County, PA: "
    "Register of Wills, as-is vs. MLS listing, cleanout, title, and tax timing."
)

ESTATE_FAQS: list[tuple[str, str]] = [
    (
        "Can I sell an inherited house in York County before probate is completely finished?",
        "In many Pennsylvania estates, a property can be listed and sold during estate administration once the York County Register of Wills has issued Letters Testamentary or Letters of Administration and the estate attorney confirms the executor or administrator has authority to sell. Always confirm timing and court or heir approvals with your Pennsylvania estate attorney before signing a contract.",
    ),
    (
        "Do I need to empty and renovate an estate home before selling it?",
        "Not necessarily. You have two main paths: selling as-is (often with minimal cleanout) to a cash or renovation buyer, or doing a targeted cleanout and light preparation before listing on the MLS. Comparing the realistic net proceeds and effort of both options for your specific property is the best first step.",
    ),
    (
        "Are estate sales exempt from the standard Pennsylvania Seller's Property Disclosure?",
        "Pennsylvania law provides specific exemptions for certain fiduciary transfers, such as an executor or administrator who has never lived in the property, though known material defects and federal lead-based paint rules (for pre-1978 homes) still require careful handling. Your estate attorney and listing agent will make sure the proper disclosures and addenda are used.",
    ),
    (
        "How does Pennsylvania inheritance tax affect the sale of an estate home?",
        "Pennsylvania imposes a state inheritance tax on most estates, with rates and deadlines depending on the beneficiary's relationship to the decedent and the date of death. Sale proceeds are often used to settle estate expenses and tax obligations, and some estates take advantage of early-payment discounts. Your estate attorney or CPA should advise on exact rates, filings, and payment dates.",
    ),
    (
        "What if I live out of state and need to sell a family home in York County?",
        "Out-of-state executors sell York County homes regularly. With your attorney's guidance, most paperwork can be handled electronically or by mail, and our team can coordinate local walkthroughs, cleanout referrals, utilities checks, photography, and closing logistics on the ground in York County.",
    ),
]

ESTATE_BODY = f"""
<section class="page-lead">
  <div class="page-lead__inner">
    <p class="eyebrow page-lead__eyebrow">York County Executor &amp; Heir Guide</p>
    <h1 class="page-lead__title">
      Selling an Inherited or Estate Home in <span class="italic">York County, PA</span>
    </h1>
    <p class="page-lead__lede">
      Handling a family property after a loss is never just a real estate transaction. Between
      probate paperwork, cleanout decisions, and coordinating with other heirs, knowing the right
      sequence of steps in York County keeps the process calm, organized, and on track.
    </p>
    <div class="page-lead__cta">
      <a href="/home-value.html" class="btn btn--primary">What's my home worth?</a>
      <a href="tel:+17174872579" class="btn btn--ghost">Call (717) 487-2579</a>
    </div>
  </div>
</section>

<section class="section" id="estate-disclaimer" style="padding-bottom: 0;">
  <div class="section__inner" style="max-width: 820px;">
    <div style="padding: 1.25rem 1.5rem; background: var(--cream); border-left: 3px solid var(--cb-blue);">
      <p style="margin: 0; color: var(--slate); font-size: 0.95rem; line-height: 1.65;">
        <strong style="color: var(--ink);">Important Note:</strong> This guide is practical real estate
        information for York County property owners and executors — <strong>not legal or tax advice</strong>.
        Probate rules, beneficiary rights, and Pennsylvania inheritance tax obligations depend on the
        specific will, deed, and estate facts. Always work with a licensed Pennsylvania estate attorney
        and CPA alongside your real estate team.
      </p>
    </div>
  </div>
</section>

<section class="section" id="probate-steps">
  <div class="section__inner" style="max-width: 820px;">
    <p class="eyebrow">Step 1 · Legal Authority First</p>
    <h2 class="section-title">Working with an estate attorney &amp; the <span class="italic">York County Register of Wills.</span></h2>
    <p style="color: var(--slate); font-size: 1.05rem; line-height: 1.75; margin-top: 1.25rem;">
      Before a home can be legally marketed or conveyed, you need clarity on how title is held
      and who has legal authority to sign on behalf of the estate:
    </p>
    <ul class="feature-list">
      <li><div class="ico">1</div><div>
        <h3>Confirm how the deed is titled</h3>
        <p>
          Some properties pass outside probate (for example, joint ownership with right of
          survivorship or a living trust). Others must go through estate administration. A quick
          deed check with your estate attorney or a York County title company settles this immediately.
        </p>
      </div></li>
      <li><div class="ico">2</div><div>
        <h3>Open the estate with the York County Register of Wills</h3>
        <p>
          When probate is required, the estate is opened through the York County Register of Wills
          (28 E. Market Street, York, PA) to issue <strong>Letters Testamentary</strong> (when there
          is a will) or <strong>Letters of Administration</strong> (when there is no will). Those
          letters establish who is legally authorized to sign a listing agreement and deed.
        </p>
      </div></li>
      <li><div class="ico">3</div><div>
        <h3>Keep the property insured, heated, and maintained</h3>
        <p>
          Standard homeowner policies can lapse or restrict coverage when a house sits vacant.
          Notify the insurance carrier right away so the estate maintains vacant-home coverage,
          keep utilities on to prevent frozen pipes or mold, and stay current on municipal bills.
        </p>
      </div></li>
    </ul>
  </div>
</section>

<section class="section section--cream" id="cash-vs-mls">
  <div class="section__inner" style="max-width: 820px;">
    <p class="eyebrow">Step 2 · Choose Your Selling Path</p>
    <h2 class="section-title">As-is cash sale vs. <span class="italic">light prep + MLS listing.</span></h2>
    <p style="color: var(--slate); font-size: 1.05rem; line-height: 1.75; margin-top: 1.25rem;">
      Executors often feel pressured to either dump the house immediately to the first postcard
      buyer or spend months renovating a property they do not live in. Neither extreme is
      automatically right. Here is how the two main paths compare:
    </p>
    <div class="two-col" style="margin-top: 1.75rem; gap: 1.5rem;">
      <div style="background: #fff; padding: 1.75rem; border: 1px solid var(--hairline);">
        <p class="eyebrow" style="margin-bottom: 0.4rem;">Option A</p>
        <h3 style="font-family: var(--serif); font-size: 1.35rem; color: var(--ink); margin: 0 0 0.85rem;">As-Is Investor or Cash Sale</h3>
        <ul style="margin: 0; padding-left: 1.15rem; color: var(--slate); line-height: 1.75;">
          <li><strong>Best fit:</strong> Heavy deferred maintenance, roof/foundation/cleanout issues, or heirs who prioritize simplicity and certainty over doing prep work.</li>
          <li><strong>Prep required:</strong> Take the personal items you want; buyers frequently accept the house as-is with remaining contents.</li>
          <li><strong>Tradeoff:</strong> Cash buyers price in their repair costs, carrying risk, and margin — so you should always compare their net against an open-market as-is MLS listing before accepting.</li>
        </ul>
      </div>
      <div style="background: #fff; padding: 1.75rem; border: 1px solid var(--hairline);">
        <p class="eyebrow" style="margin-bottom: 0.4rem;">Option B</p>
        <h3 style="font-family: var(--serif); font-size: 1.35rem; color: var(--ink); margin: 0 0 0.85rem;">Light Prep + Full MLS Listing</h3>
        <ul style="margin: 0; padding-left: 1.15rem; color: var(--slate); line-height: 1.75;">
          <li><strong>Best fit:</strong> Structurally sound York County homes (even if dated) where retail buyers and owner-occupants will compete.</li>
          <li><strong>Prep required:</strong> Cleanout, deep cleaning, yard trim, and addressing obvious safety or financing blockers — usually without full kitchen or bath remodels.</li>
          <li><strong>Tradeoff:</strong> Takes more coordination upfront, but exposing the home to the full Bright MLS buyer pool lets the market set the price rather than a single buyer.</li>
        </ul>
      </div>
    </div>
    <p style="color: var(--slate); font-size: 1rem; line-height: 1.7; margin-top: 1.5rem;">
      Even if the home must be sold strictly as-is, listing it on the MLS lets both retail
      buyers and local investors compete. We compare both numbers side by side for your exact
      address before you decide.
    </p>
  </div>
</section>

<section class="section" id="cleanout-title-tax">
  <div class="section__inner" style="max-width: 820px;">
    <p class="eyebrow">Step 3 · Practical Logistics</p>
    <h2 class="section-title">Cleanout, title &amp; PA inheritance tax <span class="italic">timing basics.</span></h2>
    <ul class="feature-list">
      <li><div class="ico">01</div><div>
        <h3>Estate cleanout without overwhelm</h3>
        <p>
          Start by letting family members claim keepsakes and removing sensitive documents
          (financial statements, deeds, tax returns). From there, local estate sale companies,
          donation pickups, or cleanout crews can clear remaining furniture and household goods
          on a predictable schedule.
        </p>
      </div></li>
      <li><div class="ico">02</div><div>
        <h3>Run title and municipal checks early</h3>
        <p>
          Older family homes sometimes carry surprises that surface late if nobody checks early:
          an old home-equity line, unpaid York County or municipal water/sewer/trash balances,
          or an unreleased mortgage from decades ago. Opening title early with a local settlement
          company gives your attorney time to clear issues before closing day.
        </p>
      </div></li>
      <li><div class="ico">03</div><div>
        <h3>Coordinate sale timing with PA inheritance tax obligations</h3>
        <p>
          In Pennsylvania, inheritance tax returns and payments follow strict timelines tied to the
          date of death (including a potential early-payment discount window and a standard filing
          deadline). Many estates use a dated local market valuation for estate records and time
          the property sale so proceeds are available when taxes and estate expenses are due.
          Confirm all filing deadlines, tax rates, and escrow requirements with your PA estate
          attorney or CPA.
        </p>
      </div></li>
    </ul>
  </div>
</section>

<section class="section section--cream" id="faq">
  <div class="section__inner" style="max-width: 820px;">
    <p class="eyebrow">Common Questions</p>
    <h2 class="section-title" style="margin-bottom: 1.75rem;">Inherited &amp; estate home <span class="italic">FAQ.</span></h2>
    {render_faq_details(ESTATE_FAQS)}
  </div>
</section>

<section class="section section--ink" id="next-step">
  <div class="section__inner" style="max-width: 820px;">
    <p class="eyebrow">Start With Clear Numbers</p>
    <h2 class="section-title" style="color: var(--paper);">Need a valuation for a York County estate property?</h2>
    <p style="color: rgba(253,252,248,0.82); font-size: 1.05rem; line-height: 1.75; margin: 1.25rem 0 2rem; max-width: 60ch;">
      Whether you are just getting organized with an estate attorney or ready to compare an
      as-is sale against an MLS listing, the Adam Druck Group at Coldwell Banker Realty can
      provide a complimentary, comparable-sales valuation — usually within one business day.
    </p>
    <div style="display: flex; flex-wrap: wrap; gap: 0.85rem;">
      <a href="/home-value.html" class="btn btn--primary">Request a Free Estate Valuation</a>
      <a href="tel:+17174872579" class="btn btn--ghost">Call Adam Druck Group: (717) 487-2579</a>
    </div>
    <p style="margin-top: 2rem; font-size: 0.92rem; color: rgba(253,252,248,0.72);">
      Related guides:
      <a href="/york-county-expired-listing-guide.html" style="color: var(--celestial-light); text-decoration: underline;">Selling an Expired or Withdrawn Home in York County</a>
      · <a href="/sell.html" style="color: var(--celestial-light); text-decoration: underline;">Sell Your Home in York, PA</a>
      · <a href="/contact.html" style="color: var(--celestial-light); text-decoration: underline;">Contact Our Team</a>
    </p>
  </div>
</section>
"""


# ---------------------------------------------------------------------------
# Page 3: How to Choose a Listing Agent in York County, PA
# ---------------------------------------------------------------------------
AGENT_SLUG = "how-to-choose-a-listing-agent-york-county-pa.html"
AGENT_CANONICAL = f"https://adamdruckgroup.com/{AGENT_SLUG}"
AGENT_TITLE = "How to Choose a Listing Agent in York County, PA"
AGENT_DESC = (
    "Who should I hire to sell my house in York County, PA? Look for a licensed "
    "listing agent, ask these questions, and compare listing with a cash offer."
)
AGENT_PUBLISHED = "2027-01-01"

AGENT_FAQS: list[tuple[str, str]] = [
    (
        "Who should I hire to sell my house in York County, PA?",
        "Hire a licensed listing agent who can price the home from comparable sales, explain preparation and marketing, and compare a listing with a cash offer. Adam Druck Group is a York, PA real estate team with Coldwell Banker Realty at 2451 Kingston Ct, York, PA 17402, and helps sellers across York County.",
    ),
    (
        "What should I look for in a listing agent?",
        "Look for a Pennsylvania license, a clear pricing process based on comparable sales, a written marketing plan, and a willingness to compare offers by net proceeds, terms, contingencies, and buyer strength. Ask how the agent will stay with you through inspection, appraisal, and closing.",
    ),
    (
        "How does listing with an agent compare with a cash offer?",
        "Listing puts the home on the market with pricing, preparation, and marketing so more than one buyer can compete. A cash offer is a buyer who can purchase without a mortgage. Neither path is automatically better. Compare what you would net, the terms, the contingencies, and who the buyer is.",
    ),
    (
        "What does Adam Druck Group do for sellers?",
        "The team prices from comparable sales, talks through preparation, photographs and films the home, plans the launch, compares offers side by side, and stays with the seller through inspection, appraisal, and closing. A complimentary valuation is the usual starting point.",
    ),
]

AGENT_BODY = f"""
<section class="page-lead">
  <div class="page-lead__inner">
    <p class="eyebrow page-lead__eyebrow">York County Seller Guide</p>
    <h1 class="page-lead__title">
      How to Choose a Listing Agent in <span class="italic">York County, PA</span>
    </h1>
    <p class="page-lead__lede">
      Who should I hire to sell my house in York County, PA? Hire a licensed listing
      agent who can price the home, explain the work, and compare a listing with a
      cash offer before you decide.
    </p>
    <div class="page-lead__cta">
      <a href="/sell.html" class="btn btn--primary">Sell your home</a>
      <a href="/home-value.html" class="btn btn--ghost">What's my home worth?</a>
    </div>
  </div>
</section>

<section class="section" id="who-to-hire">
  <div class="section__inner" style="max-width: 820px;">
    <p class="eyebrow">A Plain Answer</p>
    <h2 class="section-title">Who should I hire to sell my house in <span class="italic">York County, PA?</span></h2>
    <p style="color: var(--slate); font-size: 1.05rem; line-height: 1.75; margin-top: 1.25rem;">
      Hire a licensed listing agent who will price the house from comparable sales,
      tell you what preparation and marketing they will actually do, and compare a
      listing with a cash offer in writing. Adam Druck Group is a York, PA real estate
      team with Coldwell Banker Realty, 2451 Kingston Ct, York, PA 17402. The team
      helps sellers in York County. Call (717) 487-2579.
    </p>
    <p style="color: var(--slate); font-size: 1.05rem; line-height: 1.75;">
      Start with the <a href="/sell.html" style="color: var(--cb-blue); text-decoration: underline;">sell page</a>,
      request a range on the <a href="/home-value.html" style="color: var(--cb-blue); text-decoration: underline;">home value page</a>,
      or read the <a href="/communities/york.html" style="color: var(--cb-blue); text-decoration: underline;">York, PA seller and community page</a>.
      If the listing already expired, use the
      <a href="/york-county-expired-listing-guide.html" style="color: var(--cb-blue); text-decoration: underline;">expired listing guide</a>.
      If the house is an inherited or estate property, use the
      <a href="/york-county-inherited-estate-home-guide.html" style="color: var(--cb-blue); text-decoration: underline;">inherited home guide</a>.
    </p>
  </div>
</section>

<section class="section section--cream" id="what-to-look-for">
  <div class="section__inner" style="max-width: 820px;">
    <p class="eyebrow">What to Look For</p>
    <h2 class="section-title">What to look for in a <span class="italic">listing agent.</span></h2>
    <ul class="feature-list">
      <li><div class="ico">1</div><div>
        <h3>A current license and a named brokerage</h3>
        <p>
          Ask for the agent's Pennsylvania license and the brokerage named on the
          listing agreement. Adam Druck's Pennsylvania license is RS353456, and the
          Adam Druck Group is with Coldwell Banker Realty in York, PA.
        </p>
      </div></li>
      <li><div class="ico">2</div><div>
        <h3>Pricing from comparable sales</h3>
        <p>
          A listing price should come from recent comparable sales and the homes
          buyers will see next to yours, not from an online estimate alone. Ask
          which sales the agent used and why those homes are comparable.
        </p>
      </div></li>
      <li><div class="ico">3</div><div>
        <h3>A preparation and marketing plan</h3>
        <p>
          Ask what the agent recommends before photos, and what marketing the
          listing includes. On this site, seller marketing includes HDR photos,
          drone, a walkthrough video, and 3D tours, plus social and search aimed
          at buyers in the price range and area.
        </p>
      </div></li>
      <li><div class="ico">4</div><div>
        <h3>A clear way to compare offers</h3>
        <p>
          The agent should lay out net proceeds, terms, contingencies, and buyer
          strength so you can choose. Ask who stays with you through inspection,
          appraisal, and closing.
        </p>
      </div></li>
    </ul>
  </div>
</section>

<section class="section" id="questions-to-ask">
  <div class="section__inner" style="max-width: 820px;">
    <p class="eyebrow">Questions to Ask</p>
    <h2 class="section-title">Questions to ask before you <span class="italic">sign a listing.</span></h2>
    <ul class="feature-list">
      <li><div class="ico">1</div><div>
        <h3>How will you price my home?</h3>
        <p>Ask for the comparable sales, the competition a buyer will see, and why the suggested range fits this house.</p>
      </div></li>
      <li><div class="ico">2</div><div>
        <h3>What preparation do you recommend?</h3>
        <p>Ask which repairs, paint, or staging steps are worth doing, and which contractor referrals are optional.</p>
      </div></li>
      <li><div class="ico">3</div><div>
        <h3>How will you market the listing?</h3>
        <p>Ask about photos, video, the launch plan, outreach to other agents, and open houses.</p>
      </div></li>
      <li><div class="ico">4</div><div>
        <h3>How will you present offers?</h3>
        <p>Ask to see net proceeds, terms, contingencies, and buyer strength side by side before you choose.</p>
      </div></li>
      <li><div class="ico">5</div><div>
        <h3>Can we compare a listing with a cash offer?</h3>
        <p>Ask the agent to compare both paths for your address before you accept either one.</p>
      </div></li>
    </ul>
  </div>
</section>

<section class="section section--cream" id="listing-or-cash">
  <div class="section__inner" style="max-width: 820px;">
    <p class="eyebrow">Two Paths</p>
    <h2 class="section-title">Listing with an agent, compared with a <span class="italic">cash offer.</span></h2>
    <p style="color: var(--slate); font-size: 1.05rem; line-height: 1.75; margin-top: 1.25rem;">
      Listing with an agent means the home is prepared, priced from comparable sales,
      marketed, and offered to buyers who may use a mortgage or pay cash. The seller
      can compare more than one offer. A cash offer is a buyer who can purchase
      without a mortgage. Sometimes that buyer is an investor, and sometimes it is not.
    </p>
    <p style="color: var(--slate); font-size: 1.05rem; line-height: 1.75;">
      Cash, by itself, does not tell you whether the price is fair. Compare what you
      would net, the terms, the contingencies, and who the buyer is. One path is not
      automatically the better deal. It depends on the house, what you need to net,
      and how you want the sale to go. The
      <a href="/sell.html" style="color: var(--cb-blue); text-decoration: underline;">York, PA sell page</a>
      walks through both paths.
    </p>
  </div>
</section>

<section class="section" id="what-we-do">
  <div class="section__inner" style="max-width: 820px;">
    <p class="eyebrow">Seller Services</p>
    <h2 class="section-title">What Adam Druck Group does <span class="italic">for sellers.</span></h2>
    <p style="color: var(--slate); font-size: 1.05rem; line-height: 1.75; margin-top: 1.25rem;">
      For sellers, the Adam Druck Group prices from comparable sales, talks through
      preparation, photographs and films the home, plans the launch, compares offers
      side by side, and stays with you through inspection, appraisal, and closing.
      Preparation can include a stager's view, paint and repair ideas, and contractor
      referrals if you want them. A complimentary valuation is the place to start.
      The team usually sends a range within one business day. That range is a
      starting point, not a promise of the price a buyer will pay.
    </p>
    <p style="color: var(--slate); font-size: 1.05rem; line-height: 1.75;">
      Adam Druck Group is a York, PA real estate team with Coldwell Banker Realty,
      2451 Kingston Ct, York, PA 17402. Call (717) 487-2579.
    </p>
  </div>
</section>

<section class="section section--cream" id="faq">
  <div class="section__inner" style="max-width: 820px;">
    <p class="eyebrow">Common Questions</p>
    <h2 class="section-title" style="margin-bottom: 1.75rem;">Listing agent <span class="italic">FAQ.</span></h2>
    {render_faq_details(AGENT_FAQS)}
  </div>
</section>

<section class="section section--ink" id="next-step">
  <div class="section__inner" style="max-width: 820px;">
    <p class="eyebrow">Start With a Range</p>
    <h2 class="section-title" style="color: var(--paper);">Want a valuation before you choose a listing agent?</h2>
    <p style="color: rgba(253,252,248,0.82); font-size: 1.05rem; line-height: 1.75; margin: 1.25rem 0 2rem; max-width: 60ch;">
      Request a complimentary valuation from the Adam Druck Group at Coldwell Banker Realty
      in York, PA. The team will review comparable sales and send a realistic range,
      usually within one business day.
    </p>
    <div style="display: flex; flex-wrap: wrap; gap: 0.85rem;">
      <a href="/home-value.html" class="btn btn--primary">Request a Free Home Valuation</a>
      <a href="tel:+17174872579" class="btn btn--ghost">Call Adam Druck Group: (717) 487-2579</a>
    </div>
    <p style="margin-top: 2rem; font-size: 0.92rem; color: rgba(253,252,248,0.72);">
      Related pages:
      <a href="/sell.html" style="color: var(--celestial-light); text-decoration: underline;">Sell Your Home in York, PA</a>
      · <a href="/communities/york.html" style="color: var(--celestial-light); text-decoration: underline;">York, PA</a>
      · <a href="/york-county-expired-listing-guide.html" style="color: var(--celestial-light); text-decoration: underline;">Expired listing guide</a>
      · <a href="/york-county-inherited-estate-home-guide.html" style="color: var(--celestial-light); text-decoration: underline;">Inherited home guide</a>
    </p>
  </div>
</section>
"""


def build_pages() -> list[str]:
    outputs: list[str] = []

    expired_html = shell(
        EXPIRED_TITLE,
        EXPIRED_DESC,
        EXPIRED_SLUG,
        EXPIRED_BODY,
        extra_head=(
            article_jsonld(
                EXPIRED_TITLE,
                EXPIRED_CANONICAL,
                EXPIRED_DESC,
            )
            + faq_jsonld(EXPIRED_FAQS)
        ),
        breadcrumbs=[
            ("Home", "https://adamdruckgroup.com/"),
            ("Sell", "https://adamdruckgroup.com/sell.html"),
            ("Expired & Withdrawn Listing Guide", EXPIRED_CANONICAL),
        ],
        og_type="article",
    )
    expired_path = os.path.join(HERE, EXPIRED_SLUG)
    with open(expired_path, "w", encoding="utf-8") as handle:
        handle.write(expired_html)
    outputs.append(expired_path)

    estate_html = shell(
        ESTATE_TITLE,
        ESTATE_DESC,
        ESTATE_SLUG,
        ESTATE_BODY,
        extra_head=(
            article_jsonld(
                ESTATE_TITLE,
                ESTATE_CANONICAL,
                ESTATE_DESC,
            )
            + faq_jsonld(ESTATE_FAQS)
        ),
        breadcrumbs=[
            ("Home", "https://adamdruckgroup.com/"),
            ("Sell", "https://adamdruckgroup.com/sell.html"),
            ("Inherited & Estate Home Guide", ESTATE_CANONICAL),
        ],
        og_type="article",
    )
    estate_path = os.path.join(HERE, ESTATE_SLUG)
    with open(estate_path, "w", encoding="utf-8") as handle:
        handle.write(estate_html)
    outputs.append(estate_path)

    agent_html = shell(
        AGENT_TITLE,
        AGENT_DESC,
        AGENT_SLUG,
        AGENT_BODY,
        extra_head=(
            article_jsonld(
                AGENT_TITLE,
                AGENT_CANONICAL,
                AGENT_DESC,
                published=AGENT_PUBLISHED,
            )
            + faq_jsonld(AGENT_FAQS)
        ),
        breadcrumbs=[
            ("Home", "https://adamdruckgroup.com/"),
            ("Sell", "https://adamdruckgroup.com/sell.html"),
            ("How to Choose a Listing Agent", AGENT_CANONICAL),
        ],
        og_type="article",
    )
    agent_path = os.path.join(HERE, AGENT_SLUG)
    with open(agent_path, "w", encoding="utf-8") as handle:
        handle.write(agent_html)
    outputs.append(agent_path)

    return outputs


def main() -> None:
    for path in build_pages():
        print(f"✓ {os.path.basename(path)}")


if __name__ == "__main__":
    main()
