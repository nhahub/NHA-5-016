<div align="center">

<img src="assets/banner.svg" alt="Shoreline Analytics: satellite-based coastal erosion and risk mapping in Alexandria" width="100%">

<br>

![Study area](https://img.shields.io/badge/Study%20Area-Alexandria%2C%20Egypt-087E8B?style=for-the-badge)
![Satellite](https://img.shields.io/badge/Satellite-Sentinel--2%20L2A-2575A8?style=for-the-badge)
![Years](https://img.shields.io/badge/Years-2018%20·%202020%20·%202022%20·%202024%20·%202026-EA8A37?style=for-the-badge)
![Database](https://img.shields.io/badge/PostgreSQL%2017-PostGIS%203.5-6554C0?style=for-the-badge)

**Turning satellite observations into clear, inspectable evidence about shoreline change.**
We report a risk class **and** how much to trust it, and we say so when the evidence is weak.

[📚 Documentation](https://hagararafa17.github.io/shoreline-docs/) &nbsp;·&nbsp; [🎞️ Presentation](https://hagararafa17.github.io/shoreline-docs/present/) &nbsp;·&nbsp; [🗄️ Data model](https://hagararafa17.github.io/shoreline-docs/model.html) &nbsp;·&nbsp; [📖 Data dictionary](https://hagararafa17.github.io/shoreline-docs/dictionary.html)

</div>

---

## Contents

[Results at a glance](#-results-at-a-glance) · [Pipeline](#-the-pipeline) · [Study scope](#-study-scope) · [Method](#-method) · [Database](#-the-database) · [API](#-the-api) · [Dashboard](#-the-dashboard) · [Run it](#-run-it-locally) · [Team](#-team) · [Limitations](#-limitations) · [Future work](#-future-work) · [References](#-references)

## 📊 Results at a glance

| Transects | Assessed | Not assessed | Observations | Statistically significant after correction |
|:-:|:-:|:-:|:-:|:-:|
| **157** | **142** | **15** (each with a written reason) | **785** (157 × 5 years) | **0** |

| Risk class (rate, m/yr) | Transects | | Confidence | Transects |
|:--|:-:|:-:|:--|:-:|
| 🔴 **High** (−2 to −1) | 9 | | 🟠 **Medium** (0.60 to 0.74) | 22 |
| 🟠 Moderate (−1 to +1) | 96 | | ⚪ **Low** (0.36 to 0.60) | 120 |
| 🔵 Low (+1 to +2) | 16 | | 🟢 High (needs a significant trend) | 0 |
| 🟢 Very low (above +2) | 21 | | | |

> **How to read this.** Risk says *how much* the shoreline moves. Confidence says *how strong the evidence is*. We never merge the two.
> With five yearly points per transect, no trend stays statistically significant after correcting for 142 tests, so nothing can honestly be called "high confidence". Six of the nine High-risk transects reach Medium confidence, and those are the first places to inspect in the field.

## 🔄 The pipeline

<img src="assets/pipeline.svg" alt="Pipeline: ingest, shorelines, transects, database, serve, decide" width="100%">

| # | Stage | Owner | What happens |
|:-:|:--|:--|:--|
| 1 | **Ingest** | Asmaa | Search the Microsoft Planetary Computer STAC catalogue for Sentinel-2 L2A scenes (summer window 1 June – 31 August, scene cloud cover < 10 %), download bands B03 and B08 as GeoTIFF (10980 × 10980, EPSG:32636). Idempotent: a re-run skips what is already on disk. |
| 2 | **Shorelines** | Doha | NDWI water mask, then one shoreline vector per sector and year. |
| 3 | **Transects and rates** | Doha | 157 transects cross the 2022 shoreline at 500 m. Per transect: OLS slope and end-point rate over the five years. |
| 4 | **Database** | Hagar | PostGIS loader that recomputes every rate before saving, then risk class and confidence score. |
| 5 | **Serve** | Shahd, Nourhan | Flask REST API and Streamlit map, both reading the same database views. |
| 6 | **Decide** | Planners, reviewers | Risk and confidence side by side, GeoJSON and CSV export. |

```mermaid
flowchart LR
    A[Sentinel-2 L2A<br/>Planetary Computer STAC] --> B[NDWI water mask]
    B --> C[Dated shorelines<br/>2018 · 2020 · 2022 · 2024 · 2026]
    C --> D[157 transects<br/>OLS and end-point rate]
    D --> E[Loader: recompute,<br/>compare, then save]
    E --> F[(PostgreSQL 17 + PostGIS 3.5)]
    F --> G[Risk class + confidence]
    G --> H[Flask REST API]
    G --> I[Streamlit dashboard]
    L[Landsat 9<br/>cross-check, 2026] -.-> F
```

![Alexandria and the Mediterranean coast photographed from the International Space Station](https://assets.science.nasa.gov/content/dam/science/esd/eo/images/imagerecords/154000/154431/iss069e025231_lrg.jpg)

*Alexandria's coastal development, harbors, farmland, and salt ponds, photographed from the ISS on June 26, 2023. Image: [NASA Earth Observatory](https://science.nasa.gov/earth/earth-observatory/egypts-mediterranean-coast-154431/), ISS Crew Earth Observations.*

## 🧭 Study scope

![Alexandria photographed from the International Space Station in December 2000, showing the Mediterranean coastline and Lake Mariout](https://assets.science.nasa.gov/content/dam/science/esd/eo/images/imagerecords/1000/1056/ISS01E5025_lrg.jpg)

*Historical view of Alexandria's coastal peninsula and Lake Mariout, photographed in December 2000. Image: [NASA Earth Observatory](https://science.nasa.gov/earth/earth-observatory/alexandria-al-iskandariya-egypt-1056/), image ISS001-E-5025, Earth Sciences and Image Analysis Laboratory, Johnson Space Center.*


| Item | Scope |
| --- | --- |
| Study area | Three Alexandria coastal sectors: **Eastern Harbour** (27 assessed transects), **Corniche Infill** (46) and **Montaza Bay** (69) |
| Satellite source | Sentinel-2 Level-2A, bands B03 (green) and B08 (near infrared), 10 m |
| Years | **2018, 2020, 2022, 2024, 2026**: one summer scene per year |
| Bounding box | `[29.8, 31.1, 30.1, 31.3]` (west, south, east, north) |
| Coordinate system | EPSG:32636 (UTM 36N, metres), so rates come out directly in metres per year |
| Independent check | Landsat 9 shoreline for 2026: within 30 m of the Sentinel-2 line for **97.8 %** (Eastern Harbour), **82.3 %** (Corniche Infill) and **71.5 %** (Montaza Bay) of the length |
| Intended users | Researchers, coastal planners, reviewers inspecting coastal change |

## 🧪 Method

**Water index.** Normalized Difference Water Index, from Sentinel-2 band 3 (green) and band 8 (near infrared):

$$\mathrm{NDWI} = \frac{G - NIR}{G + NIR}$$

A threshold turns the index into a water/land mask. The boundary is vectorised as the shoreline of that year.

**Rates.** Each transect gets the position of every year's shoreline along it. The main rate is the **OLS slope** over all available years (m/yr); the **end-point rate** (EPR) is stored next to it for comparison. Negative means the shoreline moved inland (erosion). p-values come with a Benjamini–Hochberg correction over the 142 assessed transects.

**Risk class.** Fixed limits stored in a table (USGS coastal-vulnerability ranking), not hard-coded:

| Class | Rate (m/yr) | Class | Rate (m/yr) |
|:--|:-:|:--|:-:|
| Very high | below −2 | Low | +1 to +2 |
| High | −2 to −1 | Very low | above +2 |
| Moderate | −1 to +1 | | |

**Confidence score (0 to 1).** A weighted sum of six parts, each stored in a table:

| Part | Weight | Question it answers |
|:--|:-:|:--|
| Statistical evidence | 0.30 | Is the trend distinguishable from noise? |
| Line fit (R²) | 0.15 | Does a straight line describe the points? |
| Years observed | 0.15 | How many yearly points? |
| Stability without 2024 | 0.15 | Does the rate survive removing the suspect 2024 scene? |
| Landsat 9 agreement | 0.15 | Does an independent sensor agree? |
| Line quality | 0.10 | How reliable is the shoreline geometry? |

Bands: **High** ≥ 0.80 and only with a significant trend, **Medium** ≥ 0.60, **Low** below. Because no trend is significant, the highest band reachable today is Medium.

## 🗄️ The database

PostgreSQL 17 with PostGIS 3.5, schema `shoreline`, in Docker. **9 tables in three layers**, plus **5 views** and one function.

| Layer | Tables | Rule |
|:--|:--|:--|
| **Facts** (never edited) | `sectors`, `transects`, `transect_observations`, `shoreline_segments`, `cross_sensor_validation` | Raw measurements. Everything else can be rebuilt from here. |
| **Derived** | `transect_rates`, `risk_assessments` | Computed values, rebuilt by `assess_risk()`. |
| **Rules** | `risk_thresholds`, `confidence_parameters` | Limits and weights live in data. Change a row, run `assess_risk()`, and every transect is re-classified with no deployment. |

**Views:** `v_sector_year_summary`, `v_risk_calc`, `v_transect_risk`, `v_transect_map`, `v_sector_risk`. The API and the dashboard read these views only.

**The loader is a data contract.** `load_transects.py` reads the team's files, recomputes OLS and EPR from the 785 raw observations, compares them with the delivered values, and **refuses to save on any difference**. All writes happen in one transaction, so a failed load leaves the database untouched.

Flags never delete data: `SUSPECT_2024`, `ORIENTATION_REVIEWED`, `LARGE_CHANGE` (net shift of 35 m or more).

## 🔌 The API

Flask behind gunicorn, **read-only**, always JSON. The routes never touch the database directly; they ask a repository layer, which keeps them easy to test.

| Endpoint | Input | Returns |
|:--|:--|:--|
| `GET /health` | none | Liveness check |
| `GET /api/risk?lat=…&lon=…` | latitude, longitude | Nearest assessed transect within 500 m: id, sector, risk class, rate (m/yr), confidence score and band, distance |
| `GET /api/erosion[?sector=…]` | optional sector, case-insensitive | One summary per sector: stable / erosion / accretion counts, high-risk count, median and mean rate, mean confidence |

```http
GET /api/risk?lat=31.201108165030099&lon=29.891438913160542
```
```json
{
  "confidence_band": "MEDIUM",
  "confidence_score": 0.699,
  "distance_m": 0,
  "rate_m_per_year": -1.9011400385775,
  "risk_class": "HIGH",
  "sector": "Eastern Harbour",
  "transect_id": 8
}
```

| Status | When | Body |
|:-:|:--|:--|
| `400` | missing or non-numeric values, `nan`/`inf`, latitude outside ±90, longitude outside ±180 | `{"error": "coordinates out of range (lat -90..90, lon -180..180)"}` |
| `404` | more than 500 m from any transect, or unknown sector | `{"error": "location is outside the study area"}` |
| `503` | database unreachable | clear message, no crash |

**17 automated tests**: 13 unit tests (no database needed, including a simulated database failure) and 4 integration tests against the real database. The integration tests contain no fixed numbers, so a data update does not break them, and they skip themselves when no database is available.

## 🗺️ The dashboard

Streamlit with Folium, reading the same PostGIS views. Filters by sector, risk class, confidence and shoreline year; five KPI cards; a map where low-confidence markers fade; a "Why this confidence score?" breakdown per transect; exports as GeoJSON and CSV. Design rules: provisional results always visible, risk and confidence never merged, every colour has a label, the map comes first.

## 🚀 Run it locally

```bash
docker compose up --build        # db → db-init (loads the data, runs once) → api on :5000
docker compose down              # stop, keep the data
docker compose down -v           # stop and reset the data
```

Three containers: `db` (PostgreSQL 17 + PostGIS 3.5), `db-init` (one-shot loader) and `api` (gunicorn, port 5000). The start order is enforced: database healthy, then data loaded, then the API. The password lives in a `.env` file, never in the code, and the data sits in a permanent volume.

## 👥 Team

| Member | Responsibility |
| --- | --- |
| **Asmaa Bahaa** | Sentinel-2 discovery and ingestion; scene filtering and download logging |
| **Doha Yehia** · team leader | NDWI masks, shoreline extraction, transects, shoreline change and annual rates |
| **Hagar Arafa** | PostGIS schema, validated loader, risk classes and confidence scores |
| **Shahd Abdelnasser** | Flask API, Docker Compose, automated tests, deployment |
| **Nourhan Mohamed** | Streamlit / Folium dashboard, map layers, KPIs, GeoJSON export |

Instructor: Mohamed Hamed · Group **ALX5_AIS5_G1** · Digital Egypt Pioneers Initiative (DEPI), Microsoft Data Engineering track.

## ⚠️ Limitations

We found these while building it. Each one says what we did and what is still open.

| Problem | What we did | Still open |
|:--|:--|:--|
| **The 2024 scene.** Five transects (T0019, T0020, T0083, T0084, T0085) showed the 2024 shoreline 31 to 81 m away from both 2022 and 2026. | Re-checked 2024 with an alternative Sentinel-2 scene (29 July 2024) screened for cloud and for spatial consistency. Kept the raw data. Flagged the five transects `SUSPECT_2024`. Stored the rate **without** 2024 for every transect, and made "stability without 2024" a part of the confidence score. | The 2024 and 2026 lines come from alternative scenes and are still marked provisional. Imagery validation is pending. |
| **Only five years.** The first version used nine yearly scenes. The final analysis keeps every second year (2018, 2020, 2022, 2024, 2026). The years in between, 2019 included, were left out rather than repaired. | Chose the simpler, consistent set. | Five points per transect cannot prove a trend: none is significant after correction, so none reaches High confidence. See *Future work*. |
| **Satellite resolution and timing.** Sentinel-2 pixels are 10 m. One summer scene per year ignores tide, waves, storms and seasons. Mixed pixels and the water threshold can shift a line. | Fixed summer window (June to August), low scene cloud cover, one scene per year so years stay comparable. | No tide or wave correction, no sub-pixel extraction. |
| **No ground truth.** The shorelines are marked *provisional, not independently verified*. The mask check measures agreement with the water boundary, not with the real beach. | Cross-checked 2026 against Landsat 9: within 30 m for 97.8 % / 82.3 % / 71.5 % of the length (Eastern Harbour / Corniche Infill / Montaza Bay). Montaza Bay is the weakest. | No field survey, UAV or GNSS reference. We cannot yet say how close a satellite line is to the true shoreline. |
| **15 transects without a result.** 9 miss the 2018 or 2026 position, 6 have an unresolved orientation (which side is sea). | Kept them in the database with a written `exclusion_reason`. We do not guess a number. | Recover them with alternative scenes and a manual orientation check. |
| **The risk class is a project indicator.** It uses the rate alone, with USGS-style limits. | Reported next to a confidence score and a provisional notice. | Not an official hazard designation. It would need a validated model and local evidence. |

## 🔭 Future work

1. **Bring back the missing years.** Re-process 2019, 2021, 2023 and 2025 with the recipe we used for 2024: alternative scene, cloud-mask screening, spatial-consistency screening against neighbouring years. The loader already handles any number of years, so a longer series needs no redesign, and confidence rises with years observed.
2. **Add a Landsat time series.** Asmaa's large Landsat archive could fill the gaps between Sentinel-2 years and extend the record backwards. It needs careful work first: Landsat is 30 m and its spectral bands differ, so the two sensors must be cross-calibrated and every Landsat shoreline quality-checked before it is mixed with Sentinel-2.
3. **Predict only after the series can carry it.** A forecast with prediction intervals makes sense once there are enough years for a significant trend. With five points per transect we deliberately do not forecast.
4. **Validate against the ground.** Compare a handful of transects with UAV, GNSS or very-high-resolution imagery, so the confidence score can be calibrated against real error in metres.
5. **Better lines.** Tide- and wave-aware scene selection, and sub-pixel shoreline extraction (for example SAET or CoastSat style), to push below one pixel.
6. **Show uncertainty directly.** Rate with confidence intervals per transect; a robust slope (Theil–Sen) next to OLS; a map layer for coastal structures such as breakwaters and sea walls, which explain many local patterns.
7. **Keep it running.** Scheduled yearly ingestion into the same loader, API versioning and authentication, and alerts in the dashboard when a transect crosses a risk limit.

## 📚 References

<details>
<summary><b>Method and data access</b></summary>

- Microsoft Planetary Computer. [STAC catalogue](https://planetarycomputer.microsoft.com/docs/concepts/stac/): Sentinel-2 L2A search and signed asset access.
- Copernicus Data Space Ecosystem. [STAC product catalogue documentation](https://documentation.dataspace.copernicus.eu/APIs/STAC.html).
- McFeeters, S. K. (1996). [The use of the Normalized Difference Water Index (NDWI) in the delineation of open water features](https://doi.org/10.1080/01431169608948714). *International Journal of Remote Sensing, 17*(7), 1425–1432.
- Abou Samra, R. M., & Ali, R. R. (2021). [Applying DSAS tool to detect coastal changes along Nile Delta, Egypt](https://doi.org/10.1016/j.ejrs.2020.11.002). *The Egyptian Journal of Remote Sensing and Space Science, 24*(3), 463–470.
- Pucino, N., et al. (2022). [Assessing the accuracy of Sentinel-2 instantaneous subpixel shorelines using synchronous UAV ground truth surveys](https://doi.org/10.1016/j.rse.2022.113293). *Remote Sensing of Environment, 282*, 113293.
- Vos, K., et al. (2023). [Benchmarking satellite-derived shoreline mapping algorithms](https://doi.org/10.1038/s43247-023-01001-2). *Communications Earth & Environment, 4*, 345.
- Pardo-Pascual, J. E., et al. (2024). [Assessment of satellite-derived shorelines automatically extracted from Sentinel-2 imagery using SAET](https://doi.org/10.1016/j.coastaleng.2023.104426). *Coastal Engineering, 188*, 104426.
- El-Masry, E. A., et al. (2024). [Multi-decadal coastal change detection using remote sensing: The Mediterranean coast of Egypt between El-Dabaa and Ras El-Hekma](https://link.springer.com/article/10.1007/s10661-024-12359-x). *Environmental Monitoring and Assessment, 196*, 182.

</details>

<details>
<summary><b>Alexandria setting and coastal protection</b></summary>

- Soliman, A., Elsharnouby, B., & Elkamhawy, H. (2014). [Shoreline Changes Due to Construction of Alexandria Submerged Breakwater, Egypt](https://izw.baw.de/e-medien/iche-2014/PDF/07%20Sediment%20Transport%20and%20Morphodynamics/07_20.pdf). *ICHE 2014*, 675–684.
- NASA Earth Observatory. [Egypt's Mediterranean Coast](https://science.nasa.gov/earth/earth-observatory/egypts-mediterranean-coast-154431/) (ISS photograph, 26 June 2023).
- NASA Earth Observatory. [Alexandria (Al Iskandariya), Egypt](https://science.nasa.gov/earth/earth-observatory/alexandria-al-iskandariya-egypt-1056/) (ISS photograph, December 2000).
- Egypt Independent. [Irrigation Ministry to restore three archaeological sites in Alexandria](https://www.egyptindependent.com/irrigation-ministry-to-restore-three-archaeological-sites-in-alexandria/) (25 March 2021): coastal protection work at Montazah.
- State Information Service. [PM reviews progress of shoreline protection projects amid climate challenges](https://sis.gov.eg/en/media-center/news/pm-reviews-progress-of-shoreline-protection-projects-amid-climate-challenges/).
- Ministry of Water Resources and Irrigation. [Protection of Egyptian Beaches](https://www.mwri.gov.eg/?page_id=33320).
- Fouad, S. S., et al. (2025). [Soaring Building Collapses in Southern Mediterranean Coasts](https://agupubs.onlinelibrary.wiley.com/doi/full/10.1029/2024EF004883). *Earth's Future, 13*(2), e2024EF004883.
- Ministry of Tourism and Antiquities, Experience Egypt. [Alexandria guide (PDF)](https://www.experienceegypt.eg/files/Alexandria-Eng.pdf): geographic and cultural orientation, not a shoreline dataset.
- Arab Academy for Science, Technology & Maritime Transport. [Life Below Water: Watershed management strategy 2022–2023](https://aast.edu/en/sdg/contenttemp.php?page_id=121400032): institutional sustainability and water-management context.
- ARIJ. [Beaches in Alexandria: The Steady Spread of Wealth Along Egypt's Coastline](https://arij.net/investigations/beach-privatization-Egypt/en/alexandria-beaches.html): social and public-access context, not physical shoreline measurement.

</details>

---

<div align="center">

**Shoreline Analytics** · ALX5_AIS5_G1 · Alexandria, Egypt

</div>


