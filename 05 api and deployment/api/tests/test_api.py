import app as app_module
from app import app
from repository import DatabaseError

def test_health():
    client = app.test_client()
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_risk_valid_request():
    client = app.test_client()
    response = client.get("/api/risk?lat=31.21053&lon=29.90844")
    body = response.get_json()
    assert response.status_code == 200
    assert body["transect_id"] == 3
    assert body["risk_class"] == "VERY_HIGH"
    assert body["distance_m"] == 0


def test_risk_picks_the_nearest_transect():
    client = app.test_client()
    response = client.get("/api/risk?lat=31.2106&lon=29.9075")
    body = response.get_json()
    assert response.status_code == 200
    assert body["transect_id"] == 2


def test_risk_far_from_coast():
    client = app.test_client()
    response = client.get("/api/risk?lat=30.04&lon=31.24")
    assert response.status_code == 404


def test_risk_missing_parameters():
    client = app.test_client()
    response = client.get("/api/risk")
    assert response.status_code == 400


def test_risk_not_a_number():
    client = app.test_client()
    response = client.get("/api/risk?lat=abc&lon=29.9")
    assert response.status_code == 400


def test_erosion_all_sectors():
    client = app.test_client()
    response = client.get("/api/erosion")
    assert response.status_code == 200
    assert len(response.get_json()["sectors"]) == 3


def test_erosion_one_sector_ignores_capital_letters():
    client = app.test_client()
    response = client.get("/api/erosion?sector=montaza bay")
    sectors = response.get_json()["sectors"]
    assert len(sectors) == 1
    assert sectors[0]["sector_name"] == "Montaza Bay"


def test_erosion_unknown_sector():
    client = app.test_client()
    response = client.get("/api/erosion?sector=Nowhere")
    assert response.status_code == 404


class BrokenRepository:
    def nearest_transect(self, lat, lon):
        raise DatabaseError("connection refused")

    def sector_summary(self, sector=None):
        raise DatabaseError("connection refused")


def test_risk_when_database_is_down(monkeypatch):
    monkeypatch.setattr(app_module, "repo", BrokenRepository())
    client = app.test_client()
    response = client.get("/api/risk?lat=31.2&lon=29.9")
    assert response.status_code == 503
    assert "error" in response.get_json()


def test_erosion_when_database_is_down(monkeypatch):
    monkeypatch.setattr(app_module, "repo", BrokenRepository())
    client = app.test_client()
    response = client.get("/api/erosion")
    assert response.status_code == 503

def test_risk_not_finite_number():
    client = app.test_client()
    assert client.get("/api/risk?lat=nan&lon=29.9").status_code == 400
    assert client.get("/api/risk?lat=inf&lon=29.9").status_code == 400


def test_risk_coordinates_out_of_range():
    client = app.test_client()
    assert client.get("/api/risk?lat=200&lon=29.9").status_code == 400
    assert client.get("/api/risk?lat=-91&lon=29.9").status_code == 400
    assert client.get("/api/risk?lat=31.2&lon=181").status_code == 400