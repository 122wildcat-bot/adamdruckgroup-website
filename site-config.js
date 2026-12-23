/* Adam Druck Group site configuration.
 *
 * Lead intake webhook
 * -------------------
 * Paste the ADG Team Suite CMA / lead intake URL into leadIntakeUrl.
 * Leave it as an empty string until that endpoint is ready. The seller
 * valuation and buyer alert forms then keep using FormSubmit so the
 * submit button never dead-ends.
 *
 * When leadIntakeUrl is set, those two forms POST JSON:
 *   { type: "seller_valuation", ... }
 *   { type: "buyer_alert", ... }
 *
 * The endpoint must accept application/json from https://adamdruckgroup.com
 * (CORS). If the POST fails, the form falls back to FormSubmit.
 */
window.ADG_SITE_CONFIG = {
  leadIntakeUrl: "",
  formSubmitUrl: "https://formsubmit.co/yourrealtoradamd@gmail.com",
  thankYouUrl: "https://adamdruckgroup.com/thank-you.html",
  listingsUrl: "/listings.json",
  marketPulseUrl: "/market-pulse.json"
};
