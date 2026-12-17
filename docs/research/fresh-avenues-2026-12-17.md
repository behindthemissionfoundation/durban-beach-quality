# Fresh survey: open-source beach models and other Durban data avenues

Date: 2026-12-17. Written by a research helper, then checked by spot tests (UHSLC tide endpoint and the Johnson 2015 thesis download both answered on 2026-12-17). Each item is marked VERIFIED (opened) or UNVERIFIED (search snippet only). Licences: NowCast, VancouverRecWater and harbor_study have no licence, so ideas only; Chicago clear-water and codeforboston flagging are MIT; the load-shedding dataset is CC BY-NC-SA and its code GPL-3, so copy no code.

VERIFIED = opened page/repo/endpoint; UNVERIFIED = search snippet only.

## PART A - open-source models (code level)

### A1. rtsearcy/NowCast (Heal the Bay / Stanford / UCLA) - VERIFIED (cloned, read Modeling/beach_model.py)
- Language Python (pandas, sklearn). Licence: NONE in repo (no LICENSE file) -> all rights reserved; copy ideas only, not code. Last commit Mar 2019.
- Inputs: per-beach dataset of FIB (FC, ENT; TC dropped 2019) + rain (log rain lags, 'wet' = >=0.1 in in prior 72 h), tides (NOAA CO-OPS), waves (CDIP/NDBC: WVHT, DPD, APD, MWD), wind (speed, dir, alongshore/onshore components rotated to beach angle), solar radiation (CIMIS), air/water temp, river flow. Previous-sample FIB deliberately EXCLUDED as a predictor (logFC1 etc. dropped) - it is used as the "Current Method" baseline instead.
- Model: per-beach binary logistic regression (sklearn, C=0.001 = strong L2) and MLR on log10 FIB. Feature selection: drop pairs with r>0.75, then VIF<2.5 loop, then RFECV (3-fold, roc_auc).
- Validation: several split methods tried per beach: chronological C1-C4 (hold out last 1-4 years / seasons, winter seasons kept together) and random "jackknife" 75/25, 70/30, 60/40. Split skipped if <2 exceedances in train or 0 in test. Persistence ("Current Method" = previous sample exceeded) scored on the same rows.
- Acceptance criteria (in code): sensitivity >= 0.30 AND >= CM sensitivity + 0.10; specificity >= 0.85 (relaxed to CM specificity for listed hard beaches). Probability threshold TUNED on training data (scan down from max prob) to maximise sensitivity while holding specificity - not 0.5.
- Few samples: 'tf = 4' technical-feasibility minimum exceedances; strong regularisation; tiny variable sets; beaches that fail are simply not modelled.
- Copy (ideas): beach-angle rotation of wind/wave into onshore/alongshore; threshold tuning on train set to a fixed specificity; explicit gate "beat persistence by 0.10 sensitivity or don't publish"; chronological seasonal hold-out.

### A2. Chicago/clear-water - VERIFIED (cloned, Master.R, Functions/modelEcoli.R)
- Language R. Licence MIT (City of Chicago 2015) - code reusable with notice. Zenodo DOI 10.5281/zenodo.1053023.
- Inputs (final model): SAME-DAY qPCR/culture E. coli at 5 "predictor" beaches (Foster, North Ave, 31st, Leone, South Shore) predicting the other ~15 beaches; earlier versions used weather (DarkSky), USGS nowcasts, lock openings (CSO releases to lake), lake levels, water quality buoys, k-means beach clustering.
- Model: randomForest regression, ntree=1000, on log E. coli; then threshold at 235 CFU (thresh adjustable 1-1000 to draw ROC/PR curves).
- Validation: leave-one-year-out (train 2006-2015, test 2016) or k-folds; predictor beaches EXCLUDED from test set to avoid leakage. Reports ROC and precision-recall; `model_summary` table of TPR/FPR by threshold.
- Reported: weather-only RF ~7-12% sensitivity (see prior doc); sentinel-beach design is what lifted it.
- Few samples: pooled all beaches in one model (beach as feature via Client.ID); downsampling option for rare high values.
- Copy: "sentinel beaches" - use the latest sample at a neighbouring beach (or Talbot sample) as a predictor for unsampled beaches that day/week; precision-recall curves not just ROC; exclude predictor sites from test. Lock-opening analogue for Durban = pump-station overflow / sewer-fault reports.

### A3. codeforboston/flagging (Charles River Watershed Assoc.) - VERIFIED (cloned, app/data/processing/predictive_models/v1-v4.py)
- Language Python (Flask app, pandas). Licence MIT (Code for Boston 2020).
- Inputs (v4, 2025 model): hourly HOBOlink weather station (rain, RH, pressure, PAR light, dew point, wind, air temp) + USGS stream flow (Waltham) and gage height (Muddy River). Features: rolling sums of rain 0-12h, 0-24h; days since last rain (capped 60); 12/24/72h geometric means of flow, gage height, pressure, RH, PAR. Plus CSO events -> manual red flag.
- Model: per-reach (4 reaches) linear regression on log E. coli with hard-coded coefficients (refit yearly by CRWA scientists, offline); flag if predicted > 630 (2025 threshold; older 410/1260 enterococcus...). Previous versions v1-v3 were logistic regressions giving probability; v4 switched to log-linear predicted count.
- Validation: not in repo (done offline by CRWA). Model refitted each year - versioned files per year, a good pattern.
- Copy: version models by year in code (v1..v4) with the fitting year recorded; hourly feature engineering pattern (rolling windows + days since rain); CSO override separate from model.

### A4. rtsearcy/harbor_study_2022 (Searcy/Boehm, Half Moon Bay high-frequency study) - VERIFIED (cloned)
- Python; NO licence file (ideas only). Scripts: model_FIB.py, model_FIB_hybrid.py (adds hindcast/high-frequency data), LSTM_test.py, hindcast_data.py.
- Variable selection by RandomForest permutation importance (keep vars > 1.5x mean importance) or RFE + linear regression; RF regressors n=500.
- Related papers: Searcy & Boehm 2021 ES&T (doi 10.1021/acs.est.0c06742) - models trained on short HIGH-FREQUENCY sampling bursts (every 10 min over 1-2 days) performed comparably to models trained on years of routine data. Searcy & Boehm 2022 "Know before you go" (doi 10.1021/acs.est.2c05972) - SI in NOAA repository (noaa/56907). UNVERIFIED details.
- Copy: the idea that a few intensive sampling days (e.g. a Talbot/partner "sampling blitz" every 2-3 h after a storm) can train a model as well as years of weekly data. This is a cheap data-collection strategy for a non-profit.

### A5. aliielahi/ONR-WQ (Elahi et al., IEEE BigData 2024, UIC) - VERIFIED (cloned README + dataset list)
- Jupyter notebooks + LLaMA3 experiments; no licence file. Data-CHI.csv, Data-SD.csv (Chicago, San Diego).
- Idea: transfer learning / domain adaptation - train on a data-rich site (Chicago, San Diego), adapt to data-poor site; RF regressors; LLM regressors (gimmick, not useful).
- Copy: pretraining on a data-rich foreign beach set is plausible but transfer across climates/sources is weak; more useful for us is "transfer" across Durban beaches (pooling).
- Also found (UNVERIFIED): david-garza/enterococci_prediction_analysis (Galveston, Flask+sklearn, no licence) - toy.

### A6. USEPA/VirtualBeach (Virtual Beach 3.x) - VERIFIED (cloned github.com/USEPA/VirtualBeach)
- C# (.NET WinForms desktop) calling R via R.NET. No LICENSE file in repo; EPA software is normally US-government public domain (UNVERIFIED for this repo).
- Model types: MLR (stepwise/GA/exhaustive search, scored by AICc, PRESS, R2, VIF), PLS regression (PLSControl), GBM (R `gbm`, gaussian, 10,000 trees, shrinkage 0.001, depth 5, minobs 5, bag 0.5, optional CV folds). GBM "Create" signature takes regulatory threshold (default 2.3711 = log10 235) and target specificity 0.9 -> decision threshold set to hit a chosen specificity, plus an asymmetric cost option.
- Location tools (VBLocation) compute beach-orientation-rotated wind/current components (same idea as NowCast).
- Few samples: guidance (USGS SIR 2013-5166) is >= ~2 seasons; models with few exceedances rejected.
- Copy: decision threshold chosen for target specificity; PRESS/AICc for small n; beach-angle rotation.

### A7. bndesta/VancouverRecWater (Desta et al. 2024, Epidemiol Infect, doi via PMC10945941) - VERIFIED (paper + repo cloned)
- R (brms/Stan). Repo has no licence; paper CC BY 4.0. Data included (Vancouver E. coli 2013-2021 + NASA POWER hourly weather) - a ready test dataset.
- 15 beaches, 4,770 weekly geomeans. Bayesian log-normal mixed model: beach varying intercept AND varying slopes for each predictor (partial pooling), year effect. Predictors: previous-sample log E. coli (+23%/SD), 48 h rain (+20%/SD), salinity (-27%/SD), 24 h air temp x UV interaction, antecedent dry days (no effect).
- Validation: only LOO-CV (elpd) and posterior predictive checks - NO hold-out, no sens/spec. Censoring not described.
- Copy: brms partial pooling formula `logEc ~ x1+x2+... + (1 + x1 + x2 | beach)` with weakly-informative priors Normal(0,1) on standardised predictors - exactly the structure for our 15-per-year beaches. Add censoring (brms supports `y | cens(censored) ~ ...`) for "<10" results. Must add our own time-split validation.

### A8. Hong Kong EPD / HKUST (Thoe & Lee) - EPD page VERIFIED; papers UNVERIFIED (paywalled)
- Thoe, Wong, Choi & Lee 2012 J Hydro-Environ Res: MLR and ANN next-day E. coli at 4 beaches 2002-2006; 7 drivers: rain, solar radiation, wind speed, tide, salinity, water temp, PAST E. coli. ANN not better than MLR.
- Thoe & Lee 2014 J Environ Eng 140(2) doi 10.1061/(ASCE)EE.1943-7870.0000800: one MLR on ln(E. coli) per beach for 41 beaches; operational 2010-11 at 16 beaches.
- Choi & Lee 2020 IAHR: MLR ~70-80% accuracy 2016-18, slightly better than a 3D hydrodynamic model (UNVERIFIED snippet).
- EPD page (VERIFIED https://www.epd.gov.hk/epd/english/environmentinhk/water/beach_quality/forecast_system.html): inputs microbiological data, rain, onshore wind, tide, salinity, solar radiation, water temp; 4-level index (<=24, 25-180, 181-610, >610). No accuracy, no API, no code.
- Copy: predicting log concentration then mapping to bands lets one model serve several thresholds; simple MLR equals 3D model - don't build a hydrodynamic model.

### A9. UK Environment Agency PRF / Wales NRW - UNVERIFIED (search only)
- EA Pollution Risk Forecasting: weather + tide; historical decision-tree models (Exeter "Bacti" project doc ~2012). No public code or technical report found. 171/424 sites in 2023.
- Suslovaite et al. 2024 Water Research 248:120838 (Sheffield, CC BY; abstract VERIFIED on eprints.whiterose.ac.uk/id/eprint/231879): forecasting arrival time and duration of rainfall-driven E. coli peaks in a river by routing loads from STORM SEWER OVERFLOW monitors + field runoff; calibrated on hourly/2-hourly post-storm sampling. Relevant to our river-mouth beaches (uMngeni, uMhlanga, Isipingo): "time since peak + routing delay" features.

### A10. Montevideo 2025 (Armand-Ugon et al., Earth 6(4):147, MDPI CC BY) - VERIFIED (article page)
- 6 urban estuary beaches, ~7,600 samples (4x/week summer); RF, HistGradientBoosting, SVR, DT, LR via Optuna 5-fold CV; RANDOM 80/20 split, pooled; NSE ~0.70. Data on Montevideo CKAN.
- Warning example: uses same-day enterococcus as a predictor and random split -> optimistic; no classification metrics. Do not copy the validation. Note 85% of samples dry-weather (same sampling bias we likely have).

### A11. Other leads (UNVERIFIED)
- Rijeka, Croatia (arXiv 2107.03230): CatBoost/XGBoost across 15 beaches, SHAP; E. coli R2 0.71.
- EPA/USGS 2022 gradient boosting at 3 Great Lakes beaches with dataset on data.gov ("bacterial and viral fecal indicator predictive modeling using gradient boosting at three Great Lakes"); PMC9724166.
- Marlborough District Council NZ 2024 "Predictive models for swimming sites" (403 to fetch): rain/river flow best predictors at most sites; small council, sparse data - analogous situation.
- NYC harbour hierarchical model (Water Research): sites nested within drainage network, most useful where drainage data scarce.

### A12. Methods for sparse/irregular sampling, censoring, evaluation (synthesis)
- Partial pooling: beach random intercepts + random slopes (brms/Stan, PyMC, or statsmodels MixedLM); or pooled GBM with beach as categorical + beach-level static features (distance to nearest river mouth/stormwater outfall, catchment area, sewer density from GIS). Chicago pools all beaches in one RF.
- Censoring: model log E. coli with left-censored (<10) and right-censored (>max MPN, e.g. >2419.6 Colilert) likelihood (brms `cens()`, or Tobit); simpler: directly model the binary exceedance (>=500) with logistic regression, which sidesteps censoring at low end.
- Persistence: previous sample as feature (Vancouver, HK) vs as baseline only (NowCast excluded it). With ~weekly sampling, use "days since last sample" and "last result" together, and decay its weight with gap.
- Sentinel/neighbour beaches: Chicago (MIT) - latest result at nearby beaches; for us, Talbot + city results at adjacent beaches within same week.
- High-frequency bursts: Searcy & Boehm 2021 - short intensive sampling trains decent models.
- Targets/metrics in use: NowCast sens>=0.30 and >=persistence+0.10, spec>=0.85; Virtual Beach/USGS sens>=0.50, spec>=0.85, accuracy>=0.80; EPA GBM default spec 0.9; HK overall accuracy 70-80%; Chicago ROC + precision-recall; Vancouver LOO elpd. Use chronological season hold-out (NowCast C1-C4) and require >=2 exceedances in train and >=1 in test.

## PART B - other Durban data avenues (no PAIA, no Pringle)

### B1. DWS river water quality (RQIS: NMMP microbial + WMS chemistry) - UNVERIFIED (dws.gov.za returns HTTP 403 to our automated fetches; robots.txt also 403. Must be opened by a human in a browser.)
- NMMP (National Microbial Monitoring Programme): bi-monthly HTML report tables of E. coli (MPN or cfu/100 mL) + turbidity, pH, temp per site, grouped by 2004 WMA "Mvoti to Umzimkulu" (covers Durban). Index: https://www.dws.gov.za/iwqs/microbio/report/WMA2004/index.aspx (years 1990-2025 listed). Example: .../coli_MvotitoUmzimkulu_NMMP_2024-09-01_2024-10-31.htm. Notes: https://www.dws.gov.za/iwqs/microbio/report/NMMP_notes.htm. Tables generated by R scripts from the DWS database; last DB extract seen 2024-08-27.
- Sites seen in snippets are mostly UPSTREAM dam sites (Mgeni at Inanda Dam, Mlazi at Shongweni Dam) - far from the coast, probably monthly-ish. Value for daily beach forecasting: LOW-MEDIUM (background catchment contamination level, seasonal), not event-level.
- WMS chemistry: catchment listing for U (Mgeni, Mdloti, Mlazi, etc.) https://www.dws.gov.za/iwqs/wms/data/U_reg_WMS_nobor.htm with per-site record count, first/last date, plot + data link; extracted monthly. Raw data also by e-mail request to RQIS (that is a request, not PAIA - simple helpdesk ask; non-detects coded as 0.5 x detection limit).
- Zenodo record 7558906 "Water quality data and processing scripts" (UNVERIFIED, check if it bundles DWS WMS data).
- Access: public, government; site blocks automated clients -> manual browser download of the few Durban-area pages is fine.
- Zenodo 10.5281/zenodo.7558906 (VERIFIED, CC BY 4.0, Duncan Graham, Utrecht 2023): Python scripts + processed DWS water-quality DataFrame (6.2 MB archive, accessed 2022). Variables not listed - may be chemistry only. Cheap way to get a DWS WMS extract without touching dws.gov.za. Worth a 6 MB download to check for Durban U-catchment sites / E. coli.

### B2. DWS hydrology gauges (flow, levels, rainfall) - UNVERIFIED (dws.gov.za 403 to automated fetch)
- ~3,000 gauges; daily verified flows and (some) real-time unverified. Portal https://www.dws.gov.za/Hydrology/ (Verified data -> station -> daily/primary data). Commonly used URL pattern (from memory, UNVERIFIED): https://www.dws.gov.za/Hydrology/Verified/HyData.aspx?Station=U2H013&DataType=Daily&StartDT=2010-01-01&EndDT=2026-12-01&SiteType=RIV (plain text).
- Durban-relevant station IDs from search snippets: U2H003 Mgeni @ Kwa-Dabeka; U2H001 Mgeni @ Howick (68% missing 2017-25); U3R001/U3H005 Mdloti @ Cotton Lands (Hazelmere Dam); U6R001 Mlazi @ Salem (Shongweni Dam). Dams: Inanda (U2R..), Hazelmere, Shongweni - DAM SPILLS (dam level >100%) are a useful binary flood/flush signal.
- NIWIS: non-real-time gauges only captured 4x/day and updated annually (1 April) -> not usable for real-time forecasting, only for training/validating GloFAS. Weekly dam-level report (DWS "State of Reservoirs", PDF) is public and near-real-time.
- Value: MEDIUM for calibrating GloFAS modelled flow against observed (GloFAS on small coastal rivers like Mdloti/Isipingo is poor); LOW for operations.

### B3. uMngeni-uThukela Water (UUW, formerly Umgeni Water) - UNVERIFIED for data (search only)
- No public river/estuary E. coli dataset found. Infrastructure Master Plans (IMP) 2020-2024 PDFs public (e.g. https://umgeni.co.za/wp-content/uploads/2024/10/UW_IMP_2023_Vol10.pdf wastewater volume; UUW-IMP-2024 Vol 2 uMngeni System) - contain WWTW capacities, dam/system descriptions, not time series of bacteria. Jan 2024 IOL: UUW contracted by eThekwini for "risk-based" river monitoring with extra sampling points - results not published.
- Value: LOW (static context: WWTW locations/capacities for features). Skip unless a specific WWTW table needed.

### B3b. UKZN MBA dissertation: Mbatha 2024 "Assessment and enhancement of beach water quality management strategies in eThekwini" - VERIFIED (PDF read, researchspace.ukzn.ac.za/bitstreams/f63a60e6-3968-4a43-a2e2-0f080be9a0d8/download)
- Table 2.4 = eThekwini Scientific Services annual E. coli ratings per beach 2014-2024 ("never been published, available through Scientific Services") - an IMAGE in the PDF; extractable by hand. Gives per-beach annual grade back to 2014 (pre-dates our 2017 start) - useful as a beach-level prior / static feature.
- Facts: 46 beaches; beaches sampled FORTNIGHTLY by policy (more in peak season/floods/incidents -> sampling is not random: informative sampling bias to model); RIVERS sampled MONTHLY by the city at many points (an internal dataset that exists - future data ask). Lab: Scientific Services, New Germany, ISO 17025. Both E. coli and Enterococcus measured (city publishes only E. coli?).

### B4. Load-shedding history - VERIFIED (cloned github.com/beyarkay/eskom-calendar; read dataset/README.md)
- Hugging Face dataset beyarkay/south-africa-loadshedding (https://huggingface.co/datasets/beyarkay/south-africa-loadshedding): every scheduled cut for 645 areas, 7 Jul 2022 - 15 May 2025, rebuilt from 778 git commits. Tables: outages (area, start, end, stage, source link), stage_timeline (national stage over time), areas, suburbs, area_schedules. Parquet. Licence CC BY-NC-SA 4.0 (non-commercial + share-alike: OK for a non-profit, but derived data must be shared alike; attribution).
- Includes 52 eThekwini block schedules (generated/kwazulu-natal-ethekwini-block-*.csv, eThekwini ran its own blocks) - can map pump stations (from city GIS sewer layer) to blocks -> "hours of power cut in pump-station block in last 24/48 h" feature.
- Repo code GPL-3.0 (don't copy code into a non-GPL project). Project archived (load-shedding stopped ~2025).
- Pre-July 2022 history (2014-2022 stage changes): The Outlier "Loadshedding stage changes in South Africa: 2014-present" (link 404 when fetched - UNVERIFIED); EskomSePush; Wikipedia "South African energy crisis" timeline; Eskom data portal (https://www.eskom.co.za/dataportal/) has hourly "manually instructed load reduction" / load-shedding MW series (UNVERIFIED which years).
- Value: MEDIUM. Our heavy load-shedding years (2022-23) coincide with the April 2022 floods damage and the worst beach results -> confounded; test as feature but expect partial signal. Load-shedding has largely stopped since 2024-25, so limited value for future forecasts; more useful for explaining the 2022-23 training data (and avoiding a model that learns "2022 = bad").

### B5. Satellite turbidity / ocean colour - literature UNVERIFIED (search); access routes from knowledge, UNVERIFIED
- Sentinel-2 MSI: 10-20 m, ~5-day revisit (2-3 days with S2A/B/C overlap at this latitude), free; Copernicus Data Space (dataspace.copernicus.eu; free account needed - a human must register, we did not), Google Earth Engine (COPERNICUS/S2_SR_HARMONIZED; free for non-commercial/non-profit with registration), AWS open data (sentinel-2-l2a COGs, no login, STAC at earth-search.aws.element84.com). Processing: ACOLITE (open source, GPL-3) for coastal turbidity/SPM. Cloud: KZN summer (Nov-Mar, wet/high-risk season) is cloudiest -> big gaps exactly after rain.
- Sentinel-3 OLCI: 300 m daily-ish; too coarse for the 200 m surf zone but shows the uMngeni/Durban harbour plume at km scale. Landsat 8/9: 30 m, 8-day combined. MODIS 250 m red band daily (Terra/Aqua aging). Sentinel-1 SAR: cloud-free, can see slicks/fronts, not turbidity.
- Published use: SoCal (Ballona Creek) Sentinel-2/ACOLITE turbidity vs FIB - only qualitative (R2 0.45 turbidity vs field turbidity); Woolsey fire Sci Rep 2022; Tijuana plume classification (Frontiers 2020, NASA); Marseille uses Rhone plume proxies operationally with daily sampling (Copernicus Marine story). EGU25-3400 Korea: CNN on S2 bands for river fecal coliform.
- Value for us: LOW for daily forecasting (5-day revisit + clouds after rain); MEDIUM as a research/validation layer: build a plume-extent history per river mouth (uMngeni, Durban harbour mouth, uMlazi canal, Isipingo) 2017-2026 and check whether plume reaching a beach explains exceedances; and as public-facing imagery. Effort: medium-high.

### B6. Estuary / lagoon mouth state (uMhlanga, Mdloti, Tongati, Isipingo, Amanzimtoti, Mhlanga etc.) - UNVERIFIED
- No public mouth-state log found. Most are temporarily open/closed estuaries (TOCEs). eThekwini sometimes artificially breaches (news reports would record dates; our 1,836 news items may include breaching events).
- Derivable from Sentinel-2 (NDWI across mouth; California study did this with S2 + Sentinel-1, mouth openings <10 m are a limit) - semi-manual visual classification of ~5-day imagery for 6 mouths 2017-2026 is feasible (~700 scenes per mouth, many cloudy). Sentinel-1 SAR 6-12 day revisit works through cloud.
- Relevant: Mdloti/Tongati/uMhlanga receive WWTW effluent (Mdloti and Tongati WWTW, uMhlanga/Phoenix? - check city GIS). Closed mouth = effluent builds up; breach after rain = big pulse to adjacent beaches (Umdloti, Westbrook, uMhlanga). Brooker & Scharler 2020 analysed hydrological drivers of uMdloti estuary (time series). Stellenbosch thesis "Estuary breaching and mouth state prediction in South Africa" (scholar.sun.ac.za) reports 65-81% mouth-state prediction accuracy from rainfall/waves.
- Value: MEDIUM-HIGH for north-coast beaches near lagoons (a mechanism Woz'olwandle ignores - it covers only Point to Country Club). Effort: medium (manual image labelling).

### B7. Tides - VERIFIED (UHSLC ERDDAP queried)
- UHSLC tide gauge Durban, uhslc_id 181 (-29.8667, 31.05). Hourly observed sea level (mm). Fast-delivery dataset `global_hourly_fast` 1970-09-30 to 2026-09-30 (lags a few months); research-quality `global_hourly_rqds` to 2018-12-31. Endpoint (CSV, no login): https://uhslc.soest.hawaii.edu/erddap/tabledap/global_hourly_fast.csv?time,sea_level&uhslc_id=181&time>=2017-01-01 . UHSLC data are free/open (cite UHSLC; Caldwell et al.).
- Use: fit harmonic constants with UTide (Python `utide`, MIT licence) on 2008-2026 observed data -> predict tide (height, high/low times, spring/neap range) for any future date; residual = storm surge / setup. This replaces SANHO tables (SANHO-2 printed/PDF tables, copyright SA Navy; no open download found - UNVERIFIED).
- Alternatives: pyTMD + FES2014/2022 global tide model (FES needs AVISO registration); Open-Meteo Marine `sea_level_height_msl` (VERIFIED earlier per prior doc - includes tides).
- Value: MEDIUM-LOW (tide matters for river/stormwater plume behaviour and sampling time; HK and NowCast use it). Effort: low.

### B8. Observed rainfall (SAWS / eThekwini FEWS / others)
- NOAA GHCN-Daily (VERIFIED, queried NCEI API; public domain US gov): SFM00068588 DURBAN INTERNATIONAL (old Louis Botha/Durban South, 1973-2025-08) and SFM00068592 KING SHAKA INTERNATIONAL (2010-2025-08), PRCP in tenths of mm. Endpoint: https://www.ncei.noaa.gov/access/services/data/v1?dataset=daily-summaries&stations=SFM00068588,SFM00068592&dataTypes=PRCP&startDate=2017-01-01&endDate=2025-08-24&format=csv . BIG CAVEAT: only ~45-50% of days have a value at Durban Intl; King Shaka nearly empty 2022-2024 (8-26 days/yr). Missing != zero. Historic dense gauges (Durban Botanical Gardens 1871-1997, Cornubia, Umlaas Waterworks, etc.) end in the 1990s. Value: LOW-MEDIUM - sanity check of Open-Meteo/ERA5 on big storms (e.g. 2022-04-11: 90.9 mm at Durban Intl).
- NOAA ISD/Global Hourly (METAR/SYNOP for FALE King Shaka) - UNVERIFIED; precipitation groups usually sparse for SA.
- SAWS: station data free for non-commercial research on motivation letter, otherwise charged (anecdotal 2018 mailing list, UNVERIFIED). That is a request, not PAIA, but still "asking someone" - out of scope now.
- eThekwini FEWS (Delft-FEWS, Coastal Stormwater & Catchment Management + UKZN + Deltares): "hundreds" of rain, water-level, weather, coastal gauges, real-time. Public face: "eThekwini Coastal Live" mobile web app (launched Nov 2020) - VERIFIED via city PDF https://parks.durban.gov.za/uploads/0000/6/2025/10/09/fews.pdf (no URL for the app in the PDF; app URL not found - UNVERIFIED). No public API found.
- OBSForecasting (VERIFIED via ICLEI PDF https://learnwithicleiafrica.org/wp-content/uploads/2026/08/OBSForecasting-Flood-Forecasting-Platform_final.pdf): free public no-login site by ICLEI/UKZN/eThekwini/Obscape (CLARE programme), hourly river level + rain from Obscape devices in the eThekwini network; Full Dashboard shows 90 days of observed history. Only 2 sites now (Mzinyathi River level + Ntathakusa Reservoir rain; Palmiet River at Birdhurst + Pinetown Club Lane rain). Palmiet flows into uMngeni -> Palmiet level is a real-time observed proxy for uMngeni flow. Site URL not given in PDF (find and check robots/terms before any use). Value: MEDIUM for nowcast (observed rain/flow in uMngeni catchment), LOW history (90 days).
- CSIR WaveNet Durban (wavenet.csir.co.za/OnlineData/Durban/...) - wave buoy + current pages, intermittently offline 2025-26 (UNVERIFIED). Open-Meteo marine already covers waves.
- IRI Data Library SAWS sources (iridl.ldeo.columbia.edu/SOURCES/.SAWS/) - UNVERIFIED, may hold old SAWS gridded/station rainfall.
- Better gridded alternatives for history: CHIRPS v2/v3 daily 0.05 deg (free, public domain-ish), IMERG half-hourly 0.1 deg (NASA, free with Earthdata login) - UNVERIFIED for this run; useful to cross-check Open-Meteo rainfall over the small coastal catchments.

### B9. Neighbouring municipalities - UNVERIFIED (news only)
- KwaDukuza (Ballito/Salt Rock): Ballito Urban Improvement Precinct + estates run weekly (or bi-monthly) E. coli tests by BN Kirk lab at ~8 beaches + 4 tidal pools Salmon Bay-Sheffield; published as images on Facebook + email newsletter (Facebook = login/robots - not scrapable). Almost all "ideal" in 2025. Value: LOW for Durban model (clean beaches, different catchments, few exceedances); maybe as negative controls in a pooled model. Would need to ask BUIP (contact - out of scope now).
- Ray Nkonyeni / Ugu (South Coast): municipality tests seawater but results "not publicly available" (2024 report); closures announced on social media (Uvongo Dec 2024, Margate/Ramsgate May 2024). Ugu's 19 WWTWs not treating properly (GroundUp 2024). Value: LOW.
- Note eThekwini south-coast beaches (Doonside, Warner, Amanzimtoti) are inside our city data anyway.

### B10. WESSA Blue Flag results - VERIFIED (wessa.org.za/blue-flag page opened)
- Results posted only during the season on an interactive map https://www.wessa.org.za/sustainable-tourism/#map (no download). Labs send results to WESSA; standard E. coli 250, Enterococci 100 cfu/100 mL; new beaches need 20 samples.
- Durban has had NO Blue Flag beaches since withdrawing after the 2022 floods (5th year in 2026/27). KZN Blue Flags are KwaDukuza / Umdoni / Ray Nkonyeni. So current WESSA data don't cover eThekwini. Pre-2022 Durban Blue Flag seasons (uShaka, Umhlanga, Umdloti, etc.) may survive in Wayback snapshots of the WESSA map, but those samples were the city's own lab results -> likely duplicates of what we have.
- Daily Maverick "Check your beach" map (https://www.dailymaverick.co.za/projects/check-your-beach/, beta, Dec 2026): national map of Blue Flag status + water quality with per-beach source report; data loads via /api/ which robots.txt DISALLOWS -> do not scrape. Their .md article endpoints are explicitly allowed for AI agents. Value LOW-MEDIUM (secondary compilation).
- Value overall: LOW.

### B11. DFFE national coastal water quality - UNVERIFIED (search found nothing)
- No DFFE national/KZN coastal water-quality dataset or "State of the Coast" with beach bacteria tables found. National guideline: SA Water Quality Guidelines for Coastal Marine Waters Vol 2 Recreational Use (DEA 2012) - uses E. coli AND Enterococcus (95th/90th percentile grades). Daily Maverick Dec 2024: outside Durban "very little publicly accessible information" in KZN. Value: LOW.
- Side note: DWS Green Drop 2026 report (Engineering News 17 Apr 2026: "new Green Drop reports show deterioration of SA wastewater systems") - Green Drop/No Drop reports are public PDFs with per-WWTW scores and effluent compliance for eThekwini's ~27 WWTWs (2022, 2023 progress, 2026 full) -> STATIC per-WWTW risk feature (which works upstream of which beach). UNVERIFIED. Also DWS "eThekwini Dashboard" monthly reports https://www.dws.gov.za/ethekwinireports.aspx (latest seen 30 Jan 2026; DWS site blocks automated fetch) - DWS intervention monitoring of eThekwini water & sanitation; may contain WWTW compliance / sewer spill stats by month. HIGH-POTENTIAL lead, human must open in browser.

### B14a. Johnson 2015 UKZN MSc(Eng) thesis "Beach water quality: a comprehensive analysis of the pathogenic pollution of the Durban coastline" - VERIFIED (downloaded 15 MB PDF from researchspace.ukzn.ac.za/bitstreams/1a51cd81-1c60-4b12-8c28-df8f6d718154/download, text extracted)
- City (EMWSS) data for 42 beaches, E. coli Jan 2003-Dec 2013, Enterococcus Jan 2003-Jun 2013, fortnightly. Appendix A (pp 76-258): per beach seasonal averages per year (text tables), MONTHLY SAWQ rating tables (E/G/S/P per month 2003-2013, text), plus monthly geometric-mean charts (images). Not sample-level raw data.
- Value: MEDIUM - extends per-beach history back to 2003 as monthly categorical labels for both indicators -> beach-level priors (long-run risk per beach) for the hierarchical model and a check on whether 2017-2026 patterns are stable. Easily parsed from pdftotext. Thesis copyright UKZN/author - use as derived statistics with citation.
- Facts: Enterococcus failed more often than E. coli; beaches near rivers/stormwater outfalls worst; summer/autumn peaks. Durban had 10 Blue Flag beaches, withdrew 2008.
- Reminder: the user's Wayback downloads (durban.gov.za/beachwater 2008-2014 snapshots) likely contain the city's published weekly results for that period - pair with this thesis.

### B12. eThekwini council documents - partly VERIFIED
- durban.gov.za robots.txt: "User-agent: * / Disallow:" (everything allowed) - VERIFIED.
- Beach results PDFs: e.g. https://www.durban.gov.za/uploads/0000/7/2025/11/06/beaches-pools.pdf (late Oct 2025 E. coli per beach + open/closed; bands <130 excellent ... >500 poor); "Beach Status" media listing https://www.durban.gov.za/pages/government/media?year=2025 (and environment.durban.gov.za mirror). Presumably already harvested by the project.
- eThekwini Weekly Bulletin PDFs (dag./roads./www.durban.gov.za/uploads/...ethekwini-weekly-bulletin-issue-NNN.pdf, weekly) - point to beach notice boards; may contain beach-closure notices and sewer project news. Low-medium (event dates).
- EXCO press statements (durban.gov.za/press-statement/...) report sewer KPIs: functional pump stations 226 (Sep 2025), 89% blockages attended <24 h; sewer faults 850 (Dec 2025) -> 2,368 (Jan 2026) (The Post, 19 Mar 2026, UNVERIFIED). Monthly-level counts appear only sporadically. Value: LOW-MEDIUM: a monthly "sewer stress" series could be built by hand from EXCO statements/news for 2024-2026 only.
- 2024/25 Oversight Report (VERIFIED, https://economic.durban.gov.za/uploads/0000/13/2026/04/02/2024-25-financial-year-oversight-report2.pdf): public-participation comments on sewer blockages/unrepaired flood-damaged sewers; KPI names "sewer blockages", "sewer infrastructure response time" but no monthly tables in extracted text. Annual reports carry annual KPI totals only. Value: LOW.
- 2026 calendar of council committee meetings (bylaws.durban.gov.za/uploads/0000/13/2025/12/10/2026-calendar-of-ethekwini-council-committee-meetings.pdf) - agendas themselves not found online (UNVERIFIED whether published).

### B13. Court records (DA v eThekwini 3036/2023P; ActionSA case) - partly VERIFIED
- Main judgment: KZN High Court full bench, Pietermaritzburg, 18 Dec 2025; leave-to-appeal ruling [2026] ZAKZPHC 97, 2 Oct 2026 (outcome not confirmed; polity.org.za 403 to fetch). SAFLII copy not found via search (check saflii.org/za/cases/ZAKZPHC/2025/ by hand). Findings per press: 10 WWTWs without valid licences; beaches reopened without provincial (EDTEA) approval (4 approved, 5 extra opened) -> EDTEA approval/directive dates are another event series (directive of 8 August [2023?] closing beaches).
- DA replying affidavit (May 2024) - VERIFIED, public PDF https://press-admin.voteda.org/wp-content/uploads/2024/05/Unisgned-DA-Replying-Affidavit.pdf (60 pp). Cites eThekwini's own answering affidavit para 93: 82 of 273 sewer pump stations inoperative (early 2024) plus some WWTWs inoperative; annexures RA3(1-3) = beach E. coli readings Feb 2024 (from media); eThekwini annexure AA8 = beach closure directive; first Action Plan annexed to answering affidavit. Annexures themselves not online. eThekwini's answering affidavit + Action Plan are court records - obtainable from the court file or the DA (asking someone; not now).
- Value: LOW-MEDIUM for modelling (point figures, not time series). The court-ordered sewer Action Plan (due ~Feb 2026) may list pump stations by catchment and repair dates -> static/temporal infrastructure feature if public. UNVERIFIED.

### B14b. Other academic / independent lab data
- No Zenodo/figshare/Dryad/Mendeley deposit of Durban beach bacteria data found (search). UNVERIFIED negative.
- DUT Institute for Water and Wastewater Technology (IWWT, Prof Faizal Bux) - VERIFIED one release (https://www.dut.ac.za/?p=305839, 5 Jul 2024: samples 3 Jul 2024, ~14 beaches + uMngeni mouth; per-beach counts only in an IMAGE table). Sampling "regularly, usually during holidays"; releases seen Jul 2024, Apr 2025 (17 Apr: 4 OK, 6 exceed), Sep 2025?, Nov-Dec 2026 (24 Nov: Virginia, Addington, South Beach critical; improved a week later). Bands: <130 ideal, <200 acceptable, >200 poor, >400 critical.
  Value: MEDIUM - a third independent lab series (maybe 10-30 rounds x ~15 sites since ~2023), same-day multi-beach snapshots; good as extra labels and for cross-lab bias. Effort: manual transcription of images from DUT news posts (dut.ac.za; check robots) + news. Coordinate with Talbot data (same events?).
- Older: Johnson 2015 (above), Mardon 2003 UKZN thesis (coastal water quality), CRECHE/University of Natal Durban Bight E. coli/enterococci paper; Mbatha 2024 MBA. UKZN researchspace item 9d32d0c4-b2c8-43c5-8b33-f5c7bb727b93 surfaced in a beach-water search (not checked).
- News (allafrica 2025-12-19, UNVERIFIED): city site shows latest E. coli only; a SEPARATE municipal site shows recent ENTEROCOCCI readings (beachwater.durban.gov.za? - the user's Wayback list includes beachwater.durban.gov.za_ snapshots 2024-2025). Enterococci is the WHO-preferred marine indicator and failed more often in 2003-13 - worth capturing.

### B15. Citizen science - UNVERIFIED (search only)
- Adopt-a-River + Talbot: Talbot publishes weekly results on its website/social; Adopt-a-River sampling points on uMngeni (Northern Works WWTW, Riverside, Kingfisher Canoe Club / Blue Lagoon - up to 2,064,000 cfu/100 mL Jun 2024). CHECK whether our 729 Talbot results include these RIVER sites - if so they are an upstream predictor for Blue Lagoon/Country Club/Battery/Snake Park. Note Talbot changed band cut-offs over time (0-130/130-200/200-400/>400 vs 0-250/250-500).
- WaterCAN (OUTA division): DIY E. coli kits, national testing weeks (Sept), results on a portal (name/URL not confirmed; watercan.org.za/map 404); Umbilo River (below Umbilo WWTW) tested in Durban. No bulk download found. Value LOW (sporadic).
- Umbilo River community Google Group posts lab results (e.g. 21/09/2020) - public group, sporadic. Value LOW.
- miniSASS (minisass.org): open river-health macroinvertebrate scores with public map/API - not bacteria; LOW.
- Surf/lifesaving clubs: no public data found. Durban surfers' reports appear in news (IOL Dec 2023). LOW.

### B16. Anything else discovered
- Green Drop 2025 report (released Mar 2026, audits 2023/24): eThekwini WWTWs fell to "very poor" 31% (2024) from "excellent" 2011/13; per-plant scores in the full DWS report (dws.gov.za - blocked to automation; PMG copy of the overall findings: https://static.pmg.org.za/260609_GD_BD_ND_overall_findings_PC_9_June_26.pdf, UNVERIFIED content). Static per-WWTW risk feature. UUW operates 10 major eThekwini WWTWs (~90% of flow) since 2023. PMG question NW5749 refers to "eThekwini Amended Action Plan (Feb 2026)" submitted under the court order - possibly lists pump stations/WWTWs and repair timelines. PMG robots: search=yes, ai-train=no, use=reference (reference only).
- Transfer/pretraining datasets with the SAME target type: Cape Town "Coastal Water Quality" open data (to 2022; 72+ sites; SA lab methods; but winter-rain climate); NSW Beachwatch historical (summer storms + sewer overflows; open via api.beachwatch.nsw.gov.au); Vancouver repo data (A7); Chicago/San Diego (A5). Use them to test our pipeline/validation and as weak priors on rain-response shape - not as Durban labels.
- Gridded rain for small coastal catchments: CHIRPS (0.05 deg daily), GPM IMERG (30-min, 0.1 deg; Earthdata login) - UNVERIFIED here; ERA5-Land via Open-Meteo already in use.
- Population without sewer: informal-settlement polygons (eThekwini GIS / KZN COGTA servers - COGTA REST not reachable without login) and WorldPop/Google Open Buildings per catchment -> static "unsewered population upstream of beach" feature. UNVERIFIED.
- The user's Wayback downloads (durban.gov.za/beachwater 2008-2014; beachwater.durban.gov.za 2024-2025; Beaches_Pools.pdf 2023-2025) - an already-held source for pre-2017 weekly results and Enterococci; parse them.

## SUMMARY (see final report) - written at end of run
Top data avenues: (1) parse held Wayback pages + Johnson 2015 thesis -> labels back to 2003 incl. Enterococci; (2) lagoon/estuary mouth state from Sentinel-2/1; (3) observed flow/rain: OBSForecasting (Palmiet, Mzinyathi), DWS gauges + dam spills, UHSLC tide; (4) DUT IWWT independent results; (5) load-shedding by eThekwini block (HF dataset, CC BY-NC-SA). Human-browser tasks: dws.gov.za (NMMP E. coli, WMS, Green Drop, eThekwini dashboard).
Top modelling ideas: NowCast acceptance gate + specificity-tuned threshold + seasonal hold-out (ideas only, no licence); Vancouver brms partial pooling + censoring (paper CC BY, repo unlicensed); Chicago sentinel-beach predictors + PR curves (MIT).
