# Legal review: "Safe to Swim" and access to eThekwini's sewage data (18 December 2026)

Prepared for Behind the Mission Foundation NPC by an independent AI legal analyst (Claude), at the founder's request.
**This is a research memo, not legal advice.** It is written to help the foundation brief a South African attorney
quickly and to decide what to do now. Section 5 lists the points an attorney should confirm before anything
contentious is sent or published.

**How it was researched.** The project files listed in the brief were read (not edited). Facts and law were checked
with web searches on 18 December 2026. The network in this session **blocked direct fetching** of saflii.org,
lawlibrary.org.za, polity.org.za, durban.gov.za, parks.durban.gov.za and inforegulator.org.za. Court judgments, the
eThekwini PAIA manual and the Information Regulator's reports could therefore be checked **only through search-result
summaries and news reports, not the original text**. Statutory section numbers come from the analyst's knowledge of the
Acts, checked against search results where possible. Anything not confirmed from a reliable source is marked
**[UNVERIFIED]**.

---

## 1. In plain words (for Andrew)

1. **Running the site is lawful.** No South African law says only the city or a licensed body may publish a forecast
   or warning about bathing water. The National Water Act, NEMA, the Coastal Management Act, the National Health Act
   and the 2012 recreational water guidelines place duties on the authorities. None of them forbids an NGO from
   publishing its own honest, clearly labelled analysis. Overall legal risk today: **low to medium**. Most of the risk
   is not that you would lose a court case. It is a legal threat, a takedown demand to your web host, or a public
   attack on your credibility.
2. **The city almost certainly cannot sue the foundation for defamation.** In *Die Spoorbond* (1946) the Appellate
   Division held that the state cannot sue for defamation. Courts have applied the same principle to organs of state.
   It has not been finally settled for municipalities. **City officials can sue personally, though.** So never name or
   blame individuals, and never accuse the city of lying or "hiding" data. Stick to facts and links.
3. **The redflagbeach.com case is the warning to heed, not a precedent against you.** The city attacked that site
   because it made unsupported claims, had no method and looked anonymous. It answered with a takedown demand to the
   host, not a lawsuit. Your protection is the opposite profile: a named organisation, a published method, published
   error rates, the city's own data linked, and quick corrections.
4. **The main legal exposure is someone who swims at a "Lower risk" beach and gets ill.** A claim is unlikely to
   succeed: the illness is hard to prove, you are clearly not official, and you tell people to follow lifeguards and
   the city. But the wording matters. "Lower risk" in green and a page titled "Safe to swim?" could be read as a
   promise. **Change the wording and add a short terms-of-use page** (recommendations R1–R3).
5. **The court order is real, and it has survived appeal.** On 18 December 2025 the Pietermaritzburg High Court
   (DA v eThekwini) ordered the city to:
   - publish weekly beach E. coli results;
   - communicate water hazards and pollution widely to people living and working near beaches and rivers;
   - carry out and report on a sewer repair action plan.

   A separate judgment on 9 February 2026 (ActionSA's case) added an amended action plan. The city's application for
   leave to appeal the December order was **dismissed on 30 September 2026** ([2026] ZAKZPHC 97). This research could
   not establish whether the city has petitioned the Supreme Court of Appeal since then.
6. **Using the city's published results is fine** if you keep doing what you do now: credit the city, link to it, and
   keep the original files unchanged. Lab results are facts. The city has been ordered to publish them for the public.
   A copyright claim against public-health reuse is very unlikely. Still, ask for written permission or an open
   licence in your first friendly letter.
7. **The news-report list is fine as long as it stays as it is.** Keep titles, links, dates and places, write your own
   one-line summaries, and keep the full articles private. Do not republish article text or quotes. Keep respecting
   sites that refuse crawlers.
8. **Map and weather licences need two small fixes.** Add "Weather data by Open-Meteo.com (CC BY 4.0)" when weather
   goes live. Say in the privacy notice that the map pictures come from CARTO, which therefore sees visitors' internet
   addresses. The current deployment guide says the site "loads nothing from other sites", which is not true while
   the CARTO tiles are used.
9. **Do not publish Woz'olwandle's scores without written permission from Dr Pringle.** The code already hides them by
   default (`with_cwqm=False`). Keep it that way.
10. **POPIA is mostly well handled.** The location never leaves the phone, and there are no cookies on the swim site.
    The gaps:
    - a short privacy notice on the page;
    - registering the foundation's Information Officer with the Information Regulator, if not already done;
    - a written retention rule for the private news archive, which contains residents' names.
11. **Stay visibly non-party-political.** Cite the court, not "the DA's case". Treat party press releases as claims.
    Approach councillors of every party equally. This matters for your reputation and for the foundation's PBO tax
    status, if it has that status.
12. **PAIA realism: expect a slow, partial answer.** eThekwini's record is poor:
    - it is slow, unclear or silent on beach data requests from journalists (2022, 2023);
    - in December 2026 it is still telling the press to "use PAIA";
    - in 2022 the Information Regulator found every metro it assessed, eThekwini included, non-compliant with PAIA.

    Candid estimates for a well-drafted request:
    - full raw spill and pump-station logs: **about 10–15%** on the first answer, **about 25–35%** after appeal and an
      Information Regulator complaint;
    - partial or summary data (lists, counts, reports, redacted registers): **about 50–60%** in the end;
    - refusal or silence at first: **about 55–65%**.

    Realistic timeline: 2–4 months to a first real answer (including the December–January slowdown), and 9–24 months if
    it goes to the Regulator.
13. **Faster routes exist and should come first:**
    - the court-ordered action plan and progress reports already filed in court, which are public court records;
    - council and EXCO reports;
    - Green Drop reports, Auditor-General reports, MPAC reports;
    - written questions through ward councillors;
    - PAIA requests to the province (EDTEA), DFFE, DWS and uMngeni-uThukela Water, which also hold incident and
      discharge records and may be more willing to give them.
14. **Bottom line.**
    - **Legality:** you may run this service. Make it a clearly honest, clearly unofficial, well-documented analysis,
      and fix the wording and notices listed below in the next few days.
    - **PAIA:** worth doing as planned, as the last step. Ask for narrow, specific records with date ranges and a strong
      public-interest statement. Expect summaries rather than raw logs, and expect to need the internal appeal and the
      Information Regulator.

---

## 2. Detailed analysis

### Q1. Is the current service lawful?

#### 1(a) Publishing a computed risk forecast about public beaches

**What the site does.** For 44 beaches the site shows:
- a percentage chance that the water is unsafe today and for 3 days ahead, labelled "Lower risk", "Caution" or
  "High risk";
- a "Grade, last 12 months";
- the city's recent results;
- the tape "Trial forecast · not official advice · always follow lifeguards and the city's results · if the water
  looks or smells dirty, stay out".

The page title is "Safe to swim?". The "How accurate is it?" section publishes the error rates and says a specialist
has not yet reviewed the forecast (`site/wordpress-block.html`, `site/assets/app.js`).

**(i) Defamation by the municipality. Risk: LOW.**
- *Die Spoorbond v South African Railways* 1946 AD 999 held that organs of state cannot sue for defamation. The
  reasoning is that government must be open to uninhibited criticism. The English House of Lords reached the same
  view for local authorities in *Derbyshire County Council v Times Newspapers* [1993] AC 534, and South African
  courts have cited it with approval.
- A 2024 Pretoria High Court judgment recorded that *Spoorbond* predates the Constitution and noted that its reach
  to organs of state is argued about. That doubt cuts towards restricting state plaintiffs, not widening them.
- No binding appellate decision was found that squarely holds that a **municipality** cannot sue. The analyst found
  no South African case in which a municipality successfully sued a critic for damages for defamation.
- *Dikoko v Mokhatla* 2006 (6) SA 235 (CC) is about something else: a municipal official suing a mayor. It shows that
  **individual officials can and do sue**, and that the Constitutional Court weighs dignity seriously.
- Practical exposure therefore comes from (a) named officials, if the site or the foundation's social media say or
  imply that specific people are lying or covering up, and (b) businesses (hotels, beachfront operators), if a
  statement is "of and concerning" them. Trading companies can sue for defamation: *Media 24 Ltd v SA Taxi
  Securitisation* 2011 (5) SA 329 (SCA). A forecast about public sea water at a named public beach is very unlikely to
  identify a particular business.
- **Defences** if a claim were made:
  - truth and public benefit;
  - fair comment (opinion based on facts stated or known);
  - reasonable publication, *National Media v Bogoshi* 1998 (4) SA 1196 (SCA). That defence was developed for the
    media, but it is arguably available to a public-interest publisher acting reasonably; see *Khumalo v Holomisa*
    2002 (5) SA 401 (CC).

  A probability clearly stated as a model output, with method, sources and error rates published, is the strongest
  possible footing: it is presented as an estimate, not as a fact about the water.
- **Interdicts.** Prior restraint of publication on public-interest matters is granted sparingly. Courts require a
  clear case and weigh freedom of expression (s16 of the Constitution); see *Midi Television v DPP (Western Cape)* 2007
  (5) SA 540 (SCA). An organ of state's standing to interdict is itself disputed.

**(ii) Injurious falsehood (trade libel) and "fraudulent" labels. Risk: LOW.**
- Injurious falsehood needs a false statement, intent (or at least knowledge of falsity), and actual financial loss to
  the plaintiff. A municipality would struggle to show all three against a transparent statistical forecast.
- The real risk is non-judicial: a city press statement calling the site "fake" or "fraudulent" and a takedown request
  to the host. The city did exactly this to redflagbeach.com in October 2025. It sent a formal notice to the hosting
  company asking it to disable the domain and threatened legal action
  ([city press statement](https://www.durban.gov.za/press-statement/City+Issues+Stern+Warning+To+Fake+Website+Spreading+False+Information+About+Durban+Beaches),
  as reported by [Berea Mail, 29 Oct 2025](https://www.citizen.co.za/berea-mail/news-headlines/2025/10/29/fake-beach-report-sparks-legal-threat-from-ethekwini/)
  and [Time Out Durban](https://www.timeout.com/durban/news/durban-celebrates-blue-flag-beaches-warns-of-fake-red-flag-site-110325)).
  No court case was found. Takedown notices under the Electronic Communications and Transactions Act 25 of 2002
  (ECTA, s77) are aimed at *unlawful* content. A host that receives one may still remove content to protect itself.
- **Mitigation:**
  - publish who runs the site, with a physical address and a contact for complaints and corrections;
  - publish a correction policy;
  - keep the method and accuracy pages;
  - keep everything traceable to city files, which is already the project's standard;
  - consider hosting with a provider known to resist unfounded takedowns.

  Both servers are self-managed VPSs, so check each provider's acceptable-use and complaints procedure.

**(iii) Negligence (delict) if someone relies on "Lower risk" and falls ill. Risk: LOW to MEDIUM.**
- A claim needs conduct, wrongfulness, fault (negligence), causation and harm. Negligent statements can found
  liability (*Administrateur, Natal v Trust Bank van Afrika* 1979 (3) SA 824 (A)). Wrongfulness is assessed on legal
  policy and is more readily found where the harm is **physical** illness than pure financial loss. The court will ask
  whether the foundation **assumed responsibility** and whether reliance was reasonable.
- **Factors in the foundation's favour:**
  - it is free;
  - it is labelled as a trial and as unofficial;
  - it tells people to follow lifeguards and the city;
  - it shows the probability, not a yes/no;
  - it publishes its error rates;
  - the city's own results and closures remain the authoritative source;
  - **causation** is very hard to prove (gastroenteritis has many causes, and the city's own samples are weekly);
  - "If the latest test was unsafe it is never shown as lower risk".
- **Factors against:**
  - the title "Safe to swim?";
  - "Lower risk" in a calm colour;
  - "Beaches near me … how clean their water is likely to be";
  - the forecast **cannot yet see rain, river flow or spills** (the page says so further down, but not next to each
    rating);
  - by its own published score the engine misses some unsafe days. With the caution level set at about 1 in 6
    (DECISIONS.md), around 3 in 10 unsafe days can be shown below the caution line, depending on the model.

  A visitor reading only the pin colour may not see any of this.
- **Disclaimers.** A notice on a free website is not a contract unless the visitor agrees to it. It mainly helps by
  showing that reliance was not reasonable and that the foundation did not assume responsibility. Contractual
  exemption clauses can exclude liability for negligence (*Afrox Healthcare v Strydom* 2002 (6) SA 21 (SCA)) but not
  for gross negligence or intent. They are read restrictively and must be brought to the person's attention.
- The Consumer Protection Act 68 of 2008 is **probably not engaged**. It applies to goods and services supplied in the
  ordinary course of business for consideration, and a free public-interest service is unlikely to qualify. If it did
  apply, s49 would require risk notices to be "conspicuous" and in plain language. Follow that standard anyway
  (attorney to confirm, §5).
- **Mitigation (R1–R3):**
  - rename the labels so they describe the *forecast*, not the *water*;
  - put "cannot see rain or spills yet" next to each rating;
  - add a short plain-language "Before you rely on this" terms page, linked from the tape;
  - add a rain trigger: after heavy rain, show "Rain: stay out near rivers and drains" instead of "Lower risk".

**(iv) Is there any regulation limiting who may publish bathing-water advice? Risk: LOW.**
- **National Water Act 36 of 1998 (NWA)** regulates water use, pollution prevention (s19) and emergency incidents
  (s20). Its duties fall on landowners, water users, polluters and the authorities. Nothing in it restricts third-party
  publication.
- **NEMA 107 of 1998.** It imposes the duty of care (s28) and emergency-incident reporting (s30). s30(3) requires the
  responsible person to report to the authorities and to "all persons whose health may be affected" (wording to
  confirm). It does not restrict others. s31, which once gave a separate right of access to environmental information,
  had subsections (1) to (3) deleted by the National Environmental Laws Amendment Act 14 of 2009. Access now runs
  through PAIA; the whistle-blower protection in s31(4) and following remains (see Q2).
- **National Environmental Management: Integrated Coastal Management Act 24 of 2008 (ICM Act).** It regulates coastal
  public property, coastal discharges (s69, coastal waters discharge permits, e.g. the Central and Southern sea
  outfalls) and the authorities' coastal management duties. It does not licence information.
- **DEA (2012) South African Water Quality Guidelines for Coastal Marine Waters, Vol. 2: Guidelines for Recreational
  Use.** These are guidelines that set the Excellent / Good / Sufficient / Poor categories. They do not prohibit others
  from using them.
- **National Health Act 61 of 2003.** Municipal health services (including water-quality monitoring) are a municipal
  function (s32 and the definition of municipal health services). Nothing in it bars private communication.
- **Beach closures** are a city and lifeguard power under municipal by-laws. The site must never look as if it opens
  or closes beaches. It currently does not.
- **The "national grade" label.** The site's "Grade, last 12 months" is the foundation's own calculation applying the
  national method to the city's E. coli results. The guideline uses enterococci as well as E. coli and has
  sample-count rules. Calling it "the national grade" could be read as an official classification. Label it "Our
  calculation of the national guideline category (E. coli only)", with a link to the method. Risk if not changed:
  LOW to MEDIUM (credibility rather than liability).

**(v) The court order helps the foundation.** News reports of the 18 December 2025 order say the city must:
- publish weekly E. coli results for all public beaches on its website, on social media and at the beaches or on
  notice boards;
- "communicate as widely as possible to the public living and working alongside beaches and rivers about
  water-related hazards and pollution";
- implement and report on a sewer repair and maintenance action plan.

Sources: [The Witness, 19 Dec 2025](https://witness.co.za/news/pietermaritzburg/2025/12/19/ethekwini-ordered-to-publish-e-coli-results-fix-sewer-system/);
[Mercury/IOL, 19 Dec 2025](https://iol.co.za/mercury/2025-12-19-durban-sewage-spills-what-the-high-court-has-directed-ethekwini-municipality-to-do/);
[EWN, 18 Dec 2025](https://ewn.co.za/2025/12/18/judicial-blow-for-ethekwini-high-court-finds-city-failed-to-prevent-river-and-beach-pollution).

The ActionSA judgment (*ActionSA v Minister of Tourism and Others*, D11938/2022, [2026] ZAKZPHC 9, 9 February 2026)
held that the city failed its constitutional duty to maintain sewer infrastructure and ordered an amended action plan
under oath ([The Witness, 12 Feb 2026](https://witness.co.za/news/2026/02/12/court-declares-ethekwini-failed-its-constitutional-duty-over-sewage-pollution-orders-weekly-e-coli-reports/)).
Sources disagree on whether the notice-board requirement came from the December or the February order.

Leave to appeal the December order was dismissed by a full bench (reported as Mathenjwa, Poyo-Dlwati and Olsen JJ) on
30 September 2026: *eThekwini Metropolitan Municipality v Democratic Alliance and Others* (3036/2023P) [2026] ZAKZPHC 97
([SAFLII](https://www.saflii.org/za/cases/ZAKZPHC/2026/97.html); [Moneyweb](https://www.moneyweb.co.za/news/south-africa/ethekwini-loses-appeal-over-raw-sewage-spills/);
[Novanews, 16 Nov 2026](https://novanews.co.za/ethekwini-double-blow-court-invalidates-top-appointments-scuttles-sewage-appeal/)).

- **[UNVERIFIED]** the exact wording of the order paragraphs (SAFLII could not be opened from this session).
- **[UNVERIFIED]** whether the city has petitioned the SCA. Under s18(1) of the Superior Courts Act 10 of 2013, a
  pending petition can suspend the order.
- A report mentions a postponement to 22 January 2027 "for sentencing", which suggests contempt proceedings
  **[UNVERIFIED]**.

The court found **no verified or reliable data** on the state of the beaches had been shown. That finding, and the
duty to communicate hazards, support the legitimacy of independent public-interest analysis. They are also a strong
public-interest argument in a PAIA request.

#### 1(b) Reusing the city's published results. Risk: LOW

- **Copyright in facts.** Copyright protects the form of expression, not facts. A lab result (beach, date, E. coli
  count) is a fact.
- **Compilations.** Tables and compilations, including data stored in a computer, are "literary works" under the
  Copyright Act 98 of 1978 (s1 definition). Copyright can exist in an original compilation if skill and labour went
  into it (*Haupt t/a Softcopy v Brewers Marketing Intelligence* 2006 (4) SA 458 (SCA)). Copying a whole weekly table
  could, in theory, reproduce a substantial part of a compilation.
- **State works and official texts.**
  - s5 vests copyright in works made under the direction or control of "the state". Whether a municipality is "the
    state" for s5 is unsettled; otherwise the municipality owns works its employees make (s21(1)(d)).
  - s12(8)(a) says no copyright subsists in "official texts of a legislative, administrative or legal nature". Results
    published to comply with a court order and a statutory monitoring duty are *arguably* administrative official
    texts. That argument is untested.
- **Fair dealing** for research or private study (s12(1)(a)) and for reporting current events (s12(1)(c)) may also
  apply. The Copyright Amendment Bill, which would add "fair use", is **not law**. The Constitutional Court ruled on it
  on 26 June 2026 and returned it to Parliament
  ([ENSafrica](https://www.ensafrica.com/news/detail/12103/a-decade-in-the-making-constitutional-court-r);
  [acts.co.za](https://acts.co.za/news/blog/2026/07/concourt-ruling-copyright-performers-protection-bills)).
- **Terms of use.** No terms-of-use or copyright page for durban.gov.za or beachwater.durban.gov.za could be found or
  opened **[UNVERIFIED]**. National gov.za terms allow non-commercial use with acknowledgement; Western Cape terms allow
  non-commercial reproduction. eThekwini once drafted an Open Data Policy (2015), and an "EDGE" open-data portal exists
  with some water and sanitation data **[licence UNVERIFIED]**.
- **Assessment.** Extracting the results, crediting the city, linking back and not passing the site off as official is
  low risk. Enforcing copyright against the reuse of court-ordered public-health information would conflict with the
  city's constitutional transparency duties (ss 32, 152 and 195 of the Constitution) and would be politically costly.
  - Do **not** reproduce the city's logo or coat of arms, or the look of its pages.
  - Keep the "Sources" credit.
  - Ask for an explicit open licence (e.g. CC BY 4.0) in the friendly letter (R9).
- **Archiving raw PDFs.** Keeping unchanged copies privately as evidence is defensible as research. Republishing the
  PDFs themselves in the public data release is lower priority and slightly higher risk: link to the city's copy and
  publish hashes instead, unless permission is given.
- **Other sources.** The "secondary" source in `config/sources.toml` (independent lab readings such as Talbot, licence
  "mixed") needs a per-reading permission check before it is shown publicly. Johnson (2015) is used only as derived,
  cited ratings, which is fine. Do not publish the thesis PDF.
- **GIS sewer map.** No licence is stated. Use it for derived exposure features. Do not redistribute the layers without
  permission. Do not harvest the "Water_Problems" layer, which holds personal data; the project already follows this.

#### 1(c) Harvesting news headlines and links. Risk: LOW (as currently handled)

- **Headlines and links.** Short titles rarely meet the originality threshold, and in any case are an insubstantial
  part of an article. Linking to a public page is not reproduction of the article. In *Moneyweb v Media 24* [2016]
  ZAGPJHC 81, 5 May 2016, only 1 of 7 articles was found infringed. The court explained fair dealing for news reporting
  (s12(1)(c)) and held that a hyperlink alone does not establish fair dealing
  ([ip-watch](https://www.ip-watch.org/2016/05/19/news-reports-and-fair-dealing-moneyweb-v-media24/)).
- **What to publish.** Display your own one-line description ("Sewage spill reported near the uMngeni mouth, 16 Oct
  2026 — source: [outlet], link"), not quoted sentences.
- **Full-text archive (about 380 MB).**
  - Copying whole articles into a private research archive is reproduction. The research and private-study exception
    (s12(1)(a)) is the defence.
  - South Africa has no specific text-and-data-mining exception yet (it was in the Bill).
  - Risk is low while the archive stays private, is used only for analysis and is not redistributed. The decision to
    keep it out of the public repository is correct.
  - Write down a retention period, also for POPIA (see 1(f)).
- **Database rights.** South Africa has no separate "database right" like the EU's; only compilation copyright exists.
- **robots.txt and AI-crawler refusals.**
  - robots.txt is not itself law. Ignoring it can still feed a breach-of-terms or unlawful-access argument, and it
    damages reputation.
  - The Cybercrimes Act 19 of 2020 s2 (unlawful access to a computer system) is aimed at access without authority;
    reading public pages through normal public channels is not that. Getting round technical blocks would be riskier.
  - The project did **not** crawl IOL, EWN or Reddit, which disallow AI crawlers, and used only Google News titles for
    them. That is the right line.
  - Daily Maverick returned 403 on its API; the harvest then used sitemaps and the `.md` endpoint that robots.txt
    allows. That is acceptable but borderline in spirit. Note it in the methods, and ask Daily Maverick if the list is
    ever published with their links.
- **ECTA.** It has no rule against scraping. Its relevance is s77 takedown notices and the "incorporation by reference"
  rules (s11) that affect whether website terms bind a crawler.
- **Collector identity.** The collectors identify themselves honestly ("BeachWaterResearch/0.1"), consistent with
  STANDARDS 4.9. Add a contact URL to that user agent.

#### 1(d) Open-Meteo, CARTO, OpenStreetMap, Leaflet. Risk: LOW, with two fixes

| Component | Licence / terms | Status | Action |
|---|---|---|---|
| Open-Meteo data | Data CC BY 4.0; the free API is for **non-commercial** use only, with limits of 10,000 calls a day, 5,000 an hour and 600 a minute ([terms](https://open-meteo.com/en/terms)) | A non-profit public-interest site counts as non-commercial; confirm if the foundation ever charges for the API or data. The page does not yet credit Open-Meteo (weather is not yet in the public forecast) | Add "Weather data by Open-Meteo.com (CC BY 4.0)" with links when v2 goes live, and in `forecast.json` metadata. If the API is ever offered to commercial users, buy a plan |
| CARTO basemap tiles | Free for personal, research, teaching and **non-profit** use up to 5 million tile requests a month; a free API key is needed; attribution "© OpenStreetMap contributors, © CARTO" must stay visible ([CARTO FAQ](https://docs.carto.com/faqs/carto-basemaps); [terms](https://www.carto.com/legal/basemap-terms/)) | Key present in `app.js`; attribution present | Monitor monthly tile use. State in the privacy notice that tiles are loaded from CARTO (a third party, abroad). Correct the DEPLOYMENT.md claim that nothing loads from other sites |
| OpenStreetMap data (in tiles) | ODbL: credit "© OpenStreetMap contributors" with a link | Done | None |
| Leaflet 1.9.4 | BSD-2-Clause: keep the copyright and licence notice with the redistributed files | Self-hosted from server 2 | Make sure `leaflet.js` and `leaflet.css` keep their header, and add a LICENSE file in `assets/vendor/leaflet/` |
| Google Maps "Directions" link | Plain link; opens only when tapped | Fine | Mention in the privacy notice |
| Fonts | Open fonts used deliberately (DECISIONS.md) | Fine | Keep the licence files |

#### 1(e) CWQM / Woz'olwandle comparison. Risk: LOW now; MEDIUM if published without permission

- CWQM's code and outputs are Dr Pringle's or UKZN's copyright work. No licence was found (`config/sources.toml`
  says "comparison only, no reuse without written permission").
- Running or keeping outputs privately for benchmarking is a technical reproduction, defensible as research.
- **Publishing comparative scores** ("Woz'olwandle caught X% of unsafe days") would not copy their work, but it raises
  three issues:
  - a defamation or injurious-falsehood risk if the comparison were unfair or wrong, since an individual scientist and
    a university can sue;
  - academic courtesy and the foundation's relationship with UKZN;
  - possibly the terms under which the outputs were obtained.
- The code only includes CWQM scores in `accuracy.json` when `with_cwqm` is set (default off), but `app.js` is ready
  to show a "Woz'olwandle" table. Keep the flag off until there is written permission. Show Dr Pringle the comparison
  first, and give them a right of reply.

#### 1(f) POPIA (Protection of Personal Information Act 4 of 2013). Risk: LOW to MEDIUM

- **Location.** "Beaches near me" uses the browser's location only on the device. The foundation never receives it, so
  it does not *process* it. Say so in a privacy notice; the app already says so in its prompts.
- **Visitors.** According to DEPLOYMENT.md, the swim server (Caddy) keeps no logs and sets no cookies. But:
  - the page is **embedded in the WordPress site** on server 1 (behindthemission.co.za/swim/), which may have its own
    logs, cookies or analytics (not reviewed);
  - map tiles go to CARTO, so CARTO receives visitors' IP addresses;
  - Cloudflare may proxy later.

  IP addresses can be personal information. Third-party processing abroad brings in POPIA ss 20–21 (operators) and
  s72 (transfers abroad). For a public map this is routine. Disclose it in a short privacy notice that covers the
  WordPress site, CARTO and Cloudflare.
- **News archive.** Articles may name residents. Processing that information (collecting, storing, matching) is
  processing under POPIA. The available justifications are:
  - s11(1)(f), legitimate interests (public health research);
  - s12(2)(a), where information was deliberately made public or is in a public record;
  - s15(3)(e), further processing for research with safeguards.

  The s7 exclusion for "journalistic purposes" may not fit a research NGO.

  Safeguards:
  - keep names masked in anything published, as the project already does;
  - keep the full-text archive access-restricted;
  - set a retention period (s14), e.g. delete full texts once events are extracted and checked, keeping only URL and
    fingerprint;
  - never publish personal details.
- **The foundation itself.**
  - It must have an Information Officer and register them with the Information Regulator (POPIA s55, through the
    Regulator's portal), if not done **[status unknown]**.
  - As a private body it must have a PAIA manual (PAIA s51), unless a ministerial exemption for small private bodies
    still applies **[attorney to confirm current exemption]**.
  - Volunteers, donors and the contact form on the main site also need coverage in the foundation-wide privacy notice.

#### 1(g) NPC status, reputation and political neutrality. Risk: MEDIUM (reputational)

- **Corporate status.** As an NPC under the Companies Act 71 of 2008 (Schedule 1), the foundation must apply its
  assets to its stated objects. Check that public-interest environmental information and accountability work is
  within the MOI's objects.
- **PBO status.** If the foundation is an approved Public Benefit Organisation, the Income Tax Act's PBO conditions
  (s30) prohibit using resources to directly or indirectly support or oppose any political party **[attorney to
  confirm exact provision]**.
- **The partisan context.** The sewage litigation was brought by the DA and ActionSA, and some harvested reports are
  party press releases. To stay neutral:
  - refer to the cases by court and citation;
  - treat party releases as claims, as the spill-sources note already says;
  - give the city a right of reply before publishing anything critical;
  - approach councillors of all parties equally.
- **Reputation.** The main reputational risk is a public accuracy failure, such as a "Lower risk" beach being closed
  the same day. Publish a yearly accuracy report (already planned in STANDARDS 1.7), add a visible "last updated" time,
  and react quickly to city closures. Closure overrides are already in STANDARDS 5.5.

### Q2. Getting the city's data

#### 2(a) The PAIA process for a municipality

| Step | Rule (Act 2 of 2000) | Notes |
|---|---|---|
| Who | Every person has a right of access to records of a public body (s11). Reasons are irrelevant (s11(3)) | A municipality is a "public body" under paragraph (a) of the s1 definition |
| Where | The Information Officer is the municipal manager (City Manager); deputy information officers are designated (s17) | The gov.za directory lists **Musa Mbhele (Acting City Manager)**, PO Box 1014, Durban 4000, 031 311 2132 **[may be outdated]**. In 2022 Daily Maverick sent its PAIA request to deputy information officer **Adele Seheri** ([DM, 16 Feb 2022](https://www.dailymaverick.co.za/article/2022-02-16-ethekwini-municipality-unable-to-produce-durbans-safe-beaches-test-results)). Check the city's **PAIA manual** (2022 version at parks.durban.gov.za, [link](https://parks.durban.gov.za/uploads/0000/6/2025/09/22/paiamanual2022.pdf), could not be opened here) |
| Form | Form 2 (request to a public body), PAIA Regulations 2021 (GN R757, GG 45057, 27 Aug 2021) | Send by email and by hand or registered post, and keep proof of delivery. Ask for an acknowledgment and reference number |
| Fees | Request fee in Annexure B; search, preparation and reproduction fees; a deposit of up to one third if the search takes more than 6 hours (reg. 8) | Amounts **[UNVERIFIED]**: older schedules said R35, and a 2026 Information Regulator fee schedule exists. Electronic copies are cheap. Fees can be challenged on internal appeal |
| Deadline | 30 days to decide (s25(1)) | Days are counted under the Interpretation Act. December–January is slow, so file in February rather than December |
| Extension | Once, by up to 30 more days, for listed reasons (large volume, search elsewhere, consultation), with written notice (s26) | You can appeal against the extension |
| Deemed refusal | No decision in time means the request is deemed refused (s27) | Applied in *Mudau and Netshipise Attorneys v IO, CCMA* (Gauteng) |
| Third parties | If records concern third parties (e.g. contractors), notice and 21 days for their representations (ss 47–49), and 30 days before release for them to appeal | Adds 1–3 months; reduce it by not asking for contract documents |
| Internal appeal | **Yes, municipalities have one.** s74 applies to paragraph (a) public bodies, and the "relevant authority" for a municipality is the mayor, speaker or person designated by council (s1) | Lodge within 60 days (s75); the decision is due within 30 days (s77(3)), and no decision means the appeal is deemed dismissed (s77(7)). eThekwini publishes an internal appeal form ([link](https://www.durban.gov.za/uploads/0000/6/2025/09/22/paia-internal-appeal-form.pdf)). Confirm any appeal fee |
| Information Regulator | Complaint after the internal appeal, within 180 days (ss 77A–77B). The Regulator investigates and can issue an enforcement notice (s77J) | Free. It can be slow: in *Langeberg*, a 2022 request led to a Regulator finding in 2023 and a fresh 30-day order on 15 Dec 2025, with the municipality threatening review ([GroundUp](https://groundup.org.za/article/langeberg-municipality-accused-of-hiding-details-of-r60-million-contract-and-water-crisis-report/)) |
| Court | Application within 180 days after the internal appeal or Regulator outcome (s78); PAIA cases can also go to designated Magistrates' Courts | Costs. Courts require internal remedies to be exhausted first |

#### 2(b) Likely refusal grounds and how to counter them

| Ground | Likely use | Counter |
|---|---|---|
| **s23: records cannot be found or do not exist** | High. Logs may sit in SCADA or telemetry systems, works-order systems (e.g. SAP) or call centres, not as "reports" | Ask for records "in whatever form held", naming likely systems: SCADA or telemetry alarm histories, pump-station daily logs, sewer blockage and overflow job cards or works orders, the call-centre fault register, incident registers, and s30 NEMA / s20 NWA incident notifications. PAIA covers information "in any form" (s1 "record"), and s29(3) lets you ask for an electronic format. If the city says records do not exist, it must give an affidavit describing the search (s23(1)). Ask for an export of existing fields; you are not asking the city to create analysis |
| **s38(b): safety of a building, structure or system or other property** (vandalism and theft at pump stations) | High for the pump-station register and locations | The **sewer network, including rising mains, is already public on the city's GIS server**. Offer to exclude security arrangements, alarm details and staffing. Accept pump-station location to suburb or catchment level, and spill data published after a delay (e.g. 7 days). Insist on severance (s28). s46 override (below) |
| **s36: third-party commercial information** (contractors; uMngeni-uThukela Water operates the major treatment works) | Medium | s36(2)(c): s36 cannot be used to refuse the **results of environmental testing or investigation** where disclosure would reveal a serious public safety or environmental risk. Do not ask for contracts or prices |
| **s44: operations of public bodies** (opinions, advice, drafts) | Medium for internal reports | Ask for factual logs and final reports, not advice. Factual material is not protected by s44. s46 override applies |
| **s39: police dossiers or prejudice to investigations** (vandalism cases, Green Scorpion investigations) | Low to medium | Exclude case dockets and investigation files, and ask only for incident dates and places |
| **s45: manifestly frivolous, or substantial and unreasonable diversion of resources** | Medium if the request is broad (5 years × hundreds of pump stations) | Narrow scope: start with 2023-01-01 to date, and coastal catchments only (list them). Accept existing exports. Offer to receive in batches or to meet. Explain the court order and public health purpose |
| **s34: personal information of third parties** (residents' complaints) | Low | Ask for complaint records with names, contact details and addresses removed (s28) |
| **"Ongoing litigation" or "sub judice"** | Possible, given the DA and ActionSA cases | Not a PAIA ground in itself. s7 excludes PAIA only for records requested *for* criminal or civil proceedings after they have started. State clearly that the foundation is not a party and does not request records for litigation |
| **Public interest override (s46)** | — | The information officer **must** grant access, despite most grounds (ss 34(1), 36(1), 37, 38(a)/(b), 39(1), 40, 41, 42, 43, 44 and, on the analyst's reading, 45 **[confirm list]**), if disclosure would reveal (a) a substantial contravention of or failure to comply with the law, or (b) an imminent and serious public safety or environmental risk, **and** the public interest clearly outweighs the harm. Both limbs fit: two High Court findings of unlawful failure, 19 critical wastewater systems, a Green Drop score of 31%, AG material irregularities on pollution, and recurring beach closures. Cite them in the request. See also *Company Secretary of ArcelorMittal SA v Vaal Environmental Justice Alliance* 2015 (1) SA 515 (SCA), 26 Nov 2014: environmental justice NGOs and the public interest in environmental information carry weight under PAIA ([SCA judgment](https://www.supremecourtofappeal.org.za/images/judgments/2014/sca2014-184ms.pdf)) |

#### 2(c) Alternatives that may be faster

1. **Court records in the DA and ActionSA cases (best quick win).** Court files are in principle open to the public
   (*City of Cape Town v SANRAL* 2015 (3) SA 386 (SCA)). Look for:
   - the city's action plan;
   - the amended action plan under oath;
   - the progress reports filed with the Pietermaritzburg High Court (cases 3036/2023P and D11938/2022).

   These probably list pump stations, their status and the repair programme. Request copies from the Registrar, or
   from the attorneys of record. Ask **all** parties, the city included, to stay neutral.
2. **The order to communicate hazards.** Write to the city: "How and where are you publishing the hazard and pollution
   notices the court ordered? Could they also be published as a simple data feed (date, place, type, river or beach
   affected)?" This is a request to help the city comply, not to accuse it. It may yield a live spill-notice feed,
   which matters more than history.
3. **Council papers.** EXCO and committee agendas and minutes, Section 79 Water and Sanitation committee reports, MPAC
   oversight reports, annual reports (MFMA ss 121 and 127), and the "pump stations fully functional" counts already
   reported to the Presidential eThekwini Working Group. Municipal Systems Act 32 of 2000, ss 17–18 and 21A, require the
   city to make information and key documents available to the community.
4. **Ward councillors.** Any councillor can put written questions in council (rules of order); the answers become
   public. Ask councillors from more than one party for the same question, e.g. "number of sewage overflows recorded
   per pump station per month, 2023–2026". In April 2025 surcharge figures that a PAIA request had failed to produce
   came out through a councillor's question ([IOL, Apr 2025](https://iol.co.za/news/south-africa/kwazulu-natal/2025-04-04-ethekwini-ratepayers-demand-accountability-for-r669-5-million-infrastructure-surcharge-fund/)).
5. **Other public bodies, each with its own PAIA duty and often less defensive:**
   - **KZN EDTEA** (Green Scorpions): NEMA s30 incident notifications, compliance notices and directives against the
     city (Ohlanga pump station, Umgeni estuary, Amanzimtoti, among others);
   - **DFFE** (Oceans and Coasts): coastal waters discharge permits under ICM Act s69 for the sea outfalls and their
     monitoring reports (the CSIR outfall programme), and coastal protection notices;
   - **DWS**: NWA s19/s20 directives (twelve directives were reported in 2021, [coastkzn](https://www.coastkzn.co.za/2021/11/ethekwini-municipality-issued-with-12-compliance-directives-over-sewage-spills/)),
     Green Drop and No Drop data, and IRIS effluent results per works;
   - **uMngeni-uThukela Water**, which operates the major works: monthly effluent compliance;
   - **Pongola-uMzimkhulu Catchment Management Agency**: river E. coli.
6. **Parliament.** Parliamentary written replies (PMG) already give pump-station and enforcement figures. MPs can be
   asked to put questions to the Minister of Water and Sanitation (route this through more than one party).
7. **Auditor-General** municipal reports (material irregularities on pollution from the Northern and Umbilo works) are
   public.
8. **Constitution ss 32 and 24.** s32 (access to information) cannot be used to bypass PAIA: the subsidiarity
   principle in *My Vote Counts NPC v Speaker of the National Assembly* 2016 (1) SA 132 (CC). It is a strong
   interpretive argument inside PAIA. s24 (environment) underpins the court orders and the public-interest framing.
9. **NEMA s30.** The person responsible for an emergency incident must report to the authorities and to people whose
   health may be affected. Ask EDTEA and DFFE for s30 reports concerning eThekwini sewage incidents.

### Q3. Realism: will eThekwini give this information?

**Evidence found.**
- **Beach results.** In January–February 2022, Daily Maverick filed a PAIA request for the tests said to justify
  reopening beaches. It received some results, but not the ones that allegedly proved safety ([DM, 16 Feb 2022](https://www.dailymaverick.co.za/article/2022-02-16-ethekwini-municipality-unable-to-produce-durbans-safe-beaches-test-results)).
  In September 2022 it reported "eThekwini hides its Durban beach water lab results" ([DM, 4 Sep 2022](https://www.dailymaverick.co.za/article/2022-09-04-big-stink-as-ethekwini-hides-its-durban-beach-water-lab-results/)).
  In November 2023 the city delayed releasing joint sampling results ([DM, 26 Nov 2023](https://www.dailymaverick.co.za/article/2023-11-26-durban-tries-to-hide-crappy-sea-water-quality-results-again/)).
  In December 2026 the city still pointed journalists to the PAIA process for records ([DM, 14 Dec 2026](https://www.dailymaverick.co.za/article/2026-12-14-lots-of-welcome-flags-but-still-no-blue-flags-for-durban/)).
- **Other PAIA requests.** A PAIA request about data centres was refused and is under appeal (Daily Maverick, via
  search summary **[UNVERIFIED detail]**). The Ratepayers Protest Movement's November 2024 PAIA request on the
  infrastructure surcharge got a "complete non response"; the figures surfaced later through a councillor's question.
- **Information Regulator.** In 2022 its Enforcement Committee found **all 15 metros and districts assessed, including
  eThekwini, non-compliant** with PAIA ([Regulator media statement](https://inforegulator.org.za/wp-content/uploads/2022/11/Media%20Statement_Information%20Regulator's%20Enforcement%20Committee_Zooms%20in%20on%20Municipalities_v2.pdf);
  [ITWeb](https://www.itweb.co.za/article/municipalities-fail-to-comply-with-paia-says-inforeg/wbrpOMg2ybL7DLZn)).
  Only about 20–27% of municipalities file PAIA reports to the Regulator. The Regulator has said its assessment reports
  lack enforcement teeth. No eThekwini-specific PAIA enforcement notice was found. Recent notices show it is willing to
  order disclosure: Gauteng Health (June 2026), Sibanye-Stillwater (May 2026), and the Langeberg municipal water-crisis
  report (December 2025) ([acts.co.za](https://acts.co.za/news/blog/2026/07/information-regulator-enforcement-notices-popia-paia)).
- **What the city does publish voluntarily:** weekly E. coli results (now under court order); press statements on
  individual pump-station failures and vandalism; periodic counts of functional pump stations (235 in June 2026, 239 in
  August 2026); a public GIS sewer network; and a State of Environmental Compliance report naming hotspots.
- **Litigation pressure.** Two adverse judgments and a lost leave-to-appeal application mean the city is defending its
  record. That cuts both ways:
  - it raises defensiveness, and spill logs are evidence of non-compliance;
  - it weakens any refusal argument, and the court-ordered duty to communicate hazards points towards disclosure.

**Likelihood estimates.** These are judgments, not statistics. They assume a narrow, well-drafted request, a polite
informal approach first, and persistence.

| Outcome | First response (≈30–60 days) | After internal appeal + Information Regulator (≈9–24 months) |
|---|---|---|
| (i) Full raw spill/overflow and pump-station alarm logs for the period asked | 10–15% | 25–35% |
| (ii) Partial or summary data (pump-station list with status, monthly counts, some incident registers, committee and court reports, redacted) | 30–40% | 50–60% |
| (iii) Refusal (s38, s45, s44, "does not exist") or deemed refusal (silence) | 55–65%; silence is the single most likely first outcome, about 35–45% | 20–30% still nothing usable |

These overlap because a partial grant often comes with a partial refusal.

**Most likely form:** PDFs or spreadsheets of summary reports, a list of pump stations with no coordinates or only
suburbs, and incident lists with vague dates. Raw SCADA exports are unlikely unless an engineer inside the city
supports the request.

**Timeline:**
- filed in February 2027 → decision due March, perhaps extended to April;
- internal appeal → May–June;
- Regulator complaint → typically 6–18 months;
- court → a further 6–12 months, at a cost.

**What raises the odds:**
- asking for less and for specific named records;
- offering redaction and delay;
- citing the court orders and s46;
- a technical meeting with Sanitation officials before the formal request;
- offering to share results privately first;
- asking for an ongoing feed as a separate, non-PAIA proposal.

---

## 3. Prioritised recommendations

**Now (this week): site wording and notices**

1. **R1 — Labels.**
   - Change "Lower risk / Caution / High risk" to "Forecast: lower chance / Forecast: caution / Forecast: high chance".
   - Next to each beach rating, add one line: "Trial forecast. It cannot see rain, river flow or sewage spills yet.
     Not a guarantee."
   - Consider changing the page title from "Safe to swim?" to "How clean is the sea? (trial forecast)", or keep the
     question form but add the trial word next to it.
   - Change "how clean their water is likely to be" in the location prompt to "what our trial forecast says".
2. **R2 — Rain and closure overrides on the page.**
   - Show the city's closures and the court-ordered hazard notices above the forecast.
   - Never show a "lower" rating within 48 hours of heavy rain until the engine models rain. A simple rule based on
     the Open-Meteo forecast is enough.
   - Show the time the forecast was made next to each rating, not only in the panel header.
3. **R3 — A short "Before you rely on this" page** (terms of use), linked from the lime tape and the footer. It should
   cover:
   - who runs it (Behind the Mission Foundation NPC, registration number, Durban address, contact email);
   - that it is a free trial research forecast, not official advice, not reviewed by a specialist, and can be wrong in
     both directions;
   - that official sources and lifeguards prevail;
   - the higher risk for children, older people, pregnant people and people with weak immune systems, and for anyone
     with open wounds;
   - no swimming after heavy rain or near river mouths and outlets;
   - a limitation of liability to the extent the law allows (no exclusion of gross negligence or intent);
   - a corrections and complaints procedure, with a 48-hour response target;
   - data licences and attribution;
   - a statement that the foundation is non-partisan.

   Translate it into isiZulu and Afrikaans with the rest of the site.
4. **R4 — Privacy notice (POPIA).** One short page covering:
   - location stays on the device;
   - no cookies or analytics on the swim site;
   - what CARTO (map tiles), Cloudflare (if used) and the WordPress host receive (IP address, browser);
   - where the foundation's Information Officer can be reached;
   - the right to complain to the Information Regulator.

   Fix DEPLOYMENT.md's "loads nothing from other sites" statement, or self-host tiles later.
5. **R5 — The "national grade".** Rename it to "Our calculation of the national guideline category (E. coli only,
   last 12 months)" with a method link.
6. **R6 — Attribution.** Add Open-Meteo (CC BY 4.0) when weather is used. Keep the city, Johnson (2015), OSM and CARTO
   credits. Add a licence for the foundation's own open data, e.g. CC BY 4.0 for `forecast.json`, and state that the
   city's data remains the city's. Add Leaflet's licence file.
7. **R7 — CWQM.** Keep `with_cwqm` off. Send Dr Pringle the private comparison with a request for permission to
   publish, and give them a right of reply. The draft already exists in the outreach plan.

**Next (January 2027): permissions and governance**

8. **R8 — Foundation compliance.**
   - Confirm that the Information Officer is registered with the Information Regulator.
   - Confirm the PAIA manual status.
   - Write a one-page data-retention rule for the news archive: full texts deleted once events are extracted, and
     never published.
   - Confirm that the MOI objects cover this work.
   - Confirm PBO and political-activity limits with the attorney.
9. **R9 — Friendly letter to the city** (Sanitation and the Coastal, Stormwater and Catchment Management unit, copied
   to Communications). Keep it collaborative:
   - "Here is our trial forecast and method. We link to your results. Would you check it?"
   - Ask for written permission or an open licence to reuse the published results and GIS sewer layers.
   - Ask how the court-ordered hazard notices are published and whether they can be machine-readable.
   - Offer a private preview before any public findings about sewage.

   This also creates a record that the foundation acted in good faith, which helps against a "fake website" narrative.
10. **R10 — Collect the free records first:**
    - court records (action plans and progress reports);
    - council, EXCO and MPAC papers;
    - Green Drop, Auditor-General and PMG documents;
    - EDTEA, DFFE and DWS directives already reported in the media.

    Send a single neutral written question through two or three ward councillors from different parties.

**Later (February 2027 onwards, when the model works and Andrew decides): PAIA**

11. **R11 — Sequence:**
    - informal request (R9), allowing 3–4 weeks;
    - PAIA Form 2 to the eThekwini Information Officer, filed in early February, not December;
    - in parallel, smaller PAIA requests to EDTEA (s30 notices and directives), DFFE (outfall permits and monitoring)
      and uMngeni-uThukela Water (works compliance);
    - internal appeal within 60 days of any refusal or deemed refusal;
    - Information Regulator complaint;
    - court only with an attorney, and probably with a partner such as the Legal Resources Centre, the Centre for
      Environmental Rights or Section27.
12. **R12 — Avoid:**
    - language accusing officials of hiding or lying;
    - naming individual officials critically;
    - publishing pump-station coordinates linked to "failing" status (a vandalism-risk argument the city will use);
    - publishing any received logs before giving the city a right of reply;
    - campaigning with one political party;
    - asking for "all records about sewage", which invites s45 or silence;
    - asking for records for use in litigation (s7);
    - crawling sites that refuse crawlers;
    - republishing article text or city PDFs wholesale;
    - showing CWQM scores without permission.

---

## 4. Outline of the strongest PAIA request (eThekwini)

**Form and addressing**
- PAIA Form 2 (2021 Regulations) to the Information Officer (City Manager), copied to the Deputy Information Officer
  named in the current PAIA manual and to the Head: Water and Sanitation.
- Requester: Behind the Mission Foundation NPC (registration number), contact person, email.
- Form of access: electronic copies (CSV or XLSX where the data is held in a database; otherwise PDF), by email
  (s29(3)).

**Cover letter (one page)**
1. Who the foundation is (non-profit, non-partisan, public-health research). Not a party to any litigation, and not
   requesting records for legal proceedings (s7).
2. Purpose (optional under s11(3), but useful for s45 and s46): to test whether sewage incidents explain unsafe beach
   samples and to give residents earlier warnings, in support of the city's court-ordered duty to communicate water
   hazards.
3. Willingness to accept:
   - redaction of personal information (s34) and of security details (s38);
   - pump-station location to suburb or catchment level;
   - existing exports in whatever format is held;
   - batches.

   A request to discuss scope if anything is unclear (s19: the duty to assist).
4. Public interest (s46):
   - the 18 December 2025 and 9 February 2026 High Court judgments and the 30 September 2026 refusal of leave to
     appeal;
   - Green Drop 2025 (eThekwini 31%, 19 critical systems);
   - Auditor-General material irregularities on pollution;
   - recurring beach closures;
   - the risk to public health (s46(a)(ii)) and evidence of non-compliance with NEMA ss 28/30 and NWA s19 (s46(a)(i)).
5. The fee arrangements requested, and the contact for the deposit.

**Schedule of records (each numbered, with fixed dates)**

Period: 1 January 2023 to the date of the request. Area: wastewater systems draining to the coast and to the uMngeni,
Ohlanga, uMhlanga, uThongathi, uMdloti, uMbilo/uMhlatuzana, Isipingo, aManzimtoti, Little Amanzimtoti and uMbogintwini
rivers.

1. The **sewer overflow / spill incident register** or equivalent records, for example from the works-order or
   job-card system or the call-centre fault log. Fields: date and time reported, date and time stopped, location
   (street, suburb or catchment), cause, estimated volume, receiving watercourse, date resolved.
2. **Sewage pump-station status records:**
   - the register of wastewater pump stations (name, ID, wastewater treatment works catchment, receiving river);
   - monthly operational status;
   - outage, failure and alarm records (start and end times, cause such as power, mechanical or vandalism).

   Excluded: security systems and staffing.
3. **Incident notifications** the city sent under NEMA s30 or NWA s20, or in response to DWS, DFFE or EDTEA directives,
   relating to sewage discharges in the area.
4. **Monthly final-effluent compliance results** for each listed wastewater treatment works (or confirmation that
   uMngeni-uThukela Water holds them).
5. **Reports to council, EXCO and the Presidential eThekwini Working Group** on non-functional pump stations and
   sewage overflows during the period. Final versions only.
6. **Records of the hazard and pollution notices** issued under the 18 December 2025 order: dates, places, channels.
7. **Optional** (so that a refusal of this item does not taint the rest): any description of how overflow or
   pump-station data is recorded, such as data dictionaries or report templates.

Ask that each item be decided separately, and that any record withheld be identified with the section relied on (s25(3)).

---

## 5. Points an attorney should confirm

1. Whether a **municipality** can sue for defamation in South Africa today (*Die Spoorbond*; post-1994 High Court
   authority; *Derbyshire*), and whether a municipality may seek an interdict.
2. The exact wording and current status of the **DA v eThekwini order** (18 Dec 2025), the **ActionSA order**
   (9 Feb 2026) and [2026] ZAKZPHC 97 (30 Sep 2026). In particular: whether an SCA petition is pending (s18(1)
   Superior Courts Act suspension), the precise "communicate hazards" paragraph, and any contempt proceedings
   (22 Jan 2027).
3. Whether the **terms-of-use and limitation-of-liability wording** is enforceable for a free website, whether the CPA
   applies to the foundation's free service, and the right wording for the health warning.
4. Copyright status of municipal lab result tables: **s5 "state" vs municipality, s12(8)(a) official texts,
   compilation copyright**; and any durban.gov.za or EDGE portal terms of use.
5. Whether the private news full-text archive is covered by the s12(1)(a) research exception, and an appropriate
   retention period under POPIA.
6. **POPIA**: Information Officer registration, the PAIA s51 manual or exemption for small private bodies, and the
   lawful basis for processing names in news reports (s11(1)(f), s12(2)(a), s15).
7. **PAIA mechanics** for eThekwini: the current Information Officer and deputy, request and appeal fees under the 2021
   Regulations, the s46 list of grounds the override applies to (including whether s45 is covered), and the
   "relevant authority" for internal appeals.
8. **Critical Infrastructure Protection Act 8 of 2019**: which sections are in force (Proclamation 54 of 2022), and
   whether any eThekwini pump stations are declared critical infrastructure. If so, the Act's confidentiality
   provisions could support a refusal, and the foundation should avoid publishing their details.
9. **PBO and NPC**: whether the foundation is an approved PBO, and the exact limits on political activity (Income Tax
   Act s30 and the PBO regulations), plus MOI objects.
10. Licences: whether Open-Meteo's "non-commercial" free tier and CARTO's non-profit tier cover the foundation's open
    API if third parties use it commercially.
11. Whether **court records** in cases 3036/2023P and D11938/2022 (action plans and progress reports) can be obtained
    from the Registrar, and on what terms.

### Sources (selected)
- DA judgment and appeal: [EWN 18 Dec 2025](https://ewn.co.za/2025/12/18/judicial-blow-for-ethekwini-high-court-finds-city-failed-to-prevent-river-and-beach-pollution); [Witness 19 Dec 2025](https://witness.co.za/news/pietermaritzburg/2025/12/19/ethekwini-ordered-to-publish-e-coli-results-fix-sewer-system/); [Witness 12 Feb 2026](https://witness.co.za/news/2026/02/12/court-declares-ethekwini-failed-its-constitutional-duty-over-sewage-pollution-orders-weekly-e-coli-reports/); [SAFLII [2026] ZAKZPHC 97](https://www.saflii.org/za/cases/ZAKZPHC/2026/97.html); [SAFLII [2026] ZAKZPHC 9](https://www.saflii.org/za/cases/ZAKZPHC/2026/9.html); [Moneyweb](https://www.moneyweb.co.za/news/south-africa/ethekwini-loses-appeal-over-raw-sewage-spills/); [Novanews](https://novanews.co.za/ethekwini-double-blow-court-invalidates-top-appointments-scuttles-sewage-appeal/)
- redflagbeach.com: [city statement](https://www.durban.gov.za/press-statement/City+Issues+Stern+Warning+To+Fake+Website+Spreading+False+Information+About+Durban+Beaches); [Berea Mail](https://www.citizen.co.za/berea-mail/news-headlines/2025/10/29/fake-beach-report-sparks-legal-threat-from-ethekwini/); [Time Out](https://www.timeout.com/durban/news/durban-celebrates-blue-flag-beaches-warns-of-fake-red-flag-site-110325)
- Defamation: [Dikoko v Mokhatla (CC)](https://www.saflii.org/za/cases/ZACC/2006/10.pdf); [Die Spoorbond summary](https://en.wikipedia.org/wiki/Die_Spoorbond)
- Copyright: [Copyright Act (SAFLII consolidated)](https://www.saflii.org/za/legis/consol_act/ca1978133/); [ConCourt on the Amendment Bill (ENSafrica)](https://www.ensafrica.com/news/detail/12103/a-decade-in-the-making-constitutional-court-r); [Moneyweb v Media24 (ip-watch)](https://www.ip-watch.org/2016/05/19/news-reports-and-fair-dealing-moneyweb-v-media24/)
- PAIA: [PAIA Regulations 2021](https://lawlibrary.org.za/akn/za/act/gn/2021/r757); [Regulator on municipalities 2022](https://inforegulator.org.za/wp-content/uploads/2022/11/Media%20Statement_Information%20Regulator's%20Enforcement%20Committee_Zooms%20in%20on%20Municipalities_v2.pdf); [Regulator enforcement notices](https://inforegulator.org.za/enforcement-notices/); [ArcelorMittal v VEJA (SCA)](https://www.supremecourtofappeal.org.za/images/judgments/2014/sca2014-184ms.pdf); [eThekwini PAIA manual 2022](https://parks.durban.gov.za/uploads/0000/6/2025/09/22/paiamanual2022.pdf); [Langeberg (GroundUp)](https://groundup.org.za/article/langeberg-municipality-accused-of-hiding-details-of-r60-million-contract-and-water-crisis-report/)
- eThekwini disclosure record: [DM 16 Feb 2022](https://www.dailymaverick.co.za/article/2022-02-16-ethekwini-municipality-unable-to-produce-durbans-safe-beaches-test-results); [DM 4 Sep 2022](https://www.dailymaverick.co.za/article/2022-09-04-big-stink-as-ethekwini-hides-its-durban-beach-water-lab-results/); [DM 26 Nov 2023](https://www.dailymaverick.co.za/article/2023-11-26-durban-tries-to-hide-crappy-sea-water-quality-results-again/); [DM 14 Dec 2026](https://www.dailymaverick.co.za/article/2026-12-14-lots-of-welcome-flags-but-still-no-blue-flags-for-durban/); [IOL Apr 2025 (surcharge figures via councillor)](https://iol.co.za/news/south-africa/kwazulu-natal/2025-04-04-ethekwini-ratepayers-demand-accountability-for-r669-5-million-infrastructure-surcharge-fund/)
- Licences: [Open-Meteo terms](https://open-meteo.com/en/terms); [CARTO basemaps FAQ](https://docs.carto.com/faqs/carto-basemaps); [CARTO terms](https://www.carto.com/legal/basemap-terms/)
- NEMA s31 amendment: [acts.co.za](https://www.acts.co.za/national-environmental-management-act-1998/31__access_to_environmental_information_and_protection_of_whistle_blowers); CIPA: [gov.za](https://www.gov.za/documents/acts/critical-infrastructure-protection-act-8-2019-english-isixhosa-28-nov-2019)
