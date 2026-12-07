# ENSO official data and interpretation for Ecuador 2026

## What is the latest official index dataset, and how should phase and strength be labelled?

### Takeaway
Use NOAA CPC’s **RONI** as the operational index for status, with CPC’s dated diagnostic for the official phase and forecast. Keep ONI as a clearly labelled legacy comparison series; do not derive an “official” intensity tier from a single observed index value.

### Cited Findings
- NOAA’s Public Information Statement 26-05 made RONI effective for official ENSO monitoring and prediction on 1 February 2026. RONI is the three-month running mean of Niño 3.4 SST anomaly relative to the tropical mean (20°N–20°S), rescaled to the traditional index’s variance. The notice defines El Niño/La Niña using relative anomalies of at least ±0.5°C over three consecutive months; historical episodes use at least five consecutive overlapping three-month seasons meeting the threshold. It also says legacy ONI and Niño 3.4 files remain available. [NOAA/NWS PIS 26-05](https://www.weather.gov/media/notification/pdf_2026/pns26-05_Relative_ONI.pdf)
- The machine-readable NOAA RONI file is plain text with columns `SEAS YR ANOM`, one line per overlapping three-month season; e.g., DJF, JFM, …, SON. The companion monthly input file has `YR MTH ANOM`. [RONI ASCII](https://www.cpc.ncep.noaa.gov/data/indices/RONI.ascii.txt); [monthly relative Niño 3.4 ASCII](https://www.cpc.ncep.noaa.gov/data/indices/Rnino34.ascii.txt)
- NOAA CPC says RONI uses ERSSTv6, the 1991–2020 base period, and a threshold of ±0.5°C; the index page is updated by the 5th of each month. The latest RONI file record available on 7 Dec 2026 is **SON 2026 (Sep–Nov): +2.15°C**. Its table rounds this to +2.2°C. Recent values are estimates and may be revised up to two months after initial posting. [CPC RONI page](https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/enso/roni/)
- NOAA’s legacy ONI v6 table is also arranged as year rows with overlapping three-month seasons, based on the three-month mean Niño 3.4 ERSSTv6 anomaly and centered 30-year base periods updated every five years. The 2026 values through SON are −0.4, −0.2, +0.1, +0.5, +0.9, +1.4, +1.8, +2.2, +2.5, +2.7°C. CPC explicitly says RONI, rather than ONI, is now used for official monitoring and prediction. [CPC ONI v6](https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/enso/oni/v6/)
- For comparison, NOAA RONI 2026 seasonal values through SON are: DJF −0.91, JFM −0.76, FMA −0.44, MAM −0.04, AMJ +0.49, MJJ +0.97, JJA +1.36, JAS +1.69, ASO +2.01, SON +2.15°C. Values are from CPC’s ASCII file, not extrapolated. [CPC RONI ASCII](https://www.cpc.ncep.noaa.gov/data/indices/RONI.ascii.txt)
- CPC’s November 2026 ENSO Diagnostic Discussion (the latest one available on 7 Dec; next scheduled for 10 Dec) states El Niño is strengthening and strong-to-very-strong conditions are likely through JFM 2027 with probability greater than 79%. It gives about 60% probability of a “historic” event (3-month RONI ≥ +2.5°C) for OND and NDJ. These are forecast probabilities, not observed index values. [CPC ENSO Diagnostic Discussion](https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/enso_advisory/ensodisc.shtml)
- CPC’s official strength outlook uses RONI and issues nine overlapping seasonal forecasts. Its category probabilities are separate from an observed index value; the CPC page cautions that index/strength does not guarantee strength of impacts. [CPC RONI strength probabilities](https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/enso/roni/strengths/)

### Inferences
- Recommended dashboard status card: “**El Niño — CPC diagnosis (12 Nov 2026)**”; show the numeric observation separately as “RONI +2.15°C, SON 2026 (Sep–Nov), preliminary/subject to revision; CPC table rounds to +2.2°C.” Link the diagnostic and index data, and date-stamp both.
- For a locally computed signal, show `RONI > +0.5°C` or `< −0.5°C` as a threshold observation, and only call a persistent event after the selected official persistence rule is met. Do not imply this is CPC’s diagnosis unless the dashboard implements and documents CPC’s exact definition.
- Avoid assigning “weak / moderate / strong / very strong” directly from the raw RONI or legacy ONI series. If showing a strength tier, quote a dated CPC probability outlook and label it as a forecast. Keep historic comparisons on one consistent index version and base period.

### Gaps
- CPC’s live index pages do not provide a separate immutable snapshot for this check; latest values can change through later retrospective revisions. Preserve the retrieval date and source file version in the dashboard.

## Which official status and outlook sources were current on 7 December 2026, and how often are they updated?

### Takeaway
As of 7 Dec, use CPC’s November diagnostic and November RONI forecast as the latest U.S. official status/outlook, alongside WMO’s 2 Dec update/release. CPC’s next monthly discussion was scheduled for 10 Dec, so do not present its future update as already issued.

### Cited Findings
- CPC’s latest diagnostic says El Niño has strengthened, citing coupled ocean-atmosphere evidence, and expects strong-to-very-strong conditions through JFM 2027 (>79% probability). It says the next discussion is scheduled for 10 Dec 2026; its page notes oceanic/atmospheric conditions are updated weekly. [CPC ENSO Diagnostic Discussion](https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/enso_advisory/ensodisc.shtml)
- CPC’s RONI outlook and strength probabilities are issued on the second Thursday of each month with the diagnostic. The November forecast provides nine overlapping three-month seasons and is determined by a roughly 10-member team using multiple models and latest observations. [CPC RONI outlook](https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/enso/roni/outlook/); [CPC strength outlook](https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/enso/roni/strengths/)
- WMO’s November 2026 El Niño/La Niña Update, published 2 Dec, reports near-100% odds of El Niño during DJF 2026/27 and JFM 2027, 90% for FMA, and 80% for MAM. [WMO November 2026 update](https://public.wmo.int/resources/publication-series/el-ninola-nina-updates/november-2026)
- WMO’s 2 Dec release says forecasts favor El Niño persisting through March 2027, with 90% odds for FMA and 80% for MAM. It explicitly warns that Pacific event intensity does not determine impact severity in every country; outcomes depend on season, local vulnerability, and other climate drivers. [WMO release, 2 Dec 2026](https://public.wmo.int/news/media-centre/record-breaking-el-nino-set-continue-until-least-march-2027)
- WMO’s Global Seasonal Climate Update for DJF 2026/27 forecasts continuing strong El Niño and a Niño 3.4 seasonal-mean anomaly near +3.7°C; this is a forecast, not the current observed RONI. The GSCU is issued monthly and combines ENSO with other climate drivers. [WMO GSCU DJF 2026/27](https://wmo.int/resources/publication-series/global-seasonal-climate-updates/gscu-d2026-jf2027); [GSCU overview/update cadence](https://wmo.int/publication-series/global-seasonal-climate-updates/about-global-seasonal-climate-update)
- Ecuador’s INAMHI portal identifies ERFEN Report 013-2026, dated 19 Nov, as its latest national report found in this check. It separately presents an Ecuador rainfall outlook for the local forecast period; use this as a national forecast source rather than converting ENSO status into a local rainfall prediction. [INAMHI El Niño page](https://servicios.inamhi.gob.ec/fenomeno-el-nino/); [INOCAR/ERFEN Report 013-2026](https://www.inocar.mil.ec/boletin/ERFEN/erfen_20261119.pdf)
- NOAA Climate.gov’s ENSO Blog landing page did not show a 2026 update during this check (its surfaced latest entries were older). It may provide accessible background, but should not outrank the dated CPC monthly diagnostic or WMO update for current status. [NOAA ENSO Blog](https://www.climate.gov/blogs/enso)

### Inferences
- Recommended source order for an updatable dashboard: CPC RONI data for observed index; CPC diagnostic and official RONI probabilities for U.S. official status/forecast; WMO update/GSCU for global outlook; INAMHI/ERFEN for Ecuador-specific outlooks.
- Store issue date, valid period, retrieval timestamp, and next expected update separately. Use the latest issued product available on the dashboard’s “as of” date, not a calendar-month label alone.

### Gaps
- WMO’s ENSO Update series does not state a fixed monthly issue day in the cited pages. WMO GSCUs, by contrast, are explicitly monthly.
- The NOAA ENSO Blog feed is not a dependable current status cadence on the date checked.

## How should 2026 evolution, comparisons, and missing/provisional periods be displayed?

### Takeaway
Plot the official RONI observed overlapping seasons through SON 2026, visibly mark recent observations as revisable, and separate observations from forecasts. Do not fill OND/NDJ with model values as if observed.

### Cited Findings
- CPC’s RONI data file ends at SON 2026 on the 7 Dec check; SON represents September–November. The file provides exact values and the RONI page warns that recent values may be revised for up to two months. [CPC RONI ASCII](https://www.cpc.ncep.noaa.gov/data/indices/RONI.ascii.txt); [CPC RONI page](https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/enso/roni/)
- CPC’s ONI v6 table also has 2026 values only through SON in the checked source and says ONI is now retained for continuity while RONI is used for official monitoring. [CPC ONI v6](https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/enso/oni/v6/)
- The November CPC probabilities include outlooks for future overlapping seasons (including OND and NDJ); the official display is forecast probabilities and should not be confused with the observed index series. [CPC strength probabilities](https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/enso/roni/strengths/)
- WMO’s December–February global seasonal outlook is a separate three-month forecast product, updated monthly, and integrates multiple climate drivers. [WMO GSCU overview](https://wmo.int/publication-series/global-seasonal-climate-updates/about-global-seasonal-climate-update)

### Inferences
- A 2026 chart can show monthly/overlapping season ticks using labels like `SON 2026 (Sep–Nov)`, with RONI as the main series; optionally overlay ONI in a distinct line and legend label for historical continuity, never blend their values.
- Show 2026 values with a “provisional / subject to revision” style, state the file’s “retrieved 7 Dec 2026” date, and leave post-SON observation cells blank/“not yet available.” Put forecast probabilities and forecast index ranges in a visually separate panel with issue and valid dates.
- For prior-year/event comparisons, use the same RONI series, same base period and index version, and compare like-for-like overlapping three-month seasons. Mark reanalysis/revision or methodology boundaries rather than silently mixing RONI with legacy ONI.
- Avoid claims such as “El Niño caused Ecuador’s rain.” WMO explicitly cautions against deterministic country-level inference; put the national ERFEN/INAMHI rainfall forecast beside ENSO context with its own valid period, geography, and source.

### Gaps
- A continuously captured archived copy of the CPC values as they appeared on 7 Dec is not available from the cited live page. A dashboard should persist each fetched snapshot and retrieval time if reproducibility matters.
