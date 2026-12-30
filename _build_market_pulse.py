#!/usr/bin/env python3
"""Write Market Pulse figures into static HTML from market-pulse.json.

Crawlers that do not run JavaScript still see the current area counts.
lead-capture.js keeps the live card refresh for visitors.
"""
from __future__ import annotations

import html as html_lib
import json
import os
import re
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
PULSE_PATH = os.path.join(HERE, "market-pulse.json")
INDEX_PATH = os.path.join(HERE, "index.html")
PULSE_PAGE_PATH = os.path.join(HERE, "market-pulse.html")
LLMS_PATH = os.path.join(HERE, "llms.txt")
SITEMAP_PATH = os.path.join(HERE, "sitemap.xml")

TABLE_COLUMNS = (
    ("label", "Area"),
    ("activeCount", "Active"),
    ("comingSoonCount", "Coming soon"),
    ("pendingCount", "Pending"),
    ("priceDropCount", "Price drops"),
    ("backOnMarketCount", "Back on market"),
    ("medianListPrice", "Median list price"),
    ("medianDaysOnMarket", "Median days on market"),
)


def load_pulse():
    with open(PULSE_PATH, encoding="utf-8") as handle:
        pulse = json.load(handle)
    if not isinstance(pulse, dict):
        raise ValueError("market-pulse.json must be an object")
    return pulse


def _dash(value):
    return "—" if value is None or value == "" else value


def format_money(value):
    if value is None or value == "":
        return "—"
    number = float(value)
    return f"${number:,.0f}"


def format_days(value):
    if value is None or value == "":
        return "—"
    number = float(value)
    rounded = round(number * 10) / 10
    if rounded == int(rounded):
        label = str(int(rounded))
    else:
        label = f"{rounded:.1f}"
    unit = "day" if rounded == 1 else "days"
    return f"{label} {unit}"


def format_count(value):
    if value is None or value == "":
        return "—"
    return str(int(value) if float(value) == int(value) else value)


def area_by_id(pulse, area_id):
    for area in pulse.get("areas") or []:
        if area.get("id") == area_id:
            return area
    return None


def updated_line(pulse):
    updated = pulse.get("updated") or ""
    source = pulse.get("source") or ""
    if updated and source:
        return f"Updated {updated} · Source: {source}"
    if updated:
        return f"Updated {updated}"
    if source:
        return f"Source: {source}"
    return "York County market activity across 17402 and surrounding school districts."


def summary_paragraph(pulse):
    zip_area = area_by_id(pulse, "17402")
    updated = pulse.get("updated")
    if not zip_area or not updated:
        return ""
    parts = [f"As of {html_lib.escape(str(updated))}, ZIP 17402"]
    facts = []
    if zip_area.get("activeCount") is not None:
        facts.append(f"had {format_count(zip_area['activeCount'])} active listings")
    if zip_area.get("medianListPrice") is not None:
        facts.append(f"a median list price of {format_money(zip_area['medianListPrice'])}")
    if zip_area.get("medianDaysOnMarket") is not None:
        facts.append(f"a median {format_days(zip_area['medianDaysOnMarket'])} on market")
    if not facts:
        return ""
    if len(facts) == 1:
        sentence = f"{parts[0]} {facts[0]}."
    elif len(facts) == 2:
        sentence = f"{parts[0]} {facts[0]} and {facts[1]}."
    else:
        sentence = f"{parts[0]} {facts[0]}, {facts[1]}, and {facts[2]}."
    source = pulse.get("source")
    if source:
        sentence += f" Source: {html_lib.escape(str(source))}."
    return sentence


def render_table(pulse):
    areas = pulse.get("areas") or []
    if not areas:
        return '<p class="pulse-empty">Area figures will appear here when market-pulse.json includes them.</p>'
    head = "".join(
        f'<th scope="col">{html_lib.escape(label)}</th>' for _key, label in TABLE_COLUMNS
    )
    rows = []
    for area in areas:
        cells = []
        for key, _label in TABLE_COLUMNS:
            if key == "label":
                value = area.get("label") or area.get("id") or "Area"
                cells.append(f'<th scope="row">{html_lib.escape(str(value))}</th>')
            elif key == "medianListPrice":
                cells.append(f"<td>{html_lib.escape(format_money(area.get(key)))}</td>")
            elif key == "medianDaysOnMarket":
                cells.append(f"<td>{html_lib.escape(format_days(area.get(key)))}</td>")
            else:
                cells.append(f"<td>{html_lib.escape(str(_dash(format_count(area.get(key)) if area.get(key) is not None else None)))}</td>")
        rows.append("<tr>" + "".join(cells) + "</tr>")
    caption = html_lib.escape(updated_line(pulse))
    return (
        '<div class="pulse-table-wrap">'
        '<table class="pulse-table">'
        f"<caption>{caption}</caption>"
        f"<thead><tr>{head}</tr></thead>"
        f"<tbody>{''.join(rows)}</tbody>"
        "</table></div>"
    )


def dataset_jsonld(pulse):
    updated = pulse.get("updated") or date.today().isoformat()
    description = summary_paragraph(pulse) or (
        "York County market activity across 17402 and surrounding school districts."
    )
    # JSON-LD description should be plain text.
    description = re.sub(r"<[^>]+>", "", description)
    payload = {
        "@context": "https://schema.org",
        "@type": "Dataset",
        "name": "York County Market Pulse",
        "description": description,
        "creator": {"@id": "https://adamdruckgroup.com/#organization"},
        "dateModified": updated,
        "url": "https://adamdruckgroup.com/market-pulse.html",
    }
    return (
        '<script type="application/ld+json" data-pulse-dataset>\n'
        + json.dumps(payload, indent=2, ensure_ascii=False)
        + "\n</script>"
    )


def market_pulse_faqs(pulse):
    zip_area = area_by_id(pulse, "17402") or {}
    dalla = area_by_id(pulse, "dallastown") or {}
    updated = pulse.get("updated") or "the latest snapshot"
    source = pulse.get("source") or "the Market Pulse export"
    zip_price = format_money(zip_area.get("medianListPrice"))
    zip_active = format_count(zip_area.get("activeCount")) if zip_area.get("activeCount") is not None else "—"
    zip_dom = format_days(zip_area.get("medianDaysOnMarket"))
    dalla_dom = format_days(dalla.get("medianDaysOnMarket"))
    dalla_active = format_count(dalla.get("activeCount")) if dalla.get("activeCount") is not None else "—"
    dalla_price = format_money(dalla.get("medianListPrice"))
    faqs = []
    if zip_area.get("medianListPrice") is not None:
        faqs.append((
            "What is the median list price in 17402?",
            f"As of {updated}, ZIP 17402 had a median list price of {zip_price} "
            f"in the Market Pulse snapshot. The same snapshot lists {zip_active} active "
            f"listings and a median {zip_dom} on market. Source: {source}. "
            "These figures describe current listings, not a guaranteed sale price.",
        ))
    if dalla.get("medianDaysOnMarket") is not None:
        faqs.append((
            "How long are homes taking to sell in Dallastown?",
            f"As of {updated}, the Dallastown Market Pulse snapshot shows a median "
            f"{dalla_dom} on market. That is the median days-on-market figure in this "
            f"export, not a promise of how quickly one home will sell. The same snapshot "
            f"lists {dalla_active} active listings and a median list price of {dalla_price}. "
            f"Source: {source}.",
        ))
    return faqs


def llms_pulse_line(pulse):
    zip_area = area_by_id(pulse, "17402") or {}
    updated = pulse.get("updated")
    source = pulse.get("source")
    if not updated or zip_area.get("medianListPrice") is None:
        return ""
    bits = [
        f"As of {updated}, ZIP 17402 had {format_count(zip_area.get('activeCount'))} active listings",
        f"a median list price of {format_money(zip_area.get('medianListPrice'))}",
        f"and a median {format_days(zip_area.get('medianDaysOnMarket'))} on market",
    ]
    line = ", ".join(bits) + "."
    if source:
        line += f" Source: {source}."
    return line


def _replace_once(text, pattern, replacement, label):
    updated, count = re.subn(pattern, replacement, text, count=1, flags=re.S)
    if count != 1:
        raise RuntimeError(f"Could not update {label}")
    return updated


def patch_pulse_hosts(html, pulse):
    html = _replace_once(
        html,
        r'(<p class="pulse-updated" data-pulse-updated>)(.*?)(</p>)',
        r"\1" + html_lib.escape(updated_line(pulse)) + r"\3",
        "data-pulse-updated",
    )
    summary = summary_paragraph(pulse)
    summary_html = (
        f'<p class="pulse-summary" data-pulse-summary>{summary}</p>' if summary else ""
    )
    if "data-pulse-summary" in html:
        html = _replace_once(
            html,
            r'<p class="pulse-summary" data-pulse-summary>.*?</p>',
            summary_html,
            "data-pulse-summary",
        )
    else:
        html = _replace_once(
            html,
            r'(<p class="pulse-updated" data-pulse-updated>.*?</p>)',
            r"\1\n    " + summary_html,
            "insert data-pulse-summary",
        )
    html = _replace_once(
        html,
        r'(<div class="pulse-grid" data-pulse-areas>)(.*?)(</div>\s*(?:<p style="margin: 1.75rem 0 0;">|</div>\s*</section>))',
        r"\1\n      " + render_table(pulse) + r"\n    \3",
        "data-pulse-areas",
    )
    return html


def patch_market_pulse_page(html, pulse, faq_html, faq_ld):
    html = patch_pulse_hosts(html, pulse)
    dataset = dataset_jsonld(pulse)
    if "data-pulse-dataset" in html:
        html = _replace_once(
            html,
            r'<script type="application/ld\+json" data-pulse-dataset>.*?</script>',
            dataset,
            "dataset json-ld",
        )
    else:
        html = html.replace(
            "<!-- Meta Pixel -->",
            dataset + "\n\n<!-- Meta Pixel -->",
            1,
        )
    if 'id="faq"' in html:
        html = _replace_once(
            html,
            r'<section class="section section--cream" id="faq">.*?</section>',
            faq_html.strip(),
            "market pulse faq",
        )
    else:
        html = html.replace(
            "<!-- ========== FOOTER ========== -->",
            faq_html + "\n<!-- ========== FOOTER ========== -->",
            1,
        )
    if '"@type": "FAQPage"' in html:
        html = _replace_once(
            html,
            r'<script type="application/ld\+json">\s*\{\s*"@context": "https://schema.org",\s*"@type": "FAQPage".*?</script>',
            faq_ld.strip(),
            "market pulse faq json-ld",
        )
    else:
        html = html.replace(dataset, dataset + "\n" + faq_ld.strip(), 1)
    return html


def patch_index(html, pulse):
    return patch_pulse_hosts(html, pulse)


def patch_llms(text, pulse):
    facts = llms_pulse_line(pulse)
    today = date.today().isoformat()
    if re.search(r"^Last updated: ", text, flags=re.M):
        text = re.sub(r"^Last updated: .*$", f"Last updated: {today}", text, count=1, flags=re.M)
    else:
        text = text.replace(
            "# Adam Druck Group\n",
            f"# Adam Druck Group\n\nLast updated: {today}\n",
            1,
        )
    marker = "- [York County Market Pulse](https://adamdruckgroup.com/market-pulse.html):"
    if facts:
        replacement = (
            "- [York County Market Pulse](https://adamdruckgroup.com/market-pulse.html): "
            "Area market counts for 17402 and surrounding school districts. "
            + facts
        )
        text = re.sub(
            r"- \[York County Market Pulse\]\(https://adamdruckgroup.com/market-pulse.html\): .*",
            replacement,
            text,
            count=1,
        )
    if "team/adam-druck.html" not in text:
        text = text.replace(
            "- [Team](https://adamdruckgroup.com/team/)\n",
            "- [Team](https://adamdruckgroup.com/team/)\n"
            "- [Adam Druck](https://adamdruckgroup.com/team/adam-druck.html)\n",
            1,
        )
    if "/review.html" not in text:
        text = text.replace(
            "- [Contact](https://adamdruckgroup.com/contact.html)\n",
            "- [Contact](https://adamdruckgroup.com/contact.html)\n"
            "- [Leave a review](https://adamdruckgroup.com/review.html)\n",
            1,
        )
    text = text.replace(
        "The site states that he has closed 500+ transactions.",
        "The team reports 500+ transactions closed.",
    )
    return text


def patch_sitemap(pulse):
    updated = pulse.get("updated")
    if not updated or not os.path.isfile(SITEMAP_PATH):
        return
    with open(SITEMAP_PATH, encoding="utf-8") as handle:
        xml = handle.read()
    xml = re.sub(
        r"(<loc>https://adamdruckgroup.com/market-pulse.html</loc>\s*<lastmod>)[^<]+",
        r"\g<1>" + str(updated),
        xml,
        count=1,
    )
    with open(SITEMAP_PATH, "w", encoding="utf-8") as handle:
        handle.write(xml)


def build():
    pulse = load_pulse()
    import _site_faqs as faqs

    pairs = market_pulse_faqs(pulse)
    faqs.assert_answer_lengths(pairs)
    faq_html = faqs.render_faq_section(
        pairs, 'Market Pulse <span class="italic">FAQ.</span>'
    )
    faq_ld = faqs.faq_jsonld(faqs.faq_plain_pairs(pairs))

    with open(PULSE_PAGE_PATH, encoding="utf-8") as handle:
        page = handle.read()
    page = patch_market_pulse_page(page, pulse, faq_html, faq_ld)
    with open(PULSE_PAGE_PATH, "w", encoding="utf-8") as handle:
        handle.write(page)

    with open(INDEX_PATH, encoding="utf-8") as handle:
        index = handle.read()
    index = patch_index(index, pulse)
    with open(INDEX_PATH, "w", encoding="utf-8") as handle:
        handle.write(index)

    with open(LLMS_PATH, encoding="utf-8") as handle:
        llms = handle.read()
    llms = patch_llms(llms, pulse)
    with open(LLMS_PATH, "w", encoding="utf-8") as handle:
        handle.write(llms)

    patch_sitemap(pulse)
    print("✓ market pulse static HTML, llms.txt, and sitemap lastmod")
    return pulse


if __name__ == "__main__":
    build()
