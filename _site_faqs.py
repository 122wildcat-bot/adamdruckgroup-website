#!/usr/bin/env python3
"""Visible FAQ copy for pages that previously had none.

Answers use only facts already published on adamdruckgroup.com.
FAQPage JSON-LD is built from the same pairs so the markup matches the page.
"""
from __future__ import annotations

import html as html_lib
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_shell_spec = importlib.util.spec_from_file_location(
    "shell_mod", os.path.join(HERE, "_page-shell.py")
)
_shell = importlib.util.module_from_spec(_shell_spec)
_shell_spec.loader.exec_module(_shell)
faq_jsonld = _shell.faq_jsonld
plain_text = _shell.plain_text

# Community names that already have pages on this site.
COMMUNITY_PAGES = (
    "York, East York and 17402, 17403, 17404, 17406, 17407, 17408, "
    "Dallastown, Red Lion, Hanover, Dover, Etters, Felton, Manchester, "
    "Mount Wolf, York Haven, New Freedom, Stewartstown, Airville, "
    "Wrightsville, Yoe, Dillsburg, and Harrisburg"
)

WHO_IS_A_REALTOR = (
    "Who is a realtor in York, PA?",
    "Adam Druck is a York, PA realtor and team lead of Adam Druck Group at "
    "Coldwell Banker Realty, 2451 Kingston Ct, York, PA 17402, with Pennsylvania "
    "license RS353456. The team helps buyers and sellers across York County, "
    "and you can call (717) 487-2579.",
)

WORKS_IN_17402 = (
    "Do you work in 17402 / East York?",
    "Yes. Adam Druck Group works with buyers and sellers in East York and ZIP "
    "17402 from the office at 2451 Kingston Ct, York, PA 17402. Read the "
    '<a href="/communities/east-york.html">East York and 17402 community page</a>, '
    "or call (717) 487-2579 to talk with the York, PA team.",
)

WHO_TO_HIRE = (
    "Who should I hire to sell my house in York County?",
    "Hire a licensed listing agent who prices from comparable sales, prepares "
    "and markets the home, and can compare a listing with a cash offer. "
    "Adam Druck Group at Coldwell Banker Realty in York, PA does that work for "
    'York County sellers; start on the <a href="/sell.html">sell page</a> or '
    "call (717) 487-2579.",
)

WHAT_AREAS = (
    "What areas do you serve?",
    "Adam Druck Group serves York County from York, PA, and is licensed in "
    "Maryland and Delaware. Community pages cover "
    f"{COMMUNITY_PAGES}.",
)

HOME_WORTH = (
    "How do I get a home value?",
    "Use the <a href=\"/home-value.html\">home value form</a> or call (717) 487-2579, "
    "and Adam Druck Group will prepare a complimentary comparable-sales valuation "
    "for the property. The team usually sends a realistic range within one "
    "business day, and that range is a starting point, not a guaranteed sale price.",
)

HOME_VALUE_WORTH = (
    "How do I find out what my home is worth in York County?",
    "Request a complimentary comparable-sales valuation from the Adam Druck Group. "
    "The team looks at recent settled sales and the market on your street, then "
    "sends a realistic range, usually within one business day. That range is a "
    "starting point, not a guaranteed sale price. Use the "
    '<a href="/home-value.html">home value form</a> or call (717) 487-2579.',
)

LICENSED_MD_DE = (
    "Is Adam Druck licensed in Maryland and Delaware?",
    "Yes. Adam Druck is licensed in Pennsylvania, Maryland, and Delaware, and "
    "his Pennsylvania license number is RS353456. The Adam Druck Group office is "
    "Coldwell Banker Realty, 2451 Kingston Ct, York, PA 17402, and the main office "
    "phone is (717) 487-2579.",
)

HOME_AND_ABOUT_FAQS = [
    WHO_IS_A_REALTOR,
    WORKS_IN_17402,
    WHO_TO_HIRE,
    HOME_WORTH,
    WHAT_AREAS,
    LICENSED_MD_DE,
]

HOME_VALUE_FAQS = [
    HOME_VALUE_WORTH,
    (
        "Is this a Zestimate or an online home-value estimate?",
        "No. The home-value page offers a real local valuation built from actual "
        "comparable sales and the market your street is in right now. It is not "
        "an algorithm's guess. The team prepares the range, usually within one "
        "business day, and the request is complimentary and with no obligation.",
    ),
    (
        "What do I need to send for a York County home valuation?",
        "Share the property address, the school district or area, and how soon "
        "you might sell. Optional notes can cover condition or updates. The form "
        "asks for your name, email, and phone so the team can send the range. "
        "You can also call (717) 487-2579 if you prefer to speak with the team.",
    ),
    (
        "Do I have to list my home after I request a valuation?",
        "No. The valuation is complimentary and with no obligation. The range is "
        "a starting point, not a guaranteed sale price. If you later want to "
        "compare listing the home with a cash offer, that conversation can wait "
        "until you have the numbers. Call (717) 487-2579 with questions.",
    ),
]

CONTACT_FAQS = [
    (
        "How do I contact Adam Druck Group?",
        "Call (717) 487-2579, email yourrealtoradamd@gmail.com, or send the "
        "message form on this page. The office is Adam Druck Group, Coldwell "
        "Banker Realty, 2451 Kingston Ct, York, PA 17402. You can also start "
        "with Adam Druck or any agent listed on this contact page.",
    ),
    (
        "Where is the Adam Druck Group office?",
        "The office is Adam Druck Group at Coldwell Banker Realty, "
        "2451 Kingston Ct, York, PA 17402. The main phone is (717) 487-2579. "
        "The team serves York County, Pennsylvania, and is licensed in Maryland "
        "and Delaware. Most meetings happen at the property, over coffee, or by video.",
    ),
    (
        "How quickly will someone get back to me?",
        "The contact page says the team will get back to you, usually within one "
        "business day. If something is time-sensitive, call (717) 487-2579. "
        "A valuation request uses the same one-business-day timing. Adam Druck "
        "reviews inquiries for the team at Coldwell Banker Realty in York, PA.",
    ),
    LICENSED_MD_DE,
]


def render_faq_section(pairs, heading_html, *, cream=True):
    """Match the existing seller-guide FAQ block."""
    items = []
    for question, answer in pairs:
        items.append(
            "      <details>\n"
            f"        <summary>{question}</summary>\n"
            f"        <p>{answer}</p>\n"
            "      </details>"
        )
    cream_class = " section--cream" if cream else ""
    return (
        f'<section class="section{cream_class}" id="faq">\n'
        '  <div class="section__inner" style="max-width: 820px;">\n'
        '    <p class="eyebrow">Common Questions</p>\n'
        f'    <h2 class="section-title" style="margin-bottom: 1.75rem;">{heading_html}</h2>\n'
        '    <div class="faq">\n'
        + "\n".join(items)
        + "\n    </div>\n"
        "  </div>\n"
        "</section>\n"
    )


def faq_plain_pairs(pairs):
    """Question/answer text as a reader sees it, for JSON-LD matching."""
    return [(plain_text(question), plain_text(answer)) for question, answer in pairs]


def word_count(text):
    return len(plain_text(text).split())


def assert_answer_lengths(pairs, *, minimum=40, maximum=60):
    problems = []
    for question, answer in pairs:
        count = word_count(answer)
        if count < minimum or count > maximum:
            problems.append(f"{plain_text(question)!r} has {count} words")
    if problems:
        raise ValueError("FAQ answers must be 40-60 words: " + "; ".join(problems))


def escape_text(value):
    return html_lib.escape(value, quote=False)


def patch_index_faqs(path):
    """Keep the homepage FAQ section and FAQPage JSON-LD in sync with about."""
    import re

    with open(path, encoding="utf-8") as handle:
        html = handle.read()
    faq_html = render_faq_section(
        HOME_AND_ABOUT_FAQS,
        'York, PA realtor <span class="italic">FAQ.</span>',
    ).strip()
    faq_ld = faq_jsonld(faq_plain_pairs(HOME_AND_ABOUT_FAQS)).strip()
    html, section_count = re.subn(
        r'<section class="section section--cream" id="faq">.*?</section>',
        faq_html,
        html,
        count=1,
        flags=re.S,
    )
    html, ld_count = re.subn(
        r'<script type="application/ld\+json">\s*\{\s*"@context": "https://schema.org",\s*"@type": "FAQPage".*?</script>',
        faq_ld,
        html,
        count=1,
        flags=re.S,
    )
    if section_count != 1 or ld_count != 1:
        raise RuntimeError(
            f"homepage FAQ patch failed: section={section_count} jsonld={ld_count}"
        )
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(html)
