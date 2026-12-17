# Durban sewage/spill data sources - research log (resumed 2026-12-17)

## WaterCAN (OUTA) - VERIFIED
- App: https://app.watercan.org.za ; unauthenticated public JSON via https://app.watercan.org.za/api/proxy?endpoint=api%2Fsamples%2F<id> , endpoint=api/samples/map (all ~3,355 SA samples: id, lat, long, result, water_source), api/watersource (1 Tap,2 Dam,3 River,4 Reservoir,5 Bottle,6 Other,9 Beach,10 JoJo).
- Downloaded 451 detail records near Durban (wcdet/): 416 eThekwini, rest Ugu/iLembe. Dates 2022-09 to 2026-11-16 (2026:168, 2025:106, 2024:124, 2023:50).
- Sources: River 263, Tap 78, Other 69, Dam 17, Beach 9. River/Beach/Dam: ~99% "Unsafe".
- Fields: sample_date, lat/long, address, colour, smell, pollution, nitrate, nitrite, phosphate, pH, chlorine, coliform (P/A), e_coli_blue_spots (Petrifilm count, 0-11+ cap), result_text.
- Geography: dominated by Hillcrest/Kloof (Springside, uMolweni/Msunduzi upper catchments), Botanic Gardens; few beach/estuary points (Umgeni, Isipingo, Virginia, North Beach, Battery, Umdloti, Beachwood mangroves ~25 samples).
- Value: LOW-MEDIUM. Semi-quantitative kit, irregular, upstream sites; saturates (almost everything Unsafe). Useful as qualitative river-contamination evidence, not a predictor. Licence: not stated.

## Refused hosts
- www.dws.gov.za: HTTP 403 for all paths (curl and WebFetch) - IWQS/NMMP/hydrology pages unreachable from this environment.
- web.archive.org: blocked by environment.
- overpass.kumi.systems: server error; github.com HTML 403 (raw.githubusercontent works).

## eThekwini council/compliance documents - VERIFIED (downloaded in dl/)
- State of Environmental Compliance & Enforcement Report 2023/24 (secer.pdf): legal notices table - EDTEA pre-directive Ohlanga Pump Station sewage overflow; DFFE pre-coastal-protection notices Wilsons Wharf (raw sewage), Winklespruit/Kingsburgh (St Winifred's beach), Umgeni estuary; Umkhumbane River (Cato Manor) sewer damage; Amanzimtoti estuary. Public complaints counts (sewage spillage 3, overflow 2+...). Annual, undated per event. Value MEDIUM (names chronic hotspots).
- MPAC 2024/25 Oversight Report (council 2026-03-31; oversight.pdf): AG - Kingsburgh, Magabeni, Umkomaas, Mpumalanga WWTW unlicensed; Material Irregularities on pollution from Northern WWTW and Umbilo WWTW referred to DWS; wastewater capacity unused 56% vs 30% target. Value MEDIUM (identifies non-compliant works).
- DWS Green Drop 2025 PMG presentation (pmg_gd.pdf): eThekwini 2024 GD score 31%; WWTWs <31%/disqualified: Amanzimtoti, Central Sea Outfall, Craigieburn, Dassenhoek, Genazzano, Glenwood Road, Isipingo, Kingsburgh, KwaMashu, KwaNdengezi, Mpumalanga, New Germany, Northern, Phoenix, Southern Sea Outfall, Tongaat, Umbilo, Umhlatuzana, Verulam. eThekwini 19 critical systems. Value MEDIUM as static per-catchment risk weight.
- Beach Water Quality Comms Plan Jan 2026 (comms.pdf): weekly E. coli publication; incident-based media notices; beachwater.durban.gov.za. Weekly PDF e.g. https://www.durban.gov.za/uploads/0000/12/2026/12/10/beachresults10dec2026.pdf (thresholds Excellent<130, Acceptable 130-500, Poor>500).
- FEWS description (fews.pdf): Coastal, Stormwater & Catchment Mgmt Forecast Early Warning System (Delft-FEWS) - no public data feed found.

## eThekwini press statements - VERIFIED
- Kennedy Road Wastewater Pump Station vandalised 16 Oct 2026 -> overflow to uMngeni River/estuary; public told to avoid river.
- 19 Aug 2026: fully functional pump stations 235 (June) -> 239; ~80% of flood-lost wastewater flows recovered; reports to Presidential eThekwini Working Group (PEWG) Workstream 2 (Water & Sanitation) - a periodic counter of pump-station status.
- 20 Jan 2026: Country Club and Reunion beaches closed (water quality).
- Mahatma Gandhi pump station overflow (May 2026; known), Prospecton pump station vandalism, Wentworth/Lamontville sewer spillages, KwaMashu sewer (Aug 2026), Umhlathuzana bulk sewer restoration, Margaret Mncadi Ave tankering.

## News event database feasibility - VERIFIED (counts)
- Citizen community-paper WordPress REST APIs are public (e.g. https://www.citizen.co.za/berea-mail/wp-json/wp/v2/posts?search=sewage&after=2021-01-01T00:00:00). Harvested 1,057 posts (Berea Mail, Northglen News, North Coast Courier, Southlands Sun, South Coast Sun, Highway Mail) matching sewage/sewer/E.coli/effluent since 2021; 289 have spill/closure/E.coli wording in title/excerpt (2021:46, 2022:99, 2023:53, 2024:32, 2025:41, 2026:18). Saved local_sewage_articles.json.
- Sample: ~40-50% describe a specific, located event (e.g. Briardene spill Apr 2021, Thompson's Bay sewer spill Jan 2022, Garvies Feb 2023, La Lucia Nov 2024, uMhlanga 'balls of faeces' closure Jan 2025, Riverside pump station vandalism Apr 2024, Glenwood Jun 2026).
- Main citizen.co.za API: 36 Durban sewage stories. Daily Maverick API 403; GroundUp API 301.
- Estimate: 200-350 dated, located sewage/closure events 2021-2026 after adding IOL, Daily Maverick (Tony Carnie), GroundUp, TimesLIVE, ECR, SABC and city statements; but start/end times usually vague and coverage biased to newsworthy/central/northern sites. Value MEDIUM (training labels / sanity checks, not live feed).
- AquaSafe-Durban (github.com/Itx108/AquaSafe, eThekwini_Official_Water_Events.csv): 651 rows / 32 events 2023-2026 compiled from eThekwini notices - water supply, pump & power outages; no sewage events. LOW. Licence not stated.

## DWS river monitoring
- NMMP microbial reports exist at www.dws.gov.za/iwqs/microbio/report/WMA2004/coli_MvotitoUmzimkulu_NMMP_<dates>.htm (bimonthly E. coli by site) - UNVERIFIED (403). Wayback has no snapshot.
- PMG NCOP reply Q1112 (2 Nov 2026, https://static.pmg.org.za/RCW1112-2026-11-02.pdf) - VERIFIED: KZN river water-quality monitoring transferred from DWS to Pongola-uMzimkhulu Catchment Management Agency (PUCMA); sampling contract expired -> monitoring gap, resumed Q2 with internal capacity. So DWS river E. coli series for Durban likely sparse in 2025-26; PUCMA is the new data holder.
- DWS IRIS (Integrated Regulatory Information System) holds monthly WWTW effluent results per works (per news) - host iris.dws.gov.za did not resolve/connect. UNVERIFIED.

## eThekwini GIS ArcGIS REST - VERIFIED (HIGH for static exposure features)
- https://gis.durban.gov.za/server/rest/services/WebViewers/Infrastructural_Services/MapServer (public, queryable, maxRecordCount paging):
  - layer 1 Sewer Manholes: 310,460 points (ManholeID, ToManhole, depth, AsBuiltYear, LifeCycleStatus)
  - layer 2 Sewer Pipes: 308,948 segments; FeatureType GRAVITY 292,463 / TRUNK 14,229 / RISING MAIN 2,256 (rising-main start points approximate pump-station locations); diameter, material, AsBuiltYear
  - layer 3 Sewer Systems Area; layer 4 WWTW Catchments (62 polygons: Northern, Central, Southern-Jacobs/Chatsworth, KwaMashu, Umhlanga, Umdloti, Tongaat, Phoenix, Verulam, Umbilo, Umhlatuzana, Isipingo, Amanzimtoti, Kingsburgh, etc.)
  - layers 21/23 stormwater manholes/pipes, 22 culverts, 25 rivers, 26 100-yr flood plain, 28/29 catchments, 31 DMOSS.
  - Use: compute for each beach the upstream sewer length, trunk/rising-main count, pipe age, WWTW catchments draining to each river mouth -> static risk covariates and a map of where spills physically can reach the sea. No event/time data. Licence/terms not stated - ask the city before redistributing.
- Hosted/Water_Problems FeatureServer: public-report layer with only 3 test records (2020) and personal fields - not useful; do NOT harvest (PII).
- Hosted/Electricity_Problems, Road_Problems: similar citizen-report layers (not examined).

## Other sources
- Load shedding: dl/mf.csv = eskom-calendar machine_friendly.csv (22 kwazulu-natal-ethekwini block rows, current only); dl/stage_timeline.parquet = national stage timeline 2022-07-07..2025-05-15 (city_of_cape_town / all_other_areas). Licence CC BY-NC-SA 4.0 (non-commercial; OK for nonprofit but share-alike). eThekwini supplies its own areas with own block schedule. Load shedding ended mid-2024 (300 days without by Mar 2026) - useful only as a 2022-24 training covariate. EskomSePush API: free personal/non-commercial key, ~50 calls/day, forward schedules not archives. Value LOW-MEDIUM. VERIFIED (files).
- Open-Meteo Flood API (GloFAS) river discharge - VERIFIED: cell -29.775,30.975 (lower uMngeni) daily discharge, history to at least 2022, forecast; 2022-04-11 peak 106 m3/s (underestimates). Mouth cell returns nulls - use inland cells. Value MEDIUM (flow forcing for river plumes, 3-day forecast).
- DFFE/EDTEA compliance notices (Green Scorpions) - Umgeni/Connaught Bridge drain notice Jan 2025 (Daily Maverick, dl/dm.md); seven inspections Oct 2023-Nov 2024. Not published as a dataset. Value MEDIUM via PAIA.
- High Court (Pietermaritzburg) judgment 18 Dec 2025 / reported Feb 2026: city must publish immediate notice of water hazards and pollution affecting beaches - legal hook for demanding a spill-notification feed.
- SAHRC: Eastern Cape wastewater/recreational water report July 2026; no eThekwini-specific report found.
- CSIR Durban outfalls monitoring programme (40+ yrs, Central & Southern sea outfalls; faecal indicators in sea) - reports to eThekwini, not public data. UNVERIFIED. HIGH if obtainable.
- uMngeni-uThukela Water operates 10 major WWTWs (~90% of flow) since 2023/24; per-works compliance monthly via DWS IRIS (unreachable). EXCO: WWTW compliance 74.4% Aug 2025.
- Pump-station counts: 239 fully functional Aug 2026 (235 June); 88% in use Mar 2026 EXCO report with vandalised-station list (IOL 2026-03-20; IOL returns 403).
- eThekwini SHANA data exchange (launched Dec 2020) - lead only.
- Sentinel-2: no Durban sewage-plume product; UKZN Umdloti estuary thesis (turbidity R2 0.97). Value LOW for E. coli.

## Additional refused hosts
- iol.co.za (403 curl & WebFetch), dailymaverick.co.za WP API (403), iris.dws.gov.za (no connection), niwis.dws.gov.za (403), github.com HTML + gh repo API (403; only search API and raw.githubusercontent work).
