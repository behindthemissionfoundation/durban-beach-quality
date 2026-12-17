# Decisions from Andrew (17 December 2026)

These replace the older open questions and working rules in HANDOVER.md where they differ.

## Ambition
The most accurate, most user-friendly and most advanced beach water-quality engine on the web. A complete rethink,
rebuild and restructure is allowed. No deadline: get it right.

## Product
- Forecast horizon: today plus up to 3 days ahead.
- Delivery: public website / web app, plus open data and an API.
- Rating: each beach shows its national grade (SA guideline: Excellent / Good / Sufficient / Poor, from recent samples)
  plus the chance of unsafe water today and on each of the next days.
- Caution level (`miss_cost`): **5**, decided by Claude at Andrew's request after he saw the examples. In plain words:
  warn when the chance of unsafe water is about 1 in 6 or more. Reasons: calling unsafe water safe is the worst error;
  higher levels warn on most days and people stop trusting warnings; lower levels miss most unsafe days. Recheck when the
  new engine is scored (a better engine keeps this level but raises fewer false alarms) and when a specialist reviews it.
  The public always sees the chance itself, not only the label.
- Beaches: all eThekwini beaches, plus nearby (KwaDukuza/Ballito, Ugu south coast) where data exists.
- Name: will sit under the foundation's public accountability name (not yet chosen); use a placeholder.
- Languages: the main KZN languages: English, isiZulu, Afrikaans (translations to be checked by people).

## Data
- No known source of sewage-spill or pump-station data. Finding one is the top research priority ("the game changer"):
  search deeply across the web, forums, data portals and GitHub.
- Plan for the foundation's own sampling later (citizen science or paid lab): the engine must accept our own results,
  and the costs should be ready for funding proposals.

## Spill data: public sources first, PAIA last (Andrew, 17 December 2026)
- Build our own record of sewage spills from public reports (news, city statements, social media, community groups,
  forums, GitHub, open data) and the city's public sewer map. Develop and test the model on it first.
- PAIA is the last option: it will be used, but only once the model works, we are fully compliant and we know the subject
  well. Prepare drafts, but do not push for sending them yet.

## Outreach (draft only: Andrew sends everything himself)
- Justin Pringle (CWQM): licence, data, private sharing of our findings.
- eThekwini data request / PAIA.
- UKZN and Open Cities Lab.
- No water-quality specialist reviewer yet: suggest who to approach.

## Build
- Stack: chosen for maintenance, expansion and the best tool, not for cheapness.
- Hosting: Andrew has two funded Linux VPS servers with root/SSH, at least 60 GB. Andrew deploys; sessions cannot log in.
- Openness: private until a specialist reviews it, then code and data public.

## Working rules
- Build freely; commit and push to the private work branch without asking.
- Still ask before anything public, anything sent to other people or organisations, or anything that costs money.
- Ask as many questions as needed; make no assumptions.
- Explain to Andrew in plain, non-technical language: the problem, the cause, how to tackle it, the solution.

## Weather, ocean and river data (decided by Claude, 2026-12-17)
- Source: Open-Meteo (CC BY 4.0; free for non-commercial use, which covers the foundation). Datasets and river cells
  are in config/inputs.toml.
- Storage: replies are kept unchanged and fingerprinted like the city files, but in `data/cache/`, on the servers and
  not in git. Why: they are large (tens of MB a year, growing) and Open-Meteo can supply them again at any time,
  whereas the city's pages disappear. Only here may an incomplete download (the current year) be replaced by a fuller one.
- Two kinds of weather: "forecast" (what was predicted at the time; used for testing and live use) and "reanalysis"
  (corrected afterwards; used only to train on years before 2022, never as if known on the day).
- If the free allowance proves too small on the servers, a paid Open-Meteo plan is an option: Claude will ask first.

## Database (decided by Claude, 2026-12-17)
- PostgreSQL 16. It is a derived copy: `swimrisk db rebuild` refills it from data/raw and data/cache in one
  transaction, after checking both are complete and unchanged. Nothing in it is edited by hand, so it can always be
  thrown away and rebuilt, and every number in it traces back to a fingerprinted file (table `build` records which).
- Its address is only ever read from the environment variable SWIMRISK_DATABASE_URL, never written in a file in git.
- Table changes go through migrations (Alembic); a test fails if the code and the migrations ever disagree.
- The database also enforces the key rules itself (for example, a result cannot be public before it was sampled).

## Servers (Andrew, 17 December 2026)
- The engine runs on **server 2 only** (a sponsored VPS: Ubuntu 26.04, 4 cores, 3.3 GB memory, 28 GB disk seen so far;
  login with sudo, no provider control panel or console). Server 1 runs CloudPanel and Andrew's websites and is not
  touched. Email is on Google Workspace, not on either server.
- HestiaCP, which came installed on server 2 and was never used, is removed by hand (no reinstall is possible). Nothing
  on server 2 needs keeping. Because there is no console, every step must keep SSH reachable.
- Backups go to the foundation's Google Drive (with rclone), not to a second server.
- Collected files reach the development copy through a private data repository,
  **behindthemissionfoundation/durban-beach-quality-data** (created 17 December 2026 at Andrew's request). Server 2
  pushes new raw files twice a day with a write key for that repository only; Claude merges them with
  `swimrisk archive merge`. It also serves as an off-site copy until the Google Drive backup is switched on.

## Website (Andrew, 17 December 2026)
- The engine and the first website are built today (Engine v1 on lab results; weather comes in v2).
- The site runs on **server 2**, at **swim.behindthemission.co.za**, as its own small site in the look of
  behindthemission.co.za. It does not touch WordPress or server 1; no CloudPanel or WordPress login is needed.
  DNS is on Cloudflare (Andrew adds the record).
- **Public, with a clear trial notice.** This replaces the earlier "private until specialist review". Claude pointed
  out the legal risk (eThekwini called redflagbeach.com "fraudulent"); Andrew chose public. The site shows its method,
  sources and scores, says plainly it is a trial and not official advice, and points to the city's own results.
- The site uses open fonts, not the main site's commercial fonts, whose licences may not cover another site.
- 17 December 2026: the weather cache (data/cache) is also published to the data repository, so the development copy
  can train Engine v2 on the same weather the server downloaded (Open-Meteo's daily allowance is used up from the
  development machine). Merge it with `swimrisk archive merge --cache <data repo>/cache`.
