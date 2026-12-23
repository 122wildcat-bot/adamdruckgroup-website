const {test} = require('node:test');
const assert = require('node:assert/strict');
const {readFileSync} = require('node:fs');
const {join} = require('node:path');

const read = file => readFileSync(join(__dirname, '..', file), 'utf8');

test('lead intake URL lives in site-config.js', () => {
  const config = read('site-config.js');
  assert.match(config, /leadIntakeUrl:\s*""/);
  assert.match(config, /leadIntakeKey:\s*""/);
  assert.match(config, /publicBuyerDealsUrl:\s*"https:\/\/central-pa-deal-finder-production\.up\.railway\.app\/api\/public\/buyer-deals"/);
  assert.match(config, /publicBuyerDealsKey:\s*""/);
  assert.match(config, /window\.ADG_SITE_CONFIG/);
  assert.doesNotMatch(config, /CMA_WEBSITE_LEAD_KEY\s*[:=]\s*['"][^'"]+['"]/);
  assert.doesNotMatch(read('lead-capture.js'), /synthetic-website-lead-key|Bearer [A-Za-z0-9_-]{20,}/);
});

test('market-pulse.json keeps unpublished metrics null and highlights empty', () => {
  const pulse = JSON.parse(read('market-pulse.json'));
  assert.equal(pulse.schemaVersion, 1);
  assert.equal(pulse.updated, null);
  const ids = pulse.areas.map(area => area.id);
  for (const id of ['17402', 'york-suburban', 'dallastown', 'red-lion', 'spring-grove', 'central-york']) {
    assert.ok(ids.includes(id), id);
  }
  for (const area of pulse.areas) {
    for (const key of ['medianListPrice', 'medianSoldPrice', 'medianDaysOnMarket', 'priceDropCount', 'backOnMarketCount']) {
      assert.equal(area[key], null, `${area.id} ${key}`);
    }
  }
  assert.deepEqual(pulse.highlights.priceDrops, []);
  assert.deepEqual(pulse.highlights.backOnMarket, []);
  assert.deepEqual(pulse.highlights.comingSoon, []);
});

test('seller and buyer forms keep FormSubmit fallback and required fields', () => {
  const seller = read('home-value.html');
  const sell = read('sell.html');
  const buyer = read('market-pulse.html');
  for (const html of [seller, sell]) {
    assert.match(html, /data-lead-type="seller_valuation"/);
    assert.match(html, /name="schoolDistrict"/);
    assert.match(html, /name="timeline"/);
    assert.match(html, /name="name"/);
    assert.match(html, /name="phone"[^>]*required/);
    assert.match(html, /action="https:\/\/formsubmit.co\/yourrealtoradamd@gmail.com"/);
  }
  assert.match(buyer, /data-lead-type="buyer_alert"/);
  assert.match(buyer, /name="priceRange"/);
  assert.match(buyer, /name="schoolDistricts"/);
  assert.match(buyer, /name="propertyType"/);
  assert.match(buyer, /data-market-pulse/);
});

test('pixel and listing schema stay intact', () => {
  const index = read('index.html');
  const listings = JSON.parse(read('listings.json'));
  assert.match(index, /332722294813343/);
  assert.match(index, /fbq\("track", "PageView"\)/);
  assert.match(read('lead-capture.js'), /ViewContent/);
  assert.match(read('lead-capture.js'), /seller_valuation/);
  assert.match(read('lead-capture.js'), /buyer_alert/);
  assert.match(read('lead-capture.js'), /publicBuyerDealsUrl/);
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
