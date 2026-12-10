import os

import pytest
from sqlalchemy import text

pytestmark = pytest.mark.skipif(
    not os.getenv("PG_PASSWORD"),
    reason="needs the real database (set PG_PASSWORD)",
)

from app import app
from repository import PostgisRepository


@pytest.fixture
def client():
    return app.test_client()


@pytest.fixture
def engine():
    return PostgisRepository().engine


def test_risk_matches_the_database(client, engine):
    with engine.connect() as conn:
        row = conn.execute(text(
            "SELECT transect_id, sector_name, risk_class, marker_lat, marker_lon "
            "FROM shoreline.v_transect_map ORDER BY transect_id LIMIT 1")).mappings().one()
    response = client.get(f"/api/risk?lat={row['marker_lat']}&lon={row['marker_lon']}")
    body = response.get_json()
    assert response.status_code == 200
    assert body["transect_id"] == row["transect_id"]
    assert body["sector"] == row["sector_name"]
    assert body["risk_class"] == row["risk_class"]
    assert body["distance_m"] < 5


def test_risk_far_from_coast(client):
    response = client.get("/api/risk?lat=30.04&lon=31.24")
    assert response.status_code == 404


def test_erosion_totals_match_the_database(client, engine):
    with engine.connect() as conn:
        total = conn.execute(text("SELECT count(*) FROM shoreline.v_transect_map")).scalar()
    sectors = client.get("/api/erosion").get_json()["sectors"]
    assert len(sectors) == 3
    assert sum(s["n_transects"] for s in sectors) == total


def test_erosion_one_sector(client):
    first = client.get("/api/erosion").get_json()["sectors"][0]
    sectors = client.get("/api/erosion?sector=" + first["sector_name"]).get_json()["sectors"]
    assert len(sectors) == 1
    assert sectors[0]["n_transects"] == first["n_transects"]