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
1. Done 17 December 2026: server 2 pulled (assets match the code) and WordPress page 285 updated with
   `site/wordpress-block.html` (now `app.js?v=10`, `embed.css?v=14`: the phone's top strip follows the header colour: the header box is painted, a theme-color tag for older phones, and the page background for Safari on iOS 26+, which ignores theme-color). Checked on phone and desktop.
   - **Always pull on server 2 before changing the `?v=` numbers in WordPress.** Browsers keep assets for an hour.
   - The WordPress password now lives in the personal cloud environment "durban-beach-quality" (network secret for
     behindthemission.co.za), which also allows behindthemission.co.za and swim.behindthemission.co.za.
2. His Mac didn't return a location in Chrome (stuck on "Finding you…"). Most likely cause: macOS Location Services is
   off for Chrome. Told him how to fix it. It works on his iPhone.
3. Site-wide (he pastes in Appearance > Customise > Additional CSS; the REST API cannot change it):
   `site/wordpress-additional-css.css` colours the phone's top strip on every page and keeps the area below the black footer black at the end of a
   page (Safari on iOS 26+ takes both from
   the page background). Tested on home, about, donate, take action, contact and swim: no visible change otherwise.
   - Already there: `.pushdown-notification, .alert-bar { display: none !important; }` and the `--header-bg` rule.
   - The CSS end-of-page rule did not work on iPhone: Safari ignores colours set by scroll-driven animation. So
     `deploy/wordpress/btm-phone-strip.php` (a must-use plugin on server 1, `wp-content/mu-plugins/`) adds the class
     `btm-at-end` near the end of every page and makes the background black. Installed 17 December 2026 in
     /home/behindthemission/htdocs/behindthemission.co.za/wp-content/mu-plugins/ (checked live on all 17 pages).
     Server 1 asks for the sudo password first: have Andrew run `sudo -v` before pasting a multi-line command.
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
1. **Done 18 December 2026: weather tried, not adopted (L46).** Engine v2 (v1 plus rain before 06:00) scored worse
   than v1 at every lead, and even a hindsight upper bound (real rain on the sampling day, river flow) did not help.
   v1 stays live. To rerun: `git -C ../durban-beach-quality-data pull`, then in `engine/`
   `uv run swimrisk archive merge --cache ../../durban-beach-quality-data/cache` and
   `uv run swimrisk evaluate run --trial-v2` (writes `reports/evaluation-v2-trial-<date>.md`; the site is unchanged).
2. **Spill data, 18 December 2026: public reports tried as a forecast input, not adopted (L47,
   docs/research/spill-signal-2026-12-18.md).** Waiting on Andrew to choose the next step: (a) a public spill notice
   on the Swim page from the daily news feeds, or (b) a PAIA request draft for the city's overflow and pump-station
   logs (draft only; Andrew decides when, by DECISIONS).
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
