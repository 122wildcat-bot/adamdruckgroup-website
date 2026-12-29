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

const publicHtml = walk(root)
  .filter(path => path.endsWith('.html'))
  .map(path => relative(root, path));

test('public pages do not host a Market Pulse listing dump', () => {
  const offenders = [];
  for (const file of publicHtml) {
    const html = read(file);
    if (/data-pulse-highlights|pulse-highlights__list/.test(html)) offenders.push(file + ' hosts a highlight list');
    if ((file === 'index.html' || file === 'market-pulse.html') && /5582 Woods Rd|310 Locust Ln/.test(html)) {
      offenders.push(file + ' includes a feed listing address');
    }
  }
  assert.deepEqual(offenders, []);
});

test('site config and Market Pulse script do not fetch a public listing feed', () => {
  const config = read('site-config.js');
  const script = read('lead-capture.js');
  assert.match(config, /publicBuyerDealsUrl:\s*""/);
  assert.doesNotMatch(config, /\/api\/public\/buyer-deals/);
  assert.doesNotMatch(script, /buyer-deals|publicBuyerDealsUrl|highlightsFromDeals|renderHighlights|pulse-highlights__list/);
  assert.doesNotMatch(read('market-pulse.json'), /"highlights"|"address"\s*:/);
});

test('builders cannot restore the listing highlight host', () => {
  assert.doesNotMatch(read('_build_pages.py'), /data-pulse-highlights/);
  assert.doesNotMatch(read('market-pulse.html'), /data-lead-type="buyer_alert"/);
  assert.match(read('market-pulse.html'), /data-pulse-areas/);
  assert.match(read('index.html'), /data-pulse-areas/);
});
