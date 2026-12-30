const {test} = require('node:test');
const assert = require('node:assert/strict');
const {readFileSync} = require('node:fs');
const {join} = require('node:path');
const vm = require('node:vm');

const read = file => readFileSync(join(__dirname, '..', file), 'utf8');

test('lead intake URL lives in site-config.js', () => {
  const config = read('site-config.js');
  assert.match(config, /leadIntakeUrl:\s*""/);
  assert.match(config, /leadIntakeKey:\s*""/);
  assert.match(config, /publicBuyerDealsUrl:\s*""/);
  assert.match(config, /publicBuyerDealsKey:\s*""/);
  assert.doesNotMatch(config, /central-pa-deal-finder-production\.up\.railway\.app/);
  assert.match(config, /window\.ADG_SITE_CONFIG/);
  assert.doesNotMatch(config, /CMA_WEBSITE_LEAD_KEY\s*[:=]\s*['"][^'"]+['"]/);
  assert.doesNotMatch(read('lead-capture.js'), /synthetic-website-lead-key|Bearer [A-Za-z0-9_-]{20,}/);
});

test('market-pulse.json has populated area metrics and no listing rows', () => {
  const pulse = JSON.parse(read('market-pulse.json'));
  assert.equal(pulse.schemaVersion, 1);
  assert.equal(pulse.updated, '2026-12-22');
  assert.equal(pulse.source, '7-county Home Platform export');
  const ids = pulse.areas.map(area => area.id);
  assert.deepEqual(ids, ['17402', 'york-suburban', 'dallastown', 'red-lion', 'spring-grove', 'central-york']);
  const yorkSuburban = pulse.areas.find(area => area.id === 'york-suburban');
  assert.equal(yorkSuburban.medianListPrice, 304949.5);
  assert.equal(yorkSuburban.medianDaysOnMarket, 46.5);
  for (const area of pulse.areas) {
    for (const key of ['medianListPrice', 'medianDaysOnMarket', 'activeCount', 'comingSoonCount', 'pendingCount', 'priceDropCount', 'backOnMarketCount']) {
      assert.equal(typeof area[key], 'number', `${area.id} ${key}`);
      assert.ok(Number.isFinite(area[key]), `${area.id} ${key}`);
    }
    assert.equal(area.medianSoldPrice, null, `${area.id} medianSoldPrice stays unpublished until a sold figure exists`);
  }
  assert.equal(pulse.highlights, undefined);
  assert.doesNotMatch(read('market-pulse.json'), /"address"\s*:/);
  assert.doesNotMatch(read('market-pulse.json'), /5582 Woods Rd|310 Locust Ln/);
});

test('seller forms keep FormSubmit fallback and required fields', () => {
  const seller = read('home-value.html');
  const sell = read('sell.html');
  const pulse = read('market-pulse.html');
  for (const html of [seller, sell]) {
    assert.match(html, /data-lead-type="seller_valuation"/);
    assert.match(html, /name="schoolDistrict"/);
    assert.match(html, /name="timeline"/);
    assert.match(html, /name="name"/);
    assert.match(html, /name="phone"[^>]*required/);
    assert.match(html, /action="https:\/\/formsubmit.co\/yourrealtoradamd@gmail.com"/);
  }
  assert.doesNotMatch(pulse, /data-lead-type="buyer_alert"|name="priceRange"|name="schoolDistricts"|Send me alerts/);
  assert.match(pulse, /data-market-pulse/);
  assert.match(pulse, /<title>York County Market Pulse \| Adam Druck Group<\/title>/);
});

test('pixel and listing schema stay intact', () => {
  const index = read('index.html');
  const listings = JSON.parse(read('listings.json'));
  assert.match(index, /332722294813343/);
  assert.match(index, /fbq\("track", "PageView"\)/);
  assert.match(read('lead-capture.js'), /ViewContent/);
  assert.match(read('lead-capture.js'), /seller_valuation/);
  assert.doesNotMatch(read('lead-capture.js'), /buyer_alert|buyerLeadUrl|buyerPayload/);
  assert.doesNotMatch(read('lead-capture.js'), /publicBuyerDealsUrl|buyer-deals|renderHighlights|highlightsFromDeals/);
  assert.match(read('lead-capture.js'), /adamdruckgroup\.com/);
  assert.match(read('lead-capture.js'), /X-Api-Key/);
  assert.ok(Array.isArray(listings.listings));
  assert.ok(listings.listings[0].mls);
  assert.ok('url' in listings.listings[0]);
  const active = listings.listings.find(row => row.status === 'Active' || row.status === 'Coming Soon');
  assert.ok(active);
});

test('listings.json was not given new required keys', () => {
  const listings = JSON.parse(read('listings.json'));
  const keys = Object.keys(listings.listings[0]).sort();
  assert.deepEqual(keys, [
    'address', 'bathsFull', 'bathsHalf', 'beds', 'brokerage', 'city', 'closeDate',
    'gallery', 'image', 'imageAlt', 'listed', 'mls', 'pendingDate', 'photoAllowed',
    'price', 'propertyType', 'side', 'soldPrice', 'sqft', 'state', 'status', 'url', 'zip'
  ]);
});

function matchesSelector(node, selector) {
  if (!node || node.nodeType !== 1) return false;
  return selector.split(',').map(part => part.trim()).some(part => {
    if (part.startsWith('.')) return String(node.className || '').split(/\s+/).includes(part.slice(1));
    const attr = part.match(/^\[([^\]]+)\]$/);
    if (attr) return Object.prototype.hasOwnProperty.call(node.attrs, attr[1]);
    return node.tagName === part.toUpperCase();
  });
}

function createMiniDom() {
  class MiniNode {
    constructor() {
      this.childNodes = [];
      this.parentNode = null;
    }
    appendChild(child) {
      child.parentNode = this;
      this.childNodes.push(child);
      return child;
    }
    append(...children) {
      children.forEach(child => this.appendChild(typeof child === 'string' ? new MiniText(child) : child));
    }
    replaceChildren(...children) {
      this.childNodes = [];
      children.forEach(child => this.appendChild(child));
    }
    get textContent() {
      return this.childNodes.map(child => child.textContent).join('');
    }
    set textContent(value) {
      this.childNodes = [];
      if (value) this.appendChild(new MiniText(String(value)));
    }
    querySelector(selector) {
      return this.querySelectorAll(selector)[0] || null;
    }
    querySelectorAll(selector) {
      const found = [];
      const walk = node => {
        node.childNodes.forEach(child => {
          if (matchesSelector(child, selector)) found.push(child);
          if (child.childNodes) walk(child);
        });
      };
      walk(this);
      return found;
    }
  }

  class MiniText extends MiniNode {
    constructor(text) {
      super();
      this.nodeType = 3;
      this._text = String(text);
    }
    get textContent() { return this._text; }
    set textContent(value) { this._text = String(value); }
  }

  class MiniElement extends MiniNode {
    constructor(tag) {
      super();
      this.nodeType = 1;
      this.tagName = String(tag).toUpperCase();
      this.attrs = {};
      this.dataset = {};
      this.className = '';
      this.hidden = false;
      this.style = {};
    }
    setAttribute(name, value) {
      this.attrs[name] = String(value);
      if (name === 'class') this.className = String(value);
      if (name.startsWith('data-')) {
        const key = name.slice(5).replace(/-([a-z])/g, (_, ch) => ch.toUpperCase());
        this.dataset[key] = String(value);
      }
    }
    closest() { return null; }
  }

  const document = {
    body: new MiniElement('body'),
    createElement: tag => new MiniElement(tag),
    addEventListener() {},
    querySelector(selector) { return this.body.querySelector(selector); },
    querySelectorAll(selector) { return this.body.querySelectorAll(selector); }
  };

  const root = document.createElement('section');
  root.setAttribute('data-market-pulse', '');
  const updated = document.createElement('p');
  updated.setAttribute('data-pulse-updated', '');
  const areas = document.createElement('div');
  areas.setAttribute('data-pulse-areas', '');
  const highlights = document.createElement('div');
  highlights.setAttribute('data-pulse-highlights', '');
  root.append(updated, areas, highlights);
  document.body.appendChild(root);

  return { document, root, updated, areas, highlights };
}

function jsonResponse(payload, ok = true) {
  return {
    ok,
    json: async () => payload
  };
}

async function renderPulse({ livePayload, pulse } = {}) {
  const listings = JSON.parse(read('listings.json'));
  const localPulse = pulse || JSON.parse(read('market-pulse.json'));
  const { document, root, updated, areas, highlights } = createMiniDom();
  const window = {
    ADG_SITE_CONFIG: {
      listingsUrl: '/listings.json',
      marketPulseUrl: '/market-pulse.json',
      publicBuyerDealsUrl: '',
      publicBuyerDealsKey: ''
    },
    fbq: undefined
  };
  const fetch = async (url) => {
    const href = String(url);
    if (href.includes('listings.json')) return jsonResponse(listings);
    if (href.includes('market-pulse.json')) return jsonResponse(localPulse);
    if (href.includes('/api/public/buyer-deals')) {
      throw new Error('Market Pulse must not fetch the buyer-deals feed');
    }
    throw new Error(`unexpected fetch ${href}`);
  };

  vm.runInNewContext(read('lead-capture.js'), {
    window,
    document,
    fetch,
    location: { pathname: '/market-pulse.html', search: '' },
    URLSearchParams,
    sessionStorage: { setItem() {}, getItem() { return null; }, removeItem() {} },
    RadioNodeList: function RadioNodeList() {},
    HTMLFormElement: { prototype: { submit() {} } }
  });

  for (let i = 0; i < 25; i++) await Promise.resolve();
  await new Promise(resolve => setImmediate(resolve));
  for (let i = 0; i < 25; i++) await Promise.resolve();

  return {
    root,
    updated: updated.textContent,
    areasText: areas.textContent,
    highlightsText: highlights.textContent,
    areaCards: areas.querySelectorAll('article'),
    highlightGroups: highlights.querySelectorAll('.pulse-highlights__group'),
    pageText: root.textContent
  };
}

function assertNoListingDump(view) {
  assert.equal(view.highlightGroups.length, 0);
  assert.equal(view.highlightsText, '');
  assert.doesNotMatch(view.pageText, /5582 Woods Rd|310 Locust Ln|Coming Soon homes|Price Drops|Back on Market|High DOM/);
  assert.doesNotMatch(view.pageText, /MLS #/);
}

test('Market Pulse renders area cards and never a listing address list', async () => {
  const pulse = JSON.parse(read('market-pulse.json'));
  pulse.highlights = {
    comingSoon: [{ mls: 'PAYK2106380', address: '5582 Woods Rd', city: 'Stewartstown', status: 'Coming Soon', price: 370000 }],
    priceDrops: [{ mls: 'PAYK2112710', address: '784 Menges Mills Rd', city: 'Spring Grove', status: 'Active', price: 305000 }],
    backOnMarket: [{ mls: 'PAYK2110946', address: '1603 Blue Jay Dr', city: 'Dover', status: 'Active', price: 182900 }],
    highDom: [{ mls: 'PALA1', address: '310 Locust Ln', city: 'Mt Joy', status: 'Active', price: 250000 }]
  };
  const view = await renderPulse({
    pulse,
    livePayload: {
      generatedAt: '2026-12-29T01:18:36.793Z',
      total: 2,
      listings: [
        { mls: 'PAYK2106380', address: '5582 Woods Rd', city: 'Stewartstown', county: 'York', price: 370000, status: 'Coming Soon', tag: 'Coming Soon' },
        { mls: 'PALA1', address: '310 Locust Ln', city: 'Mt Joy', county: 'Lancaster', price: 250000, status: 'Active', tag: 'High DOM' }
      ]
    }
  });
  assert.equal(view.areaCards.length, 6);
  assert.match(view.updated, /2026-12-22/);
  assertNoListingDump(view);
  assert.doesNotMatch(view.pageText, /Not published/);
});

test('medianSoldPrice null is omitted without rendering Not published', async () => {
  const view = await renderPulse();
  assert.doesNotMatch(view.pageText, /Not published/);
  assert.doesNotMatch(view.areasText, /Median sold price/);
  assert.match(view.areasText, /\$304,950/);
  assert.match(view.areasText, /46\.5 days/);
  assert.match(view.areasText, /\$377,000/);

  const pulse = JSON.parse(read('market-pulse.json'));
  pulse.areas[0].medianSoldPrice = 365000;
  const populated = await renderPulse({ pulse });
  assert.match(populated.areasText, /Median sold price/);
  assert.match(populated.areasText, /\$365,000/);
  assert.doesNotMatch(populated.pageText, /Not published/);
});

test('market-pulse.html cache-busts lead-capture.js and uses visitor-facing copy', () => {
  const html = read('market-pulse.html');
  assert.match(html, /lead-capture\.js\?v=20261230a/);
  assert.doesNotMatch(html, /data-pulse-highlights/);
  assert.match(read('index.html'), /lead-capture\.js\?v=20261230a/);
  assert.doesNotMatch(read('index.html'), /data-pulse-highlights/);
  assert.match(html, /York County market activity across 17402 and surrounding school districts/);
  assert.doesNotMatch(html, /Empty figures stay unpublished/);
  assert.doesNotMatch(html, /Not published/);
  assert.doesNotMatch(html, /Adam Druck Group listings now/);
  assert.doesNotMatch(html, /listing counts for this school district/);
});

test('Market Pulse area cards omit team listing counts and keep market stats', async () => {
  const source = read('lead-capture.js');
  assert.doesNotMatch(source, /Adam Druck Group listings now/);
  assert.doesNotMatch(source, /listing counts for this school district/);
  assert.doesNotMatch(source, /pulse-card__team/);

  const view = await renderPulse();
  assert.equal(view.areaCards.length, 6);
  assert.doesNotMatch(view.areasText, /Adam Druck Group listings now/);
  assert.doesNotMatch(view.areasText, /listing counts for this school district/);
  assert.doesNotMatch(view.pageText, /Adam Druck Group listings now/);
  assert.doesNotMatch(view.pageText, /listing counts for this school district/);

  const pulse = JSON.parse(read('market-pulse.json'));
  const labels = ['Median list price', 'Median days on market', 'Active listings', 'Coming soon', 'Price drops', 'Back on market'];
  for (const card of view.areaCards) {
    const text = card.textContent;
    assert.doesNotMatch(text, /Adam Druck Group listings now/);
    assert.doesNotMatch(text, /listing counts for this school district/);
    for (const label of labels) {
      assert.match(text, new RegExp(label));
    }
  }

  const yorkSuburban = view.areaCards.find(card => card.querySelector('h3') && card.querySelector('h3').textContent === 'York Suburban');
  assert.ok(yorkSuburban);
  assert.match(yorkSuburban.textContent, /\$304,950/);
  assert.match(yorkSuburban.textContent, /46\.5 days/);
  assert.match(yorkSuburban.textContent, /Active listings44/);

  const zipCard = view.areaCards.find(card => card.querySelector('h3') && card.querySelector('h3').textContent === '17402');
  assert.ok(zipCard);
  assert.match(zipCard.textContent, /\$377,000/);
  assert.match(zipCard.textContent, /Active listings50/);

  for (const area of pulse.areas) {
    const card = view.areaCards.find(node => node.querySelector('h3') && node.querySelector('h3').textContent === area.label);
    assert.ok(card, area.label);
    assert.match(card.textContent, new RegExp(`Active listings${area.activeCount}`));
    assert.match(card.textContent, new RegExp(`Coming soon${area.comingSoonCount}`));
    assert.match(card.textContent, new RegExp(`Price drops${area.priceDropCount}`));
    assert.match(card.textContent, new RegExp(`Back on market${area.backOnMarketCount}`));
  }

  assertNoListingDump(view);
});
