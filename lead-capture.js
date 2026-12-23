/* Seller valuation, buyer alerts, market pulse, and listing ViewContent. */
(() => {
  const config = window.ADG_SITE_CONFIG || {};
  const PHONE = "(717) 487-2579";
  const ON_MARKET = ["Active", "Coming Soon", "New Listing", "Pending", "Under Contract"];

  const money = (value) => {
    const n = Number(value);
    if (!Number.isFinite(n) || n <= 0) return "";
    return Math.round(n).toLocaleString("en-US", { style: "currency", currency: "USD", maximumFractionDigits: 0 });
  };

  const formatDays = (value) => {
    const n = Number(value);
    if (!Number.isFinite(n)) return "";
    const rounded = Math.round(n * 10) / 10;
    const label = Number.isInteger(rounded) ? String(rounded) : rounded.toFixed(1);
    return `${label} ${rounded === 1 ? "day" : "days"}`;
  };

  const track = (event, params) => {
    if (typeof window.fbq !== "function") return;
    if (params && Object.keys(params).length) window.fbq("track", event, params);
    else window.fbq("track", event);
  };

  const markLead = (contentName) => {
    try { sessionStorage.setItem("adgLeadTracked", "1"); } catch (err) {}
    track("Lead", { content_name: contentName, content_category: "lead_form" });
  };

  const listingFromCard = (card) => {
    const address = (card.querySelector(".listing-card__address") || {}).textContent || "";
    const status = (card.querySelector(".listing-card__status") || {}).textContent || "";
    const mlsText = (card.querySelector(".listing-card__mls") || {}).textContent || "";
    const mls = mlsText.replace(/^MLS\s*#/i, "").trim();
    return {
      content_name: address.trim(),
      content_category: status.trim(),
      content_ids: mls ? [mls] : [],
      content_type: "home_listing"
    };
  };

  document.addEventListener("click", (event) => {
    const card = event.target.closest && event.target.closest(".listing-card");
    if (!card) return;
    const payload = listingFromCard(card);
    if (!payload.content_name && !payload.content_ids.length) return;
    track("ViewContent", payload);
  });

  const listingDetail = document.querySelector("[data-listing-detail], .listing-detail");
  if (listingDetail) {
    const title = (document.querySelector("h1") || {}).textContent || "";
    const mlsMatch = document.body.textContent.match(/MLS\s*#([A-Z0-9-]+)/i);
    const statusMatch = document.body.textContent.match(/Status:\s*([A-Za-z ]+)/);
    track("ViewContent", {
      content_name: title.trim(),
      content_category: statusMatch ? statusMatch[1].trim() : "",
      content_ids: mlsMatch ? [mlsMatch[1]] : [],
      content_type: "home_listing"
    });
  }

  const trim = (value) => String(value || "").trim();
  const sellerIntakeUrl = () => trim(config.leadIntakeUrl);
  const buyerIntakeUrl = () => trim(config.buyerLeadUrl);
  const intakeUrlFor = (type) => (type === "buyer_alert" ? buyerIntakeUrl() : sellerIntakeUrl());

  const fieldValue = (form, name) => {
    const field = form.elements.namedItem(name);
    if (!field) return "";
    if (field instanceof RadioNodeList) return String(field.value || "").trim();
    if (field.type === "checkbox") return field.checked;
    return String(field.value || "").trim();
  };

  const selectedValues = (form, name) =>
    [...form.querySelectorAll(`input[name="${name}"]:checked`)].map((input) => input.value);

  const setStatus = (form, text, kind) => {
    const status = form.querySelector("[data-lead-status]");
    if (!status) return;
    status.hidden = !text;
    status.textContent = text || "";
    status.dataset.kind = kind || "";
  };

  const showSuccess = (form, message) => {
    form.classList.add("is-sent");
    const success = form.querySelector("[data-lead-success]");
    if (success) {
      success.hidden = false;
      const copy = success.querySelector("[data-lead-success-copy]");
      if (copy) copy.textContent = message;
    }
    [...form.elements].forEach((el) => {
      if (el.matches("button, input, select, textarea")) el.disabled = true;
    });
    const button = form.querySelector('button[type="submit"]');
    if (button) button.textContent = "Sent";
  };

  const sellerPayload = (form) => {
    const notes = [
      fieldValue(form, "notes"),
      fieldValue(form, "schoolDistrict") ? `School district / area: ${fieldValue(form, "schoolDistrict")}` : "",
      fieldValue(form, "timeline") ? `Selling timeline: ${fieldValue(form, "timeline")}` : ""
    ].filter(Boolean).join("\n");
    return {
      address: fieldValue(form, "address"),
      name: fieldValue(form, "name"),
      email: fieldValue(form, "email"),
      phone: fieldValue(form, "phone"),
      notes: notes.slice(0, 4000),
      source: "adamdruckgroup.com"
    };
  };

  const buyerPayload = (form) => ({
    type: "buyer_alert",
    name: fieldValue(form, "name"),
    email: fieldValue(form, "email"),
    phone: fieldValue(form, "phone"),
    priceRange: fieldValue(form, "priceRange"),
    schoolDistricts: selectedValues(form, "schoolDistricts"),
    propertyType: fieldValue(form, "propertyType"),
    page: location.pathname,
    source: new URLSearchParams(location.search).get("utm_source") || "website",
    submittedAt: new Date().toISOString()
  });

  const validate = (form, type) => {
    if (typeof form.reportValidity === "function" && !form.reportValidity()) return false;
    if (type === "buyer_alert" && !selectedValues(form, "schoolDistricts").length) {
      setStatus(form, "Choose at least one school district or area.", "error");
      return false;
    }
    const honey = form.elements.namedItem("_honey");
    if (honey && String(honey.value || "").trim()) return false;
    return true;
  };

  const postIntake = async (url, payload, type) => {
    const headers = { "Content-Type": "application/json", Accept: "application/json" };
    const key = type === "seller_valuation" ? trim(config.leadIntakeKey) : "";
    if (key) {
      const headerName = trim(config.leadIntakeKeyHeader) || "X-Api-Key";
      headers[headerName] = headerName.toLowerCase() === "authorization" ? `Bearer ${key}` : key;
    }
    const response = await fetch(url, {
      method: "POST",
      headers,
      body: JSON.stringify(payload)
    });
    if (!response.ok) throw new Error(String(response.status));
    return response;
  };

  const fallbackSubmit = (form) => {
    form.dataset.leadFallback = "1";
    HTMLFormElement.prototype.submit.call(form);
  };

  document.querySelectorAll("form[data-lead-type]").forEach((form) => {
    const type = form.dataset.leadType;
    const button = form.querySelector('button[type="submit"]');
    const label = button ? button.textContent : "";

    form.addEventListener("submit", async (event) => {
      if (form.dataset.leadFallback === "1") return;
      if (!validate(form, type)) {
        event.preventDefault();
        return;
      }

      const url = intakeUrlFor(type);
      if (!url) {
        markLead(type);
        return;
      }

      event.preventDefault();
      if (button) {
        button.disabled = true;
        button.textContent = "Sending…";
      }
      setStatus(form, "Sending your request…", "pending");

      const payload = type === "buyer_alert" ? buyerPayload(form) : sellerPayload(form);
      try {
        await postIntake(url, payload, type);
        markLead(type);
        setStatus(form, "", "");
        showSuccess(
          form,
          type === "buyer_alert"
            ? "You're on the list. We'll send York County coming-soon, price-drop, and back-on-market alerts that match what you asked for."
            : "Request received. The Adam Druck Group will prepare a local valuation from comparable sales, usually within one business day."
        );
      } catch (err) {
        setStatus(
          form,
          "The team intake desk did not respond. Sending this through the backup inbox instead.",
          "error"
        );
        markLead(type);
        fallbackSubmit(form);
      } finally {
        if (button && !form.classList.contains("is-sent")) {
          button.disabled = false;
          button.textContent = label;
        }
      }
    });
  });

  const metric = (value, format) => {
    if (value == null || value === "") return null;
    if (format === "money") {
      const formatted = money(value);
      return formatted ? { text: formatted, empty: false } : null;
    }
    if (format === "days") {
      const formatted = formatDays(value);
      return formatted ? { text: formatted, empty: false } : null;
    }
    const n = Number(value);
    return Number.isFinite(n) ? { text: String(n), empty: false } : null;
  };

  const teamMatches = (listings, area) => {
    const match = area.match || {};
    return listings.filter((row) => {
      if (!ON_MARKET.includes(row.status)) return false;
      if (match.zip) return String(row.zip || "") === String(match.zip);
      if (match.city) return String(row.city || "").toLowerCase() === String(match.city).toLowerCase();
      return false;
    });
  };

  const renderHighlights = (root, highlights) => {
    const host = root.querySelector("[data-pulse-highlights]");
    if (!host) return;
    const groups = [
      ["comingSoon", "Coming Soon"],
      ["priceDrops", "Price Drops"],
      ["backOnMarket", "Back on Market"]
    ];
    if (Array.isArray(highlights && highlights.highDom) && highlights.highDom.length) {
      groups.push(["highDom", "High DOM"]);
    }
    const blocks = [];
    groups.forEach(([key, label]) => {
      const rows = Array.isArray(highlights && highlights[key]) ? highlights[key] : [];
      const usable = rows.filter((row) => row && (row.address || row.mls));
      const section = document.createElement("div");
      section.className = "pulse-highlights__group";
      const heading = document.createElement("h3");
      heading.textContent = label;
      section.appendChild(heading);
      if (!usable.length) {
        const empty = document.createElement("p");
        empty.className = "pulse-empty";
        empty.textContent = `No ${label.toLowerCase()} homes in the current York County snapshot.`;
        section.appendChild(empty);
      } else {
        const list = document.createElement("ul");
        list.className = "pulse-highlights__list";
        usable.forEach((row) => {
          const item = document.createElement("li");
          const title = [row.address, row.city, row.state, row.zip, row.county].filter(Boolean).join(", ");
          const bits = [row.status, money(row.price), row.previousPrice ? `was ${money(row.previousPrice)}` : "", row.dropPercent != null ? `${row.dropPercent}% drop` : "", row.mls ? `MLS #${row.mls}` : ""]
            .filter(Boolean)
            .join(" · ");
          if (row.url && /^https?:\/\//i.test(row.url)) {
            const link = document.createElement("a");
            link.href = row.url;
            link.target = "_blank";
            link.rel = "noopener";
            link.textContent = title || row.mls;
            item.appendChild(link);
          } else {
            const strong = document.createElement("strong");
            strong.textContent = title || row.mls;
            item.appendChild(strong);
          }
          if (bits) {
            const meta = document.createElement("span");
            meta.textContent = bits;
            item.appendChild(meta);
          }
          list.appendChild(item);
        });
        section.appendChild(list);
      }
      blocks.push(section);
    });
    host.replaceChildren(...blocks);
  };

  const renderPulse = (root, listings, pulse) => {
    const areasHost = root.querySelector("[data-pulse-areas]");
    const updated = root.querySelector("[data-pulse-updated]");
    const areas = Array.isArray(pulse && pulse.areas) ? pulse.areas : [];
    if (updated) {
      updated.textContent = pulse && pulse.updated
        ? `Updated ${pulse.updated}. York County market activity across 17402 and surrounding school districts.`
        : "York County market activity across 17402 and surrounding school districts.";
    }
    if (!areasHost) return;
    if (!areas.length) {
      areasHost.innerHTML = '<p class="pulse-empty">Area figures will appear here when market-pulse.json includes them.</p>';
      return;
    }
    areasHost.replaceChildren(...areas.map((area) => {
      const card = document.createElement("article");
      card.className = "pulse-card";
      const title = document.createElement("h3");
      title.textContent = area.label || area.id || "Area";
      card.appendChild(title);

      const match = area.match || {};
      const canCountTeam = Boolean(match.zip || match.city);
      const team = canCountTeam ? teamMatches(listings, area) : [];
      const teamLine = document.createElement("p");
      teamLine.className = "pulse-card__team";
      if (canCountTeam) {
        const active = team.filter((row) => ["Active", "Coming Soon", "New Listing"].includes(row.status)).length;
        const pending = team.filter((row) => ["Pending", "Under Contract"].includes(row.status)).length;
        teamLine.textContent = `Adam Druck Group listings now: ${active} on market` + (pending ? `, ${pending} pending` : "");
      } else {
        teamLine.textContent = "Adam Druck Group listing counts for this school district are available from the team.";
      }
      card.appendChild(teamLine);

      const dl = document.createElement("dl");
      [
        ["Median list price", metric(area.medianListPrice, "money")],
        ["Median sold price", metric(area.medianSoldPrice, "money")],
        ["Median days on market", metric(area.medianDaysOnMarket, "days")],
        ["Active listings", metric(area.activeCount)],
        ["Coming soon", metric(area.comingSoonCount)],
        ["Price drops", metric(area.priceDropCount)],
        ["Back on market", metric(area.backOnMarketCount)]
      ].forEach(([label, value]) => {
        if (!value) return;
        const wrap = document.createElement("div");
        const dt = document.createElement("dt");
        dt.textContent = label;
        const dd = document.createElement("dd");
        dd.textContent = value.text;
        wrap.append(dt, dd);
        dl.appendChild(wrap);
      });
      card.appendChild(dl);
      return card;
    }));
    renderHighlights(root, pulse && pulse.highlights);
  };

  const PUBLIC_DEAL_FIELDS = ["mls", "address", "city", "county", "price", "previousPrice", "dropPercent", "beds", "baths", "sqft", "dom", "status", "tag"];
  const PRIVATE_DEAL_FIELDS = ["arv", "remarks", "privateRemarks", "ownerNotes", "notes", "flipProfit", "marketValue"];

  const publicDealRow = (row) => {
    if (!row || typeof row !== "object") return null;
    const clean = {};
    PUBLIC_DEAL_FIELDS.forEach((key) => {
      if (row[key] != null && row[key] !== "") clean[key] = row[key];
    });
    if (!clean.address && !clean.mls) return null;
    return clean;
  };

  const highlightsFromDeals = (payload) => {
    const rows = Array.isArray(payload && payload.listings) ? payload.listings : [];
    const highlights = { comingSoon: [], priceDrops: [], backOnMarket: [], highDom: [] };
    rows.forEach((row) => {
      const clean = publicDealRow(row);
      if (!clean) return;
      if (PRIVATE_DEAL_FIELDS.some((key) => Object.prototype.hasOwnProperty.call(row, key))) return;
      const tag = String(clean.tag || "");
      if (/price drop/i.test(tag)) highlights.priceDrops.push(clean);
      else if (/back on market/i.test(tag)) highlights.backOnMarket.push(clean);
      else if (/coming soon/i.test(tag)) highlights.comingSoon.push(clean);
      else if (/high dom/i.test(tag)) highlights.highDom.push(clean);
    });
    return highlights;
  };

  const loadLocalPulse = () =>
    fetch(config.marketPulseUrl || "/market-pulse.json", { cache: "no-cache" }).then((res) => {
      if (!res.ok) throw new Error("pulse");
      return res.json();
    }).catch(() => ({ areas: [], highlights: {} }));

  const loadLiveBuyerDeals = () => {
    const url = trim(config.publicBuyerDealsUrl);
    if (!url) return Promise.resolve(null);
    const headers = { Accept: "application/json" };
    const key = trim(config.publicBuyerDealsKey);
    if (key) headers["x-buyer-deals-key"] = key;
    return fetch(url, { cache: "no-cache", headers }).then((res) => {
      if (!res.ok) throw new Error(String(res.status));
      return res.json();
    }).then((payload) => ({
      highlights: highlightsFromDeals(payload),
      updated: payload && payload.generatedAt ? String(payload.generatedAt).slice(0, 10) : null,
      live: true
    })).catch(() => null);
  };

  const HIGHLIGHT_BUCKETS = ["comingSoon", "priceDrops", "backOnMarket"];

  const mergeHighlights = (localHighlights, liveHighlights) => {
    const local = localHighlights && typeof localHighlights === "object" ? localHighlights : {};
    const live = liveHighlights && typeof liveHighlights === "object" ? liveHighlights : {};
    const merged = {};
    HIGHLIGHT_BUCKETS.forEach((key) => {
      const liveRows = Array.isArray(live[key]) ? live[key] : [];
      const localRows = Array.isArray(local[key]) ? local[key] : [];
      merged[key] = liveRows.length ? liveRows : localRows;
    });
    const liveHighDom = Array.isArray(live.highDom) ? live.highDom : [];
    const localHighDom = Array.isArray(local.highDom) ? local.highDom : [];
    if (liveHighDom.length) merged.highDom = liveHighDom;
    else if (localHighDom.length) merged.highDom = localHighDom;
    return merged;
  };

  const pulseRoots = [...document.querySelectorAll("[data-market-pulse]")];
  if (pulseRoots.length) {
    Promise.all([
      fetch(config.listingsUrl || "/listings.json", { cache: "no-cache" }).then((res) => {
        if (!res.ok) throw new Error("listings");
        return res.json();
      }),
      loadLocalPulse(),
      loadLiveBuyerDeals()
    ]).then(([listingData, pulse, live]) => {
      const listings = Array.isArray(listingData.listings) ? listingData.listings : [];
      const merged = Object.assign({}, pulse || {});
      merged.highlights = mergeHighlights(pulse && pulse.highlights, live && live.highlights);
      if (live && HIGHLIGHT_BUCKETS.some((key) => Array.isArray(live.highlights && live.highlights[key]) && live.highlights[key].length)) {
        merged.liveBuyerDeals = true;
      }
      pulseRoots.forEach((root) => renderPulse(root, listings, merged));
    }).catch(() => {
      pulseRoots.forEach((root) => {
        const areasHost = root.querySelector("[data-pulse-areas]");
        if (areasHost) {
          areasHost.innerHTML = `<p class="pulse-empty">Market figures could not be loaded. Call ${PHONE} or try again shortly.</p>`;
        }
      });
    });
  }
})();
