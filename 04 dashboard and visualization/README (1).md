# Dashboard

**Owner:** Nourhan Fathy. Streamlit + Folium dashboard: map, year slider, risk markers, KPI cards, GeoJSON export.
Works with the five-year database (2018, 2020, 2022, 2024, 2026; 157 transects, 142 assessed).
Put this folder inside the project as `dashboard/`, next to `extraction/` and `database/`.

## Run

```powershell
pip install -r requirements.txt
$env:PG_PASSWORD = "the database password"     # user shoreline_user, database shoreline_db, localhost:5432 are the defaults
python -m streamlit run app.py --server.headless true
```
Open http://localhost:8501. The first run creates `.streamlit/config.toml` (colour theme) if it is missing; stop with Ctrl+C and run again.
Or give one URL: `$env:PG_URL = "postgresql+psycopg2://shoreline_user:PASSWORD@localhost:5432/shoreline_db"`.
Never write the password in a file or commit it. `DATA_SOURCE=mock` shows random sample data (design work only).

## What it reads

| From | Used for |
|---|---|
| `v_transect_risk` joined with `v_transect_map` | one row per assessed transect: rate, risk, confidence and its six parts, review flag, marker position, line |
| `sectors`, `shoreline_segments` | sector outlines and the shoreline of each year |
| `transect_observations` | which years the rates use (the year slider offers only these five) |

## Files

| File | Job |
|---|---|
| `app.py` | the screens |
| `data_access.py` | the only file that knows the data source |
| `mock_data.py` | sample data |

## Risk markers

One marker per assessed transect, at the middle of its 1000 m line, coloured by Risk Class. Faded and smaller = low confidence.
Rates use all five study years, so markers do not change with the year slider.
