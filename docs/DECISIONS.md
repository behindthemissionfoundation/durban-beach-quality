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
- Caution level (`miss_cost`): not decided. Show Andrew real examples of each choice first.
- Beaches: all eThekwini beaches, plus nearby (KwaDukuza/Ballito, Ugu south coast) where data exists.
- Name: will sit under the foundation's public accountability name (not yet chosen); use a placeholder.
- Languages: the main KZN languages: English, isiZulu, Afrikaans (translations to be checked by people).

## Data
- No known source of sewage-spill or pump-station data. Finding one is the top research priority ("the game changer"):
  search deeply across the web, forums, data portals and GitHub.
- Plan for the foundation's own sampling later (citizen science or paid lab): the engine must accept our own results,
  and the costs should be ready for funding proposals.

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
