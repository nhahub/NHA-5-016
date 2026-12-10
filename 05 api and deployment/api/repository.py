import os
from decimal import Decimal
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from sqlalchemy.exc import SQLAlchemyError
from math import asin, cos, radians, sin, sqrt


class DatabaseError(Exception):
    pass


SAMPLE_TRANSECTS = [
    {"transect_id": 2, "sector_name": "Corniche Infill", "lat": 31.21051, "lon": 29.90739,
     "risk_class": "MODERATE", "rate_m_per_year": 0.33, "confidence_score": 0.36, "confidence_band": "LOW"},
    {"transect_id": 3, "sector_name": "Corniche Infill", "lat": 31.21053, "lon": 29.90844,
     "risk_class": "VERY_HIGH", "rate_m_per_year": -2.4, "confidence_score": 0.81, "confidence_band": "HIGH"},
    {"transect_id": 4, "sector_name": "Montaza Bay", "lat": 31.2900, "lon": 30.0200,
     "risk_class": "LOW", "rate_m_per_year": 0.2, "confidence_score": 0.52, "confidence_band": "MEDIUM"},
]

SAMPLE_SECTORS = [
    {"sector_name": "Corniche Infill", "n_transects": 50, "median_rate": -0.2, "mean_rate": -0.3, "n_high_risk": 4},
    {"sector_name": "Eastern Harbour", "n_transects": 18, "median_rate": 0.1, "mean_rate": 0.0, "n_high_risk": 1},
    {"sector_name": "Montaza Bay", "n_transects": 77, "median_rate": 0.9, "mean_rate": 1.4, "n_high_risk": 6},
]

def distance_m(lat1, lon1, lat2, lon2):
    lat1, lon1, lat2, lon2 = map(radians, (lat1, lon1, lat2, lon2))
    a = sin((lat2 - lat1) / 2) ** 2 + cos(lat1) * cos(lat2) * sin((lon2 - lon1) / 2) ** 2
    return 6371000 * 2 * asin(sqrt(a))


class SampleRepository:
    def nearest_transect(self, lat, lon):
        best = None
        best_distance = None
        for t in SAMPLE_TRANSECTS:
            d = distance_m(lat, lon, t["lat"], t["lon"])
            if best is None or d < best_distance:
                best = t
                best_distance = d
        result = dict(best)
        result["distance_m"] = best_distance
        return result
        
    def sector_summary(self, sector=None):
        rows = []
        for s in SAMPLE_SECTORS:
            if sector is None or s["sector_name"].lower() == sector.lower():
                rows.append(s)
        return rows

def to_plain(row):
    result = {}
    for key, value in dict(row).items():
        if isinstance(value, Decimal):
            value = float(value)
        result[key] = value
    return result


class PostgisRepository:
    def __init__(self):
        url = URL.create(
            "postgresql+psycopg2",
            username=os.getenv("PG_USER", "shoreline_user"),
            password=os.environ["PG_PASSWORD"],
            host=os.getenv("PG_HOST", "localhost"),
            port=int(os.getenv("PG_PORT", "5432")),
            database=os.getenv("PG_DB", "shoreline_db"),
        )
        self.engine = create_engine(url, pool_pre_ping=True)

    def nearest_transect(self, lat, lon):
        sql = text("""
            SELECT transect_id, sector_name, rate_m_per_year, risk_class,
                   confidence_score, confidence_band,
                   ST_Distance(
                       ST_SetSRID(ST_MakePoint(marker_lon, marker_lat), 4326)::geography,
                       ST_SetSRID(ST_MakePoint(:lon, :lat), 4326)::geography) AS distance_m
            FROM shoreline.v_transect_map
            ORDER BY distance_m
            LIMIT 1
        """)
        try:
            with self.engine.connect() as conn:
                row = conn.execute(sql, {"lat": lat, "lon": lon}).mappings().first()
        except SQLAlchemyError as error:
            raise DatabaseError(str(error))
        return to_plain(row) if row else None

    def sector_summary(self, sector=None):
        sql = "SELECT * FROM shoreline.v_sector_risk"
        params = {}
        if sector:
            sql += " WHERE lower(sector_name) = lower(:sector)"
            params["sector"] = sector
        sql += " ORDER BY sector_name"
        try:
            with self.engine.connect() as conn:
                rows = conn.execute(text(sql), params).mappings().all()
        except SQLAlchemyError as error:
            raise DatabaseError(str(error))
        return [to_plain(r) for r in rows]