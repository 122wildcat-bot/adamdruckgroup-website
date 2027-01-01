#!/usr/bin/env python3
"""Reusable shell for sub-pages. Produces a consistent header + footer."""
import html as html_lib
import json
import re

# ---------------------------------------------------------------------------
# Site-wide JSON-LD schema. Injected in <head> on every page.
# This is what unlocks Google rich-result eligibility (stars, org, contact).
# ---------------------------------------------------------------------------
JSONLD_ORGANIZATION = """
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "RealEstateAgent",
  "@id": "https://adamdruckgroup.com/#organization",
  "name": "Adam Druck Group",
  "alternateName": "Adam Druck Group at Coldwell Banker Realty",
  "url": "https://adamdruckgroup.com",
  "logo": "https://adamdruckgroup.com/images/brand/adg-transparent.png",
  "image": "https://adamdruckgroup.com/images/hero/york-hero.jpg",
  "description": "Top-producing real estate team at Coldwell Banker Realty serving York County, Pennsylvania and the surrounding tri-state region. 500+ transactions closed.",
  "telephone": "+1-717-487-2579",
  "email": "yourrealtoradamd@gmail.com",
  "priceRange": "$$-$$$$",
  "address": {
    "@type": "PostalAddress",
    "streetAddress": "2451 Kingston Ct",
    "addressLocality": "York",
    "addressRegion": "PA",
    "postalCode": "17402",
    "addressCountry": "US"
  },
  "geo": {
    "@type": "GeoCoordinates",
    "latitude": 39.9648,
    "longitude": -76.6851
  },
  "areaServed": [
    {"@type": "City", "name": "York, PA"},
    {"@type": "City", "name": "East York, PA"},
    {"@type": "City", "name": "West York, PA"},
    {"@type": "City", "name": "Dallastown, PA"},
    {"@type": "City", "name": "Red Lion, PA"},
    {"@type": "City", "name": "Dover, PA"},
    {"@type": "City", "name": "Hanover, PA"},
    {"@type": "City", "name": "Dillsburg, PA"},
    {"@type": "City", "name": "Spring Grove, PA"},
    {"@type": "City", "name": "Shrewsbury, PA"},
    {"@type": "City", "name": "New Freedom, PA"},
    {"@type": "City", "name": "Wrightsville, PA"},
    {"@type": "City", "name": "Harrisburg, PA"},
    {"@type": "State", "name": "Pennsylvania"},
    {"@type": "State", "name": "Maryland"},
    {"@type": "State", "name": "Delaware"}
  ],
  "founder": {
    "@id": "https://adamdruckgroup.com/team/adam-druck.html#person",
    "@type": "Person",
    "name": "Adam Druck",
    "url": "https://adamdruckgroup.com/team/adam-druck.html",
    "hasCredential": {
    "@type": "EducationalOccupationalCredential",
    "credentialCategory": "license",
    "recognizedBy": {
      "@type": "Organization",
      "name": "Pennsylvania Real Estate Commission"
    },
    "identifier": "RS353456"
  },
    "jobTitle": "Team Lead, REALTOR®",
    "worksFor": {
      "@type": "Organization",
      "name": "Coldwell Banker Realty"
    }
  },
  "knowsAbout": [
    "Buying a home in York County",
    "Selling a home in York County",
    "Home valuation",
    "York County real estate market",
    "Relocation"
  ],
  "parentOrganization": {
    "@type": "Organization",
    "name": "Coldwell Banker Realty",
    "url": "https://www.coldwellbankerhomes.com/pa/york/office/york/oid_5046/"
  },
  "sameAs": [
    "https://www.zillow.com/profile/adruck6",
    "https://www.realtor.com/realestateagents/62294176ff484fb0381df987",
    "https://www.homes.com/real-estate-agents/adam-druck/l2j0s8e/",
    "https://www.fastexpert.com/agents/adam-druck-95292/",
    "https://www.facebook.com/AdamDruckRealtor/",
    "https://www.instagram.com/adam_druck_realtor/",
    "https://www.linkedin.com/in/adam-druck-8637a41b5/",
    "https://www.coldwellbankerhomes.com/pa/york/team/adam-druck-team/tid_4202/",
    "https://www.coldwellbankerhomes.com/pa/york/agent/adam-druck/aid_295866/"
  ]
}
</script>
"""

JSONLD_WEBSITE = """
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "WebSite",
  "@id": "https://adamdruckgroup.com/#website",
  "url": "https://adamdruckgroup.com",
  "name": "Adam Druck Group",
  "publisher": {"@id": "https://adamdruckgroup.com/#organization"},
  "inLanguage": "en-US"
}
</script>
"""


# Housing special ad category: PageView and Lead only. No advanced matching
# and no form values. The loader also skips URLs that carry a private token
# or a client property address. Google Analytics uses the same gate. It does
# not strip other query strings, because the pixel does not either.
META_PIXEL = r"""<!-- Meta Pixel -->
<script>
(function () {
  var id = "332722294813343";
  var path = location.pathname || "";
  if (path === "/myhome.html" || path.indexOf("/cma/") === 0) return;
  var blocked = false;
  try {
    var denied = /^(email|e-mail|phone|tel|name|firstname|lastname|address|street|message|token|t)$/i;
    new URLSearchParams(location.search).forEach(function (value, key) {
      if (denied.test(key)) blocked = true;
    });
  } catch (err) {}
  if (blocked) return;
  !function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)};if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version="2.0";n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}(window,document,"script","https://connect.facebook.net/en_US/fbevents.js");
  fbq("set", "autoConfig", false, id);
  fbq("init", id);
  fbq("track", "PageView");
  if (/\/thank-you\.html$/.test(path)) {
    var already = false;
    try {
      already = sessionStorage.getItem("adgLeadTracked") === "1";
      sessionStorage.removeItem("adgLeadTracked");
    } catch (err) {}
    if (!already) fbq("track", "Lead");
  }
})();
</script>
<noscript><img height="1" width="1" style="display:none" alt="" referrerpolicy="no-referrer" src="https://www.facebook.com/tr?id=332722294813343&amp;ev=PageView&amp;noscript=1" /></noscript>
<!-- Google tag (gtag.js) -->
<script>
(function () {
  var id = "G-M1W19LSSBR";
  var path = location.pathname || "";
  if (path === "/myhome.html" || path.indexOf("/cma/") === 0) return;
  var blocked = false;
  try {
    var denied = /^(email|e-mail|phone|tel|name|firstname|lastname|address|street|message|token|t)$/i;
    new URLSearchParams(location.search).forEach(function (value, key) {
      if (denied.test(key)) blocked = true;
    });
  } catch (err) {}
  if (blocked) return;
  window.dataLayer = window.dataLayer || [];
  function gtag(){window.dataLayer.push(arguments);}
  window.gtag = gtag;
  gtag("js", new Date());
  gtag("config", id, {
    allow_google_signals: false,
    allow_ad_personalization_signals: false
  });
  var s = document.createElement("script");
  s.async = true;
  s.src = "https://www.googletagmanager.com/gtag/js?id=G-M1W19LSSBR";
  var n = document.getElementsByTagName("script")[0];
  n.parentNode.insertBefore(s, n);
  if (/\/thank-you\.html$/.test(path)) gtag("event", "generate_lead");
})();
</script>
"""


def jsonld_script(data):
    """Serialize a schema.org object as a JSON-LD script tag."""
    return (
        '<script type="application/ld+json">\n'
        + json.dumps(data, indent=2, ensure_ascii=False)
        + "\n</script>\n"
    )


def plain_text(value):
    """Visible text of a fragment, for JSON-LD that must match the page."""
    text = re.sub(r"<[^>]+>", "", value or "")
    return re.sub(r"\s+", " ", html_lib.unescape(text)).strip()


def faq_jsonld(pairs):
    """FAQPage for questions and answers that are rendered on the page."""
    entities = []
    for question, answer in pairs:
        q = plain_text(question)
        a = plain_text(answer)
        if not q or not a:
            continue
        entities.append({
            "@type": "Question",
            "name": q,
            "acceptedAnswer": {"@type": "Answer", "text": a},
        })
    return jsonld_script({
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": entities,
    })


def breadcrumb_jsonld(crumbs):
    """crumbs is a list of (name, absolute url), home first."""
    return jsonld_script({
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": index,
                "name": name,
                "item": url,
            }
            for index, (name, url) in enumerate(crumbs, start=1)
        ],
    })


def blog_posting_jsonld(headline, canonical, description=None, date_published=None, date_modified=None):
    """BlogPosting built from the article's own headline. Dates are omitted when unknown."""
    data = {
        "@context": "https://schema.org",
        "@type": "BlogPosting",
        "headline": headline,
        "author": {
            "@type": "Person",
            "name": "Adam Druck",
            "@id": "https://adamdruckgroup.com/team/adam-druck.html#person",
        },
        "publisher": {"@id": "https://adamdruckgroup.com/#organization"},
        "mainEntityOfPage": canonical,
        "image": "https://adamdruckgroup.com/images/hero/york-hero.jpg",
        "inLanguage": "en-US",
    }
    if description:
        data["description"] = description
    if date_published:
        data["datePublished"] = date_published
    if date_modified:
        data["dateModified"] = date_modified
    return jsonld_script(data)


def shell(title, description, canonical_slug, body_html, extra_head="", *, robots=None, breadcrumbs=None, og_type="website", og_image=None, og_image_width=None, og_image_height=None):
    canonical_url = f"https://adamdruckgroup.com/{canonical_slug}"
    og_image = og_image or "https://adamdruckgroup.com/images/hero/york-hero.jpg"
    # york-hero.jpg is 2560×1707. Do not advertise it as 1200×630.
    og_image_width = og_image_width or ("2560" if og_image.endswith("/images/hero/york-hero.jpg") else "")
    og_image_height = og_image_height or ("1707" if og_image.endswith("/images/hero/york-hero.jpg") else "")
    og_size = ""
    if og_image_width and og_image_height:
        og_size = (
            f'\n<meta property="og:image:width" content="{og_image_width}" />'
            f'\n<meta property="og:image:height" content="{og_image_height}" />'
        )
    robots_content = robots or "index, follow, max-image-preview:large"
    breadcrumb_block = breadcrumb_jsonld(breadcrumbs) if breadcrumbs else ""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{title}</title>
<meta name="description" content="{description}" />
<meta name="theme-color" content="#012169" />
<meta name="author" content="Adam Druck Group" />
<meta name="robots" content="{robots_content}" />
<meta name="google-site-verification" content="1WGCk5WyM1KNoxqdy_fbgdbiVcqvBEbPIqIQ0wHMTqg" />

<!-- Canonical -->
<link rel="canonical" href="{canonical_url}" />

<!-- Open Graph -->
<meta property="og:title" content="{title}" />
<meta property="og:description" content="{description}" />
<meta property="og:type" content="{og_type}" />
<meta property="og:url" content="{canonical_url}" />
<meta property="og:image" content="{og_image}" />{og_size}
<meta property="og:site_name" content="Adam Druck Group" />
<meta property="og:locale" content="en_US" />

<!-- Twitter Card -->
<meta name="twitter:card" content="summary_large_image" />
<meta name="twitter:title" content="{title}" />
<meta name="twitter:description" content="{description}" />
<meta name="twitter:image" content="{og_image}" />

<!-- Fonts: Fraunces (serif display) + Inter (sans body) -->
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link rel="preconnect" href="https://www.googletagmanager.com" />
<link rel="preconnect" href="https://connect.facebook.net" />
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,300;9..144,400;9..144,500;9..144,600&family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet" />

<link rel="stylesheet" href="/styles.css" />
<link rel="icon" type="image/svg+xml" href="/favicon.svg" />

<!-- Structured data (site-wide organization + website) -->
{JSONLD_ORGANIZATION}
{JSONLD_WEBSITE}
{breadcrumb_block}
{extra_head}
{META_PIXEL}
</head>
<body class="subpage">

<!-- ========== NAVIGATION ========== -->
<header class="nav is-scrolled" id="nav">
  <div class="nav__inner">
    <a href="/" class="nav__logo" aria-label="Adam Druck Group — Home">
      <svg class="nav__logo-mark" viewBox="0 0 120 44" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
        <text x="0" y="30" font-family="Inter, system-ui, sans-serif" font-weight="700" font-size="28" fill="#012169">A</text>
        <text x="34" y="30" font-family="Inter, system-ui, sans-serif" font-weight="700" font-size="28" fill="#012169">D</text>
        <text x="69" y="30" font-family="Inter, system-ui, sans-serif" font-weight="700" font-size="28.5" fill="#418FDE">G</text>
        <line x1="0" y1="38" x2="103" y2="38" stroke="#012169" stroke-width="1.5"/>
      </svg>
      <span class="nav__logo-text">
        <span class="nav__logo-name">Adam Druck Group</span>
        <span class="nav__logo-sub">Coldwell Banker Realty</span>
      </span>
    </a>
    <nav class="nav__links" aria-label="Primary">
      <a href="/buy.html">Buy</a>
      <a href="/sell.html">Sell</a>
      <a href="/invest.html">Invest</a>
      <a href="/communities.html">Communities</a>
      <a href="/home-value.html">Home Value</a>
      <a href="/market-pulse.html">Market Pulse</a>
      <a href="/insights.html">Insights</a>
      <a href="/about.html">About</a>
      <a href="/contact.html">Contact</a>
      <a href="https://adamdruck.sites.cbmoxi.com/search" class="nav__cta" target="_blank" rel="noopener">Search Homes</a>
    </nav>
    <button class="nav__toggle" id="navToggle" aria-label="Open menu" aria-expanded="false">
      <span></span><span></span><span></span>
    </button>
  </div>
</header>

{body_html}

<!-- ========== FOOTER ========== -->
<footer class="footer">
  <div class="footer__inner">
    <div class="footer__col footer__col--brand">
      <svg class="footer__logo" viewBox="0 0 120 44" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
        <text x="0" y="30" font-family="Inter, system-ui, sans-serif" font-weight="700" font-size="28" fill="#FDFCF8">A</text>
        <text x="34" y="30" font-family="Inter, system-ui, sans-serif" font-weight="700" font-size="28" fill="#FDFCF8">D</text>
        <text x="69" y="30" font-family="Inter, system-ui, sans-serif" font-weight="700" font-size="28.5" fill="#418FDE">G</text>
        <line x1="0" y1="38" x2="103" y2="38" stroke="#FDFCF8" stroke-width="1.5"/>
      </svg>
      <p class="footer__tagline">A different standard of real estate.<br/>York County, Pennsylvania and beyond.</p>
    </div>

    <div class="footer__col">
      <p class="footer__head">Contact</p>
      <p><a href="tel:+17174872579">(717) 487-2579</a></p>
      <p><a href="mailto:yourrealtoradamd@gmail.com">yourrealtoradamd@gmail.com</a></p>
      <p>2451 Kingston Ct<br/>York, PA 17402</p>
    </div>

    <div class="footer__col">
      <p class="footer__head">Explore</p>
      <p><a href="/buy.html">Buy</a></p>
      <p><a href="/sell.html">Sell</a></p>
      <p><a href="/invest.html">Invest</a></p>
      <p><a href="/communities.html">Communities</a></p>
      <p><a href="/insights.html">Insights</a></p>
      <p><a href="/home-value.html">Home Value</a></p>
      <p><a href="/market-pulse.html">Market Pulse</a></p>
      <p><a href="/about.html">About</a></p>
      <p><a href="/review.html">Leave a Review</a></p>
      <p><a href="https://adamdruck.sites.cbmoxi.com/search" target="_blank" rel="noopener">Search Homes</a></p>
    </div>

    <div class="footer__col">
      <p class="footer__head">Find Us</p>
      <p><a href="https://www.zillow.com/profile/adruck6" target="_blank" rel="noopener">Zillow</a></p>
      <p><a href="https://www.realtor.com/realestateagents/62294176ff484fb0381df987" target="_blank" rel="noopener">Realtor.com</a></p>
      <p><a href="https://www.homes.com/real-estate-agents/adam-druck/l2j0s8e/" target="_blank" rel="noopener">Homes.com</a></p>
      <p><a href="https://www.facebook.com/AdamDruckRealtor/" target="_blank" rel="noopener">Facebook</a></p>
      <p><a href="https://www.instagram.com/adam_druck_realtor/" target="_blank" rel="noopener">Instagram</a></p>
      <p><a href="https://www.linkedin.com/in/adam-druck-8637a41b5/" target="_blank" rel="noopener">LinkedIn</a></p>
    </div>

    <div class="footer__col footer__col--compliance">
      <p class="footer__head">Compliance</p>
      <p>Adam Druck · PA License RS353456</p>
      <p>Licensed in PA, MD &amp; DE</p>
      <p class="footer__eho" aria-label="Equal Housing Opportunity">
        <svg width="22" height="22" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5">
          <path d="M3 11l9-7 9 7v9a1 1 0 01-1 1h-5v-6h-6v6H4a1 1 0 01-1-1v-9z"/>
          <line x1="3" y1="11" x2="21" y2="11"/>
          <line x1="12" y1="4" x2="12" y2="11"/>
        </svg>
        Equal Housing Opportunity
      </p>
    </div>
  </div>

  <div class="footer__legal">
    <p>© <span id="year"></span> Adam Druck Group. All rights reserved. <a href="/privacy.html">Privacy</a></p>
    <p>
      Adam Druck is a licensed real estate agent affiliated with Coldwell Banker Realty.
      Coldwell Banker Realty fully supports the principles of the Fair Housing Act and the
      Equal Opportunity Act. Each office is independently owned and operated. REALTOR® and
      the REALTOR® logo are registered trademarks of the National Association of REALTORS®.
    </p>
  </div>
</footer>

<script src="/site-config.js" defer></script>
<script src="/lead-capture.js?v=20261230a" defer></script>
<script src="/script.js?v=20261229c" defer></script>
<!-- Privacy-friendly analytics (GoatCounter). Claim the site code
     'adamdruckgroup' at goatcounter.com to activate; harmless no-op until then. -->
<script data-goatcounter="https://adamdruckgroup.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
</body>
</html>
"""
