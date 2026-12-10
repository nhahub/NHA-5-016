import math
import os
from flask import Flask, jsonify, request

from repository import DatabaseError, PostgisRepository, SampleRepository

MAX_DISTANCE_M = 500

app = Flask(__name__)

if os.getenv("PG_PASSWORD"):
    repo = PostgisRepository()
else:
    repo = SampleRepository()

@app.errorhandler(DatabaseError)
def database_down(error):
    return jsonify(error="the database is not available, try again later"), 503


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.get("/api/risk")
def risk():
    try:
        lat = float(request.args["lat"])
        lon = float(request.args["lon"])
    except (KeyError, ValueError):
        return jsonify(error="lat and lon are required and must be numbers"), 400
    if not (math.isfinite(lat) and math.isfinite(lon) and -90 <= lat <= 90 and -180 <= lon <= 180):
        return jsonify(error="coordinates out of range (lat -90..90, lon -180..180)"), 400
    row = repo.nearest_transect(lat, lon)
    if row is None or row["distance_m"] > MAX_DISTANCE_M:
        return jsonify(error="location is outside the study area"), 404

    return jsonify(
        transect_id=row["transect_id"],
        sector=row["sector_name"],
        risk_class=row["risk_class"],
        rate_m_per_year=row["rate_m_per_year"],
        confidence_score=row["confidence_score"],
        confidence_band=row["confidence_band"],
        distance_m=round(row["distance_m"], 1),
    )


@app.get("/api/erosion")
def erosion():
    sector = request.args.get("sector")
    rows = repo.sector_summary(sector)
    if sector and not rows:
        return jsonify(error="unknown sector: " + sector), 404
    return jsonify(sectors=rows)