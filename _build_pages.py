#!/usr/bin/env python3
"""Build all Adam Druck Group sub-pages using the shared shell."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
# Import shell function from _page-shell.py (dash in filename → importlib)
import importlib.util
spec = importlib.util.spec_from_file_location("shell_mod", os.path.join(os.path.dirname(__file__), "_page-shell.py"))
shell_mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shell_mod)
shell = shell_mod.shell
import _build_local_intent as local_intent

OUT = os.path.dirname(__file__)

# ======================================================================
# BUY
# ======================================================================
buy_body = """
<section class="page-lead">
  <div class="page-lead__inner">
    <p class="eyebrow page-lead__eyebrow">For Buyers</p>
    <h1 class="page-lead__title">
      Buy a home in <span class="italic">York, PA.</span>
    </h1>
    <p class="page-lead__lede">
      Work with a York, PA real estate agent on the Adam Druck Group.
      From first-home buyers navigating PHFA programs to discerning clients seeking
      discreet representation — we negotiate, inspect, and advocate like the keys
      are our own. Licensed across Pennsylvania, Maryland, and Delaware.
    </p>
    <div class="page-lead__cta">
      <a href="/search.html" class="btn btn--ghost">Search ADG listings</a>
      <a href="https://adamdruck.sites.cbmoxi.com/search" target="_blank" rel="noopener" class="btn btn--primary">Search Homes</a>
      <a href="/market-pulse.html#alerts" class="btn btn--ghost">Price-drop alerts</a>
    </div>
  </div>
</section>

<section class="section">
  <div class="section__inner">
    <div class="two-col">
      <div>
        <p class="eyebrow">The Buyer Experience</p>
        <h2 class="section-title" style="margin-bottom: 1.5rem;">
          Everything you need, <span class="italic">in the right order.</span>
        </h2>
        <p style="color: var(--slate); font-size: 1.05rem; line-height: 1.65; max-width: 55ch;">
          A home purchase has more than twenty moving pieces. We keep them in sequence
          so you can focus on the home, not the process.
        </p>
      </div>
      <div>
        <ol class="feature-list">
          <li><div class="ico">1</div><div>
            <h3>Lender Introductions</h3>
            <p>We connect you with trusted local lenders so you can compare rates and pick the right fit — before you fall in love with a home you can't secure.</p>
          </div></li>
          <li><div class="ico">2</div><div>
            <h3>Curated Home Search</h3>
            <p>We send only the listings worth your time, including off-market homes surfaced through our network — not algorithmic noise.</p>
          </div></li>
          <li><div class="ico">3</div><div>
            <h3>Honest Walkthroughs</h3>
            <p>At every showing we point out roof age, electrical concerns, moisture signs, and resale considerations — before you're under contract, not after.</p>
          </div></li>
          <li><div class="ico">4</div><div>
            <h3>Strategic Offers</h3>
            <p>We craft offers that win in today's market: escalation clauses, smart contingencies, and the terms that matter most to the seller on the other side.</p>
          </div></li>
          <li><div class="ico">5</div><div>
            <h3>Inspection &amp; Negotiation</h3>
            <p>We negotiate repair credits with purpose and protect your earnest money through every contingency period.</p>
          </div></li>
          <li><div class="ico">6</div><div>
            <h3>Closing &amp; Beyond</h3>
            <p>We attend every closing in person — and stay in touch long after, for refinances, renovations, and your next move.</p>
          </div></li>
        </ol>
      </div>
    </div>
  </div>
</section>

<section class="section section--cream">
  <div class="section__inner">
    <div class="section__head">
      <p class="eyebrow">Who We Serve</p>
      <h2 class="section-title">Every buyer, <span class="italic">every price point.</span></h2>
    </div>
    <div class="client-types">
      <div class="client-type">
        <span class="client-type__num">01</span>
        <h3>First-Time Buyers</h3>
        <p>Patient guidance through financing options, inspections, and the offer process — at the pace that's right for you.</p>
      </div>
      <div class="client-type">
        <span class="client-type__num">02</span>
        <h3>Move-Up &amp; Move-Down</h3>
        <p>Sophisticated sequencing between the sale of your current home and the purchase of your next — with minimal gap and maximum leverage.</p>
      </div>
      <div class="client-type">
        <span class="client-type__num">03</span>
        <h3>Luxury &amp; Estate</h3>
        <p>Discreet representation, curated showings, and negotiation fluency for properties above the $700K threshold.</p>
      </div>
      <div class="client-type">
        <span class="client-type__num">04</span>
        <h3>Relocation Buyers</h3>
        <p>Virtual tours, neighborhood orientation, and local expertise for clients moving into York County from out of state.</p>
      </div>
      <div class="client-type">
        <span class="client-type__num">05</span>
        <h3>New Construction</h3>
        <p>We represent you at the builder's table — where having your own advocate matters more than most buyers realize.</p>
      </div>
      <div class="client-type">
        <span class="client-type__num">06</span>
        <h3>Tri-State Buyers</h3>
        <p>Licensed and active in PA, MD, and DE — so a shift in your search zone doesn't require a new agent.</p>
      </div>
    </div>
  </div>
</section>

<section class="section section--ink">
  <div class="section__inner" style="text-align: center; max-width: 720px;">
    <p class="eyebrow">Ready When You Are</p>
    <h2 class="section-title" style="color: var(--paper); margin-bottom: 1.5rem;">
      Let's start the search <span class="italic" style="color: var(--celestial-light);">with a conversation.</span>
    </h2>
    <p style="color: rgba(253, 252, 248, 0.75); font-size: 1.1rem; line-height: 1.6; margin-bottom: 2.5rem; max-width: 55ch; margin-left: auto; margin-right: auto;">
      Twenty minutes on a call. We'll learn what you're looking for, share what's realistic,
      and build a custom shortlist within one business day.
    </p>
    <div style="display: flex; flex-wrap: wrap; justify-content: center; gap: 1rem;">
      <a href="/#contact" class="btn btn--primary">Start a Buyer Call</a>
      <a href="tel:+17174872579" class="btn btn--ghost" style="color: var(--paper); border-color: rgba(253,252,248,0.3);">(717) 487-2579</a>
    </div>
  </div>
</section>
""" + local_intent.BUY_SECTION

# ======================================================================
# SELL
# ======================================================================
sell_body = """
<section class="page-lead">
  <div class="page-lead__inner">
    <p class="eyebrow page-lead__eyebrow">For Sellers</p>
    <h1 class="page-lead__title">
      Sell your home in <span class="italic">York, PA.</span>
    </h1>
    <p class="page-lead__lede">
      Sell with a York, PA real estate agent at Coldwell Banker Realty.
      Coldwell Banker Realty's global reach paired with our York County roots.
      We price with precision, stage with purpose, and market with the same rigor
      we'd bring to our own homes.
    </p>
    <div class="page-lead__cta">
      <a href="#valuation" class="btn btn--primary">Get My Home's Value</a>
      <a href="tel:+17174872579" class="btn btn--ghost">(717) 487-2579</a>
    </div>
  </div>
</section>

<section class="section" id="valuation">
  <div class="section__inner">
    <div class="valuation-cta">
      <div>
        <p class="eyebrow">Complimentary &amp; No Obligation</p>
        <h2>Real local home valuation. <span style="font-style:italic; color: var(--celestial-light);">Not a Zestimate.</span></h2>
        <p>
          A real local valuation — not an algorithmic estimate. We'll send a side-by-side
          analysis of recent comparable sales, active competition in your market, and a
          realistic price range. Usually within one business day.
        </p>
      </div>
      <form class="valuation-form lead-form" method="POST" action="https://formsubmit.co/yourrealtoradamd@gmail.com" data-lead-type="seller_valuation">
        <input type="hidden" name="_subject" value="Home Valuation Request from adamdruckgroup.com" />
        <input type="hidden" name="_template" value="table" />
        <input type="hidden" name="_captcha" value="false" />
        <input type="hidden" name="_blacklist" value="Please contact me by email — adam druck group, Please contact me by email - adam druck group" />
        <input type="hidden" name="_next" value="https://adamdruckgroup.com/thank-you.html" />
        <input type="hidden" name="type" value="seller_valuation" />
        <p class="contact__form-honeypot" aria-hidden="true">
          <label>Don't fill this out if you're human: <input name="_honey" tabindex="-1" autocomplete="off" /></label>
        </p>
        <div>
          <label>Property address</label>
          <input name="address" placeholder="123 Main St, York PA 17402" required />
        </div>
        <div>
          <label>School district / area</label>
          <select name="schoolDistrict" required>
            <option value="">Select a district or area</option>
            <option>York Suburban</option>
            <option>Dallastown</option>
            <option>Red Lion</option>
            <option>Spring Grove</option>
            <option>Central York</option>
            <option>Northeastern</option>
            <option>West York</option>
            <option>Dover</option>
            <option>Other</option>
          </select>
        </div>
        <div>
          <label>Selling timeline</label>
          <select name="timeline" required>
            <option>ASAP / 0-3 months</option>
            <option>3-6 months</option>
            <option>6-12 months</option>
            <option>Just curious</option>
          </select>
        </div>
        <div>
          <label>Full name</label>
          <input name="name" autocomplete="name" required />
        </div>
        <div>
          <label>Email</label>
          <input type="email" name="email" placeholder="you@example.com" required />
        </div>
        <div>
          <label>Phone</label>
          <input type="tel" name="phone" placeholder="(717) 487-2579" required />
        </div>
        <div>
          <label>Property notes (optional)</label>
          <textarea name="notes" rows="3" placeholder="Condition, updates, or timing notes"></textarea>
        </div>
        <button type="submit" class="btn btn--primary">Request My Valuation</button>
        <p class="lead-status" data-lead-status hidden></p>
        <div class="lead-success" data-lead-success hidden>
          <h3>Request received.</h3>
          <p data-lead-success-copy></p>
        </div>
      </form>
    </div>
  </div>
</section>

<section class="section section--cream">
  <div class="section__inner">
    <div class="section__head" style="margin: 0 auto 4rem; text-align: center;">
      <p class="eyebrow">The Listing Process</p>
      <h2 class="section-title">
        Six steps. <span class="italic">One seamless sale.</span>
      </h2>
    </div>
    <div class="steps">
      <div class="step"><h3>Pricing Strategy</h3><p>Real comparable sales, real market positioning — engineered to drive multiple offers rather than chase the market down.</p></div>
      <div class="step"><h3>Pre-Listing Prep</h3><p>Stager consultation, paint and repair recommendations, and trusted contractor referrals to maximize your return.</p></div>
      <div class="step"><h3>Professional Marketing</h3><p>HDR photography, drone, walkthrough video, and 3D tours — paired with targeted social and search campaigns.</p></div>
      <div class="step"><h3>Strategic Launch</h3><p>Coordinated coming-soon, agent-network outreach, and timed open houses to concentrate demand on day one.</p></div>
      <div class="step"><h3>Offer Review</h3><p>We compare every offer side-by-side — net proceeds, terms, contingencies, and buyer strength — so you choose with clarity.</p></div>
      <div class="step"><h3>Smooth Close</h3><p>We manage inspection, appraisal, and timeline — so you can pack, not negotiate every detail.</p></div>
    </div>
  </div>
</section>

<section class="section">
  <div class="section__inner">
    <div class="two-col">
      <div>
        <p class="eyebrow">Marketing That Matters</p>
        <h2 class="section-title">Your home, <span class="italic">presented properly.</span></h2>
        <p style="color: var(--slate); font-size: 1.05rem; line-height: 1.7; max-width: 55ch;">
          A sign in the yard and an MLS upload is not a marketing plan. Every listing
          we take receives the full treatment — because the first two weeks on market
          determine how the next six will go.
        </p>
        <ul class="feature-list" style="margin-top: 2rem;">
          <li><div class="ico">—</div><div>
            <h3>Professional Photography</h3>
            <p>HDR-blended interior and exterior, shot at the right time of day for the right rooms.</p>
          </div></li>
          <li><div class="ico">—</div><div>
            <h3>Drone &amp; Video</h3>
            <p>Aerial context for the property and neighborhood, plus a walkthrough video buyers can share with their families.</p>
          </div></li>
          <li><div class="ico">—</div><div>
            <h3>Targeted Digital Campaigns</h3>
            <p>Paid placement on social and search platforms, targeted to active buyers in your price tier and geography.</p>
          </div></li>
          <li><div class="ico">—</div><div>
            <h3>Agent Network Outreach</h3>
            <p>Direct email and phone outreach to top-producing agents in your region — before the listing goes live.</p>
          </div></li>
        </ul>
      </div>
      <div style="background: var(--cream); padding: 3rem; border-left: 3px solid var(--celestial);">
        <p class="eyebrow">Recent Result</p>
        <p style="font-family: var(--serif); font-size: 1.35rem; line-height: 1.45; font-style: italic; color: var(--ink); margin: 0 0 1.5rem;">
          &ldquo;Adam was so helpful and professional during the sale of our home.
          He priced our home so we received multiple offers within a couple days —
          the offer we accepted was over our list price and we settled within 30 days.&rdquo;
        </p>
        <p style="margin: 0; font-size: 0.78rem; letter-spacing: 0.15em; text-transform: uppercase; font-weight: 600; color: var(--muted);">
          — Verified Seller, York PA &middot; Zillow
        </p>
      </div>
    </div>
  </div>
</section>
""" + local_intent.SELL_SECTION

# ======================================================================
# INVEST
# ======================================================================
invest_body = """
<section class="page-lead">
  <div class="page-lead__inner">
    <p class="eyebrow page-lead__eyebrow">For Investors</p>
    <h1 class="page-lead__title">
      Where serious investors <span class="italic">find the right deals.</span>
    </h1>
    <p class="page-lead__lede">
      Flips, BRRRRs, buy-and-hold, and long-term portfolio building — with an agent
      who can underwrite a deal in their head while standing in the basement.
      Local family with deep construction roots. Off-market flow. Real numbers.
    </p>
    <div class="page-lead__cta">
      <a href="/deal-list.html" class="btn btn--primary">Get on the Deal List</a>
      <a href="tel:+17174872579" class="btn btn--ghost">(717) 487-2579</a>
    </div>
  </div>
</section>

<!-- ADG editorial --><!-- ADG editorial -->
<section class="section">
  <div class="section__inner">
    <div class="two-col">
      <div>
        <p class="eyebrow">Why Investors Work With Us</p>
        <h2 class="section-title">An agent <span class="italic">in the trenches with you.</span></h2>
        <p style="color: var(--slate); font-size: 1.05rem; line-height: 1.7; max-width: 55ch;">
          Most agents send you Zillow links. We send spreadsheets. Adam has personally
          analyzed, funded, flipped, held, and sold York County deals — and brings that
          lens to every property you walk with us.
        </p>
        <p style="color: var(--slate); font-size: 1.05rem; line-height: 1.7; max-width: 55ch;">
          We don't just open the door. We tell you what the rehab will cost, what it
          should appraise for, and whether the numbers actually make sense — before
          you write the offer.
        </p>
        <a href="/#contact" class="btn btn--primary" style="margin-top: 1rem;">Request Deal Flow</a>
      </div>
      <div>
        <ul class="feature-list">
          <li><div class="ico">—</div><div>
            <h3>Off-Market Deal Flow</h3>
            <p>Pocket listings, distressed sellers, and pre-MLS opportunities surfaced through our local investor network.</p>
          </div></li>
          <li><div class="ico">—</div><div>
            <h3>Underwriting Support</h3>
            <p>ARV, rehab scope, holding costs, and exit modeling — worked through with you, not around you.</p>
          </div></li>
          <li><div class="ico">—</div><div>
            <h3>Vetted Contractor Network</h3>
            <p>General contractors, electricians, plumbers, and roofers we have personally used and would hire again.</p>
          </div></li>
          <li><div class="ico">—</div><div>
            <h3>Lender Connections</h3>
            <p>Hard money, DSCR, conventional, and portfolio lenders — matched to the capital structure your deal actually needs.</p>
          </div></li>
          <li><div class="ico">—</div><div>
            <h3>Cash-Flow Analysis</h3>
            <p>Real rents, real expenses, real cash-on-cash and DSCR figures — not pro-forma fantasy.</p>
          </div></li>
          <li><div class="ico">—</div><div>
            <h3>1031 &amp; Portfolio Strategy</h3>
            <p>Scale, refinance, exchange, exit. We help you build the portfolio — not just buy the property.</p>
          </div></li>
        </ul>
      </div>
    </div>
  </div>
</section>

<section class="section section--cream">
  <div class="section__inner">
    <div class="section__head" style="text-align: center; margin: 0 auto 3.5rem;">
      <p class="eyebrow">Investor FAQ</p>
      <h2 class="section-title">Straight answers <span class="italic">to the questions investors ask.</span></h2>
    </div>
    <div class="faq" style="max-width: 780px; margin: 0 auto;">
      <details open>
        <summary>Do you surface deals before they hit the MLS?</summary>
        <p>Yes. A meaningful portion of our investor closings come from off-market or pre-MLS sources we cultivate — pocket listings, wholesaler relationships, and direct seller leads. The first call is to decide what qualifies for you.</p>
      </details>
      <details>
        <summary>Can you estimate rehab costs before I submit an offer?</summary>
        <p>We'll walk the property with you, provide our honest scope estimate, and bring in our trusted general contractor for a formal bid — typically before your inspection period ends.</p>
      </details>
      <details>
        <summary>Do you work with out-of-state investors?</summary>
        <p>Yes. A significant share of our investor clients live outside Pennsylvania. We serve as your boots on the ground and quarterback the full project remotely — walkthroughs, inspections, contractor coordination, and closing.</p>
      </details>
      <details>
        <summary>What exit strategies do you help model?</summary>
        <p>Flip, BRRRR refinance, long-term hold, 1031 exchange, and owner-occupy-to-rental transitions. We build the model alongside you so the strategy and the property are chosen together.</p>
      </details>
      <details>
        <summary>What's your fee structure for active investors?</summary>
        <p>Standard buy-side commission, paid by the seller in the majority of transactions. For volume relationships there are flat-fee and rebate structures worth a direct conversation.</p>
      </details>
      <details>
        <summary>Do you also work with new-construction investors?</summary>
        <p>Yes — through our building arm we have direct experience with barndominium new builds and small-scale development in York County. Ask us about NHSG LLC projects.</p>
      </details>
    </div>
  </div>
</section>

<section class="section section--ink">
  <div class="section__inner" style="text-align: center; max-width: 720px;">
    <p class="eyebrow">Deal Flow Starts With a Call</p>
    <h2 class="section-title" style="color: var(--paper); margin-bottom: 1.5rem;">
      Tell us what you're <span class="italic" style="color: var(--celestial-light);">actually looking for.</span>
    </h2>
    <p style="color: rgba(253, 252, 248, 0.78); font-size: 1.1rem; line-height: 1.6; margin-bottom: 2.5rem; max-width: 55ch; margin-left: auto; margin-right: auto;">
      Target buy-box, capital available, timeline, and exit. We'll line up the opportunities
      that fit — and save you the ones that don't.
    </p>
    <div style="display: flex; flex-wrap: wrap; justify-content: center; gap: 1rem;">
      <a href="/#contact" class="btn btn--primary">Request Deal Flow</a>
      <a href="tel:+17174872579" class="btn btn--ghost" style="color: var(--paper); border-color: rgba(253,252,248,0.3);">(717) 487-2579</a>
    </div>
  </div>
</section>
"""

# ======================================================================
# COMMUNITIES
# ======================================================================
communities_body = """
<section class="page-lead">
  <div class="page-lead__inner">
    <p class="eyebrow page-lead__eyebrow">Communities</p>
    <h1 class="page-lead__title">
      Pennsylvania, Maryland, <span class="italic">Delaware.</span>
    </h1>
    <p class="page-lead__lede">
      Licensed in all three states, active across the region. School districts,
      commute times, and the character of each community — the context that
      doesn't show up in a listing photo.
    </p>
    <div class="page-lead__cta">
      <a href="/homes-for-sale-york-pa.html" class="btn btn--ghost">Homes for sale</a>
      <a href="/communities/east-york.html" class="btn btn--ghost">17402</a>
      <a href="/communities/york-17403.html" class="btn btn--ghost">17403</a>
      <a href="/communities/york-17404.html" class="btn btn--ghost">17404</a>
      <a href="/communities/york-17406.html" class="btn btn--ghost">17406</a>
      <a href="/communities/york-17408.html" class="btn btn--ghost">17408</a>
      <a href="/communities/york.html" class="btn btn--ghost">York</a>
      <a href="/communities/hanover.html" class="btn btn--ghost">Hanover</a>
      <a href="/communities/dallastown.html" class="btn btn--ghost">Dallastown</a>
      <a href="/communities/red-lion.html" class="btn btn--ghost">Red Lion</a>
      <a href="/communities/dover.html" class="btn btn--ghost">Dover</a>
      <a href="/communities/etters.html" class="btn btn--ghost">Etters</a>
      <a href="/communities/dillsburg.html" class="btn btn--ghost">Dillsburg</a>
      <a href="/communities/harrisburg.html" class="btn btn--ghost">Harrisburg</a>
      <a href="https://adamdruck.sites.cbmoxi.com/search" target="_blank" rel="noopener" class="btn btn--primary">Search Homes</a>
      <a href="/#contact" class="btn btn--ghost">Tour a Neighborhood</a>
    </div>
    <aside class="home-value-cta">
      <p class="home-value-cta__text">What's my home worth?</p>
      <a class="btn btn--primary" href="/home-value.html">What's my home worth?</a>
    </aside>
  </div>
</section>

<section class="section">
  <div class="section__inner">
    <div class="hoods-group">
      <h2 class="hoods-group__title">Pennsylvania</h2>
      <div class="hoods">
        <a class="hood" href="/communities/york.html">
          <img src="images/communities/york.jpg" alt="Historic downtown York, Pennsylvania" loading="lazy" />
          <div class="hood__label"><h3>Spring Garden &middot; York</h3><p>Historic · Walkable</p></div>
        </a>
        <a class="hood" href="/communities/dover.html">
          <img src="images/communities/dover.jpg" alt="Dover Township neighborhood at sunset" loading="lazy" />
          <div class="hood__label"><h3>Dover Township</h3><p>Borough and township · Route 74</p></div>
        </a>
        <a class="hood" href="/communities/dallastown.html">
          <img src="images/communities/redlion.jpg" alt="Pennsylvania small-town main street" loading="lazy" />
          <div class="hood__label"><h3>Dallastown</h3><p>Borough · Walkable</p></div>
        </a>
        <a class="hood" href="/communities/red-lion.html">
          <img src="images/communities/redlion.jpg" alt="Red Lion, Pennsylvania streetscape" loading="lazy" />
          <div class="hood__label"><h3>Red Lion</h3><p>Value · Acreage</p></div>
        </a>
        <a class="hood" href="/communities/hanover.html">
          <img src="images/communities/hanover.jpg" alt="Hanover area aerial view" loading="lazy" />
          <div class="hood__label"><h3>Hanover &amp; West Manchester</h3><p>Commuter · Active</p></div>
        </a>
        <a class="hood" href="/communities/stewartstown.html">
          <img src="images/communities/stewartstown.jpg" alt="Rural Pennsylvania road in autumn" loading="lazy" />
          <div class="hood__label"><h3>Stewartstown</h3><p>Borough · York County</p></div>
        </a>
        <div class="hood">
          <img src="images/communities/hanover.jpg" alt="Small-town Pennsylvania aerial" loading="lazy" />
          <div class="hood__label"><h3>East Berlin &amp; Wrightsville</h3><p>River · Character</p></div>
        </div>
        <a class="hood" href="/communities/harrisburg.html">
          <picture><source srcset="images/communities/harrisburg.webp" type="image/webp" /><img src="images/communities/harrisburg.jpg" alt="Pennsylvania State Capitol in Harrisburg" loading="lazy" /></picture>
          <div class="hood__label"><h3>Harrisburg Metro</h3><p>Capital Region</p></div>
        </a>
      </div>
    </div>

    <div class="hoods-group">
      <h2 class="hoods-group__title">Maryland &amp; Delaware</h2>
      <div class="hoods">
        <div class="hood">
          <img src="images/communities/aberdeen.jpg" alt="Maryland suburban neighborhood aerial" loading="lazy" />
          <div class="hood__label"><h3>Aberdeen &middot; Harford County</h3><p>Commuter · APG-Adjacent</p></div>
        </div>
        <div class="hood">
          <img src="images/communities/aberdeen.jpg" alt="Northern Maryland community" loading="lazy" />
          <div class="hood__label"><h3>Bel Air &amp; Northern MD</h3><p>Harford County</p></div>
        </div>
        <div class="hood">
          <picture><source srcset="images/communities/delaware.webp" type="image/webp" /><img src="images/communities/delaware.jpg" alt="Historic Elkton-area streetscape" loading="lazy" /></picture>
          <div class="hood__label"><h3>Elkton &middot; Cecil County</h3><p>Value · Commuter Bridge</p></div>
        </div>
        <div class="hood">
          <picture><source srcset="images/communities/delaware.webp" type="image/webp" /><img src="images/communities/delaware.jpg" alt="Historic New Castle, Delaware" loading="lazy" /></picture>
          <div class="hood__label"><h3>Northern Delaware</h3><p>Licensed &amp; Active</p></div>
        </div>
      </div>
    </div>

    <p style="text-align: center; color: var(--muted); margin-top: 4rem; font-size: 1.05rem;">
      Don't see your area? We're licensed in
      <strong style="color: var(--cb-blue);">PA, MD, and DE</strong>
      and transact across the region regularly.
      <a href="/#contact" style="color: var(--cb-blue); text-decoration: underline; text-underline-offset: 3px;">Tell us where you're looking &rarr;</a>
    </p>
  </div>
</section>
"""

# ======================================================================
# INSIGHTS
# ======================================================================
insights_body = """
<section class="page-lead">
  <div class="page-lead__inner">
    <p class="eyebrow page-lead__eyebrow">Insights</p>
    <h1 class="page-lead__title">
      Real numbers. <span class="italic">Local context.</span>
    </h1>
    <p class="page-lead__lede">
      Market notes, buyer and seller guides, and investor playbooks — all
      grounded in actual York County transactions and data.
    </p>
    <p style="color: var(--muted); font-style: italic; font-family: var(--serif); font-size: 1.1rem;">
      Want new notes delivered as they publish?
      <a href="/contact.html#message" style="color: var(--cb-blue); text-decoration: underline;">Join the list.</a>
    </p>
    <aside class="home-value-cta">
      <p class="home-value-cta__text">What's my home worth?</p>
      <a class="btn btn--primary" href="/home-value.html">What's my home worth?</a>
    </aside>
  </div>
</section>

<section class="section">
  <div class="section__inner">
    <div class="posts">
      <article class="post">
        <div class="post__cover post__cover--p1"><span class="post__cover-mark">&ldquo;</span></div>
        <div class="post__body">
          <p class="post__meta">Neighborhood</p>
          <h3 class="post__title"><a href="/insights/east-york-and-17402.html" style="color: inherit; text-decoration: none;">East York and 17402, York, PA</a></h3>
          <p class="post__dek">Springettsbury Township and ZIP 17402 as our guide already describes them, plus the York County November 2026 snapshot. Countywide figures, not ZIP 17402.</p>
          <a class="post__tag" href="/insights/east-york-and-17402.html">Read the article &rarr;</a>
        </div>
      </article>

      <article class="post">
        <div class="post__cover post__cover--p1"><span class="post__cover-mark">&ldquo;</span></div>
        <div class="post__body">
          <p class="post__meta">Market Report</p>
          <h3 class="post__title"><a href="/insights/york-county-market-indicators.html" style="color: inherit; text-decoration: none;">Q1 York County: Inventory, Pricing &amp; What Spring Actually Looks Like</a></h3>
          <p class="post__dek">A clear read on whether spring will behave like last year — with charts that actually matter to buyers, sellers, and investors.</p>
          <a class="post__tag" href="/insights/york-county-market-indicators.html">Read the article &rarr;</a>
        </div>
      </article>

      <article class="post">
        <div class="post__cover post__cover--p2"><span class="post__cover-mark">&ldquo;</span></div>
        <div class="post__body">
          <p class="post__meta">Investor Guide</p>
          <h3 class="post__title"><a href="/insights/seventy-percent-rule-reconsidered.html" style="color: inherit; text-decoration: none;">The 70% Rule, Reconsidered: Flip Math for York's Real Margins</a></h3>
          <p class="post__dek">Why the standard formula misses local realities — and how we actually underwrite the deals we bring investors.</p>
          <a class="post__tag" href="/insights/seventy-percent-rule-reconsidered.html">Read the article &rarr;</a>
        </div>
      </article>

      <article class="post">
        <div class="post__cover post__cover--p3"><span class="post__cover-mark">&ldquo;</span></div>
        <div class="post__body">
          <p class="post__meta">First-Time Buyers</p>
          <h3 class="post__title"><a href="/insights/pa-first-time-buyer-programs.html" style="color: inherit; text-decoration: none;">Pennsylvania First-Time Buyer Programs Most Lenders Won't Mention</a></h3>
          <p class="post__dek">Down-payment assistance, PHFA loan structures, and tax credits that quietly save thousands at closing.</p>
          <a class="post__tag" href="/insights/pa-first-time-buyer-programs.html">Read the article &rarr;</a>
        </div>
      </article>

      <article class="post">
        <div class="post__cover post__cover--p4"><span class="post__cover-mark">&ldquo;</span></div>
        <div class="post__body">
          <p class="post__meta">Sellers</p>
          <h3 class="post__title"><a href="/insights/pricing-strategy-list-high-costs-money.html" style="color: inherit; text-decoration: none;">Pricing Strategy: Why &lsquo;Just List High&rsquo; Costs You Money</a></h3>
          <p class="post__dek">The data behind multiple-offer pricing — and what to actually do in a normalizing market.</p>
          <a class="post__tag" href="/insights/pricing-strategy-list-high-costs-money.html">Read the article &rarr;</a>
        </div>
      </article>

      <article class="post">
        <div class="post__cover post__cover--p5"><span class="post__cover-mark">&ldquo;</span></div>
        <div class="post__body">
          <p class="post__meta">Investor Case Study</p>
          <h3 class="post__title"><a href="/insights/brrrr-york-county-walkthrough.html" style="color: inherit; text-decoration: none;">BRRRR in York County: A Real Deal, From Acquisition to Refi</a></h3>
          <p class="post__dek">Walking through a single-family project with honest numbers — purchase, rehab, rent, refinance, and long-term hold economics.</p>
          <a class="post__tag" href="/insights/brrrr-york-county-walkthrough.html">Read the article &rarr;</a>
        </div>
      </article>

      <article class="post">
        <div class="post__cover post__cover--p6"><span class="post__cover-mark">&ldquo;</span></div>
        <div class="post__body">
          <p class="post__meta">Neighborhood Spotlight</p>
          <h3 class="post__title"><a href="/insights/dover-township-second-look.html" style="color: inherit; text-decoration: none;">Why Dover Township Deserves a Second Look</a></h3>
          <p class="post__dek">Rents, vacancies, schools, and the development pipeline — the full picture behind a market that's quietly moving.</p>
          <a class="post__tag" href="/insights/dover-township-second-look.html">Read the article &rarr;</a>
        </div>
      </article>
    </div>
  </div>
</section>

<section class="section section--cream">
  <div class="section__inner" style="text-align: center; max-width: 680px;">
    <p class="eyebrow">Delivered When Published</p>
    <h2 class="section-title">Get notes <span class="italic">when they go live.</span></h2>
    <p style="color: var(--slate); font-size: 1.05rem; margin-bottom: 2rem;">
      A short monthly email with the latest report and one or two pieces worth reading. No noise.
    </p>
    <a href="/#contact" class="btn btn--primary">Join the List</a>
  </div>
</section>
"""

# ======================================================================
# ABOUT
# ======================================================================
about_body = """
<section class="page-lead">
  <div class="page-lead__inner">
    <p class="eyebrow page-lead__eyebrow">About</p>
    <h1 class="page-lead__title">
      Born in York. <span class="italic">Built for York real estate.</span>
    </h1>
    <p class="page-lead__lede">
      Deep family roots across York County. Five hundred-plus families served across
      Pennsylvania, Maryland, and Delaware. One commitment: do right by every
      client, every time.
    </p>
    <p class="page-lead__lede">
      Adam Druck is a York, PA real estate agent and REALTOR® with the Adam Druck Group
      at Coldwell Banker Realty. He grew up in York County and works with buyers and
      sellers across Pennsylvania, Maryland, and Delaware.
    </p>
    <div class="page-lead__cta">
      <a href="/homes-for-sale-york-pa.html" class="btn btn--ghost">Homes for sale</a>
      <a href="/buy.html" class="btn btn--ghost">Buy</a>
      <a href="/sell.html" class="btn btn--ghost">Sell</a>
      <a href="/contact.html" class="btn btn--primary">Contact Adam</a>
    </div>
  </div>
</section>

<section class="section">
  <div class="section__inner">
    <div class="about-lead">
      <div class="about-lead__photo">
        <img src="/images/team/adam.jpg" alt="Adam Druck, REALTOR® and Team Owner of the Adam Druck Group at Coldwell Banker Realty" />
      </div>
      <div class="about-lead__body">
        <p class="eyebrow">Meet Adam</p>
        <h2>From the family workshop to the closing table.</h2>
        <p>
          Adam Druck is a York County native and the fourth generation of one of
          the area's oldest family businesses &mdash;
          <strong>Ben Druck Door Company</strong>.
          Growing up around blueprints, framing, and finish work gave him something
          most agents simply don't have: an instinct for what a house actually <em>is</em>
          &mdash; bones, systems, problems, and potential.
        </p>
        <p>
          He brought that instinct into real estate and has since closed
          <strong>500+ transactions</strong> across Pennsylvania, Maryland, and Delaware.
          He works with first-time buyers navigating their first inspection, sellers
          who deserve a market-beating result, and investors who need an agent who
          can underwrite a project in their head while standing in the basement.
        </p>
        <p>
          Adam is a licensed REALTOR® in <strong>Pennsylvania, Maryland, and Delaware</strong>
          at Coldwell Banker Realty, Team Owner of the Adam Druck Group, and a
          member of NAR, PAR, and RAYAC.
        </p>
        <a href="/#contact" class="btn btn--primary">Work With Adam</a>
      </div>
    </div>
  </div>
</section>

<section class="section section--cream">
  <div class="section__inner">
    <div class="section__head" style="text-align: center; margin: 0 auto 3.5rem;">
      <p class="eyebrow">Our Values</p>
      <h2 class="section-title">Why clients come back &mdash; <span class="italic">and send their friends.</span></h2>
    </div>
    <div class="values">
      <div class="value">
        <span class="value__marker">01</span>
        <h3>Honest Counsel</h3>
        <p>If a property doesn't make sense for you, we'll tell you. Our long game is your trust — not this transaction.</p>
      </div>
      <div class="value">
        <span class="value__marker">02</span>
        <h3>Fast Response</h3>
        <p>Calls, texts, and emails answered within the hour — evenings and weekends included, when the market moves.</p>
      </div>
      <div class="value">
        <span class="value__marker">03</span>
        <h3>Local Depth</h3>
        <p>Which streets flood, which schools are turning, which builders cut corners — the information you cannot Google.</p>
      </div>
      <div class="value">
        <span class="value__marker">04</span>
        <h3>Real Marketing</h3>
        <p>Professional photo, video, drone, social, and targeted paid campaigns on every listing — not just an MLS upload.</p>
      </div>
    </div>
  </div>
</section>

<section class="section">
  <div class="section__inner" style="text-align: center; max-width: 680px;">
    <p class="eyebrow">The Full Team</p>
    <h2 class="section-title">A full bench. <span class="italic">Built around you.</span></h2>
    <p style="color: var(--slate); font-size: 1.1rem; line-height: 1.65; margin: 1rem 0 2.5rem;">
      Real estate touches dozens of specialists — lenders, inspectors, title officers, attorneys,
      contractors, stagers, photographers. Our team orchestrates all of them so you don't have to.
    </p>
    <a href="/#team" class="btn btn--primary">Meet the Team</a>
  </div>
</section>
"""

# ======================================================================
# HOME VALUE (lead magnet)
# ======================================================================
home_value_body = """
<section class="page-lead">
  <div class="page-lead__inner">
    <p class="eyebrow page-lead__eyebrow">Complimentary &amp; No Obligation</p>
    <h1 class="page-lead__title">
      Real local home valuation. <span class="italic">Not a Zestimate.</span>
    </h1>
    <p class="page-lead__lede">
      Not an algorithm&rsquo;s guess. A real local valuation built from actual
      comparable sales and the market your street is in right now &mdash;
      prepared by the team, usually within one business day.
    </p>
    <p class="page-lead__lede"><a href="/sell.html#sell-my-house">Selling in York, PA</a> — how listing compares with a cash offer.</p>
    <p class="page-lead__lede">Seller guides: <a href="/york-county-expired-listing-guide.html">Expired or withdrawn listings</a> · <a href="/york-county-inherited-estate-home-guide.html">Inherited &amp; estate homes</a>.</p>
  </div>
</section>

<section class="section" id="request">
  <div class="section__inner">
    <div class="two-col">
      <div>
        <p class="eyebrow">How it works</p>
        <h2 class="section-title">Three steps. <span class="italic">One business day.</span></h2>
        <ul class="feature-list" style="margin-top: 2rem;">
          <li><div class="ico">1</div><div>
            <h3>Tell us the address</h3>
            <p>Share the property, school district, and how soon you might sell. The form takes about a minute.</p>
          </div></li>
          <li><div class="ico">2</div><div>
            <h3>We run the real analysis</h3>
            <p>Recent settled sales, active competition, condition and street-level factors an algorithm can&rsquo;t see.</p>
          </div></li>
          <li><div class="ico">3</div><div>
            <h3>You get a straight answer</h3>
            <p>A realistic range and what it means &mdash; whether you&rsquo;re selling this spring or just keeping score.</p>
          </div></li>
        </ul>
      </div>
      <form class="contact__form lead-form" method="POST" action="https://formsubmit.co/yourrealtoradamd@gmail.com" data-lead-type="seller_valuation" id="valuation">
        <input type="hidden" name="_subject" value="Home Value Request from adamdruckgroup.com" />
        <input type="hidden" name="_template" value="table" />
        <input type="hidden" name="_captcha" value="false" />
        <input type="hidden" name="_next" value="https://adamdruckgroup.com/thank-you.html" />
        <input type="hidden" name="type" value="seller_valuation" />
        <p class="contact__form-honeypot" aria-hidden="true">
          <label>Don&rsquo;t fill this out if you&rsquo;re human: <input name="_honey" tabindex="-1" autocomplete="off" /></label>
        </p>
        <label class="contact__form-full">
          <span>Property address</span>
          <input type="text" name="address" placeholder="123 Main St, York PA 17402" required />
        </label>
        <label class="contact__form-full">
          <span>School district / area</span>
          <select name="schoolDistrict" required>
            <option value="">Select a district or area</option>
            <option>York Suburban</option>
            <option>Dallastown</option>
            <option>Red Lion</option>
            <option>Spring Grove</option>
            <option>Central York</option>
            <option>Northeastern</option>
            <option>West York</option>
            <option>Dover</option>
            <option>Other</option>
          </select>
        </label>
        <label class="contact__form-full">
          <span>Selling timeline</span>
          <select name="timeline" required>
            <option>ASAP / 0-3 months</option>
            <option>3-6 months</option>
            <option>6-12 months</option>
            <option>Just curious</option>
          </select>
        </label>
        <label class="contact__form-full">
          <span>Full name</span>
          <input type="text" name="name" autocomplete="name" required />
        </label>
        <label>
          <span>Email</span>
          <input type="email" name="email" required />
        </label>
        <label>
          <span>Phone</span>
          <input type="tel" name="phone" required />
        </label>
        <label class="contact__form-full">
          <span>Property notes (optional)</span>
          <textarea name="notes" rows="3" placeholder="Condition, updates, or timing notes"></textarea>
        </label>
        <button type="submit" class="btn btn--primary contact__form-full">Get My Home&rsquo;s Value</button>
        <p class="lead-status contact__form-full" data-lead-status hidden></p>
        <div class="lead-success" data-lead-success hidden>
          <h3>Request received.</h3>
          <p data-lead-success-copy></p>
        </div>
        <p class="contact__form-note contact__form-full">
          By submitting, you agree to be contacted by the Adam Druck Group. We never share your information.
        </p>
        <p class="contact__form-note contact__form-full">
          Prefer to speak with us or haven&rsquo;t heard back within one business day?
          <a href="tel:+17174872579">Call the Adam Druck Group</a> to confirm your request.
        </p>
      </form>
    </div>
  </div>
</section>
"""

privacy_body = """
<section class="page-lead">
  <div class="page-lead__inner">
    <p class="eyebrow page-lead__eyebrow">Privacy</p>
    <h1 class="page-lead__title">Privacy</h1>
    <p class="page-lead__lede">
      How this site uses the Meta Pixel and Google Analytics. Adam Druck Group at Coldwell Banker Realty,
      2451 Kingston Ct, York, PA 17402.
    </p>
  </div>
</section>
<section class="section">
  <div class="section__inner" style="max-width: 720px;">
    <h2 style="font-family: var(--serif); color: var(--ink); font-weight: 400; font-size: 1.8rem; margin: 0 0 0.8rem;">Advertising and the Meta Pixel</h2>
    <p style="color: var(--slate); font-size: 1.05rem; line-height: 1.75;">
      This site uses the Meta Pixel, a cookie from Meta, the company behind Facebook and Instagram.
      The pixel measures visits. It also lets the team show ads on Facebook and Instagram to people who have visited the site.
    </p>
    <p style="color: var(--slate); font-size: 1.05rem; line-height: 1.75;">
      The pixel is not given the name, email, phone number, or address you type into a form.
      When you open a listing card, the pixel may receive that listing&rsquo;s public address, status, and MLS number.
      A seller valuation or buyer-alert request is counted as a lead. That count does not include what you typed.
    </p>
    <p style="color: var(--slate); font-size: 1.05rem; line-height: 1.75;">
      You can review or opt out of ads from Meta in
      <a href="https://www.facebook.com/adpreferences" target="_blank" rel="noopener">Meta’s ad preferences</a>.
    </p>
    <h2 style="font-family: var(--serif); color: var(--ink); font-weight: 400; font-size: 1.8rem; margin: 2rem 0 0.8rem;">Google Analytics</h2>
    <p style="color: var(--slate); font-size: 1.05rem; line-height: 1.75;">
      This site also uses Google Analytics to count visits and see which pages people open.
      It is not given the name, email, phone number, or address you type into a form.
      A visit to the thank-you page is counted as a lead. That count does not include what you typed.
      Advertising and personalization signals are turned off.
    </p>
    <p style="color: var(--slate); font-size: 1.05rem; line-height: 1.75;">
      You can opt out of Google Analytics with the
      <a href="https://tools.google.com/dlpage/gaoptout" target="_blank" rel="noopener">Google Analytics opt-out add-on</a>.
    </p>
    <p style="color: var(--slate); font-size: 1.05rem; line-height: 1.75;">
      Pages on this site also load fonts from Google and a visit counter from GoatCounter. Those are separate from the Meta Pixel and Google Analytics.
    </p>
  </div>
</section>
"""

market_pulse_body = """
<section class="page-lead">
  <div class="page-lead__inner">
    <p class="eyebrow page-lead__eyebrow">York County Market Pulse</p>
    <h1 class="page-lead__title">
      Price drops, back-on-market homes, <span class="italic">and local counts.</span>
    </h1>
    <p class="page-lead__lede">
      York County market activity across 17402 and surrounding school districts,
      updated from recent MLS snapshots.
    </p>
    <div class="page-lead__cta">
      <a href="#alerts" class="btn btn--primary">Get buyer alerts</a>
      <a href="/home-value.html" class="btn btn--ghost">What&rsquo;s my home worth</a>
    </div>
  </div>
</section>

<section class="section" id="pulse" data-market-pulse>
  <div class="section__inner">
    <p class="eyebrow">School districts and 17402</p>
    <h2 class="section-title">York County <span class="italic">market pulse.</span></h2>
    <p class="pulse-updated" data-pulse-updated>Loading current listing counts.</p>
    <div class="pulse-grid" data-pulse-areas></div>
  </div>
</section>

<section class="section section--cream" id="alerts">
  <div class="section__inner">
    <div class="two-col">
      <div>
        <p class="eyebrow">Buyer alerts</p>
        <h2 class="section-title">York County price drops <span class="italic">and back-on-market homes.</span></h2>
        <p style="color: var(--slate); font-size: 1.05rem; line-height: 1.7; max-width: 55ch;">
          Ask for instant alerts on Coming Soon, price drops, and back-on-market homes
          in York and Central PA. Tell us the price range, school districts, and property type
          you want, and the Adam Druck Group will follow up.
        </p>
      </div>
      <form class="contact__form lead-form" method="POST" action="https://formsubmit.co/yourrealtoradamd@gmail.com" data-lead-type="buyer_alert">
        <input type="hidden" name="_subject" value="Buyer Alert Request from adamdruckgroup.com" />
        <input type="hidden" name="_template" value="table" />
        <input type="hidden" name="_captcha" value="false" />
        <input type="hidden" name="_next" value="https://adamdruckgroup.com/thank-you.html" />
        <input type="hidden" name="type" value="buyer_alert" />
        <p class="contact__form-honeypot" aria-hidden="true">
          <label>Don&rsquo;t fill this out if you&rsquo;re human: <input name="_honey" tabindex="-1" autocomplete="off" /></label>
        </p>
        <label class="contact__form-full">
          <span>Full name</span>
          <input type="text" name="name" autocomplete="name" required />
        </label>
        <label>
          <span>Email</span>
          <input type="email" name="email" required />
        </label>
        <label>
          <span>Phone</span>
          <input type="tel" name="phone" required />
        </label>
        <label class="contact__form-full">
          <span>Target price range</span>
          <select name="priceRange" required>
            <option value="">Select a range</option>
            <option>Under $250,000</option>
            <option>$250,000 – $350,000</option>
            <option>$350,000 – $500,000</option>
            <option>$500,000 – $750,000</option>
            <option>$750,000+</option>
          </select>
        </label>
        <fieldset class="contact__form-full" style="border:0; padding:0; margin:0;">
          <legend style="font-size:0.75rem; font-weight:600; letter-spacing:0.1em; text-transform:uppercase; color:var(--slate); margin-bottom:0.6rem;">Preferred school districts / areas</legend>
          <div class="form-checkgrid">
            <label><input type="checkbox" name="schoolDistricts" value="York Suburban" /> York Suburban</label>
            <label><input type="checkbox" name="schoolDistricts" value="Dallastown" /> Dallastown</label>
            <label><input type="checkbox" name="schoolDistricts" value="Red Lion" /> Red Lion</label>
            <label><input type="checkbox" name="schoolDistricts" value="Spring Grove" /> Spring Grove</label>
            <label><input type="checkbox" name="schoolDistricts" value="Central York" /> Central York</label>
            <label><input type="checkbox" name="schoolDistricts" value="Northeastern" /> Northeastern</label>
            <label><input type="checkbox" name="schoolDistricts" value="West York" /> West York</label>
            <label><input type="checkbox" name="schoolDistricts" value="Dover" /> Dover</label>
            <label><input type="checkbox" name="schoolDistricts" value="17402" /> 17402</label>
            <label><input type="checkbox" name="schoolDistricts" value="Other" /> Other</label>
          </div>
        </fieldset>
        <label class="contact__form-full">
          <span>Property type</span>
          <select name="propertyType" required>
            <option value="">Select a type</option>
            <option>Any</option>
            <option>Residential</option>
            <option>Townhouse</option>
            <option>Condo</option>
            <option>Multi-Family</option>
            <option>Land</option>
            <option>Commercial</option>
          </select>
        </label>
        <button type="submit" class="btn btn--primary contact__form-full">Send me alerts</button>
        <p class="lead-status contact__form-full" data-lead-status hidden></p>
        <div class="lead-success" data-lead-success hidden>
          <h3>You&rsquo;re on the list.</h3>
          <p data-lead-success-copy></p>
        </div>
        <p class="contact__form-note contact__form-full">
          By submitting, you agree to be contacted by the Adam Druck Group. We never share your information.
        </p>
      </form>
    </div>
  </div>
</section>
"""

pages = [
    ('home-value.html',  "What's My Home Worth in York, PA | Adam Druck Group", 'A real local home valuation for York County, PA — actual comparable sales, not an algorithm. Complimentary from the Adam Druck Group at Coldwell Banker Realty.', 'home-value.html', home_value_body, 'Home Value'),
    ('market-pulse.html', 'York County Market Pulse & Buyer Alerts | Adam Druck Group', 'York County, PA market activity for 17402 and nearby school districts, including Coming Soon homes, price drops, and back-on-market listings.', 'market-pulse.html', market_pulse_body, 'Market Pulse'),
    ('buy.html',         local_intent.BUY_TITLE, local_intent.BUY_DESC, 'buy.html', buy_body, 'Buy'),
    ('sell.html',        local_intent.SELL_TITLE, local_intent.SELL_DESC, 'sell.html', sell_body, 'Sell'),
    ('homes-for-sale-york-pa.html', local_intent.HOMES_TITLE, local_intent.HOMES_DESC, 'homes-for-sale-york-pa.html', local_intent.homes_body(), 'Homes for sale'),
    ('invest.html',      'Real Estate Investment Services | Adam Druck Group', 'York County investor specialist: flips, BRRRR, buy-and-hold, and 1031 strategy. Off-market deal flow, underwriting, and contractor network.', 'invest.html', invest_body, 'Invest'),
    ('communities.html', 'Communities We Serve: PA, MD & DE | Adam Druck Group', 'York County communities and tri-state neighborhoods — Spring Garden, Dover, Dallastown, Aberdeen, Bel Air, and more.', 'communities.html', communities_body, 'Communities'),
    ('insights.html',    'Market Insights & Reports | Adam Druck Group', 'York County market reports, investor playbooks, and buyer/seller guides from the Adam Druck Group at Coldwell Banker Realty.', 'insights.html', insights_body, 'Insights'),
    ('about.html',       local_intent.ABOUT_TITLE, local_intent.ABOUT_DESC, 'about.html', about_body, 'About'),
    ('privacy.html',     'Privacy | Adam Druck Group', 'How the Adam Druck Group site uses the Meta Pixel and Google Analytics to measure visits, without sending what you type into a form.', 'privacy.html', privacy_body, 'Privacy'),
]

LOCAL_FAQ = {
    'buy.html': local_intent.faq_jsonld(local_intent.BUY_FAQS),
    'sell.html': local_intent.faq_jsonld(local_intent.SELL_FAQS),
    'homes-for-sale-york-pa.html': local_intent.faq_jsonld(local_intent.BUY_FAQS),
}

for slug, title, desc, canonical, body, crumb in pages:
    html = shell(
        title, desc, canonical, body,
        LOCAL_FAQ.get(slug, ''),
        breadcrumbs=[
            ("Home", "https://adamdruckgroup.com/"),
            (crumb, f"https://adamdruckgroup.com/{canonical}"),
        ],
    )
    with open(os.path.join(OUT, slug), 'w') as f:
        f.write(html)
    print(f'✓ {slug} ({len(html):,} bytes)')
