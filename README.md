# Adam Druck Group

Static site for [adamdruckgroup.com](https://adamdruckgroup.com), served by GitHub Pages.

## Katie Kopp landing page

Katie's permanent landing page is [adamdruckgroup.com/katiekopp](https://adamdruckgroup.com/katiekopp/), served from `katiekopp/index.html`. GitHub Pages adds the trailing slash automatically. The page is reached by its direct link and is not added to the main site's navigation.

The landing page, privacy notice, and thank-you page are standalone HTML source files in `katiekopp/`; the `_build_*.py` scripts do not generate them. Shared styles and images remain in `katie-kopp/styles.css` and `katie-kopp/assets/` so existing asset links stay valid. The old `/katie-kopp/` pages redirect visitors to the corresponding `/katiekopp/` pages, preserving query strings and section anchors when JavaScript is enabled.

The contact form keeps its existing FormSubmit recipient and Katie's CC, with its return URL pointing to `/katiekopp/thank-you.html`. Do not submit production inquiries as deployment checks.

## Listings

The home page and [sales.html](sales.html) both read [`listings.json`](listings.json). There is no live MLS or IDX feed. A live feed would need an IDX agreement approved by Adam's office.

The same file is also written into the HTML of `index.html`, `sales.html`, and `homes-for-sale-york-pa.html` so the current listings can be read without JavaScript. `_build_listings.py` also writes one static page per listing at `listings/<slug>.html` and rebuilds `sitemap.xml`. Current listing pages also read public remarks, MLS facts, and gallery paths from [`listing-details.json`](listing-details.json). Sold listings fall back to the card fields when that file has no matching MLS entry. After any change to `listings.json` or `listing-details.json`, rebuild those files:

```bash
python3 scripts/sync_listing_details.py
python3 _build_pages.py
python3 _build_listings.py
```

`script.js` still replaces the listing grids when it loads. Listing cards link to the matching `/listings/<slug>.html` page. The Coldwell Banker / MLS URL stays on that listing page when `listings.json` has a `url`. `/property.html?mls=` redirects to the static listing page when the MLS number is found, and that shell is `noindex`.

Listing changes still arrive as pull requests that edit `listings.json`. After a listings update lands on `main`, `.github/workflows/sync-listing-pages.yml` rebuilds the listing pages, prerendered cards, and sitemap, then commits only if those files changed. The workflow commit message includes `[skip listing-sync]` so it does not retrigger itself.

One array, `listings`, drives every section. A daily update adds a row, removes a row, or changes `status` and the dates and prices that go with it.

| `status` | Where it shows | Sorted by |
| --- | --- | --- |
| `Active`, `Coming Soon`, `New Listing` | Newest listings, under the home page hero | `listed`, newest first |
| `Pending`, `Under Contract` | Pending, lower on the home page | `pendingDate`, newest first |
| `Sold` | Latest 6 on the home page, and all of them on `/sales.html` | `closeDate`, newest first |

`homepageSoldLimit` is how many sold cards the home page shows. Keep it between 6 and 9.

Every card shows **Coldwell Banker Realty**. The page fills that name in if `brokerage` is blank. Leave the Equal Housing Opportunity lines in place.

### Change a listing by hand

Edit `listings.json` only. Do not guess a price, date, bed count, or address.

To move a home from Newest to Pending, set `status` to `Pending` and set `pendingDate` to `YYYY-MM-DD`. To mark it sold by hand, set `status` to `Sold`, set `soldPrice` and `closeDate`, and set `side` to `listing` or `buyer`. The sold card uses `soldPrice` and `closeDate`, not the list price.

Remove a home by deleting its object. If it had photos, delete `images/listings/<mls-lowercase>/` when nothing else uses those files.

### Add a card photo

Active, Coming Soon, and Pending cards already have an `image` field. Leave it `null` only when no verified front exists. The card then says "Photo coming soon." To fill one in:

1. Save a JPEG you can verify is that property as `images/listings/<mls-in-lowercase>/front.jpg`. About 1280 pixels on the long side, JPEG quality around 70.
2. Set these two fields on that listing and leave every other field alone:

```json
"image": "images/listings/payk2113324/front.jpg",
"imageAlt": "Front of 653 Broadway, Hanover, PA"
```

Use the lowercase MLS number in the path. `photoAllowed` stays `true` on these rows. One card photo is enough for the home and sales grids. Full galleries for current listings live in `listing-details.json` and `images/listings/<mls>/01.jpg` and after. Do not add gallery photos to buyer-side sold rows.

These eight listings now use a photo from Adam's own gallery. `01.jpg` is the front, except 426 Jennifer Dr and 478 Rear Wasp St. Those `01` files are twilight shots with a replaced sky, so the card uses `02` instead: the daytime front on Jennifer, and the side entry on Wasp. A small Bright MLS mark sat in the bottom-left corner and was cropped off the lawn.

| MLS | Card photo |
| --- | --- |
| `PAYK2113324` | Front of 653 Broadway, Hanover |
| `PAAD2026056` | Front of 32 Quiet Creek Dr, Gettysburg |
| `PAAD2025752` | Front of 2581 Old Harrisburg Rd, Unit 31, Gettysburg |
| `PAYK2113022` | Front of 245 Abbey Dr, Mount Wolf |
| `PAYK2107306` | Front of 13 Maul Ave, Felton |
| `PAYK2109168` | Front of 251 Highview Dr, Airville |
| `PAYK2109526` | Daytime front of 426 Jennifer Dr, New Cumberland |
| `PALA2095588` | Side entry of 478 Rear Wasp St, Marietta |

13925 Wolf Rd already uses `images/listings/payk2113766/front.jpg` (the daytime front). Do not use the twilight front of that house. A sold row may use a saved front photo of that property. Leave `image` null when there is no usable photo.

### Daily updates

A daily update may add a row or change status, dates, and prices. Do not set `image` back to null when `images/listings/<mls-lowercase>/front.jpg` is already in the repo. Point `image` at that file.

For a new row, or any listing-side row whose `image` is still null, save a front photo before opening the pull request:

```bash
python3 scripts/attach_card_photos.py
```

The script reads a Moxi listing page (`url` contains `/listing/`) and writes that page's lead property photo. It does not change price, status, dates, beds, baths, or square footage. Install Pillow first if needed: `python3 -m pip install pillow`.

A photo on that listing's own Moxi page is a verified photo of the property. If there is no Moxi listing page, the Coldwell Banker Homes photo is verified when its image URL contains the MLS number. Save that file the same way. Do not put a remote image URL in `image`. Those links expire, and some CDNs block hotlinking.

If the lead frame is twilight and a later frame is the daytime front, pass that frame before a file exists: `python3 scripts/attach_card_photos.py --index MLS=2`. The script will not replace a `front.jpg` that is already saved. 1120 Millcreek Rd is already saved from frame 2. 1456 Wheatfield Dr has only the dusk front, with the house number in the photo, so that frame stays.

Leave `image` null only when no verified photo exists. An on-market card then says "Photo coming soon." A sold card shows the navy and white Adam Druck Group mark. Buyer-side rows stay `photoAllowed: false` unless a front photo was already saved for that MLS.

### Add an on-market listing

Copy an existing Active or Pending object and replace the values from the MLS sheet.

- `price` is the list price as a number (`350000`, not `"$350,000"`).
- `beds`, `bathsFull`, and `bathsHalf` are counts. One full and one half is `1` and `1`, shown as `1.5 ba`.
- `sqft` is a number. Use null when the sheet has no square footage.
- `url` is the Moxi listing page when one exists. Otherwise use `searchUrl`.
- `image` is a path such as `images/listings/payk2113766/front.jpg`, or `null`.
- Use a photo only when you know it is that property. Resize the card photo to about 1280 pixels on the long side, JPEG quality around 70. The card loads `image` only. After the Moxi listing page exists, run `python3 scripts/sync_listing_details.py` to save the public details and the full gallery.
- The twilight front of 13925 Wolf Rd is AI-altered. Do not use it. The card photo is the daytime front.

### Sold rows and the importer

Closed sales are loaded with `scripts/import_closed_sales.py`. The team export is one CSV that already includes every agent. Co-listings are one row, with both names in `TeamMember` separated by a semicolon. Pass that file by itself. The script replaces the Sold rows with that set and leaves Active, Coming Soon, and Pending rows in place. If a closed MLS is still sitting in those rows, the closed row replaces it.

```bash
python3 scripts/import_closed_sales.py adg-team-closed-12mo.csv
```

Keep the CSVs out of this repo. They contain private agent remarks. The importer writes only the public card fields. It does not copy `ListAgent`, `CoListAgent`, `BuyerAgent`, or `PhotoURL`.

`TeamMember` becomes `agents`, using the names on this site:

| In the export | On the card |
| --- | --- |
| Adam Druck | Adam Druck |
| Trevor Logan Stuck | Trevor Stuck |
| Zachery E Keller | Zach Keller |
| Katie A. Kopp | Katie Kopp |
| Tyler John Zeller | Tyler Zeller |

A card with one name says "Sold by Trevor Stuck". A card with two says "Sold by Adam Druck and Trevor Stuck". `/sales.html` has a filter for those names. A co-listed sale shows up under each agent. Amanda Eisenhart is not a separate credit in this export. Her co-listed rows are already assigned to Adam in `TeamMember`.

Rules the importer already applies:

- 13925 Wolf Rd and 13975 Wolf Rd are left out. They were lot sales and would sit next to the active Wolf Rd house.
- If the same address was closed once as the listing and once as the buyer, the buyer row is dropped. 433 Valley St is kept once, as the listing.
- `AdamSide` of `Listing`, `Both`, or `Listing+Buyer` becomes `side: "listing"` and the card says "Listed by Adam Druck Group". `Buyer` becomes `side: "buyer"` and the card says "Represented the Buyer".
- Land and commercial sales are kept. `propertyType` is the tag on the card (`Land`, `Commercial`, `Multi-Family`, `Residential`).
- `PhotoURL` is ignored. A sold photo is a file saved as `images/listings/<mls-in-lowercase>/front.jpg`. The importer keeps that photo if it is already on the row, and never copies `PhotoURL`.

### Photos on sold cards

A sold card uses `images/listings/<mls-in-lowercase>/front.jpg` when that file is a real photo of the property. Set `image`, `imageAlt`, and `photoAllowed: true`. The card lazy-loads it with the same frame as an active listing.

Leave `image` null when there is no usable photo: a vacant lot, a builder's representative photo, or a home with no listing photo. That card shows the navy and white Adam Druck Group mark instead of a broken image.

Buyer-side rows stay `side: "buyer"`. An import keeps a front photo already saved for that MLS. It does not copy a photo onto a row that does not already have one.

### Fields

| Field | On-market | Sold |
| --- | --- | --- |
| `mls` | yes | yes |
| `status` | yes | `Sold` |
| `side` | `listing` | `listing` or `buyer` |
| `agents` | omit | public names, such as `["Trevor Stuck"]` |
| `propertyType` | yes | yes |
| `price` | list price | list price from the sheet; the card shows `soldPrice` |
| `soldPrice` | null | close price |
| `closeDate` | null | `YYYY-MM-DD` |
| `pendingDate` | set for Pending | null |
| `address`, `city`, `state`, `zip` | yes | yes |
| `beds`, `bathsFull`, `bathsHalf`, `sqft` | yes, or null | yes, or null |
| `listed` | `YYYY-MM-DD` | null |
| `brokerage` | `Coldwell Banker Realty` | `Coldwell Banker Realty` |
| `url` | Moxi page or search | null unless a real listing page is known |
| `image` | path or null | path, or null when no usable photo |
| `photoAllowed` | true | true when a front photo is saved; false on a buyer-side row with no photo |

## Lead intake webhook

Seller valuation and buyer-alert forms read [`site-config.js`](site-config.js).

```js
window.ADG_SITE_CONFIG = {
  leadIntakeUrl: "",
  leadIntakeKey: "",
  leadIntakeKeyHeader: "X-Api-Key",
  buyerLeadUrl: "",
  publicBuyerDealsUrl: "https://central-pa-deal-finder-production.up.railway.app/api/public/buyer-deals",
  publicBuyerDealsKey: ""
};
```

### Seller valuation → MVE `POST /api/cma/website-lead`

MVE accepts this body only:

```json
{
  "address": "123 Main St, York PA 17402",
  "name": "Full Name",
  "email": "name@example.com",
  "phone": "(717) 487-2579",
  "notes": "School district / area: York Suburban\nSelling timeline: Just curious",
  "source": "adamdruckgroup.com"
}
```

The request must send `CMA_WEBSITE_LEAD_KEY` as `Authorization: Bearer` or `X-Api-Key`. That secret stays on MVE and on a proxy. It is never committed here.

This site is static GitHub Pages, so the browser cannot hold `CMA_WEBSITE_LEAD_KEY`. Point `leadIntakeUrl` at a Cloudflare Worker or other server proxy that:

1. Accepts `POST` from `https://adamdruckgroup.com`
2. Adds `X-Api-Key` from the Worker secret `CMA_WEBSITE_LEAD_KEY`
3. Forwards the JSON to MVE `/api/cma/website-lead`

Leave `leadIntakeUrl` and `leadIntakeKey` blank until that proxy is ready. Blank keeps FormSubmit, so the submit button still works. If the proxy POST fails, the form falls back to FormSubmit.

MVE does not grant CORS for this hook. A direct browser POST to MVE will fail, and the form will use FormSubmit.

### Buyer alerts

`buyerLeadUrl` is optional. Leave it blank to keep FormSubmit. Do not POST buyer alerts to `/api/cma/website-lead`.

## Market pulse file

[`market-pulse.json`](market-pulse.json) is the nightly Home Platform drop. The home page and [`market-pulse.html`](market-pulse.html) read it with `listings.json`.

- `updated`: ISO date or `null`
- `source`: text label for the export
- `areas[]`: one object per highlighted area (`17402`, York Suburban, Dallastown, Red Lion, Spring Grove, Central York)
- Area metrics (`medianListPrice`, `medianSoldPrice`, `medianDaysOnMarket`, `activeCount`, `comingSoonCount`, `pendingCount`, `priceDropCount`, `backOnMarketCount`) stay `null` until a real figure is written. The page omits a metric row while that figure is `null`, and renders it automatically once a later export fills it in.
- `match.zip` or `match.city` lets the page count current team listings from `listings.json`. School-district team counts stay off the card unless `listings.json` later stores a district, because that file has city and ZIP only.
- `highlights.comingSoon`, `highlights.priceDrops`, and `highlights.backOnMarket` are arrays. Each item may include `mls`, `address`, `city`, `state`, `zip`, `status`, `price`, `previousPrice`, `url`, and `schoolDistrict`. Empty arrays render a short empty-state line.

Do not invent median prices, days on market, or counts. Do not change the `listings.json` schema to feed this section.

## Live buyer-deals feed

`publicBuyerDealsUrl` is set to the live Deal Finder feed at `https://central-pa-deal-finder-production.up.railway.app/api/public/buyer-deals`. The Market Pulse widget reads that feed first. The feed is CORS-open and returns only public MLS fields: MLS ID, address, city, county, price, previous price, drop percent, beds, baths, sqft, DOM, status, and a tag such as `Price Drop` or `Back on Market`.

Each highlight bucket (`comingSoon`, `priceDrops`, `backOnMarket`) is replaced from the live feed only when that live bucket is non-empty. An empty or partial live response keeps the matching `market-pulse.json` bucket, so Coming Soon stays visible even when Deal Finder is only returning price drops. If the live request fails, the widget falls back to `market-pulse.json`. Leave `publicBuyerDealsKey` blank unless Deal Finder sets `PUBLIC_BUYER_DEALS_KEY`. Do not commit that key.
