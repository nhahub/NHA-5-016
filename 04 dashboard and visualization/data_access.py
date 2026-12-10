"""The only file that knows where the data comes from.

DATA_SOURCE=postgis  (default) reads the database schema `shoreline`: the views v_transect_risk and v_transect_map and the
                     tables sectors, shoreline_segments and transect_observations
DATA_SOURCE=mock     random sample data, only for design work

PostGIS settings (environment variables), either one URL or the parts:
    PG_URL=postgresql+psycopg2://shoreline_user:PASSWORD@localhost:5432/shoreline_db
    PG_PASSWORD=...   (PG_USER=shoreline_user, PG_HOST=localhost, PG_PORT=5432, PG_DB=shoreline_db are the defaults)
"""
import json
import os
from decimal import Decimal

import pandas as pd
import streamlit as st

SOURCE = os.getenv("DATA_SOURCE", "postgis").lower()
LABELS = {"postgis": "PostGIS database", "mock": "SAMPLE DATA"}
NUMERIC = ["rate_m_per_year", "rate_excl_2024", "epr_m_per_year", "r_squared", "adjusted_p_value", "confidence_score",
           "part_statistical", "part_fit", "part_years", "part_stability", "part_geometry", "part_validation",
           "observed_years", "risk_rank", "lat", "lon"]


def source_label():
    return LABELS.get(SOURCE, SOURCE)


@st.cache_resource
def _engine():
    from sqlalchemy import create_engine
    from sqlalchemy.engine import URL
    url = os.getenv("PG_URL")
    if not url:
        if not os.getenv("PG_PASSWORD"):
            raise RuntimeError("Set PG_URL, or PG_PASSWORD (user shoreline_user, database shoreline_db on localhost).")
        url = URL.create("postgresql+psycopg2", username=os.getenv("PG_USER", "shoreline_user"),
                         password=os.getenv("PG_PASSWORD"), host=os.getenv("PG_HOST", "localhost"),
                         port=int(os.getenv("PG_PORT", "5432")), database=os.getenv("PG_DB", "shoreline_db"))
    return create_engine(url, pool_pre_ping=True)


def _plain(v):
    return float(v) if isinstance(v, Decimal) else (v.item() if hasattr(v, "item") else v)


def _fc(df, geom_col="g"):
    feats = [{"type": "Feature", "properties": {k: _plain(v) for k, v in r.items() if k != geom_col},
              "geometry": json.loads(r[geom_col])} for _, r in df.iterrows()]
    return {"type": "FeatureCollection", "features": feats}


@st.cache_data(ttl=600)
def load_sectors():
    if SOURCE == "mock":
        import mock_data
        return mock_data.sectors_geojson()
    df = pd.read_sql("SELECT sector_name, ST_AsGeoJSON(ST_Transform(geom, 4326)) AS g FROM shoreline.sectors", _engine())
    return _fc(df)


@st.cache_data(ttl=600)
def load_years():
    """The study years the rates are built from (2018, 2020, 2022, 2024, 2026). The database still holds all nine
    shoreline years, but only these five enter the analysis, so only these are offered."""
    if SOURCE == "mock":
        import mock_data
        return mock_data.YEARS
    df = pd.read_sql("SELECT DISTINCT obs_year FROM shoreline.transect_observations ORDER BY 1", _engine())
    return [int(y) for y in df["obs_year"]]


@st.cache_data(ttl=600)
def load_shorelines(year: int):
    if SOURCE == "mock":
        import mock_data
        return mock_data.shorelines_geojson(year)
    from sqlalchemy import text
    q = text("""SELECT z.sector_name, s.obs_year, s.dataset_source, s.length_m,
                       ST_AsGeoJSON(ST_Transform(s.geom, 4326)) AS g
                FROM shoreline.shoreline_segments s JOIN shoreline.sectors z USING (sector_id)
                WHERE s.obs_year = :y""")
    return _fc(pd.read_sql(q, _engine(), params={"y": int(year)}))


@st.cache_data(ttl=600)
def load_transects() -> pd.DataFrame:
    """One row per assessed transect: every column of v_transect_risk, plus the marker position and the line from
    v_transect_map (lat, lon, line_geojson). The two views are joined because each lacks columns the other has."""
    if SOURCE == "mock":
        import mock_data
        return mock_data.transects_df()
    df = pd.read_sql("""SELECT r.*, m.marker_lat AS lat, m.marker_lon AS lon, m.line_geojson
                        FROM shoreline.v_transect_risk r
                        JOIN shoreline.v_transect_map m USING (transect_id)""", _engine())
    for c in NUMERIC:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c])
    return df
