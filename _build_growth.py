"""Render the ADG listing search and registration shells. Data stays in listings.json."""
from pathlib import Path
import runpy
from _listing_cards import inject_search_file
ROOT = Path(__file__).resolve().parent
shell = runpy.run_path(str(ROOT / '_page-shell.py'))['shell']

def inquiry(kind):
    options = {
        'property': ['Request a showing', 'Ask a question', 'Open house sign-in'],
        'search': ['Request matching listings'],
        'investors': ['Get on the Deal List'],
    }[kind]
    selects = ''.join(f'<option>{item}</option>' for item in options)
    return f"""
    <form class="contact__form" id="request" method="post" action="https://formsubmit.co/yourrealtoradamd@gmail.com" autocomplete="off">
      <input type="hidden" name="_subject" value="New Message from adamdruckgroup.com/contact">
      <input type="hidden" name="_template" value="table">
      <input type="hidden" name="_next" value="https://adamdruckgroup.com/thank-you.html">
      <input type="hidden" name="mls"><input type="hidden" name="criteria">
      <p class="contact__form-honeypot" aria-hidden="true"><input name="_honey" tabindex="-1" autocomplete="off"></p>
      <label>Request<select name="request">{selects}</select></label>
      <label>Name<input name="name" maxlength="120" required></label>
      <label>Email<input name="email" type="email" required maxlength="254"></label>
      <label>Phone (optional)<input name="phone" type="tel" maxlength="45"></label>
      <label>Are you working with an agent?<select name="representation"><option>Prefer not to say</option><option>Yes</option><option>No</option></select></label>
      <label>Timeline<input name="timeline" maxlength="140"></label>
      <label>Questions or specific criteria<textarea name="message" maxlength="1500"></textarea></label>
      <label><input type="checkbox" name="permission" value="Reply requested"> Please contact me about this request.</label>
      <button type="submit" class="btn btn--primary">Submit request</button>
      <p>This goes to Adam Druck Group via FormSubmit. Alerts require separate confirmation.</p>
    </form>"""

filters = """
<form id="filters">
<label>Town or ZIP<input type="search" name="place" maxlength="80"></label>
<label>Status<select name="status"><option value="available">Active and coming soon</option><option>Active</option><option>Coming Soon</option><option>Pending</option><option>Sold</option></select></label>
<label>Maximum price<input type="number" min="0" name="price"></label>
<label>Property type<select name="type"><option value="">All types</option></select></label>
<label>Minimum bedrooms<input name="beds" type="number" min="0"></label>
<label>Minimum baths<input name="baths" type="number" min="0" step=".5"></label>
<button class="btn btn--ghost" type="reset">Clear filters</button>
</form>"""

def build(slug, title, intro, kind, extra=''):
    body = f"""
<main id="growth" data-view="{kind}">
<section class="page-lead"><div class="page-lead__inner">
<p class="eyebrow page-lead__eyebrow">Adam Druck Group · Coldwell Banker Realty</p>
<h1 class="page-lead__title">{title}</h1><p class="page-lead__lede">{intro}</p>
<div class="page-lead__cta"><a class="btn btn--ghost" href="/search.html">ADG listings</a>
<a class="btn btn--ghost" href="https://adamdruck.sites.cbmoxi.com/search">Full market search</a></div>
</div></section>
<section class="section"><div class="container">
{extra}
<p id="feedback" role="status">Loading listings…</p>
<div class="listings__grid" id="results"></div>
<div id="details"></div>
<div id="inquiry" hidden>{inquiry(kind)}</div>
<noscript>Please enable JavaScript or call Adam Druck Group at (717) 487-2579.</noscript>
</div></section></main>
<script defer src="/growth.js"></script>
"""
    head = '<link rel="stylesheet" href="/growth.css">'
    if kind=='property':
        head+='<script defer src="/qr.js"></script>'
    page_title = title + ' | Adam Druck Group'
    html=shell(
        page_title, intro, slug, body, head,
        robots='noindex, follow' if kind=='property' else None,
        breadcrumbs=[
            ("Home", "https://adamdruckgroup.com/"),
            (title, "https://adamdruckgroup.com/" + slug),
        ],
    )
    (ROOT/slug).write_text(html,encoding='utf8')
    if slug == 'search.html':
        inject_search_file(str(ROOT / slug))

if __name__=='__main__':
    build('search.html','Search ADG listings','Filter our team inventory. For other homes, use the full market search.','search',filters)
    build('property.html','Property details','Explore an Adam Druck Group listing at Coldwell Banker Realty, or ask the team a question about the property.','property')
    build('deal-list.html','Investor Deal List','Tell us what you want to buy. A team member will review your criteria before setting up alerts.','investors',
          '<p>Include your preferred locations, budget, property type, renovation tolerance, financing and investment strategy below.</p>')
