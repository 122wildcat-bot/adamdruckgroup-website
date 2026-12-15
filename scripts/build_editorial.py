"""Compile only reviewed, public material. Never put source records in this repository."""
import json
import re
from datetime import date
from html import escape
from pathlib import Path
from urllib.parse import quote

ROOT=Path(__file__).resolve().parents[1]

def amount(number):
    if type(number) is not int or number<0: raise ValueError('Expected nonnegative whole dollars')
    return f'${number:,}'

def image(path,alt):
    if not re.fullmatch(r'images/projects/[a-zA-Z0-9_-]+\.(jpg|jpeg|webp|png)',path) or not (ROOT/path).is_file():
        raise ValueError('Use an approved local project image')
    return f'<figure><img src="/{path}" alt="{alt}" loading="lazy" style="max-width:100%"><figcaption>{alt}</figcaption></figure>'

def showcase(rows):
    cards=[]
    for r in rows:
        if r.get('approved') is not True or r.get('publicationRights') is not True: continue
        cards.append(f"""<article class="section__inner">
<h2 class="section-title">{escape(r['title'])}</h2>
<div class="two-col">{image(r['before'],'Before renovation')}{image(r['after'],'After renovation')}</div>
<p>Purchase {amount(r['purchase'])} · Renovation {amount(r['rehab'])} · Estimated ARV {amount(r['arv'])} · Actual sale {amount(r['sale'])}</p>
<p>{escape(r['timeline'])} · {escape(r['lesson'])}</p>
<p>Source · {escape(r['source'])}. Past results do not guarantee future returns.</p>
<a href="/deal-list.html" class="btn btn--primary">Get on the Deal List</a></article>""")
    return '<section class="section">'+'\n'.join(cards)+'</section>' if cards else ''

def market(row):
    if not row or row.get('approved') is not True or row.get('displayRights') is not True: return ''
    end=date.fromisoformat(row['periodEnd'])
    if end>date.today() or row['source']!='Bright MLS': raise ValueError('Invalid period or source')
    if any(type(row[k]) is not int or row[k]<0 for k in ('sales','dom')) or row['sales']==0: raise ValueError('Invalid statistics')
    return f"""<p>Bright MLS · {escape(row['area'])} · Month ending {end.isoformat()}</p>
<p>{row['sales']} closed sales · Median sale price {amount(row['median'])} · Median days on market {row['dom']}</p>"""

def insert(file,html):
    p=ROOT/file
    s=p.read_text(encoding='utf8')
    marker='<!-- ADG editorial -->'
    if s.count(marker)!=2: raise ValueError(file)
    first,_,last=s.split(marker)
    p.write_text(first+marker+html+marker+last,encoding='utf8',newline='\n')

if __name__=='__main__':
    data=json.loads((ROOT/'editorial.json').read_text(encoding='utf8'))
    insert('invest.html',showcase(data['projects']))
    for f in (ROOT/'communities').glob('*.html'):
        insert(f,market(data['markets'].get(f.stem)))
