// ==========================================================
// Adam Druck Group — interactive behaviors
// ==========================================================

// Scroll-triggered nav background (only on homepage with transparent hero nav)
const nav = document.getElementById('nav');
const isSubpage = document.body.classList.contains('subpage');
if (nav && !isSubpage) {
  const onScroll = () => {
    if (window.scrollY > 40) nav.classList.add('is-scrolled');
    else nav.classList.remove('is-scrolled');
  };
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();
}

// Mobile menu
const navToggle = document.getElementById('navToggle');
let mobileMenu = null;
function buildMobileMenu() {
  if (mobileMenu) return mobileMenu;
  mobileMenu = document.createElement('div');
  mobileMenu.className = 'mobile-menu';
  mobileMenu.innerHTML = `
    <nav aria-label="Mobile">
      <a href="/buy.html">Buy</a>
      <a href="/sell.html">Sell</a>
      <a href="/invest.html">Invest</a>
      <a href="/communities.html">Communities</a>
      <a href="/home-value.html">Home Value</a>
      <a href="/market-pulse.html">Market Pulse</a>
      <a href="/insights.html">Insights</a>
      <a href="/about.html">About</a>
      <a href="/contact.html">Contact</a>
      <a href="https://adamdruck.sites.cbmoxi.com/search" target="_blank" rel="noopener">Search Homes</a>
    </nav>
  `;
  document.body.appendChild(mobileMenu);
  mobileMenu.addEventListener('click', (e) => {
    if (e.target.tagName === 'A' || e.target === mobileMenu) {
      mobileMenu.classList.remove('is-open');
      navToggle.setAttribute('aria-expanded', 'false');
    }
  });
  return mobileMenu;
}
navToggle?.addEventListener('click', () => {
  const menu = buildMobileMenu();
  const isOpen = menu.classList.toggle('is-open');
  navToggle.setAttribute('aria-expanded', String(isOpen));
});

// Current year in footer (may not exist on every page)
const _yearEl = document.getElementById('year');
if (_yearEl) _yearEl.textContent = new Date().getFullYear();

// Keep the browser's validated POST as the only delivery path.
// Ignore quick repeat clicks or Enter while navigation is pending.
document.querySelectorAll('form[action^="https://formsubmit.co/"]').forEach(form => {
  // Keep the original native submission and owner notification path.
  const params=new URLSearchParams(location.search);
  const receipt=window.crypto?.randomUUID?.() || '';
  function tag(name,value){
    if(form.elements.namedItem(name)) return;
    const item=document.createElement('input');
    item.type='hidden';item.name=name;item.value=value;form.append(item);
  }
  tag('source', (params.get('utm_source')||'website').slice(0,80));
  tag('page',location.pathname);
  tag('campaign',(params.get('utm_campaign')||'').slice(0,120));
  if(receipt)tag('inquiry_ref',receipt);
  const button = form.querySelector('button[type="submit"]');
  const label = button?.textContent;
  let timer = null;
  function reset() {
    if (timer === null) return;
    clearTimeout(timer);
    timer = null;
    if (button) {
      button.removeAttribute('aria-disabled');
      button.textContent = label;
    }
  }

  form.addEventListener('submit', event => {
    if (event.defaultPrevented) return;
    if (timer !== null) {
      event.preventDefault();
      return;
    }
    // Permit manual retries if navigation stalls. Never auto-resend.
    timer = setTimeout(reset, 15000);
    if (button) {
      button.setAttribute('aria-disabled', 'true');
      button.textContent = 'Sending…';
    }
    queueMicrotask(() => { if (event.defaultPrevented) reset(); });
  });
  window.addEventListener('pageshow', reset);
});

// Smooth-scroll for internal anchors (in case smooth behavior is off)
document.querySelectorAll('a[href^="#"]').forEach(link => {
  link.addEventListener('click', (e) => {
    const target = document.querySelector(link.getAttribute('href'));
    if (target) {
      e.preventDefault();
      target.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
  });
});

// ==========================================================
// Rotating testimonials — verified reviews from Zillow & Homes.com
// ==========================================================
const TESTIMONIALS = [
  {
    quote: "Adam is by far the best realtor I have ever worked with. His knowledge of home construction and eye for potential problems is invaluable.",
    name: "K. Garvin", meta: "York, PA — Buyer", agent: "Adam Druck", source: "Zillow"
  },
  {
    quote: "Adam was so helpful and professional during the sale of our home. He priced our home so we received multiple offers within a couple days — the offer we accepted was over our list price and we settled within 30 days.",
    name: "Townhouse Seller", meta: "York, PA — Seller", agent: "Adam Druck", source: "Zillow"
  },
  {
    quote: "As first-time homebuyers, we couldn’t have asked for a better experience than working with Zach. He was incredibly kind, patient, and supportive throughout the entire process.",
    name: "Kelsey Groff", meta: "First-Time Buyer", agent: "Zachery Keller", source: "Zillow"
  },
  {
    quote: "Trevor went above and beyond to get the deal done. It didn’t matter what time of day it was — he was always extremely responsive. He sold our house in a day and helped us buy our dream home.",
    name: "Verified Client", meta: "Dover, PA — Buyer & Seller", agent: "Trevor Stuck", source: "Zillow"
  },
  {
    quote: "I was a first-time home buyer with some nerves going into the process. Adam took me under his wing and guided me throughout the entire process.",
    name: "S. Eaton", meta: "York, PA — First-Time Buyer", agent: "Adam Druck", source: "Zillow"
  },
  {
    quote: "Could not recommend Zach enough. My wife and I got married and settled on this property within 5 days. Zach went above and beyond for us.",
    name: "Luke O.", meta: "Central PA — Buyer", agent: "Zachery Keller", source: "Zillow"
  },
  {
    quote: "We were extremely pleased with Amanda’s expertise in selling my mother’s home. She was always available to answer questions and give sound advice.",
    name: "Verified Client", meta: "York, PA — Seller", agent: "Amanda Eisenhart", source: "Zillow"
  },
  {
    quote: "Adam was very attentive to the transaction, specifically because I purchased the home from California. I would recommend him in the future.",
    name: "Out-of-State Buyer", meta: "York, PA — Relocation", agent: "Adam Druck", source: "Zillow"
  },
  {
    quote: "Zachery did an outstanding job helping us sell our house in MD and buy a house in PA. He listened to our needs and was always available.",
    name: "Phil Byle", meta: "MD → PA — Relocation", agent: "Zachery Keller", source: "Zillow"
  },
  {
    quote: "Amanda is very organized and patient. She returns calls and messages in a timely manner — great to work with and has an eye for layout and design.",
    name: "Verified Client", meta: "York, PA — Buyer", agent: "Amanda Eisenhart", source: "Zillow"
  }
];

(function initTestimonials() {
  const track = document.getElementById('testimonials-track');
  const controls = document.querySelector('.testimonials__controls');
  if (!track || !controls) return;

  // Shuffle so the order feels fresh on each visit (Fisher–Yates)
  const deck = TESTIMONIALS.slice();
  for (let i = deck.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [deck[i], deck[j]] = [deck[j], deck[i]];
  }

  // Render
  deck.forEach((t, i) => {
    const slide = document.createElement('figure');
    slide.className = 'testimonial' + (i === 0 ? ' is-active' : '');
    slide.innerHTML = `
      <blockquote>“${t.quote}”</blockquote>
      <figcaption class="testimonial__cite">
        — ${t.name}, ${t.meta}<br>
        On working with <strong>${t.agent}</strong>
      </figcaption>
    `;
    track.appendChild(slide);

    const dot = document.createElement('button');
    dot.type = 'button';
    dot.className = 'testimonials__dot' + (i === 0 ? ' is-active' : '');
    dot.setAttribute('role', 'tab');
    dot.setAttribute('aria-label', `Show review ${i + 1} of ${deck.length}`);
    dot.dataset.idx = String(i);
    controls.appendChild(dot);
  });

  const slides = Array.from(track.querySelectorAll('.testimonial'));
  const dots = Array.from(controls.querySelectorAll('.testimonials__dot'));
  let idx = 0;
  let timer = null;
  const INTERVAL = 6500;

  function show(n) {
    idx = (n + slides.length) % slides.length;
    slides.forEach((s, i) => s.classList.toggle('is-active', i === idx));
    dots.forEach((d, i) => {
      d.classList.toggle('is-active', i === idx);
      d.setAttribute('aria-selected', i === idx ? 'true' : 'false');
    });
  }
  function next() { show(idx + 1); }
  function start() { stop(); timer = setInterval(next, INTERVAL); }
  function stop()  { if (timer) { clearInterval(timer); timer = null; } }

  dots.forEach(d => d.addEventListener('click', () => {
    show(parseInt(d.dataset.idx, 10));
    start(); // restart the cycle on manual nav
  }));

  // Pause on hover / focus
  const section = document.getElementById('testimonials');
  section.addEventListener('mouseenter', stop);
  section.addEventListener('mouseleave', start);
  section.addEventListener('focusin', stop);
  section.addEventListener('focusout', start);

  // Only auto-cycle when visible — saves battery on long pages
  const vis = new IntersectionObserver((entries) => {
    entries.forEach(e => e.isIntersecting ? start() : stop());
  }, { threshold: 0.2 });
  vis.observe(section);

  // Respect user’s motion preference — still rotate, but the CSS transition is shorter
  start();
})();

// Subtle reveal on scroll (cheap, no library)
const revealEls = document.querySelectorAll('.section-title, .agent, .area-card, .stat, .editorial__image, .editorial__caption, .hero__title');
const io = new IntersectionObserver((entries) => {
  entries.forEach(entry => {
    if (entry.isIntersecting) {
      entry.target.classList.add('is-in');
      io.unobserve(entry.target);
    }
  });
}, { threshold: 0.1 });
revealEls.forEach(el => io.observe(el));

// ==========================================================
// Listings — one listings.json, split by status. No IDX feed.
// ==========================================================
(() => {
  const grids = [...document.querySelectorAll('[data-group]')];
  if (!grids.length) return;

  const SEARCH_URL = 'https://adamdruck.sites.cbmoxi.com/search';
  const BROKERAGE = 'Coldwell Banker Realty';
  const money = new Intl.NumberFormat('en-US', {
    style: 'currency', currency: 'USD', maximumFractionDigits: 0
  });
  const num = new Intl.NumberFormat('en-US');

  const groupOf = (listing) => {
    const status = String(listing.status || '').toLowerCase();
    if (status.includes('sold')) return 'sold';
    if (status.includes('pending') || status.includes('contract')) return 'pending';
    return 'newest';
  };

  const statusClass = (status) => {
    const statusText = String(status || '').toLowerCase();
    if (statusText.includes('sold')) return 'is-sold';
    if (statusText.includes('coming')) return 'is-soon';
    if (statusText.includes('contract') || statusText.includes('pending')) return 'is-pending';
    if (statusText.includes('new')) return 'is-new';
    return 'is-active';
  };

  const safeUrl = (url) => {
    try {
      const parsed = new URL(url, window.location.origin);
      if (parsed.protocol === 'http:' || parsed.protocol === 'https:') return parsed.href;
    } catch (e) { /* fall through */ }
    return '';
  };

  const safeImage = (src) => {
    if (typeof src !== 'string') return '';
    const value = src.trim();
    if (!value || /^\s*javascript:/i.test(value) || value.startsWith('//')) return '';
    return value;
  };

  const canShowPhoto = (listing) => {
    if (listing.photoAllowed === false) return false;
    return !!safeImage(listing.image);
  };

  const formatDate = (iso) => {
    if (typeof iso !== 'string' || !iso) return '';
    const parts = iso.split('-').map(Number);
    if (parts.length < 3 || parts.some((part) => !part)) return '';
    return new Date(parts[0], parts[1] - 1, parts[2]).toLocaleDateString('en-US', {
      month: 'short', day: 'numeric', year: 'numeric'
    });
  };

  const sideLabel = (listing) => {
    const side = String(listing.side || '').toLowerCase();
    if (side === 'buyer') return 'Represented the Buyer';
    if (side === 'listing' || side === 'both') return 'Listed by Adam Druck Group';
    return '';
  };

  const agentNames = (listing) => {
    if (!Array.isArray(listing.agents)) return [];
    return listing.agents
      .map((name) => String(name || '').trim())
      .filter(Boolean);
  };

  const agentLabel = (listing) => {
    const names = agentNames(listing);
    if (!names.length) return '';
    if (names.length === 1) return `Sold by ${names[0]}`;
    if (names.length === 2) return `Sold by ${names[0]} and ${names[1]}`;
    return `Sold by ${names.slice(0, -1).join(', ')}, and ${names[names.length - 1]}`;
  };

  const sortKey = (listing, group) => {
    if (group === 'sold') return String(listing.closeDate || '');
    if (group === 'pending') return String(listing.pendingDate || listing.listed || '');
    return String(listing.listed || '');
  };

  const bathsLabel = (listing) => {
    const full = Number(listing.bathsFull ?? listing.baths ?? 0);
    const half = Number(listing.bathsHalf ?? 0);
    const total = full + half * 0.5;
    return Number.isInteger(total) ? String(total) : String(total);
  };

  const slugifyPart = (value) => String(value || '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
  const listingBaseSlug = (listing) => {
    const parts = [listing.address, listing.city, listing.state, listing.zip].map(slugifyPart).filter(Boolean);
    return parts.join('-') || slugifyPart(listing.mls || 'listing');
  };
  const listingSlugs = (listings) => {
    const bases = new Map();
    listings.forEach((listing) => {
      const mls = String(listing.mls || '').trim();
      if (!mls) return;
      const base = listingBaseSlug(listing);
      if (!bases.has(base)) bases.set(base, []);
      bases.get(base).push(mls);
    });
    const mapping = {};
    const used = new Set();
    listings.forEach((listing) => {
      const mls = String(listing.mls || '').trim();
      if (!mls) return;
      const base = listingBaseSlug(listing);
      let slug = base;
      if ((bases.get(base) || []).length > 1) {
        const suffix = slugifyPart(mls);
        slug = suffix ? `${base}-${suffix}` : base;
      }
      if (used.has(slug)) {
        const suffix = slugifyPart(mls) || 'listing';
        slug = `${base}-${suffix}`;
        let n = 2;
        while (used.has(slug)) {
          slug = `${base}-${suffix}-${n}`;
          n += 1;
        }
      }
      used.add(slug);
      mapping[mls] = slug;
    });
    return mapping;
  };
  let slugMap = {};

  const el = (tag, className, text) => {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text != null) node.textContent = text;
    return node;
  };

  const placeholder = () => {
    const wrap = el('div', 'listing-card__placeholder');
    wrap.innerHTML = '<svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M6 20 L24 7 L42 20 V40 H6 Z"/><path d="M19 40 V28 H29 V40"/></svg>';
    wrap.appendChild(el('span', null, 'Photo coming soon'));
    return wrap;
  };

  const brandPlaceholder = () => {
    const wrap = el('div', 'listing-card__placeholder listing-card__placeholder--brand');
    wrap.setAttribute('aria-hidden', 'true');
    wrap.innerHTML = '<span class="listing-card__brand-mark"><span>A</span><span>D</span><span class="is-g">G</span></span><span class="listing-card__brand-rule"></span><span class="listing-card__brand-name">Adam Druck Group</span>';
    return wrap;
  };

  const card = (listing) => {
    const sold = groupOf(listing) === 'sold';
    const showPhoto = canShowPhoto(listing);
    const article = el('article', 'listing-card');
    const names = agentNames(listing);
    if (names.length) article.dataset.agents = names.join('|');
    const href = safeUrl(listing.url || '');
    const linked = Boolean(href) && (!sold || /\/listing\//.test(href));
    const pageSlug = slugMap[listing.mls];
    const page = pageSlug ? `/listings/${pageSlug}.html` : '';
    const destination = page || (linked ? href : (sold ? '' : SEARCH_URL));
    const internal = Boolean(page);
    const shell = document.createElement(destination ? 'a' : 'div');
    shell.className = 'listing-card__link';
    if (destination) {
      shell.href = destination;
      if (!internal) {
        shell.target = '_blank';
        shell.rel = 'noopener';
      }
    }

    const street = listing.address || 'Listing';
    const place = [listing.city, listing.state].filter(Boolean).join(', ');
    const placeLine = [place, listing.zip].filter(Boolean).join(' ');

    const media = el('div', 'listing-card__media');
    if (showPhoto) {
      let src = safeImage(listing.image);
      if (src && !/^https?:/i.test(src) && src.charAt(0) !== '/') src = '/' + src;
      const picture = document.createElement('picture');
      const stem = src.replace(/\.(jpe?g)$/i, '');
      const source = document.createElement('source');
      source.type = 'image/webp';
      source.srcset = `${stem}-480.webp 480w, ${stem}-800.webp 800w, ${stem}.webp 1280w`;
      source.sizes = '(max-width: 640px) 92vw, 360px';
      const img = document.createElement('img');
      img.src = src;
      img.alt = listing.imageAlt || `Photo of ${street}`;
      img.width = 1280;
      img.height = 854;
      img.loading = 'lazy';
      img.decoding = 'async';
      img.addEventListener('error', () => {
        picture.remove();
        media.appendChild(sold ? brandPlaceholder() : placeholder());
      });
      picture.appendChild(source);
      picture.appendChild(img);
      media.appendChild(picture);
    } else if (sold) {
      media.appendChild(brandPlaceholder());
    } else {
      media.appendChild(placeholder());
    }
    media.appendChild(el('span', `listing-card__status ${statusClass(listing.status)}`, listing.status || 'Listing'));
    shell.appendChild(media);

    const body = el('div', 'listing-card__body');

    const amount = sold ? listing.soldPrice : listing.price;
    if (amount != null && amount !== '') {
      body.appendChild(el('p', 'listing-card__price', money.format(Number(amount))));
    }
    body.appendChild(el('h3', 'listing-card__address', street));
    if (placeLine) body.appendChild(el('p', 'listing-card__place', placeLine));
    if (sold && listing.propertyType) {
      body.appendChild(el('p', 'listing-card__type listing-card__type--inline', listing.propertyType));
    }

    const facts = [];
    if (listing.beds != null && listing.beds !== '') facts.push(`${listing.beds} bd`);
    if (listing.bathsFull != null || listing.bathsHalf != null) facts.push(`${bathsLabel(listing)} ba`);
    if (listing.sqft) facts.push(`${num.format(Number(listing.sqft))} sq ft`);
    if (facts.length) body.appendChild(el('p', 'listing-card__facts', facts.join(' · ')));

    if (sold && listing.closeDate) {
      body.appendChild(el('p', 'listing-card__closed', `Closed ${formatDate(listing.closeDate)}`));
    }
    if (sold) {
      const credit = agentLabel(listing);
      if (credit) body.appendChild(el('p', 'listing-card__agent', credit));
      const label = sideLabel(listing);
      if (label) body.appendChild(el('p', 'listing-card__side', label));
    }

    body.appendChild(el('p', 'listing-card__broker', String(listing.brokerage || BROKERAGE).trim() || BROKERAGE));
    if (listing.mls) body.appendChild(el('p', 'listing-card__mls', `MLS #${listing.mls}`));
    if (destination) {
      shell.appendChild(body);
      const onListingPage = internal || /\/listing\//.test(destination);
      body.appendChild(el('p', 'listing-card__cta', onListingPage ? 'View listing' : 'Search listings'));
    } else {
      shell.appendChild(body);
    }

    article.appendChild(shell);
    return article;
  };

  const showMessage = (grid, text) => {
    grid.replaceChildren(el('p', 'listings__status', text));
  };

  const AGENT_ORDER = ['Adam Druck', 'Trevor Stuck', 'Zach Keller', 'Katie Kopp', 'Tyler Zeller'];

  const mountAgentFilter = (grid, rows) => {
    const host = document.getElementById('sales-filter');
    const options = host && host.querySelector('.sales-filter__options');
    const status = document.getElementById('sales-filter-status');
    if (!host || !options) return;

    const counts = new Map();
    rows.forEach((row) => {
      agentNames(row).forEach((name) => counts.set(name, (counts.get(name) || 0) + 1));
    });
    const names = [...counts.keys()].sort((a, b) => {
      const ia = AGENT_ORDER.indexOf(a);
      const ib = AGENT_ORDER.indexOf(b);
      if (ia === -1 && ib === -1) return a.localeCompare(b);
      if (ia === -1) return 1;
      if (ib === -1) return -1;
      return ia - ib;
    });

    const apply = (name) => {
      let shown = 0;
      [...grid.children].forEach((card) => {
        if (!card.classList || !card.classList.contains('listing-card')) return;
        const agents = (card.dataset.agents || '').split('|').filter(Boolean);
        const match = name === 'all' || agents.includes(name);
        card.hidden = !match;
        if (match) shown += 1;
      });
      [...options.children].forEach((btn) => {
        btn.setAttribute('aria-pressed', btn.dataset.agent === name ? 'true' : 'false');
      });
      if (status) {
        status.textContent = name === 'all'
          ? `Showing all ${shown} sales.`
          : `Showing ${shown} ${shown === 1 ? 'sale' : 'sales'} for ${name}.`;
      }
    };

    const button = (name, label) => {
      const node = document.createElement('button');
      node.type = 'button';
      node.className = 'sales-filter__btn';
      node.dataset.agent = name;
      node.textContent = label;
      node.setAttribute('aria-pressed', name === 'all' ? 'true' : 'false');
      node.addEventListener('click', () => apply(name));
      return node;
    };

    options.replaceChildren(
      button('all', `All · ${rows.length}`),
      ...names.map((name) => button(name, `${name} · ${counts.get(name)}`))
    );
    if (status) status.textContent = `Showing all ${rows.length} sales.`;
    host.hidden = false;
  };

  fetch('/listings.json', { cache: 'no-cache' })
    .then((res) => {
      if (!res.ok) throw new Error(String(res.status));
      return res.json();
    })
    .then((data) => {
      const listings = Array.isArray(data.listings) ? data.listings : [];
      slugMap = listingSlugs(listings);
      const grouped = { newest: [], pending: [], sold: [] };
      listings.forEach((listing) => {
        const group = groupOf(listing);
        (grouped[group] || grouped.newest).push(listing);
      });

      document.querySelectorAll('[data-listing-section]').forEach((section) => {
        const group = section.dataset.listingSection;
        const count = (grouped[group] || []).length;
        if ((group === 'pending' || group === 'sold') && count === 0) section.hidden = true;
      });

      grids.forEach((grid) => {
        const group = grid.dataset.group === 'current' ? 'newest' : grid.dataset.group;
        let rows = [];
        if (grid.dataset.group === 'current') {
          rows = (grouped.newest || []).concat(grouped.pending || []);
        } else {
          rows = (grouped[group] || []).slice();
        }
        const cityFilter = String(grid.dataset.city || '').trim().toLowerCase();
        const zipFilter = String(grid.dataset.zip || '').trim();
        if (cityFilter) {
          rows = rows.filter((row) => String(row.city || '').trim().toLowerCase() === cityFilter);
        }
        if (zipFilter) {
          rows = rows.filter((row) => String(row.zip || '').trim() === zipFilter);
        }
        rows.sort((a, b) => sortKey(b, group === 'sold' ? 'sold' : group).localeCompare(sortKey(a, group === 'sold' ? 'sold' : group)));
        if (group === 'sold' && grid.dataset.limit !== 'all') {
          const limit = Number(data.homepageSoldLimit) || 6;
          rows = rows.slice(0, limit);
        }
        if (!rows.length) {
          showMessage(grid, group === 'newest' ? 'No listings to show right now.' : 'Nothing to show yet.');
          return;
        }
        grid.replaceChildren(...rows.map(card));
        if (group === 'sold' && grid.dataset.limit === 'all') mountAgentFilter(grid, rows);
      });

      const summary = document.getElementById('sold-summary');
      if (summary && grouped.sold.length) {
        const dates = grouped.sold.map((row) => row.closeDate).filter(Boolean).sort();
        const span = dates.length
          ? `, ${formatDate(dates[0])} through ${formatDate(dates[dates.length - 1])}`
          : '';
        summary.textContent = `${grouped.sold.length} closings${span}. Newest first.`;
      }
    })
    .catch(() => {
      grids.forEach((grid) => {
        if (grid.querySelector('.listing-card')) return;
        showMessage(grid, 'Listings could not be loaded.');
      });
    });
})();

// Listing photo gallery + lightbox. Full-size frames load only when opened.
(() => {
  const root = document.querySelector('[data-listing-gallery]');
  if (!root) return;
  let photos = [];
  try {
    photos = JSON.parse(root.getAttribute('data-gallery') || '[]');
  } catch (e) {
    photos = [];
  }
  if (!Array.isArray(photos) || !photos.length) return;

  const lightbox = document.getElementById('listingLightbox');
  const image = lightbox?.querySelector('.listing-lightbox__image');
  const counter = lightbox?.querySelector('[data-gallery-count]');
  const heroCount = root.querySelector('.listing-hero__count');
  let index = 0;
  let touchX = null;

  const webpFromJpeg = (src) => String(src || '').replace(/\.(jpe?g)$/i, '.webp');

  const setPhoto = (img, src, alt) => {
    if (!img) return;
    const picture = img.closest('picture');
    const webp = webpFromJpeg(src);
    if (picture) {
      const source = picture.querySelector('source');
      if (source && webp !== src) source.srcset = webp;
    }
    img.src = src;
    if (alt) img.alt = alt;
    img.onerror = () => {
      img.onerror = null;
      if (picture) {
        const source = picture.querySelector('source');
        if (source) source.remove();
      }
      img.src = src;
    };
  };

  const showHero = (next) => {
    index = (next + photos.length) % photos.length;
    const main = root.querySelector('.listing-hero__main img');
    setPhoto(main, photos[index], `Photo ${index + 1} of ${photos.length}`);
    if (heroCount) heroCount.textContent = `${index + 1} / ${photos.length}`;
  };

  const renderLightbox = () => {
    if (!image || !counter) return;
    const src = photos[index];
    const webp = webpFromJpeg(src);
    image.src = webp !== src ? webp : src;
    image.onerror = () => {
      image.onerror = null;
      image.src = src;
    };
    image.alt = `Photo ${index + 1} of ${photos.length}`;
    counter.textContent = `${index + 1} / ${photos.length}`;
    showHero(index);
  };

  const openLightbox = (next) => {
    if (!lightbox) return;
    index = (next + photos.length) % photos.length;
    lightbox.hidden = false;
    document.body.classList.add('listing-lightbox-open');
    renderLightbox();
    lightbox.querySelector('[data-gallery-close]')?.focus();
  };

  const closeLightbox = () => {
    if (!lightbox || lightbox.hidden) return;
    lightbox.hidden = true;
    document.body.classList.remove('listing-lightbox-open');
    if (image) image.removeAttribute('src');
  };

  root.querySelectorAll('[data-gallery-open]').forEach((button) => {
    button.addEventListener('click', () => {
      const next = Number(button.getAttribute('data-gallery-open') || 0);
      if (photos.length === 1) {
        openLightbox(0);
        return;
      }
      if (button.classList.contains('listing-hero__thumb')) {
        showHero(next);
        return;
      }
      openLightbox(next);
    });
  });

  lightbox?.querySelector('[data-gallery-close]')?.addEventListener('click', closeLightbox);
  lightbox?.querySelector('[data-gallery-prev]')?.addEventListener('click', () => {
    index = (index - 1 + photos.length) % photos.length;
    renderLightbox();
  });
  lightbox?.querySelector('[data-gallery-next]')?.addEventListener('click', () => {
    index = (index + 1) % photos.length;
    renderLightbox();
  });
  lightbox?.addEventListener('click', (event) => {
    if (event.target === lightbox) closeLightbox();
  });
  document.addEventListener('keydown', (event) => {
    if (!lightbox || lightbox.hidden) return;
    if (event.key === 'Escape') closeLightbox();
    if (event.key === 'ArrowLeft') {
      index = (index - 1 + photos.length) % photos.length;
      renderLightbox();
    }
    if (event.key === 'ArrowRight') {
      index = (index + 1) % photos.length;
      renderLightbox();
    }
  });
  lightbox?.addEventListener('touchstart', (event) => {
    touchX = event.changedTouches[0]?.clientX ?? null;
  }, { passive: true });
  lightbox?.addEventListener('touchend', (event) => {
    if (touchX === null) return;
    const delta = (event.changedTouches[0]?.clientX ?? touchX) - touchX;
    touchX = null;
    if (Math.abs(delta) < 40) return;
    index = delta > 0 ? (index - 1 + photos.length) % photos.length : (index + 1) % photos.length;
    renderLightbox();
  }, { passive: true });
})();

