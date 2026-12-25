const {test} = require('node:test');
const assert = require('node:assert/strict');
const {readFileSync} = require('node:fs');
const {join} = require('node:path');
const vm = require('node:vm');
const read = file => readFileSync(join(__dirname, '..', file), 'utf8');
const script = read('script.js');
const pages = ['index.html', 'contact.html', 'sell.html', 'home-value.html'];
const action = read(pages[0]).match(/<form [^>]*action="([^"]+)"/)[1];

// Run the actual site script with no network or customer data.
function simulate() {
  const form = new EventTarget();
  const window = new EventTarget();
  const attrs = new Map();
  const button = {
    textContent: 'Send',
    setAttribute: (k,v) => attrs.set(k,v),
    removeAttribute: k => attrs.delete(k)
  };
  form.querySelector = selector => selector === 'button[type="submit"]' ? button : null;
  form.elements = { namedItem: () => ({}) };
  const document = {
    getElementById: () => null, querySelector: () => null,
    querySelectorAll: s => s === 'form[action^="https://formsubmit.co/"]' ? [form] : [],
    body: {classList: {contains: () => false}}
  };
  let timeout;
  vm.runInNewContext(script, {
    window, document, IntersectionObserver: class {}, queueMicrotask,
    URLSearchParams, location: { search: '', pathname: '/' },
    setTimeout(fn,ms) { assert.equal(ms,15000); timeout=fn; return 1; },
    clearTimeout() { timeout=null; }
  });
  return {
    form, button, attrs, submit: () => form.dispatchEvent(new Event('submit',{cancelable:true})),
    back: () => window.dispatchEvent(new Event('pageshow')), expire: () => timeout()
  };
}

for (const page of pages) test(page + ' keeps one native form and a single destination', () => {
  const html = read(page);
  assert.equal((html.match(/<form\b/g)||[]).length, 1);
  const markup = html.match(/<form\b[^>]*>[\s\S]*?<\/form>/)[0];
  assert.match(markup, /method="POST"/i);
  assert.equal(new URL(action).origin, 'https://formsubmit.co');
  assert.ok(markup.includes('action="'+action+'"'));
  assert.match(markup, /name="_subject"/);
  assert.match(markup, /name="_honey"/);
  assert.ok(markup.includes('name="_next" value="https://adamdruckgroup.com/thank-you.html"'));
  assert.match(markup, /<button type="submit"/);
  assert.doesNotMatch(markup, /_cc|_autoresponse|_webhook|formaction|onsubmit/i);
  const revision = /script\.js\?v=([\w-]+)/;
  assert.ok(revision.test(html));
  assert.equal(html.match(revision)[1], read(pages[0]).match(revision)[1]);
  assert.doesNotMatch(html + script, /web-lead|sendBeacon|CRM_LEAD_URL|new FormData\(/i);
});
test('one native submit per burst, Back restores controls', async () => {
  const ui = simulate();
  assert.equal(ui.submit(), true);
  assert.equal(ui.attrs.get('aria-disabled'),'true');
  for (let i=0;i<5;i++) assert.equal(ui.submit(),false);
  await Promise.resolve();
  assert.equal(ui.submit(),false);
  ui.back();
  assert.equal(ui.attrs.size,0);
  assert.equal(ui.button.textContent,'Send');
  assert.equal(ui.submit(),true);
});
test('stalled navigation permits a later manual retry', () => {
  const ui=simulate();
  assert.ok(ui.submit());
  ui.expire();
  assert.equal(ui.button.textContent,'Send');
  assert.ok(ui.submit());
});
test('cancelled navigation releases the guard', async () => {
  const ui=simulate();
  ui.form.addEventListener('submit',e=>e.preventDefault(),{once:true});
  assert.equal(ui.submit(),false);
  await Promise.resolve();
  assert.equal(ui.button.textContent,'Send');
  assert.ok(ui.submit());
});
test('Home Value offers the existing office phone without copying form data', () => {
  const html = read('home-value.html');
  const form = html.match(/<form\b[\s\S]*?<\/form>/)[0];
  const phone = html.split('<footer')[1].match(/href="(tel:\+?\d{10,11})"/)[1];
  assert.ok(form.includes('href="' + phone + '"'));
  assert.doesNotMatch(form, /onclick|javascript:|mailto:/i);
});
