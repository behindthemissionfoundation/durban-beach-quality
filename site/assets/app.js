// Safe to Swim: a map of every beach, coloured by the chance its water is unsafe.
// Reads data/forecast.json and data/accuracy.json from server 2. No cookies, no trackers.
// "Beaches near me" uses the browser's location on the visitor's own device only: it is never sent anywhere.
"use strict";

(() => {
  const ZONE = "Africa/Johannesburg";
  // Data sits next to this script on server 2, so the same script works on the subdomain and inside WordPress.
  const DATA = new URL("../data/", document.currentScript.src);
  // CARTO Basemaps key for Behind the Mission (free plan). It is public by nature: it sits in every visitor's browser.
  const TILES = "https://basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png?key=cb1_5rth_1_fa22c90771c127af28fbb0ee";
  const TILE_CREDIT = '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>';
  const UNKNOWN = "Not enough information";
  const RISK = {
    "Lower risk": { cls: "lower", label: "Lower risk" },
    "Caution": { cls: "caution", label: "Caution" },
    "High risk": { cls: "high", label: "High risk" },
    [UNKNOWN]: { cls: "unknown", label: "No forecast" },
  };
  const NEAR_KM = 60; // further than this from every beach: probably not in Durban
  const NAMES = {
    "Engine v1": "Our forecast",
    "CWQM (Woz'olwandle)": "Woz'olwandle",
    "Beach track record": "Guess: the beach's last 2 years",
    "Same as last time": "Guess: same as the last test",
    "Always safe": "Guess: always \"safe\"",
    "City open/closed status": "The city's open/closed status",
  };

  const state = { forecast: null, day: 0, selected: null, me: null, query: "", showAll: false, markers: new Map(), map: null, meMarker: null };

  // ---------- small helpers ----------
  function el(tag, attrs, ...children) {
    const node = document.createElement(tag);
    for (const [key, value] of Object.entries(attrs || {})) {
      if (value === null || value === undefined || value === false) continue;
      if (key === "class") node.className = value;
      else if (key.startsWith("on")) node.addEventListener(key.slice(2), value);
      else node.setAttribute(key, value);
    }
    for (const child of children.flat()) {
      if (child === null || child === undefined || child === false || child === "") continue;
      node.append(child instanceof Node ? child : document.createTextNode(String(child)));
    }
    return node;
  }
  const $ = (id) => document.getElementById(id);
  const parseDay = (iso) => { const [y, m, d] = iso.split("-").map(Number); return new Date(Date.UTC(y, m - 1, d, 12)); };
  const fmtDate = (iso, opts) => parseDay(iso).toLocaleDateString("en-ZA", { timeZone: "UTC", ...opts });
  const daysBetween = (a, b) => Math.round((parseDay(b) - parseDay(a)) / 86400000);
  const pct = (x) => (x === null || x === undefined ? "–" : Math.round(x * 100) + "%");
  const fmtKm = (k) => (k < 1 ? Math.max(50, Math.round(k * 20) * 50) + " m" : (k < 10 ? k.toFixed(1) : Math.round(k)) + " km");

  function oneIn(chance) {
    if (chance < 0.02) return "less than 1 in 50";
    if (chance > 0.67) return "more than 2 in 3";
    return "about 1 in " + Math.max(2, Math.round(1 / chance));
  }
  function dayLabel(iso, long) {
    const gap = daysBetween(state.forecast.issue_date, iso);
    if (gap === 0) return "Today";
    if (gap === 1) return "Tomorrow";
    return fmtDate(iso, { weekday: long ? "long" : "short" });
  }
  function ago(iso) {
    const gap = daysBetween(iso, state.forecast.issue_date);
    if (gap <= 0) return "today";
    if (gap === 1) return "yesterday";
    return gap + " days ago";
  }
  function km(a, b) {
    const rad = Math.PI / 180;
    const h = Math.sin((b.lat - a.lat) * rad / 2) ** 2
      + Math.cos(a.lat * rad) * Math.cos(b.lat * rad) * Math.sin((b.lon - a.lon) * rad / 2) ** 2;
    return 12742 * Math.asin(Math.sqrt(h));
  }
  const riskOf = (beach, day) => RISK[beach.days[day === undefined ? state.day : day].risk] || RISK[UNKNOWN];
  const theDay = () => state.forecast.beaches[0].days[state.day].date;
  // "today", "tomorrow", "on Saturday"
  const when = () => (state.day === 0 ? "today" : state.day === 1 ? "tomorrow" : "on " + dayLabel(theDay(), true));
  const beachById = (id) => state.forecast.beaches.find((b) => b.id === id);

  // ---------- map ----------
  function pinIcon(beach) {
    const on = state.selected === beach.id;
    const zoom = state.map ? state.map.getZoom() : 10;
    const size = on ? 34 : zoom <= 10 ? 14 : zoom <= 12 ? 18 : 24;
    return L.divIcon({
      className: "swim-pin-wrap",
      html: '<span class="swim-pin swim-pin--' + riskOf(beach).cls + (on ? " is-on" : "") + '"></span>',
      iconSize: [size, size],
      iconAnchor: [size / 2, size / 2],
    });
  }
  function drawPins() {
    for (const beach of state.forecast.beaches) {
      const marker = state.markers.get(beach.id);
      marker.setIcon(pinIcon(beach));
      marker.setZIndexOffset(state.selected === beach.id ? 1000 : 0);
    }
  }
  function makeMap() {
    // On phones one finger must scroll the page, not the map: the map moves only after a tap on it.
    const touch = window.matchMedia("(pointer: coarse)").matches;
    const map = L.map("swim-map", { scrollWheelZoom: false, dragging: !touch });
    L.tileLayer(TILES, { attribution: TILE_CREDIT, maxZoom: 18 }).addTo(map);
    for (const beach of state.forecast.beaches) {
      const marker = L.marker([beach.lat, beach.lon], { icon: pinIcon(beach), title: beach.name, alt: beach.name, riseOnHover: true })
        .addTo(map)
        .on("click", () => select(beach.id));
      marker.bindTooltip(beach.name, { direction: "top", offset: [0, -12] });
      state.markers.set(beach.id, marker);
    }
    // The page scrolls past the map; the mouse wheel zooms it only after a click on it.
    map.on("click", () => map.scrollWheelZoom.enable());
    map.on("zoomend", drawPins);
    map.getContainer().addEventListener("mouseleave", () => map.scrollWheelZoom.disable());
    if (touch) {
      const hint = el("div", { class: "swim-maphint", "aria-hidden": "true" }, "Tap the map to move it");
      map.getContainer().append(hint);
      map.on("click", () => { map.dragging.enable(); hint.hidden = true; });
      // Scrolled away from the map: lock it again so the page scrolls freely next time.
      new IntersectionObserver(([entry]) => {
        if (entry.intersectionRatio < 0.3 && map.dragging.enabled()) { map.dragging.disable(); hint.hidden = false; }
      }, { threshold: [0, 0.3] }).observe(map.getContainer());
    }
    state.map = map;
    fitAll();
    drawPins();
  }
  function fitAll() {
    state.map.fitBounds(state.forecast.beaches.map((b) => [b.lat, b.lon]), { padding: [24, 24] });
  }

  // ---------- day buttons ----------
  function setDay(i) {
    state.day = i;
    drawDays();
    drawPins();
    drawPanel();
  }
  function drawDays() {
    $("swim-days").replaceChildren(...state.forecast.beaches[0].days.map((d, i) => el("button", {
      type: "button",
      class: "swim-day" + (i === state.day ? " is-on" : ""),
      "aria-pressed": i === state.day ? "true" : "false",
      onclick: () => setDay(i),
    }, dayLabel(d.date), el("small", {}, fmtDate(d.date, { day: "numeric", month: "short" })))));
  }

  // ---------- side panel: list ----------
  function badge(beach, big) {
    const r = riskOf(beach);
    return el("span", { class: "swim-badge swim-badge--" + r.cls + (big ? " swim-badge--big" : "") }, r.label);
  }
  function row(beach, distance) {
    return el("li", {},
      el("button", { type: "button", class: "swim-row", onclick: () => select(beach.id, true) },
        el("span", { class: "swim-row__name" }, beach.name,
          distance === undefined ? null : el("small", {}, fmtKm(distance) + " away")),
        badge(beach),
        el("span", { class: "swim-row__go", "aria-hidden": "true" }, "→")));
  }
  function summary() {
    const c = { lower: 0, caution: 0, high: 0, unknown: 0 };
    for (const b of state.forecast.beaches) c[riskOf(b).cls] += 1;
    const parts = [
      c.high && c.high + " high risk",
      c.caution && c.caution + " caution",
      c.lower && c.lower + " lower risk",
      c.unknown && c.unknown + " with no recent test",
    ].filter(Boolean);
    return [c, el("p", { class: "swim-summary" }, el("strong", {}, dayLabel(theDay(), true) + ": "), parts.join(" · "))];
  }
  function listView() {
    const all = state.forecast.beaches;
    const q = state.query.trim().toLowerCase();
    const [c, line] = summary();
    let items;
    let title;
    let foot = null;
    if (q) {
      items = all.filter((b) => b.name.toLowerCase().includes(q)).map((b) => [b]);
      title = items.length ? "Matching beaches" : "No beach matches “" + state.query.trim() + "”";
    } else if (state.me) {
      items = all.map((b) => [b, km(state.me, b)]).sort((a, b) => a[1] - b[1]).slice(0, 6);
      title = "Closest to you";
      foot = el("p", { class: "swim-note" }, "Your location stays on your device. We never see it.");
    } else if (state.showAll) {
      items = all.map((b) => [b]);
      title = "All beaches, north to south";
    } else {
      items = all.filter((b) => ["high", "caution"].includes(riskOf(b).cls)).map((b) => [b]);
      title = items.length ? "Take care " + when() : "No beach is above lower risk " + when() + ".";
    }
    const more = !q && !state.me
      ? el("button", { type: "button", class: "swim-link", onclick: () => { state.showAll = !state.showAll; drawPanel(); } },
          state.showAll ? "Show fewer" : "Show all " + all.length + " beaches")
      : null;
    return [
      line,
      el("div", { class: "swim-search" },
        el("label", { for: "swim-find", class: "swim-sr" }, "Find a beach"),
        el("input", {
          id: "swim-find", type: "search", placeholder: "Find a beach…", autocomplete: "off", value: state.query,
          oninput: (e) => { state.query = e.target.value; drawPanel(true); },
        })),
      el("h3", { class: "swim-h" }, title),
      items.length ? el("ol", { class: "swim-list" }, items.map(([b, d]) => row(b, d))) : null,
      !q && !state.me && !state.showAll ? el("p", { class: "swim-hint" }, "Tap a pin on the map for any beach.") : null,
      more, foot,
    ];
  }

  // ---------- side panel: one beach ----------
  function detailView(beach) {
    const d = beach.days[state.day];
    const last = beach.last_test;
    const chance = d.chance === null
      ? el("p", { class: "swim-chance" }, "No recent test, so no forecast. ",
          el("a", { href: "https://beachwater.durban.gov.za/" }, "Check the city's results."))
      : el("p", { class: "swim-chance" }, "Chance the water is unsafe " + when() + ": ", el("strong", {}, oneIn(d.chance)));
    const strip = el("div", { class: "swim-strip", role: "group", "aria-label": "Pick a day" },
      beach.days.map((x, i) => el("button", {
        type: "button",
        class: "swim-strip__day swim-strip__day--" + riskOf(beach, i).cls + (i === state.day ? " is-on" : ""),
        "aria-pressed": i === state.day ? "true" : "false",
        onclick: () => setDay(i),
      }, el("b", {}, dayLabel(x.date)), pct(x.chance))));
    const status = beach.city_status ? beach.city_status.charAt(0) + beach.city_status.slice(1).toLowerCase() : "Not published";
    const facts = el("dl", { class: "swim-facts" },
      el("div", {}, el("dt", {}, "Last city test"),
        el("dd", {}, last ? fmtDate(last.date, { day: "numeric", month: "short" }) + ", " + ago(last.date) : "None")),
      el("div", {}, el("dt", {}, "E. coli per 100 mL"),
        el("dd", { class: last && last.unsafe ? "is-bad" : null }, last ? last.ecoli + (last.unsafe ? " (unsafe)" : "") : "–")),
      el("div", {}, el("dt", {}, "Grade, last 12 months"),
        el("dd", {}, beach.grade + (beach.grade === "Not enough tests" ? " (" + beach.grade_tests + ")" : ""))),
      el("div", {}, el("dt", {}, "City says"), el("dd", {}, status)));
    const tests = beach.recent_tests.map((t) => el("li", { class: t.unsafe ? "is-bad" : null },
      el("span", {}, fmtDate(t.date, { day: "numeric", month: "short", year: "numeric" })),
      el("span", {}, t.ecoli + (t.unsafe ? " · unsafe" : ""))));
    return [
      el("button", { type: "button", class: "swim-link swim-back", onclick: () => select(null) }, "← Back to the list"),
      el("h3", { class: "swim-name", id: "swim-name", tabindex: "-1" }, beach.name),
      el("div", { class: "swim-badges" }, badge(beach, true),
        state.me ? el("span", { class: "swim-away" }, fmtKm(km(state.me, beach)) + " from you") : null),
      chance, strip, facts,
      el("details", { class: "swim-more" }, el("summary", {}, "Recent tests (E. coli per 100 mL)"),
        tests.length ? el("ul", { class: "swim-tests" }, tests) : el("p", {}, "No published tests.")),
      el("p", { class: "swim-links" },
        el("a", { class: "swim-btn swim-btn--small", href: "https://www.google.com/maps/dir/?api=1&destination=" + beach.lat + "," + beach.lon, rel: "noopener", target: "_blank" }, "Directions ↗")),
    ];
  }

  function drawPanel(keepFocus) {
    const beach = beachById(state.selected);
    $("swim-view").replaceChildren(...(beach ? detailView(beach) : listView()).filter(Boolean));
    if (keepFocus) {
      const box = $("swim-find");
      box.focus();
      box.setSelectionRange(box.value.length, box.value.length);
    }
  }

  function select(id, pan) {
    state.selected = id;
    drawPins();
    drawPanel();
    history.replaceState(null, "", id ? "#beach=" + id : location.pathname + location.search);
    const beach = beachById(id);
    if (!beach) return;
    if (pan) state.map.setView([beach.lat, beach.lon], Math.max(state.map.getZoom(), 13));
    // On phones the panel sits under the map: bring it into view.
    if (window.matchMedia("(max-width: 899px)").matches) $("swim-panel").scrollIntoView({ behavior: "smooth", block: "start" });
    $("swim-name").focus({ preventScroll: true });
  }

  // ---------- location ----------
  function nearMe(fromBanner) {
    const btn = $("swim-near");
    const say = (text) => { $("swim-locmsg").textContent = text; };
    if (!("geolocation" in navigator)) { say("Your browser cannot share your location. Search for a beach instead."); return; }
    btn.disabled = true;
    say("Finding you…");
    // Some computers never answer (for example a Mac with Location Services off for the browser): stop waiting.
    let answered = false;
    const STUCK = "Your device has not shared a location. On a computer, check that Location Services is on "
      + "for your browser (Mac: System Settings › Privacy & Security; Windows: Settings › Privacy › Location). "
      + "Or tap a pin or search for a beach.";
    const watchdog = setTimeout(() => { if (!answered) { btn.disabled = false; say(STUCK); } }, 12000);
    navigator.geolocation.getCurrentPosition((pos) => {
      answered = true;
      clearTimeout(watchdog);
      btn.disabled = false;
      const me = { lat: pos.coords.latitude, lon: pos.coords.longitude };
      const nearest = state.forecast.beaches.map((b) => [b, km(me, b)]).sort((a, b) => a[1] - b[1]);
      if (nearest[0][1] > NEAR_KM) {
        say("You seem to be far from Durban, so the map shows every beach.");
        fitAll();
        return;
      }
      say("");
      Object.assign(state, { me, selected: null, query: "", showAll: false });
      if (state.meMarker) state.meMarker.remove();
      state.meMarker = L.marker([me.lat, me.lon], {
        icon: L.divIcon({ className: "swim-pin-wrap", html: '<span class="swim-me"></span>', iconSize: [18, 18], iconAnchor: [9, 9] }),
        keyboard: false, interactive: false, zIndexOffset: 2000,
      }).addTo(state.map);
      state.map.fitBounds([[me.lat, me.lon], ...nearest.slice(0, 3).map(([b]) => [b.lat, b.lon])], { padding: [40, 40], maxZoom: 14 });
      drawPins();
      drawPanel();
      // From the banner on a phone, show the map and the closest beaches straight away.
      if (fromBanner === true && window.matchMedia("(max-width: 899px)").matches) {
        $("swim-days").scrollIntoView({ behavior: "smooth", block: "start" });
      }
    }, (err) => {
      answered = true;
      clearTimeout(watchdog);
      btn.disabled = false;
      say(err.code === 1 ? "Location not shared. Tap a pin or search for a beach instead." : STUCK);
    }, { enableHighAccuracy: false, timeout: 10000, maximumAge: 600000 });
  }

  // ---------- accuracy ----------
  function scoreTable(caption, scores) {
    const names = Object.keys(NAMES).filter((n) => scores[n]);
    if (!names.length) return null;
    return el("div", { class: "swim-table" }, el("table", {},
      el("caption", {}, caption),
      el("thead", {}, el("tr", {},
        el("th", { scope: "col" }, "Forecast"),
        el("th", { scope: "col" }, "Unsafe days caught"),
        el("th", { scope: "col" }, "False alarms"),
        el("th", { scope: "col" }, "Penalty (lower is better)"))),
      el("tbody", {}, names.map((n) => {
        const s = scores[n];
        return el("tr", { class: n === "Engine v1" ? "is-ours" : null },
          el("th", { scope: "row" }, NAMES[n]),
          el("td", {}, pct(s.caught) + " of " + s.unsafe),
          el("td", {}, pct(s.false_alarm_rate)),
          el("td", {}, s.penalty.toFixed(2)));
      }))));
  }
  async function accuracy() {
    const box = $("swim-accuracy");
    if (!box) return;
    try {
      const a = await load("accuracy.json");
      const ours = a.all_beaches["Engine v1"];
      const n = ours.beach_days.toLocaleString("en-ZA");
      const period = fmtDate(a.period[0], { month: "long", year: "numeric" }) + " to " + fmtDate(a.period[1], { month: "long", year: "numeric" });
      const tables = [scoreTable("All " + n + " city tests, " + period, a.all_beaches)];
      if (a.where_cwqm_runs) tables.push(scoreTable("Only the 6 central beaches Woz'olwandle covers", a.where_cwqm_runs));
      box.replaceChildren(
        el("p", {}, "Tested on " + n + " past lab results, it warned about ",
          el("strong", {}, Math.round(ours.caught * 10) + " in 10 unsafe days"),
          " and gave a false alarm on about ",
          el("strong", {}, "1 in " + Math.round(1 / Math.max(ours.false_alarm_rate, 0.01)) + " safe days"), "."),
        el("details", { class: "swim-more" }, el("summary", {}, "See the full scores"), tables.filter(Boolean)));
    } catch (err) {
      box.textContent = "The scores could not be loaded.";
    }
  }

  async function load(path) {
    const reply = await fetch(new URL(path, DATA), { cache: "no-cache" });
    if (!reply.ok) throw new Error(path + ": " + reply.status);
    return reply.json();
  }

  async function main() {
    accuracy();
    if (!$("swim-map") || typeof L === "undefined") return;
    try {
      state.forecast = await load("forecast.json");
    } catch (err) {
      $("swim-issued").textContent = "Today's forecast could not be loaded. Please try again later, or check the city's results.";
      return;
    }
    const f = state.forecast;
    const made = new Date(f.made_at).toLocaleString("en-ZA", { timeZone: ZONE, weekday: "short", day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });
    $("swim-issued").textContent = "Updated " + made;
    const wanted = (location.hash.match(/beach=([a-z0-9-]+)/) || [])[1];
    if (beachById(wanted)) state.selected = wanted;
    makeMap();
    drawDays();
    drawPanel();
    $("swim-near").addEventListener("click", () => nearMe(false));
    if (state.selected) {
      const b = beachById(state.selected);
      state.map.setView([b.lat, b.lon], 14);
    } else {
      askForLocation();
    }
  }

  // ---------- the "find the closest beach" banner, shown as soon as the page opens ----------
  // The browser's own permission prompt only appears after the visitor taps "Use my location".
  // "Not now" is remembered for this browser tab only (sessionStorage, never sent anywhere).
  const ASKED = "swim-location-asked";
  async function askForLocation() {
    if (!("geolocation" in navigator)) return;
    try { if (sessionStorage.getItem(ASKED)) return; } catch (err) { /* storage blocked: ask anyway */ }
    let permission = "prompt";
    try {
      permission = (await navigator.permissions.query({ name: "geolocation" })).state;
    } catch (err) { /* older browsers: show the banner */ }
    if (permission === "denied") return;
    if (permission === "granted") { nearMe(true); return; } // already allowed before: no need to ask again
    const close = () => {
      banner.remove();
      document.removeEventListener("keydown", onKey);
      try { sessionStorage.setItem(ASKED, "1"); } catch (err) { /* ignore */ }
    };
    const onKey = (e) => { if (e.key === "Escape") close(); };
    const yes = el("button", { type: "button", class: "swim-btn swim-btn--orange", onclick: () => { close(); nearMe(true); } }, "📍 Use my location");
    const banner = el("section", { class: "swim swim-ask", role: "region", "aria-label": "Find the closest beach" },
      el("p", { class: "swim-ask__title" }, "Find your closest beach"),
      el("p", { class: "swim-ask__text" },
        "Share your location and we'll show the beaches nearest to you and how clean their water is likely to be. ",
        "It stays on your device: we never see it or store it."),
      el("p", { class: "swim-ask__note" }, "After you tap the button, your browser will ask you to allow it."),
      el("div", { class: "swim-ask__buttons" }, yes,
        el("button", { type: "button", class: "swim-link", onclick: close }, "Not now")));
    document.body.append(banner);
    document.addEventListener("keydown", onKey);
  }

  // Phones colour the strip by the camera and clock from the page. Tell them the header's colour, and keep it in
  // step when the header turns white (scrolled) or black (menu open).
  function syncPhoneTopColour() {
    const header = document.querySelector(".site-header");
    const inner = header && header.querySelector(".site-header__inner");
    if (!header || !inner) return;
    let meta = document.querySelector('meta[name="theme-color"]');
    if (!meta) { meta = document.createElement("meta"); meta.name = "theme-color"; document.head.append(meta); }
    // Safari on iOS 26 and later ignores theme-color and uses the page background, so paint that too.
    const sync = () => {
      const colour = getComputedStyle(inner).backgroundColor;
      meta.content = colour;
      document.documentElement.style.setProperty("--swim-top", colour);
      document.documentElement.classList.add("swim-top-colour");
    };
    sync();
    const watch = new MutationObserver(() => requestAnimationFrame(sync));
    watch.observe(header, { attributes: true, attributeFilter: ["class", "data-mobile-toggle-visible"] });
    watch.observe(document.body, { attributes: true, attributeFilter: ["class"] });
    watch.observe(document.documentElement, { attributes: true, attributeFilter: ["class"] });
    inner.addEventListener("transitionend", sync);
  }

  syncPhoneTopColour();
  main();
})();
