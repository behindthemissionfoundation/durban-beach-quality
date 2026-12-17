// Safe to Swim: renders data/forecast.json and data/accuracy.json. No cookies, no trackers, no outside requests.
"use strict";

const ZONE = "Africa/Johannesburg";
// Data sits next to this script on server 2, so the same script works on the subdomain and inside WordPress.
const DATA = new URL("../data/", document.currentScript.src);
const RISK_CLASS = {
  "Lower risk": "risk-lower",
  "Caution": "risk-caution",
  "High risk": "risk-high",
  "Not enough information": "risk-unknown",
};
const NAMES = {
  "Engine v1": "Our forecast (Engine v1)",
  "CWQM (Woz'olwandle)": "Woz'olwandle",
  "Beach track record": "Simple guess: the beach's last 2 years",
  "Same as last time": "Simple guess: same as the last test",
  "Always safe": "Simple guess: always \"safe\"",
  "City open/closed status": "The city's open/closed status",
};
const ORDER = Object.keys(NAMES);

function el(tag, attrs, ...children) {
  const node = document.createElement(tag);
  for (const [key, value] of Object.entries(attrs || {})) {
    if (key === "class") node.className = value;
    else node.setAttribute(key, value);
  }
  for (const child of children) {
    if (child === null || child === undefined) continue;
    node.append(child instanceof Node ? child : document.createTextNode(String(child)));
  }
  return node;
}

function parseDay(iso) {
  const [y, m, d] = iso.split("-").map(Number);
  return new Date(Date.UTC(y, m - 1, d, 12));
}

function fmtDate(iso, opts) {
  return parseDay(iso).toLocaleDateString("en-ZA", { timeZone: "UTC", ...opts });
}

function daysBetween(a, b) {
  return Math.round((parseDay(b) - parseDay(a)) / 86400000);
}

function oneIn(chance) {
  if (chance === null) return null;
  if (chance < 0.02) return "less than 1 in 50";
  if (chance > 0.67) return "more than 2 in 3";
  return "about 1 in " + Math.max(2, Math.round(1 / chance));
}

function dayLabel(iso, issue) {
  const gap = daysBetween(issue, iso);
  if (gap === 0) return "Today";
  if (gap === 1) return "Tomorrow";
  return fmtDate(iso, { weekday: "short" });
}

function ago(iso, issue) {
  const gap = daysBetween(iso, issue);
  if (gap <= 0) return "today";
  if (gap === 1) return "yesterday";
  return gap + " days ago";
}

function card(beach, issue) {
  const today = beach.days[0];
  const top = el("div", { class: "card-top" },
    el("h3", {}, beach.name),
    el("span", { class: "pill " + RISK_CLASS[today.risk] }, today.risk));
  const chance = today.chance === null
    ? el("p", { class: "chance" }, "No recent test, so no forecast. ",
        el("a", { href: "https://beachwater.durban.gov.za/" }, "Check the city's results."))
    : el("p", { class: "chance" }, "Chance of unsafe water today: ", el("strong", {}, oneIn(today.chance)));
  const days = el("div", { class: "days", "aria-label": "Next days" },
    ...beach.days.map((d) => el("div", { class: "day " + RISK_CLASS[d.risk] },
      el("b", {}, dayLabel(d.date, issue)), d.chance === null ? "–" : Math.round(d.chance * 100) + "%")));

  const last = beach.last_test;
  const facts = el("dl", { class: "facts" },
    el("div", {}, el("dt", {}, "Last test"),
      el("dd", {}, last ? fmtDate(last.date, { day: "numeric", month: "short" }) + " (" + ago(last.date, issue) + ")" : "None")),
    el("div", {}, el("dt", {}, "E. coli per 100 mL"),
      el("dd", { class: last && last.unsafe ? "unsafe" : "" }, last ? last.ecoli + (last.unsafe ? " (unsafe)" : "") : "–")),
    el("div", {}, el("dt", {}, "Grade (last 12 months)"),
      el("dd", {}, beach.grade + (beach.grade === "Not enough tests" ? " (" + beach.grade_tests + ")" : ""))),
    el("div", {}, el("dt", {}, "City status"),
      el("dd", {}, beach.city_status ? beach.city_status.charAt(0) + beach.city_status.slice(1).toLowerCase() : "Not published")));

  const rows = beach.recent_tests.map((t) => el("tr", {},
    el("td", {}, fmtDate(t.date, { day: "numeric", month: "short", year: "numeric" })),
    el("td", { class: t.unsafe ? "unsafe" : "" }, t.ecoli + (t.unsafe ? " unsafe" : ""))));
  const more = el("details", {},
    el("summary", {}, "Recent tests"),
    rows.length
      ? el("table", { class: "tests" },
          el("thead", {}, el("tr", {}, el("th", { scope: "col" }, "Sampled"), el("th", { scope: "col" }, "E. coli per 100 mL"))),
          el("tbody", {}, ...rows))
      : el("p", { class: "note" }, "No published tests."),
    beach.cwqm_covers ? el("p", { class: "note" }, "Woz'olwandle also forecasts this beach.") : null);

  return el("li", { class: "card", "data-name": beach.name.toLowerCase() }, top, chance, days, facts, more);
}

function scoreTable(caption, scores) {
  const names = ORDER.filter((n) => scores[n]);
  if (!names.length) return null;
  const pct = (x) => (x === null ? "–" : Math.round(x * 100) + "%");
  return el("div", { class: "table-wrap" }, el("table", { class: "scores" },
    el("caption", {}, caption),
    el("thead", {}, el("tr", {},
      el("th", { scope: "col" }, "Forecast"),
      el("th", { scope: "col" }, "Unsafe days caught"),
      el("th", { scope: "col" }, "False alarms on safe days"),
      el("th", { scope: "col" }, "Penalty (lower is better)"))),
    el("tbody", {}, ...names.map((n) => {
      const s = scores[n];
      return el("tr", { class: n === "Engine v1" ? "ours" : "" },
        el("th", { scope: "row" }, NAMES[n]),
        el("td", {}, pct(s.caught) + " of " + s.unsafe),
        el("td", {}, pct(s.false_alarm_rate)),
        el("td", {}, s.penalty.toFixed(2)));
    }))));
}

async function load(path) {
  const reply = await fetch(new URL(path, DATA), { cache: "no-cache" });
  if (!reply.ok) throw new Error(path + ": " + reply.status);
  return reply.json();
}

async function main() {
  if (!document.getElementById("swim-list")) return;
  const list = document.getElementById("swim-list");
  const issued = document.getElementById("swim-issued");
  try {
    const f = await load("forecast.json");
    const made = new Date(f.made_at).toLocaleString("en-ZA", { timeZone: ZONE, hour: "2-digit", minute: "2-digit" });
    issued.textContent = "Forecast for " + fmtDate(f.issue_date, { weekday: "long", day: "numeric", month: "long", year: "numeric" })
      + " · updated " + made + " · " + f.engine;
    list.replaceChildren(...f.beaches.map((b) => card(b, f.issue_date)));
    const find = document.getElementById("swim-find");
    find.addEventListener("input", () => {
      const q = find.value.trim().toLowerCase();
      for (const item of list.children) item.hidden = q !== "" && !item.dataset.name.includes(q);
    });
  } catch (err) {
    issued.textContent = "Today's forecast could not be loaded. Please try again later, or check the city's results.";
  }
  try {
    const a = await load("accuracy.json");
    const box = document.getElementById("swim-accuracy");
    const period = fmtDate(a.period[0], { month: "long", year: "numeric" }) + " to " + fmtDate(a.period[1], { month: "long", year: "numeric" });
    const all = a.all_beaches["Engine v1"];
    const tables = [scoreTable("All " + all.beach_days + " city tests, " + period + ": every beach", a.all_beaches)];
    if (a.where_cwqm_runs) tables.push(scoreTable("Only where Woz'olwandle forecasts (6 central beaches)", a.where_cwqm_runs));
    box.replaceChildren(...tables.filter(Boolean));
  } catch (err) {
    document.getElementById("swim-accuracy").textContent = "The scores could not be loaded.";
  }
}

main();
