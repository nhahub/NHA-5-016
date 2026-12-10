"""Sample data with the SAME column names as the real PostGIS views.
Used while the real database is not available (DATA_SOURCE=mock)."""
import numpy as np
import pandas as pd

YEARS = [2018, 2020, 2022, 2024, 2026]
# sector: (west_lon, east_lon, n_transects, mean_rate, sd_rate)  -- lon limits from reference_sectors.gpkg
SECTORS = {
    "Eastern Harbour": (29.8854, 29.90694, 26, 0.2, 1.4),
    "Corniche Infill": (29.90694, 29.94875, 42, 0.25, 1.3),
    "Montaza Bay": (29.94875, 30.01599, 77, 1.4, 1.6),
}
THRESHOLDS = [("VERY_HIGH", 5, None, -2.0), ("HIGH", 4, -2.0, -1.0), ("MODERATE", 3, -1.0, 1.0),
              ("LOW", 2, 1.0, 2.0), ("VERY_LOW", 1, 2.0, None)]


def _coast_lat(lon):
    return 31.205 + 0.006 * np.sin((lon - 29.88) * 55) + 0.01 * (lon - 29.88)


def risk_class(rate):
    for name, rank, lo, hi in THRESHOLDS:
        if (lo is None or rate >= lo) and (hi is None or rate < hi):
            return name, rank


def sectors_geojson():
    feats = []
    for name, (w, e, *_rest) in SECTORS.items():
        ring = [[w, 31.18], [e, 31.18], [e, 31.23], [w, 31.23], [w, 31.18]]
        feats.append({"type": "Feature", "properties": {"sector_name": name},
                      "geometry": {"type": "Polygon", "coordinates": [ring]}})
    return {"type": "FeatureCollection", "features": feats}


def shorelines_geojson(year):
    feats = []
    for name, (w, e, n, mean, _sd) in SECTORS.items():
        lons = np.linspace(w, e, 40)
        lats = _coast_lat(lons) + mean * 0.00001 * 9 * (year - 2018)   # drift, metres -> degrees (rough)
        src = "Original scene" if year <= 2023 else "Alternative scene"
        feats.append({"type": "Feature",
                      "properties": {"sector_name": name, "obs_year": year, "dataset_source": src,
                                     "length_m": round(float((e - w) * 95000), 1)},
                      "geometry": {"type": "LineString", "coordinates": [[float(a), float(b)] for a, b in zip(lons, lats)]}})
    return {"type": "FeatureCollection", "features": feats}


def transects_df(seed=7):
    rng = np.random.default_rng(seed)
    rows, tid = [], 1
    for name, (w, e, n, mean, sd) in SECTORS.items():
        lons = np.linspace(w + 0.0005, e - 0.0005, n)
        for lon in lons:
            rate = float(rng.normal(mean, sd))
            rate_ex = rate + float(rng.normal(0, 0.3))
            r2 = float(np.clip(rng.beta(1.2, 6), 0, 1))
            adj_p = float(np.clip(rng.beta(2, 1.2), 0.001, 1))
            sig = bool(adj_p < 0.05 and r2 > 0.3)
            yrs = int(rng.integers(5, 10))
            cls, rank = risk_class(rate)
            parts = rng.uniform(0.2, 0.9, 6)
            score = float(np.clip(0.3 * (1 - adj_p) + 0.15 * r2 + 0.15 * yrs / 9 + 0.4 * parts[3:].mean(), 0, 1))
            band = "HIGH" if (score >= 0.8 and sig) else ("MEDIUM" if score >= 0.6 else "LOW")
            rows.append(dict(
                transect_id=tid, sector_name=name, rate_m_per_year=round(rate, 3), rate_excl_2024=round(rate_ex, 3),
                r_squared=round(r2, 3), adjusted_p_value=round(adj_p, 4), observed_years=yrs, significant=sig,
                spatially_verified=False, reliability_class="Sample",
                trend="Accretion" if rate > 0.5 else ("Erosion" if rate < -0.5 else "No linear change"),
                risk_class=cls, risk_rank=rank, confidence_score=round(score, 3), confidence_band=band,
                result_status="PROVISIONAL", transect_code=f"T{tid:04d}", epr_m_per_year=round(rate_ex, 3), review_flag=None, lon=float(lon), lat=float(_coast_lat(lon))))
            tid += 1
    return pd.DataFrame(rows)
