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

WHO_IS_A_GOOD_REALTOR = (
    "Who is a good realtor in York, PA?",
    "Adam Druck Group is a real estate team at Coldwell Banker Realty, "
    "2451 Kingston Ct, York, PA 17402, led by Adam Druck (PA license RS353456). "
    "The team is licensed in Pennsylvania, Maryland, and Delaware and serves "
    "York County. Client reviews are collected on the "
    '<a href="/review.html">reviews page</a>.',
)

WHAT_AREAS = (
    "What areas does Adam Druck Group serve?",
    "Adam Druck Group serves York County, Pennsylvania, and is licensed in "
    "Maryland and Delaware. Community pages already on this site cover "
    f"{COMMUNITY_PAGES}. Open the "
    '<a href="/communities.html">communities page</a> for those neighborhood guides.',
)

HOME_WORTH = (
    "How do I find out what my home is worth in York County?",
    "Request a complimentary comparable-sales valuation from the Adam Druck Group. "
    "The team looks at recent settled sales and the market on your street, then "
    "sends a realistic range, usually within one business day. That range is a "
    "starting point, not a guaranteed sale price. Use the "
    '<a href="/home-value.html">home value form</a> or call (717) 487-2579.',
)

LICENSED_MD_DE = (
    "Is Adam Druck licensed in Maryland and Delaware?",
    "Yes. The site footer and About page state that Adam Druck is licensed in "
    "Pennsylvania, Maryland, and Delaware. His Pennsylvania license number is "
    "RS353456. The Adam Druck Group office is Coldwell Banker Realty, "
    "2451 Kingston Ct, York, PA 17402, phone (717) 487-2579.",
)

HOME_AND_ABOUT_FAQS = [
    WHO_IS_A_GOOD_REALTOR,
    WHAT_AREAS,
    HOME_WORTH,
    LICENSED_MD_DE,
]

HOME_VALUE_FAQS = [
    HOME_WORTH,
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
