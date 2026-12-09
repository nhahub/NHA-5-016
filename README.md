<div align="center">

# 🌊 Shoreline Analytics

### Satellite-Based Coastal Erosion and Risk Mapping in Alexandria

![Study area](https://img.shields.io/badge/Study%20Area-Alexandria%2C%20Egypt-087E8B?style=for-the-badge)
![Satellite](https://img.shields.io/badge/Satellite-Sentinel--2-2575A8?style=for-the-badge)
![Observation years](https://img.shields.io/badge/Observation%20Years-2018%E2%80%932026-EA8A37?style=for-the-badge)
![Focus](https://img.shields.io/badge/Focus-Geospatial%20Analytics-6554C0?style=for-the-badge)

*Turning satellite observations into clear, inspectable evidence about shoreline change.*

</div>

---

## 🗺️ Project at a glance

| 📍 Study area | 🛰️ Imagery | 📆 Observation period | 🏖️ Coastal sectors |
|:--|:--|:--|:--|
| Alexandria, Egypt | Sentinel-2 Level-2A | 2018–2026 | Corniche Infill · Eastern Harbour · Montaza Bay |

Shoreline Analytics measures shoreline movement across selected Alexandria coastal sectors and presents annualized change estimates through a spatial database, map dashboard, and REST API.

![Alexandria and the Mediterranean coast photographed from the International Space Station](https://assets.science.nasa.gov/content/dam/science/esd/eo/images/imagerecords/154000/154431/iss069e025231_lrg.jpg)

*Alexandria's coastal development, harbors, farmland, and salt ponds, photographed from the ISS on June 26, 2023. Image: [NASA Earth Observatory](https://science.nasa.gov/earth/earth-observatory/egypts-mediterranean-coast-154431/), ISS Crew Earth Observations.*

## Contents

- [Study scope](#study-scope)
- [Processing workflow](#how-the-platform-works)
- [Analysis method](#analysis-method)
- [Architecture and technology](#architecture-and-technology)
- [Data and API interfaces](#data-and-api-interfaces)
- [Project API](#project-api)
- [Team responsibilities](#team-responsibilities)
- [Project documents](#project-documents)
- [References and local context](#references-and-local-context)
- [Limitations](#limitations)

## 🧭 Study scope

| Item | Project scope |
| --- | --- |
| Study area | Three selected Alexandria coastal sectors: Corniche Infill, Eastern Harbour, and Montaza Bay |
| Satellite source | Sentinel-2 Level-2A multispectral imagery |
| Observation period | 2018–2026, subject to suitable scene availability |
| Temporal sampling | One selected low-cloud scene per year in the current plan |
| Main outputs | Shoreline vectors, shoreline displacement, annualized rate estimates, confidence metadata, and risk classes |
| Intended users | Researchers, coastal planners, and decision makers inspecting coastal change |

The study presents change estimates at sector level. Annual observations provide a consistent comparison framework, with interpretation bounded by the image dates and spatial resolution.

![Alexandria photographed from the International Space Station in December 2000, showing the Mediterranean coastline and Lake Mariout](https://assets.science.nasa.gov/content/dam/science/esd/eo/images/imagerecords/1000/1056/ISS01E5025_lrg.jpg)

*Alexandria's coastal peninsula between the Mediterranean Sea and Lake Mariout, photographed from the ISS in December 2000. Image: [NASA Earth Observatory](https://science.nasa.gov/earth/earth-observatory/alexandria-al-iskandariya-egypt-1056/), image ISS001-E-5025, Earth Sciences and Image Analysis Laboratory, Johnson Space Center.*

## 🔄 How the platform works

```mermaid
flowchart LR
    A[Alexandria sector boundaries] --> B[Search Sentinel-2 catalogue]
    B --> C[Select and retrieve suitable scenes]
    C --> D[Validate, clip, and prepare imagery]
    D --> E[Calculate NDWI and water mask]
    E --> F[Extract dated shoreline vectors]
    F --> G[Compare shorelines and estimate rates]
    G --> H[(PostgreSQL / PostGIS)]
    H --> I[Streamlit / Folium map]
    H --> J[Flask REST API]
    I --> K[Map inspection and GeoJSON export]
```

## 🧪 Analysis method

The water index is the Normalized Difference Water Index (NDWI):

$$\mathrm{NDWI} = \frac{G - NIR}{G + NIR}$$

For Sentinel-2, the plan uses Band 3 (green) and Band 8 (near infrared). An agreed threshold converts the index into a water/land mask; the boundary is then vectorized as a shoreline for each observation date. The threshold and any cleanup steps must be documented and checked against the imagery.

For comparable shoreline positions, net shoreline movement can be expressed as the signed or absolute distance between observations according to the chosen transect/baseline convention. The annualized rate is displacement divided by elapsed time in years (m/year). The project should document the sign convention, dates, geometry comparison method, and confidence limitations before interpreting a positive or negative rate as erosion or accretion.

## 🧰 Architecture and technology

| Layer | Component | Purpose |
| --- | --- | --- |
| Imagery discovery | Copernicus Data Space Ecosystem STAC API | Search Sentinel-2 catalogue items by area, date, and cloud-cover metadata |
| Processing | Python geospatial pipeline | Validate imagery, calculate NDWI, extract shorelines, and derive metrics |
| Spatial storage | PostgreSQL with PostGIS | Store dated shorelines, sector identifiers, metrics, and confidence fields |
| Visualization | Streamlit with Folium | Explore sector results and observations on an interactive map |
| Service | Flask REST API | Serve risk and erosion queries |
| Local deployment | Docker Compose | Run the database and application components locally |

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=flat-square&logo=postgresql&logoColor=white)
![PostGIS](https://img.shields.io/badge/PostGIS-3D6D9A?style=flat-square)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-222222?style=flat-square&logo=flask&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=flat-square&logo=docker&logoColor=white)

## 🔌 Data and API interfaces

### Upstream imagery catalogue: Copernicus STAC

The current Copernicus Data Space Ecosystem (CDSE) STAC catalogue documents a STAC API rooted at `https://stac.dataspace.copernicus.eu/v1/`. The Sentinel-2 Level-2A collection identifier is `sentinel-2-l2a`; item searches use `POST /v1/search`. This is a **catalogue search API**: it returns matching item metadata and asset references. Retrieval of the imagery assets is a separate step and may require the applicable CDSE access flow.

Example request for the Alexandria bounding box documented in [requirements-gathering.md](requirements-gathering.md) (`[west, south, east, north]`):

```http
POST https://stac.dataspace.copernicus.eu/v1/search
Content-Type: application/json
```

```json
{
  "collections": ["sentinel-2-l2a"],
  "bbox": [29.8, 31.1, 30.1, 31.3],
  "datetime": "2018-01-01T00:00:00Z/2026-12-31T23:59:59Z",
  "query": {
    "eo:cloud_cover": {"lte": 10}
  },
  "limit": 100
}
```

Paginate by following the API's returned `next` link until the results are exhausted. A bounding box is a coarse search area; apply the actual sector geometry when clipping or filtering. Scene cloud cover is a scene-level screening field and does not guarantee cloud-free pixels over a particular beach. Check the current CDSE documentation for collection availability, API behavior, and download authorization when implementing data access.

### Project API

The Flask API provides two query capabilities:

| Capability | Input | Response |
| --- | --- | --- |
| Risk by coordinates | Latitude and longitude | Risk label, available erosion rate, and confidence; clear validation error for invalid/out-of-scope coordinates |
| Erosion by sector | Sector identifier and, where applicable, observation period | Sector erosion metrics and associated confidence/data details |

The API contract pairs these inputs with structured JSON responses and clear errors for invalid or out-of-scope requests.

## 👥 Team responsibilities

| Team member | Main technical responsibilities |
| --- | --- |
| **Asmaa Bahaa** | Sentinel-2 data discovery/extraction and ingestion; scene filtering and download logging |
| **Doha Yehia** | NDWI and water/land masks; shoreline vector extraction; shoreline change comparison and annual erosion-rate estimation |
| **Hagar Arafa** | PostgreSQL/PostGIS schema, shoreline loading, risk classes, and confidence queries |
| **Nourhan Mohamed** | Streamlit/Folium dashboard, map layers, year selection, KPIs, and GeoJSON export |
| **Shahd Abdelnasser** | Flask API, Docker Compose, automated tests, and deployment documentation |

This ownership updates the project plan: shoreline change and annual erosion rates move from Asmaa to Doha; Asmaa's work includes data extraction in addition to ingestion.

## 📄 Project documents

- [Project proposal](project-proposal.md) — problem, objectives, scope, and delivery plan.
- [Project planning and management](project-planning-and-management.md) — architecture, schedule, roles, risks, and KPIs.
- [Requirements gathering](requirements-gathering.md) — user stories, workflows, functional and non-functional requirements.
- [Literature review](literature-review.md) — background on remote sensing, shoreline extraction, and coastal change.

Word-format copies of the project documents and an `index.html` project page are also included.

## 📚 References and local context

The following sources are background and contextual evidence. They do not provide input shoreline geometries or replace the project's satellite measurements. Each entry notes how it can inform the work.

### Shoreline processes and Alexandria setting

1. Soliman, A., Elsharnouby, B., & Elkamhawy, H. (2014). [Shoreline Changes Due to Construction of Alexandria Submerged Breakwater, Egypt](https://izw.baw.de/e-medien/iche-2014/PDF/07%20Sediment%20Transport%20and%20Morphodynamics/07_20.pdf). *Proceedings of the 11th International Conference on Hydroscience & Engineering (ICHE 2014)*, 675–684. **Use:** Alexandria-specific evidence of shoreline response to coastal structures; useful when interpreting local change patterns.
2. NASA Earth Observatory. [Egypt's Mediterranean Coast](https://science.nasa.gov/earth/earth-observatory/egypts-mediterranean-coast-154431/) (ISS astronaut photograph, 26 June 2023). **Use:** Visual context for Alexandria's coast, harbors, agricultural areas, and salt ponds. Image credit: ISS Crew Earth Observations / Johnson Space Center.
3. NASA Earth Observatory. [Alexandria (Al Iskandariya), Egypt](https://science.nasa.gov/earth/earth-observatory/alexandria-al-iskandariya-egypt-1056/) (ISS astronaut photograph, December 2000; ISS001-E-5025). **Use:** Historical visual context for the coastal peninsula and Lake Mariout. Image credit: Earth Sciences and Image Analysis Laboratory, Johnson Space Center.
4. Ministry of Tourism and Antiquities, Experience Egypt. [Alexandria guide (PDF)](https://www.experienceegypt.eg/files/Alexandria-Eng.pdf). **Use:** Geographic and cultural orientation for the study area; a visitor guide, not a geospatial boundary dataset.
5. [Montaza Palace: location and entrances](https://montazapalace.com/en/location-entrance/). **Use:** A location reference for Montaza Bay sector orientation. Confirm coordinates and boundaries against authoritative GIS data before analysis.
6. [Irrigation Ministry to restore three archaeological sites in Alexandria](https://www.egyptindependent.com/irrigation-ministry-to-restore-three-archaeological-sites-in-alexandria/) (Egypt Independent, 25 March 2021). **Use:** Reports coastal protection/restoration work at Montazah's sea wall, lighthouse, and bridge, providing heritage and intervention context.

### Coastal protection and climate context

7. State Information Service. [PM reviews progress of shoreline protection projects amid climate challenges](https://sis.gov.eg/en/media-center/news/pm-reviews-progress-of-shoreline-protection-projects-amid-climate-challenges/). **Use:** Government reporting on shoreline protection projects and climate-related pressures; cite with project/date details when discussing interventions.
8. State Information Service. [Irrigation Minister reviews coastal protection projects to confront climate change impacts](https://sis.gov.eg/en/media-center/news/irrigation-minister-reviews-coastal-protection-projects-to-confront-climate-change-impacts). **Use:** Government reporting on coastal-protection planning and implementation.
9. Ministry of Water Resources and Irrigation, Egyptian General Authority for Shore Protection. [Protection of Egyptian Beaches](https://www.mwri.gov.eg/?page_id=33320). **Use:** Official institutional overview of Egyptian beach-protection activity and coastal risks. Verify the current page and project details before citing specific figures.
10. Fouad, S. S., et al. (2025). [Soaring Building Collapses in Southern Mediterranean Coasts: Hydroclimatic Drivers & Adaptive Landscape Mitigations](https://agupubs.onlinelibrary.wiley.com/doi/full/10.1029/2024EF004883). *Earth's Future*, 13(2), e2024EF004883. **Use:** Broader southern Mediterranean hydroclimatic and built-environment risk context; not a direct validation source for these sector-level shoreline rates.

### Coastal access and sustainability context

11. ARIJ. [Beaches in Alexandria: The Steady Spread of Wealth Along Egypt's Coastline](https://arij.net/investigations/beach-privatization-Egypt/en/alexandria-beaches.html). **Use:** Investigative reporting and cited data on public access and beach commercialization; relevant to social context, not physical shoreline measurement.
12. Arab Academy for Science, Technology & Maritime Transport. [Life Below Water: Watershed management strategy 2022–2023](https://aast.edu/en/sdg/contenttemp.php?page_id=121400032). **Use:** Institutional sustainability and water-management context.
13. [ScienceDirect article, PII S1110016825010270](https://www.sciencedirect.com/science/article/pii/S1110016825010270). **Use:** Further coastal/environmental research context. Verify the article's citation details and relevance before using it as a formal academic citation.

### Data access and method references

- Copernicus Data Space Ecosystem. [STAC product catalogue documentation](https://documentation.dataspace.copernicus.eu/APIs/STAC.html) — catalogue root, collections, item search, filters, and pagination/API behavior.
- Copernicus Data Space Ecosystem. [API documentation overview](https://documentation.dataspace.copernicus.eu/APIs.html) — catalogue and data-access API family overview.
- McFeeters, S. K. (1996). [The use of the Normalized Difference Water Index (NDWI) in the delineation of open water features](https://doi.org/10.1080/01431169608948714). *International Journal of Remote Sensing, 17*(7), 1425–1432. **Use:** Foundational NDWI method reference.
- Abou Samra, R. M., & Ali, R. R. (2021). [Applying DSAS tool to detect coastal changes along Nile Delta, Egypt](https://doi.org/10.1016/j.ejrs.2020.11.002). *The Egyptian Journal of Remote Sensing and Space Science, 24*(3), 463–470. **Use:** Egyptian coastal-change and rate-analysis precedent.
- Pucino, N., et al. (2022). [Assessing the accuracy of Sentinel-2 instantaneous subpixel shorelines using synchronous UAV ground truth surveys](https://doi.org/10.1016/j.rse.2022.113293). *Remote Sensing of Environment, 282*, 113293. **Use:** Shoreline accuracy and validation considerations.
- Vos, K., et al. (2023). [Benchmarking satellite-derived shoreline mapping algorithms](https://doi.org/10.1038/s43247-023-01001-2). *Communications Earth & Environment, 4*, 345. **Use:** Method comparison and uncertainty context.
- Pardo-Pascual, J. E., et al. (2024). [Assessment of satellite-derived shorelines automatically extracted from Sentinel-2 imagery using SAET](https://doi.org/10.1016/j.coastaleng.2023.104426). *Coastal Engineering, 188*, 104426. **Use:** Sentinel-2 shoreline extraction method and performance context.
- El-Masry, E. A., et al. (2024). [Multi-decadal coastal change detection using remote sensing: The Mediterranean coast of Egypt between El-Dabaa and Ras El-Hekma](https://link.springer.com/article/10.1007/s10661-024-12359-x). *Environmental Monitoring and Assessment, 196*, 182. **Use:** Egyptian Mediterranean coastal change context.

## ⚠️ Limitations

- One image per year captures shoreline position on the selected acquisition date; it will miss seasonal movement, storms, and short-lived events.
- Sentinel-2's 10 m bands limit the detail of the derived boundary. Mixed pixels, waves, water level, tide, cloud/haze, and threshold choice can shift an extracted line.
- A scene-level cloud percentage does not ensure a clear view of each sector. Record acquisition date, cloud screening, processing parameters, and quality checks for every result.
- Annualized rates are estimates over the interval between observations. Their comparability depends on consistent shoreline definitions, dates/seasons, geometry handling, and a documented sign convention.
- A risk class is a project-defined indicator and should not be presented as an official hazard designation without a validated model and supporting evidence.

---

**Shoreline Analytics** · ALX5_AIS5_G1 · Alexandria, Egypt
