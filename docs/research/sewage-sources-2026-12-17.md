# Sewage and spill data for Durban: what exists (research, 17 December 2026)

Detailed working log: `sewage-sources-log-2026-12-17.md`. VERIFIED = opened and saw data.

## Main finding
Durban has **no public, time-stamped record** of sewage spills or pump-station failures. A historical spill record can be
built from city press statements, local newspaper archives and the city's public sewer-network map. A live feed needs a
PAIA request or an arrangement under the December 2025 court order.

## High value
1. **eThekwini GIS sewer network** (VERIFIED, public map server):
   https://gis.durban.gov.za/server/rest/services/WebViewers/Infrastructural_Services/MapServer
   310,460 manholes; 308,948 pipe segments (2,256 pumped "rising mains", which locate pump stations approximately); 62
   treatment-works catchments; stormwater, rivers, flood lines. No event data: use for fixed risk per beach (how much sewer
   and how many pump stations drain towards each river mouth). No licence stated: ask before redistributing. Do NOT harvest
   the "Water_Problems" layer (personal details).
2. **Local newspaper archives** (VERIFIED): six Citizen community papers (Berea Mail, Northglen News, North Coast Courier,
   Southlands Sun, South Coast Sun, Highway Mail) have searchable feeds. 1,057 sewage posts since 2021, 289 mentioning a
   spill, overflow, closure or E. coli. Estimate: 200–350 dated, located spill events 2021–2026 once other outlets and city
   statements are added. Good for testing and training, not as a live signal.
3. **City press statements** (VERIFIED, 1,298 pages scanned, 74 on sewage): e.g. Mahatma Gandhi pump station (May–June
   2026), Kennedy Road pump station vandalised 16 Oct 2026 with overflow into the uMngeni; Country Club and Reunion closed
   20 Jan 2026; pump stations fully working: 235 (June 2026), 239 (Aug 2026).
4. **Compliance documents** (VERIFIED): Green Drop 2025, eThekwini 31%, many works critical (Northern, Central, Southern,
   KwaMashu, Umbilo, Isipingo, Amanzimtoti, Kingsburgh, Tongaat, Phoenix...). Auditor-General findings; city enforcement
   notices (Ohlanga pump station, Umgeni estuary, Amanzimtoti estuary and others). Use as fixed risk per catchment.

## Medium value
- Open-Meteo river discharge (VERIFIED): modelled daily uMngeni flow, history and forecast (use cell -29.775, 30.975).
- Load-shedding history 2022–2025 (licence CC BY-NC-SA 4.0); little help after mid-2024.
- DWS river E. coli monitoring: unreachable; river monitoring in KZN moved to the Pongola-uMzimkhulu Catchment Management
  Agency and lapsed (parliamentary reply, 2 Nov 2026).
- Treatment-works effluent results (DWS IRIS): unreachable; PAIA.
- CSIR sea-outfall monitoring (40+ years): not public; high value if obtained.

## Low value
- WaterCAN (VERIFIED API): 451 Durban-area records, mostly rivers, coarse test kit; evidence, not a predictor.
- No satellite sewage-plume product for Durban.

## Next actions
1. Pull the sewer-network map layers and compute each beach's upstream sewer exposure.
2. Build the 2021–2026 spill event database from newspapers and city statements; test whether recent spills explain unsafe
   samples.
3. PAIA request to eThekwini for spill/overflow incident logs, pump-station register and failure/alarm logs, treatment-works
   effluent results, NEMA s30 / NWA s20 incident notices, and committee reports on non-functional pump stations; ask whether
   an ongoing feed is possible (draft for Andrew to send).
4. PAIA to the Catchment Management Agency / DWS (river E. coli, IRIS) and DFFE / EDTEA (compliance notices).
5. Ask that the court-ordered pollution notices be published as machine-readable data; ask CSIR or the city for outfall reports.
