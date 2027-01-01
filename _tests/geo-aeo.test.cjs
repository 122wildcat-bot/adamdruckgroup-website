const {test} = require('node:test');
const assert = require('node:assert/strict');
const {readFileSync, readdirSync, statSync} = require('node:fs');
const {join, relative} = require('node:path');

const root = join(__dirname, '..');
const read = file => readFileSync(join(root, file), 'utf8');

function walk(dir, files = []) {
  for (const name of readdirSync(dir)) {
    if (name === '.git' || name === 'node_modules' || name === 'images') continue;
    const path = join(dir, name);
    if (statSync(path).isDirectory()) walk(path, files);
    else files.push(path);
  }
  return files;
}

function jsonLdBlocks(html) {
  return [...html.matchAll(/<script type="application\/ld\+json"[^>]*>([\s\S]*?)<\/script>/g)]
    .map(match => JSON.parse(match[1]));
}

function visibleFaqPairs(html) {
  const section = html.match(/<section class="section section--cream" id="faq">[\s\S]*?<\/section>/);
  assert.ok(section, 'visible FAQ section');
  return [...section[0].matchAll(/<summary>([\s\S]*?)<\/summary>\s*<p>([\s\S]*?)<\/p>/g)].map(([, q, a]) => [
    q.replace(/<[^>]+>/g, '').replace(/\s+/g, ' ').trim(),
    a.replace(/<[^>]+>/g, '').replace(/&amp;/g, '&').replace(/&rsquo;/g, '’').replace(/\s+/g, ' ').trim()
  ]);
}

test('JSON-LD on public HTML parses', () => {
  const failures = [];
  for (const path of walk(root).filter(file => file.endsWith('.html'))) {
    const html = readFileSync(path, 'utf8');
    const rel = relative(root, path);
    for (const match of html.matchAll(/<script type="application\/ld\+json"[^>]*>([\s\S]*?)<\/script>/g)) {
      try {
        JSON.parse(match[1]);
      } catch (err) {
        failures.push(`${rel}: ${err.message}`);
      }
    }
  }
  assert.deepEqual(failures, []);
});

test('Market Pulse figures are in static HTML without JavaScript', () => {
  const pulse = JSON.parse(read('market-pulse.json'));
  for (const file of ['market-pulse.html', 'index.html']) {
    const html = read(file);
    assert.match(html, /Updated 2026-12-22 · Source: 7-county Home Platform export/);
    assert.match(html, /<table class="pulse-table">/);
    assert.match(html, /\$377,000/);
    assert.match(html, /45 days/);
    assert.match(html, /As of 2026-12-22, ZIP 17402 had 50 active listings/);
    assert.doesNotMatch(html, /Loading current listing counts/);
    for (const area of pulse.areas) {
      assert.match(html, new RegExp(area.label.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')));
    }
  }
  const page = read('market-pulse.html');
  const dataset = jsonLdBlocks(page).find(block => block['@type'] === 'Dataset');
  assert.ok(dataset);
  assert.equal(dataset.name, 'York County Market Pulse');
  assert.equal(dataset.dateModified, pulse.updated);
  assert.equal(dataset.creator['@id'], 'https://adamdruckgroup.com/#organization');
  assert.equal(dataset.license, undefined);
  assert.equal(dataset.distribution, undefined);
});

test('new FAQ pages keep visible answers and matching FAQPage JSON-LD', () => {
  for (const file of ['index.html', 'about.html', 'home-value.html', 'contact.html', 'market-pulse.html']) {
    const html = read(file);
    const visible = visibleFaqPairs(html);
    assert.ok(visible.length >= 2, file);
    const faq = jsonLdBlocks(html).find(block => block['@type'] === 'FAQPage');
    assert.ok(faq, `${file} FAQPage`);
    assert.equal(faq.mainEntity.length, visible.length, file);
    faq.mainEntity.forEach((entity, index) => {
      assert.equal(entity.name, visible[index][0], `${file} question ${index}`);
      assert.equal(entity.acceptedAnswer.text, visible[index][1], `${file} answer ${index}`);
      const words = entity.acceptedAnswer.text.split(/\s+/).length;
      assert.ok(words >= 40 && words <= 60, `${file} answer ${index} has ${words} words`);
    });
    assert.doesNotMatch(html, /aggregateRating|"@type": "Review"/);
  }
});

test('organization schema links founder and keeps published sameAs URLs only', () => {
  const html = read('about.html');
  const org = jsonLdBlocks(html).find(block => block['@id'] === 'https://adamdruckgroup.com/#organization' && block.sameAs);
  assert.ok(org);
  assert.equal(org.founder['@id'], 'https://adamdruckgroup.com/team/adam-druck.html#person');
  assert.deepEqual(org.knowsAbout, [
    'Buying a home in York County',
    'Selling a home in York County',
    'Home valuation',
    'York County real estate market',
    'Relocation'
  ]);
  assert.deepEqual(org.sameAs, [
    'https://www.zillow.com/profile/adruck6',
    'https://www.realtor.com/realestateagents/62294176ff484fb0381df987',
    'https://www.homes.com/real-estate-agents/adam-druck/l2j0s8e/',
    'https://www.fastexpert.com/agents/adam-druck-95292/',
    'https://www.facebook.com/AdamDruckRealtor/',
    'https://www.instagram.com/adam_druck_realtor/',
    'https://www.linkedin.com/in/adam-druck-8637a41b5/',
    'https://www.coldwellbankerhomes.com/pa/york/team/adam-druck-team/tid_4202/',
    'https://www.coldwellbankerhomes.com/pa/york/agent/adam-druck/aid_295866/'
  ]);
  assert.equal(org.openingHours, undefined);
  assert.equal(org.telephone, '+1-717-487-2579');
  assert.equal(org.address.streetAddress, '2451 Kingston Ct');
  assert.equal(org.address.postalCode, '17402');
});

test('robots.txt names newer AI search agents and still allows the site', () => {
  const robots = read('robots.txt');
  for (const agent of ['Claude-SearchBot', 'Claude-User', 'Perplexity-User', 'OAI-SearchBot', 'GPTBot']) {
    if (agent === 'GPTBot') {
      assert.doesNotMatch(robots, /User-agent: GPTBot/);
    } else {
      assert.match(robots, new RegExp(`User-agent: ${agent}`));
    }
  }
  assert.match(robots, /User-agent: \*\nAllow: \//);
  assert.doesNotMatch(robots, /Disallow: \/\n/);
});

test('llms.txt is attributed, dated, and uses generated Market Pulse facts', () => {
  const llms = read('llms.txt');
  const pulse = JSON.parse(read('market-pulse.json'));
  assert.match(llms, /Last updated: \d{4}-\d{2}-\d{2}/);
  assert.match(llms, /The team reports 500\+ transactions closed\./);
  assert.doesNotMatch(llms, /The site states that he has closed 500\+ transactions\./);
  assert.match(llms, /team\/adam-druck\.html/);
  assert.match(llms, /review\.html/);
  assert.match(llms, new RegExp(`As of ${pulse.updated}, ZIP 17402 had ${pulse.areas[0].activeCount} active listings`));
  assert.match(llms, /\$377,000/);
  assert.match(llms, /7-county Home Platform export/);
});

test('IndexNow key file matches its filename', () => {
  const key = 'f26981fb18d0c05f96170f452a25c423';
  assert.equal(read(`${key}.txt`).trim(), key);
});
