# Handover: Safe to Swim (updated 17 December 2026, evening)

Read this first in a new chat. It replaces the chat history. Then read, in order: `docs/DECISIONS.md` (what Andrew decided),
`docs/STANDARDS.md` (rules for every change), `docs/ARCHITECTURE.md`, `docs/EVALUATION.md` (test bench rules),
`docs/DEPLOYMENT.md` (servers and the WordPress page) and the latest lessons in `docs/LESSONS.md` (L42–L45).

## Who and what
- **Andrew** founded and chairs Behind the Mission Foundation NPC (Durban). He is not a developer: explain in plain words,
  give one clear path, step by step, and run things yourself where you can. He gets frustrated by back-and-forth
  instructions and by being asked to do things Claude could do. Ask before anything public, anything sent to other
  people, or anything that costs money.
- **Goal:** a public beach water-quality forecast for every eThekwini beach (chance of unsafe E. coli, today plus 3 days,
  and the SA grade). It must be measurably more accurate than CWQM / Woz'olwandle (Dr Justin Pringle, UKZN). Accuracy is
  judged only on city lab results the engine had not seen (walk-forward, see `docs/EVALUATION.md`).

## Where things are
- Code: GitHub `behindthemissionfoundation/durban-beach-quality` (private). Work branch `claude/cool-maxwell-6x1onu`;
  commit and push there freely.
- Data: private repo `durban-beach-quality-data` (raw city pages and PDFs, and the weather cache), filled by server 2.
- Engine: `engine/` (Python 3.13, uv, typer CLI `uv run swimrisk`). 200 tests pass, 4 skipped (need a test database).
- Website code: `site/` (`assets/app.js`, `assets/embed.css`, Leaflet in `assets/vendor/leaflet/`,
  `wordpress-block.html` = the WordPress page content, `wordpress-page-header-pattern.html`).
- `../cwqm` is reference only (see Limits).

## Live now
- **https://behindthemission.co.za/swim/** (WordPress page 285, published). It has:
  - a blue header with a breadcrumb;
  - a map of all 44 beaches with pins coloured by risk;
  - day buttons;
  - "Beaches near me", plus a location banner shown on arrival;
  - a side panel with a list or the details of one beach;
  - short sections: how it works, accuracy, open data;
  - a lime "trial forecast" strip.
- Main menu ("MFOL primary", id 2): "Swim" (item 302) is top-level after "Our Work". "Home" was removed.
- Server 2 (169.255.30.50, swim.behindthemission.co.za, Caddy) serves `/assets/*` from the code and
  `/data/forecast.json` and `/data/accuracy.json`. These are rebuilt at 04:55, 16:55 and 22:05 UTC by systemd timers.
- Map tiles: CARTO Voyager with Behind the Mission's free key (in `app.js`; 5 million requests a month).

## Waiting on Andrew right now
1. He must paste on server 2: `sudo -iu swimrisk bash -c 'cd /opt/swimrisk/app && git pull --ff-only'`.
   When he says "done", update WordPress page 285 with `site/wordpress-block.html` (it already loads `app.js?v=8` and
   `embed.css?v=12`). Use a REST POST to `/wp-json/wp/v2/pages/285` with `{"content": ...}`.
   - What this pull brings:
     - the phone layout;
     - a blue header at the top, so phones colour the camera strip;
     - the map scrolls the page until it is tapped;
     - the 12-second "stop waiting for a location" fix;
     - an opt-out from Chrome's automatic dark mode.
   - **Always pull before changing the `?v=` numbers in WordPress.** Server 2 lets browsers keep assets for an hour, so
     a new number served with old files gets stuck.
2. His Mac didn't return a location in Chrome (stuck on "Finding you…"). Most likely cause: macOS Location Services is
   off for Chrome. Told him how to fix it. It works on his iPhone.
3. Optional, site-wide (he pastes in Customise > Additional CSS):
   - `body:has(.topper--feature) .site-header:not(.is-stuck) { --header-bg: var(--color-blue); }`
   - `:root { color-scheme: only light; }`
   - Already there: `.pushdown-notification, .alert-bar { display: none !important; }`
4. When website work is finished: he revokes the WordPress Application Password "Claude swim page"
   (Users > Profile > Application Passwords). The network proxy injects it for behindthemission.co.za. Never ask for
   passwords in chat.
5. Restrict the CARTO key to behindthemission.co.za in the CARTO dashboard.
6. Unanswered: may Woz'olwandle's scores be shown publicly? Until he says yes, keep `--public-cwqm` off (default).

## WordPress access (how it works)
- The REST API works with full admin rights because of a narrow exception in the theme.
  - The file is `wp-content/themes/mfol-rebuild/inc/abilities.php` on server 1; the backup is `abilities.php.bak-claude`.
  - Without it, the theme limits application passwords to the MCP route. A theme update would undo it.
- Claude cannot SSH to either server and cannot open CloudPanel: outbound port 22 is blocked here, and no computer
  folders are available. Andrew runs server commands and pastes the output.
- Theme: "MFOL Rebuild" with mfol/* blocks.
  - Colours: `--color-blue #3384ff`, `--color-orange #ff6914`, `--color-green #bdff32`, `--color-yellow #ffcd1e`,
    `--color-red #f61919`.
  - Fonts: `--f-trim` (headings), `--f-mono` (buttons and labels), `--f-body`.
  - Blue page headers use `.topper.topper--feature`.
- Saved pattern "BTM page header with breadcrumb" (wp_block 298, unsynced) for other pages.

## Accuracy so far (Engine v1, walk-forward from 1 April 2023, lead 0)
Measured on all beaches: 1,740 beach-days, 287 unsafe.

| Forecast | Penalty (lower is better) | Unsafe days caught | False alarms |
|---|---|---|---|
| Engine v1 | 0.528 | 69% | 33% |
| Beach track record | 0.566 | | |
| Same as last time | 0.620 | | |
| Always safe | 0.825 | | |
| City open/closed status | 0.587 (subset) | | |

Where CWQM runs (273 beach-days, 35 unsafe):

| Forecast | Penalty | Unsafe days caught |
|---|---|---|
| Engine v1 | 0.597 | 43% |
| CWQM | 0.659 | 3% |
| Same as last time | 0.480 | |

The bootstrap ranges overlap: **nothing is proven yet**. Engine v1 uses only past lab results; it cannot see rain, rivers
or spills. Unsafe results fell to 2–4% a month from December 2025 to August 2026 (cause unknown, L42).

## Next work (in order)
1. **Weather into the engine (task #5).**
   - Server 2 downloads marine, forecast and reanalysis weather. `deploy/publish-data.sh` pushes the cache to the data
     repo. Open-Meteo is rate-limited from this container, so get weather via the data repo.
   - Commands:
     - `git -C ../durban-beach-quality-data pull`
     - `uv run swimrisk archive merge --cache ../durban-beach-quality-data/cache`
     - `archive merge` for raw
   - Then build **Engine v2** (rain, river flow, swell). It must beat v1 on the bench before it replaces v1.
2. Spill data (Andrew's top data priority): public sources first, PAIA last.
3. Later:
   - isiZulu and Afrikaans;
   - monitoring and alerts if the forecast service fails;
   - Google Drive backups (deferred by Andrew);
   - specialist review before the "trial" label comes off.
   - Optionally redirect swim.behindthemission.co.za/ to behindthemission.co.za/swim/ (keep /data and /assets), with a
     Caddy change.

## Limits (keep these)
- `../cwqm` is reference only: never edit, reset or commit it. Run its `main.py` only with `WOZA_DRY_RUN=1` and a local
  `WOZA_JSON_OUT`. Copy no code or calibrated values without Justin Pringle's written permission.
- Do not email, publish, create public repos or request keys without Andrew's yes. Outreach is drafts only; Andrew sends.
- Public pages keep the trial notice: not official advice, not yet reviewed by a water-quality specialist.
- No visitor tracking, and no personal data. Location stays in the visitor's browser.
- Respect licences: Leaflet (BSD-2), OpenStreetMap and CARTO attribution, and the thesis is private (only derived
  ratings, cited).
