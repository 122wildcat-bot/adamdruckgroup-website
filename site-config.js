/* Adam Druck Group site configuration.
 *
 * Seller valuation intake
 * -----------------------
 * MVE PR #62 accepts POST /api/cma/website-lead with:
 *   Authorization: Bearer <CMA_WEBSITE_LEAD_KEY>
 *   or X-Api-Key: <CMA_WEBSITE_LEAD_KEY>
 *
 * This site is static GitHub Pages. Never put CMA_WEBSITE_LEAD_KEY in this
 * file or anywhere else in the repo. Point leadIntakeUrl at a Cloudflare
 * Worker or other server proxy that holds the secret and forwards the POST
 * to MVE. Leave leadIntakeUrl blank until that proxy is ready; the form
 * then keeps using FormSubmit.
 *
 * leadIntakeKey stays blank on the public site. A Worker should inject the
 * real key. Only set leadIntakeKey for a local proxy test, never in a commit
 * that will be published.
 *
 * Buyer alerts
 * ------------
 * buyerLeadUrl is a separate optional webhook. Leave it blank to keep
 * FormSubmit. Do not send buyer alerts to /api/cma/website-lead.
 *
 * Public buyer deals
 * ------------------
 * Market Pulse shows area stats only. Do not point publicBuyerDealsUrl
 * at a listing feed, and leave publicBuyerDealsKey blank.
 */
window.ADG_SITE_CONFIG = {
  leadIntakeUrl: "",
  leadIntakeKey: "",
  leadIntakeKeyHeader: "X-Api-Key",
  buyerLeadUrl: "",
  formSubmitUrl: "https://formsubmit.co/yourrealtoradamd@gmail.com",
  thankYouUrl: "https://adamdruckgroup.com/thank-you.html",
  listingsUrl: "/listings.json",
  marketPulseUrl: "/market-pulse.json",
  publicBuyerDealsUrl: "",
  publicBuyerDealsKey: ""
};
