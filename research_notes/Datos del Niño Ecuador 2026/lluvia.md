# Rainfall comparison evidence for Ecuador cantons

Evidence note prepared 7 December 2026. A later API check tested short ranges at one point; no 222-canton aggregate has
been calculated. The initial ERA5-Land recommendation below was corrected after that check.

## What Open-Meteo Historical / ERA5 can support

### Takeaway
Use Open-Meteo Historical with `models=era5` for a consistent, model-based estimate of precipitation at grid scale—not as a rain-gauge observation or an official canton measurement. Clearly label it “ERA5 reanalysis estimate” and keep any INAMHI station series separate. ERA5-Land is finer, but Open-Meteo does not provide precipitation forcing from that land model.

### Cited Findings
- Open-Meteo documents Historical Weather as reanalysis-based: ERA5 is 0.25° (~25 km), hourly, from 1940; ERA5-Land is 0.1° (~11 km), hourly, from 1950. It says recent daily data have about a five-day delay. Its daily `precipitation_sum` is the sum of daily precipitation including rain, showers and snowfall. [Open-Meteo Historical Weather API](https://open-meteo.com/en/docs/historical-weather-api)
- Open-Meteo’s maintainer explains that ERA5-Land does not include precipitation forcing fields; direct API probes for the same Ecuador point/date returned `null` with `models=era5_land` but numeric `precipitation_sum` with `models=era5`. A short 2026 sample returned data through 30 November, consistent with the documented recent-data delay. This is a product-support issue, not permission to call the output an observation. [Open-Meteo issue #453](https://github.com/open-meteo/open-meteo/issues/453)
- Open-Meteo describes reanalysis as combining observations with numerical models, which fill gaps by estimating conditions; its output is therefore not a direct observation at the requested coordinate. The API returns the weather grid-cell center actually used, which may be kilometres from the requested coordinate. Its default 90 m elevation model affects cell selection and statistical downscaling; `elevation=nan` disables downscaling. [Open-Meteo Historical Weather API](https://open-meteo.com/en/docs/historical-weather-api)
- Copernicus states ERA5-Land replays the land component of ERA5. Observations do not directly enter the ERA5-Land land simulation, but influence it indirectly through ERA5 atmospheric forcing. ERA5-Land is a model estimate with uncertainty, which generally grows further back in time as fewer observations constrained the forcing. [Copernicus ERA5-Land dataset](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-land?tab=overview)
- Open-Meteo limits the free API by weighted calls. At one daily variable, one model, 222 locations, and the 2021-01-01–2026-12-07 range (2,167 days), the documented weight formula estimates about 3,437 calls for a full refresh, below its 5,000/hour and 10,000/day quotas. Batch calls reduce HTTP requests but do not reduce weighted cost. [Open-Meteo rate-limit formula](https://github.com/open-meteo/open-meteo/blob/main/docs/api-rate-limiting.md)
- For an observed-data comparison, Ecuador’s official open-data portal describes INAMHI monthly total precipitation as measurements from principal meteorological stations (the listed dataset is for 2019, not a 2026 feed). [Datos Abiertos Ecuador / INAMHI monthly precipitation](https://www.datosabiertos.gob.ec/dataset/eaa8894f-68d1-4a15-80f8-1a6f528f946c)

### Inferences
- Appropriate claims: “the ERA5 estimate for this point/grid-cell was X mm for the stated period” and “it was above/below this same-product reference.” Avoid “INAMHI measured X,” “the canton received exactly X,” or presenting a grid estimate as a gauge reading.
- Do not silently splice ERA5, ERA5-Land, a 9 km post-2017 product, forecasts, or station observations into one comparison series. Product/resolution changes can look like climate changes; Open-Meteo recommends ERA5 or ERA5-Land for consistent multi-decade analysis. This dashboard uses ERA5 consistently because the selected rainfall variable is not available from its ERA5-Land API product.
- If an “observed” layer is later added, display station identity/location, units, observation period, quality-control and completeness status, and station count separately from gridded model estimates. A station network’s point coverage does not automatically equal a canton-wide mean.

### Gaps
- This research did not verify 2026 INAMHI station-data availability, quality control, completeness, or station-to-canton coverage. The cited open-data dataset is explicitly historical (2019); confirm availability directly with INAMHI before presenting live station observations.

## Comparison windows, normals, and data completeness

### Takeaway
Offer both (1) like-for-like comparisons with prior years and (2) a 1991–2020 climate-normal context. They answer different questions: “how does this period compare with recent years?” versus “how does it compare with a standard 30-year climate reference?” Calculate both from the same ERA5 series and spatial definition; label a grid-derived normal as a model-based normal, not an official station normal.

### Cited Findings
- WMO defines climatological standard normals as means over the most recent 30-year period, updated every decade from a year ending in 1: the current period is 1 January 1991–31 December 2020. WMO distinguishes these from its fixed 1961–1990 climate-change monitoring reference. [WMO-No. 1343, 2026, Spanish edition](https://library.wmo.int/viewer/69888/download?file=WMO-1343-2026_es.pdf&type=pdf&navigator=1)
- WMO-No. 1203 focuses on surface observing stations but says many calculation principles also apply to area averages and gridded points. It advises consistent reference periods when comparing different data forms. [WMO Guidelines on the Calculation of Climate Normals, WMO-No. 1203](https://library.wmo.int/viewer/60338/)
- NOAA’s WMO normals metadata describes the 1991–2020 products as uniform 30-year normals, including monthly precipitation statistics, calculated using WMO-No. 1203 methods. [NOAA NCEI WMO 1991–2020 normals metadata](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.nodc:0253808)
- Open-Meteo reports roughly five days of delay for daily ERA5/ERA5-Land data. A dashboard should therefore determine and show the latest available date from the returned data rather than assume that “today” is complete. [Open-Meteo Historical Weather API](https://open-meteo.com/en/docs/historical-weather-api)

### Inferences
- Recommended dashboard metrics:
  - Period total (mm), e.g. month-to-date or season-to-date, plus absolute anomaly (mm) and percent of baseline. Suppress percent change when the baseline is zero or very small.
  - Current-period rank/percentile among prior years for the identical calendar window; state the years included. A minimum sample and missing-data rule should be set before ranking.
  - Monthly normal: mean of the 30 ERA5 calendar-month totals in 1991–2020; compare a completed month with it. For a partial current month, compare month-to-date only against the same month/day window in each reference year, and call it “month-to-date,” not a full-month anomaly.
  - Year/season-to-date: compare the same start and end dates in prior years (and the same season definition); do not compare a partial current year with full prior-year totals or extrapolate it to a full year.
- Define the timestamp convention and timezone explicitly. For Ecuador local calendar days, request the API’s `America/Guayaquil` timezone and use its returned daily dates consistently; do not compare local-day totals with UTC-day totals. [Open-Meteo Historical Weather API](https://open-meteo.com/en/docs/historical-weather-api)
- Handle leap days by comparing exact month/day windows and retaining 29 February in complete annual totals. For day-of-year charts, either omit 29 February from every year or show it separately; do not let the extra day shift subsequent dates. For annual totals, note that leap years have one additional day.
- Never interpret missing daily data as zero rainfall. Publish valid/expected days and a completeness flag; suppress or mark totals and ranks below a predeclared coverage threshold. If a day is missing in any comparison year, either use a common valid-day mask for all compared years or do not make a like-for-like ranking. Do not silently impute gaps.
- A 1991–2020 grid-derived normal is computable from the daily archive, but it is not the official WMO station normal. If an official INAMHI station normal is available, show it as a different series with station metadata, not as if it were the same spatial statistic.

### Gaps
- The cited public summaries do not specify a universally appropriate missing-day threshold for a canton dashboard. Choose and publish one based on the intended statistic and data process; do not imply that a locally chosen threshold is a WMO rule.
- Exact completeness requirements and accepted substitutions for calculating official Ecuador station normals need confirmation from the INAMHI data owner and WMO-No. 1203’s detailed rules for the specific variable/product.

## Canton aggregation, useful displays, and claims to avoid

### Takeaway
Prefer a polygon-based area mean from fixed ERA5 grid cells over a single “canton point.” When only a point query is feasible, treat it as a fixed representative-grid-cell proxy, disclose its returned grid-cell center and elevation handling, and avoid implying canton-wide coverage. Rainfall totals and ranks are descriptive indicators, not by themselves a hazard assessment or proof of ENSO causation.

### Cited Findings
- WMO-No. 1203 says its normal-calculation principles can be used for area averages and points in gridded datasets, not just observing stations. [WMO-No. 1203](https://library.wmo.int/viewer/60338/)
- ERA5-Land’s nominal 0.1° grid is about 11 km and ERA5’s is 0.25° (~25 km) in Open-Meteo’s documentation. Its point API identifies the grid-cell center used and permits elevation-based cell selection/downscaling. This dashboard uses ERA5 for precipitation. [Open-Meteo Historical Weather API](https://open-meteo.com/en/docs/historical-weather-api)
- Common daily precipitation indices are defined in the ETCCDI list: Rx1day is maximum 1-day precipitation; CDD is maximum consecutive days with precipitation below 1 mm; R95pTOT is total precipitation on wet days (≥1 mm) above the reference-period 95th percentile. [ETCCDI indices](https://etccdi.pacificclimate.org/list_27_indices.shtml)
- INAMHI’s climate portal publishes seasonal rainfall outlooks and maps separately from historical measurements, illustrating that forecasts/outlooks are a distinct product. [INAMHI Clima](https://servicios.inamhi.gob.ec/clima/)

### Inferences
- For a canton statistic, intersect the fixed grid with the official canton polygon and area-weight grid-cell precipitation by overlap. Keep the polygon/boundary version and cell weighting fixed across years. Use the same input grid and method for every date and for the 1991–2020 reference. Small cantons or steep Andes/coastal terrain may be represented by very few coarse cells; surface that limitation and avoid false precision.
- A centroid/representative point is a pragmatic fallback, not an areal mean. A point can land in a different grid cell than intended; for mountain terrain, the ~11 km grid and elevation-dependent handling cannot resolve every local orographic contrast. Store and display the API-returned cell center, selected model, elevation setting, and fetch/update date.
- Useful visuals: a ranked table of period-total anomalies (mm and %, with baseline and completeness), small-multiple seasonal/monthly charts, current cumulative curve against the prior-year range/median for the same dates, and a map of area-weighted anomalies with uncertainty/completeness or “low spatial representativeness” flags. State ranking is relative among cantons, not hazard severity.
- Optional extremes summaries can include Rx1day, Rx5day, wet-day counts (≥1 mm), CDD and/or R95pTOT, provided they are calculated from daily data over a complete, explicitly stated window and fixed percentile baseline. Percentile-based indices need a stable reference threshold; label the baseline and method. Do not call a high rank a return period or warning threshold.
- Do not translate “above normal,” “highest among years shown,” or a precipitation percentile into “flood/landslide danger” without a separate, locally validated hazard framework, impacts/exposure, and official warning criteria. Do not attribute a canton anomaly to El Niño/La Niña from rainfall comparison alone; any ENSO context should be explicitly labeled as context, with causal attribution left to an appropriate analysis.

### Gaps
- No official canton-boundary source or exact Ecuador boundary version was specified. The implementation should cite the authoritative boundary dataset it uses and preserve its version.
- This note does not establish operational rainfall warning thresholds, flood/landslide impacts, or an ENSO attribution method for Ecuador; those require relevant INAMHI/risk-management products and separate analysis.
