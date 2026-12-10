"""Reads the team's result files (CSV + GeoPackage from the `extraction` folder) and rebuilds the same tables the
database views give. Pure Python + pandas + numpy, so it needs no database, no geopandas and no pyproj.

Why it exists: (1) the dashboard still works when the database is not running, (2) it lets us check the database
logic (04_risk_confidence.sql) from the outside: the numbers here must match the views.
The risk and confidence rules below are a line-by-line copy of 04_risk_confidence.sql and 03_analysis_tables.sql.
"""
import json
import math
import re
import sqlite3
import struct
from pathlib import Path

import numpy as np
import pandas as pd

# ---------------------------------------------------------------- UTM zone 36N (EPSG:32636) -> WGS 84
_A, _F = 6378137.0, 1 / 298.257223563
_K0, _E0, _ZONE_LON0 = 0.9996, 500000.0, 33.0


def utm36n_to_lonlat(e, n):
    """Inverse transverse Mercator (Krueger series, error below 1 mm for this area). Works on numbers or arrays."""
    e, n = np.asarray(e, float), np.asarray(n, float)
    n_ = _F / (2 - _F)
    A = _A / (1 + n_) * (1 + n_**2 / 4 + n_**4 / 64)
    b = [n_ / 2 - 2 * n_**2 / 3 + 37 * n_**3 / 96, n_**2 / 48 + n_**3 / 15, 17 * n_**3 / 480]
    xi, eta = n / (_K0 * A), (e - _E0) / (_K0 * A)
    xi_p, eta_p = xi.copy(), eta.copy()
    for j, bj in enumerate(b, start=1):
        xi_p = xi_p - bj * np.sin(2 * j * xi) * np.cosh(2 * j * eta)
        eta_p = eta_p - bj * np.cos(2 * j * xi) * np.sinh(2 * j * eta)
    chi = np.arcsin(np.sin(xi_p) / np.cosh(eta_p))
    d = [2 * n_ - 2 * n_**2 / 3 - 2 * n_**3, 7 * n_**2 / 3 - 8 * n_**3 / 5, 56 * n_**3 / 15]
    lat = chi + sum(dj * np.sin(2 * j * chi) for j, dj in enumerate(d, start=1))
    lon = math.radians(_ZONE_LON0) + np.arctan2(np.sinh(eta_p), np.cos(xi_p))
    return np.degrees(lon), np.degrees(lat)


# ---------------------------------------------------------------- geometry readers
def _wkb(buf, off=0):
    """Minimal WKB reader: Point, LineString, Polygon, Multi*. Returns (type, coordinates, new_offset)."""
    order = "<" if buf[off] == 1 else ">"
    gtype = struct.unpack_from(order + "I", buf, off + 1)[0] % 1000
    off += 5

    def pts(o, count):
        arr = np.frombuffer(buf, dtype=order + "f8", count=2 * count, offset=o).reshape(count, 2)
        return arr.copy(), o + 16 * count

    if gtype == 1:
        p, off = pts(off, 1)
        return gtype, p[0], off
    if gtype == 2:
        cnt = struct.unpack_from(order + "I", buf, off)[0]
        p, off = pts(off + 4, cnt)
        return gtype, p, off
    if gtype == 3:
        nr = struct.unpack_from(order + "I", buf, off)[0]
        off += 4
        rings = []
        for _ in range(nr):
            cnt = struct.unpack_from(order + "I", buf, off)[0]
            p, off = pts(off + 4, cnt)
            rings.append(p)
        return gtype, rings, off
    if gtype in (4, 5, 6):
        n = struct.unpack_from(order + "I", buf, off)[0]
        off += 4
        parts = []
        for _ in range(n):
            t, g, off = _wkb(buf, off)
            parts.append(g)
        return gtype, parts, off
    raise ValueError(f"WKB type {gtype} not supported")


def gpkg_geometry(blob):
    """GeoPackage geometry blob -> (type, coordinates) in the file's own CRS."""
    env = {0: 0, 1: 32, 2: 48, 3: 48, 4: 64}[(blob[3] >> 1) & 7]
    t, g, _ = _wkb(bytes(blob), 8 + env)
    return t, g


def _read_gpkg(path, table):
    con = sqlite3.connect(path)
    df = pd.read_sql(f'SELECT * FROM "{table}"', con)
    con.close()
    return df


def _lonlat(xy):
    lon, lat = utm36n_to_lonlat(xy[:, 0], xy[:, 1])
    return np.column_stack([lon, lat])


def _line_feature(xy, props):
    ll = _lonlat(xy)
    return {"type": "Feature", "properties": props, "geometry": {"type": "LineString", "coordinates": ll.round(6).tolist()}}


def _interpolate_mid(xy):
    """Point half-way along the line (same as ST_LineInterpolatePoint(geom, 0.5))."""
    seg = np.hypot(*np.diff(xy, axis=0).T)
    half, run = seg.sum() / 2, 0.0
    for i, s in enumerate(seg):
        if run + s >= half:
            t = (half - run) / s if s else 0
            return xy[i] + t * (xy[i + 1] - xy[i])
        run += s
    return xy[-1]


def _wkt_line(text):
    nums = re.findall(r"(-?\d+\.?\d*(?:e-?\d+)?)\s+(-?\d+\.?\d*(?:e-?\d+)?)", text)
    return np.array(nums, float)


# ---------------------------------------------------------------- the loader
def load_all(folder):
    """Returns dict: sectors (GeoJSON), shorelines (DataFrame year/sector/source/length/geometry), transects (DataFrame)."""
    folder = Path(folder)

    # sectors
    sec = _read_gpkg(folder / "sectors.gpkg", "sectors")
    feats = []
    for r in sec.itertuples():
        _, rings = gpkg_geometry(r.geom)
        ring = _lonlat(rings[0]).round(6).tolist()
        feats.append({"type": "Feature", "properties": {"sector_name": r.sector},
                      "geometry": {"type": "Polygon", "coordinates": [ring]}})
    sectors = {"type": "FeatureCollection", "features": feats}

    # shoreline segments (205)
    seg = _read_gpkg(folder / "shorelines_by_sector_ANALYSIS_2018_2026_v2.gpkg", "shorelines_by_sector_ANALYSIS_2018_2026_v2")
    seg["xy"] = [gpkg_geometry(b) for b in seg["geom"]]
    rows = []
    for r in seg.itertuples():
        t, g = r.xy
        parts = [g] if t == 2 else list(g)
        for p in parts:
            rows.append({"sector_name": r.sector, "obs_year": int(r.year), "dataset_source": r.dataset_source,
                         "length_m": float(r.length_m), "xy": p})
    shore = pd.DataFrame(rows)
    geom_q = (seg.dropna(subset=["within_20m_percentage"]).groupby("sector")["within_20m_percentage"].mean() / 100.0)

    # transect results (145) + settings copied from the database
    rel = pd.read_csv(folder / "transect_statistical_reliability.csv")
    sens = pd.read_csv(folder / "erosion_rate_sensitivity_test.csv")
    ver = pd.read_csv(folder / "Significant_Transect_Spatial_Verification.csv")
    cross = pd.read_csv(folder / "Independent_Cross_Sensor_Validation_2026.csv").set_index("sector")
    lines = pd.read_csv(folder / "Alexandria_168_Transects.csv").set_index("transect_id")["geometry_wkt"]
    excl = sens[sens.scenario == "Exclude 2024"].set_index("transect_id")["linear_rate"]
    verified = set(ver.loc[ver.spatial_verification == "Passed", "transect_id"])
    val_q = cross["within_30m_pct"] / 100.0

    def risk(rate):  # risk_thresholds table: rate_min <= rate < rate_max
        if rate >= 2.0:
            return "VERY_LOW", 1
        if rate >= 1.0:
            return "LOW", 2
        if rate >= -1.0:
            return "MODERATE", 3
        if rate >= -2.0:
            return "HIGH", 4
        return "VERY_HIGH", 5

    out = []
    for r in rel.itertuples():
        rate = float(r.rate_m_per_year)
        cls, rank = risk(rate)
        p_stat = max(0.0, min(1.0, (0.5 - r.adjusted_p_value) / (0.5 - 0.05)))
        p_fit = float(r.r_squared)
        p_years = min(1.0, r.observed_years / 9.0)
        p_stab = 0.5 if r.transect_id not in excl.index else max(0.0, 1.0 - abs(rate - excl[r.transect_id]) / max(1.0, abs(rate)))
        p_geom = float(geom_q.get(r.sector, 0.5))
        p_val = float(val_q.get(r.sector, 0.5))
        score = (0.30 * p_stat + 0.15 * p_fit + 0.15 * p_years + 0.15 * p_stab + 0.10 * p_geom + 0.15 * p_val) / 1.0
        score = round(max(0.0, min(1.0, score)), 3)
        band = "HIGH" if (score >= 0.8 and r.statistically_significant) else ("MEDIUM" if score >= 0.6 else "LOW")
        xy = _wkt_line(lines[r.transect_id]) if r.transect_id in lines.index else None
        lat = lon = None
        gj = None
        if xy is not None:
            mid = _interpolate_mid(xy)
            lon, lat = (float(v) for v in utm36n_to_lonlat(mid[0], mid[1]))
            gj = json.dumps({"type": "LineString", "coordinates": _lonlat(xy).round(6).tolist()})
        out.append(dict(
            transect_id=int(r.transect_id), sector_name=r.sector, rate_m_per_year=round(rate, 6),
            rate_excl_2024=None if r.transect_id not in excl.index else round(float(excl[r.transect_id]), 6),
            r_squared=p_fit, adjusted_p_value=float(r.adjusted_p_value), observed_years=int(r.observed_years),
            significant=bool(r.statistically_significant), spatially_verified=int(r.transect_id) in verified,
            reliability_class=r.reliability_class, trend=r.trend, risk_class=cls, risk_rank=rank,
            confidence_score=score, confidence_band=band, part_statistical=round(p_stat, 3), part_fit=round(p_fit, 3),
            part_years=round(p_years, 3), part_stability=round(p_stab, 3), part_geometry=round(p_geom, 3),
            part_validation=round(p_val, 3), result_status="PROVISIONAL",
            marker_lat=lat, marker_lon=lon, line_geojson=gj))
    return {"sectors": sectors, "shorelines": shore, "transects": pd.DataFrame(out)}


def shoreline_geojson(shore, year):
    d = shore[shore.obs_year == year]
    return {"type": "FeatureCollection", "features": [
        _line_feature(r.xy, {"sector_name": r.sector_name, "obs_year": int(r.obs_year), "dataset_source": r.dataset_source,
                             "length_m": r.length_m}) for r in d.itertuples()]}
