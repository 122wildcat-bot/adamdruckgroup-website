#!/usr/bin/env python3
"""York County market snapshot.

Update this one block each month. The sell page, the homes-for-sale page,
and the York County market article all render it from here.

County figures only. Do not add ZIP codes, towns, year-to-date totals,
or numbers from Redfin, Realtor.com, or Zillow.
"""
import html

# November 2026 compared with November 2025.
# Source: RAYAC November 2026 Housing Snapshot, published Dec 8, 2026.
SNAPSHOT = {
    "area": "York County",
    "current_label": "November 2026",
    "prior_label": "November 2025",
    "report_name": "RAYAC November 2026 Housing Snapshot",
    "published": "Dec 8, 2026",
    "source_url": "https://rayac.com/rayac-releases-november-housing-statistics/",
    "stats_source": "Bright MLS",
    "rows": [
        ("Median sold price", "$301,000", "$300,000"),
        ("Closed sales", "381", "444"),
        ("Median days on market", "12", "12"),
        ("Active listings", "1,135", "861"),
        ("Months of supply", "2.5", "1.92"),
    ],
}


def snapshot_html():
    """Dated county table. Safe to drop inside an existing section."""
    data = SNAPSHOT
    area = html.escape(data["area"])
    current = html.escape(data["current_label"])
    prior = html.escape(data["prior_label"])
    rows = []
    for label, now, then in data["rows"]:
        rows.append(
            "<tr>"
            f'<th scope="row" style="text-align: left; padding: 0.55rem 0.4rem; border-bottom: 1px solid rgba(1,33,105,0.12);">{html.escape(label)}</th>'
            f'<td style="text-align: right; padding: 0.55rem 0.4rem; border-bottom: 1px solid rgba(1,33,105,0.12);">{html.escape(now)}</td>'
            f'<td style="text-align: right; padding: 0.55rem 0.4rem; border-bottom: 1px solid rgba(1,33,105,0.12);">{html.escape(then)}</td>'
            "</tr>"
        )
    report = html.escape(data["report_name"])
    published = html.escape(data["published"])
    stats = html.escape(data["stats_source"])
    url = html.escape(data["source_url"], quote=True)
    return f"""
<div class="market-snapshot" id="york-county-snapshot">
  <p class="eyebrow">York County market snapshot</p>
  <h2 style="font-family: var(--serif); color: var(--ink); font-weight: 400; font-size: clamp(1.6rem, 3vw, 2.1rem); line-height: 1.15; margin: 0.3rem 0 0.6rem;">{area}, {current}</h2>
  <p style="color: var(--slate); font-size: 1.02rem; line-height: 1.7; margin: 0 0 1rem;">
    {area} only, {current} compared with {prior}. These are not ZIP-code figures and they are not for one town.
  </p>
  <table style="width: 100%; border-collapse: collapse; color: var(--ink); font-size: 1rem;">
    <caption style="caption-side: bottom; text-align: left; padding-top: 0.8rem; color: var(--slate); font-size: 0.95rem; line-height: 1.6;">
      Source: <a href="{url}" style="color: var(--cb-blue);" target="_blank" rel="noopener">{report}</a> (published {published}), statistics source {stats}. Information deemed reliable but not guaranteed.
    </caption>
    <thead>
      <tr>
        <th scope="col" style="text-align: left; padding: 0.4rem; border-bottom: 2px solid var(--cb-blue);">York County</th>
        <th scope="col" style="text-align: right; padding: 0.4rem; border-bottom: 2px solid var(--cb-blue);">{current}</th>
        <th scope="col" style="text-align: right; padding: 0.4rem; border-bottom: 2px solid var(--cb-blue);">{prior}</th>
      </tr>
    </thead>
    <tbody>
      {''.join(rows)}
    </tbody>
  </table>
</div>
"""
