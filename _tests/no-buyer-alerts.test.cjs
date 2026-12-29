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

const publicFiles = walk(root)
  .map(path => relative(root, path))
  .filter(file => /\.(html|js|txt|xml|json)$/.test(file) && !file.startsWith('_tests/'));

const alertPattern = /buyer[ -]?alerts?|price[ -]?drop alerts?|Get buyer alerts|Send me alerts|buyer_alert|market-pulse\.html#alerts|#alerts|Buyer Alert Request/i;

test('public pages and data do not offer buyer or price-drop alert signup', () => {
  const offenders = [];
  for (const file of publicFiles) {
    if (file === 'listings.json' || file.startsWith('listings/')) continue;
    const text = read(file);
    if (alertPattern.test(text)) offenders.push(file);
  }
  assert.deepEqual(offenders, []);
});

test('builders and lead capture cannot restore buyer alert signup', () => {
  assert.doesNotMatch(read('_build_pages.py'), alertPattern);
  assert.doesNotMatch(read('lead-capture.js'), /buyer_alert|buyerLeadUrl|buyerPayload|price-drop/);
  assert.doesNotMatch(read('site-config.js'), /buyerLeadUrl|buyer alert/i);
  assert.match(read('site-config.js'), /leadIntakeUrl:\s*""/);
  assert.match(read('site-config.js'), /leadIntakeKey:\s*""/);
  assert.match(read('market-pulse.html'), /data-pulse-areas/);
  assert.match(read('home-value.html'), /data-lead-type="seller_valuation"/);
  assert.match(read('contact.html'), /formsubmit\.co/);
});
