import json
import math
from pathlib import Path

import altair as alt
import folium
import pandas as pd
import streamlit as st
from streamlit_folium import st_folium

import data_access as da

CONFIG = """[theme]
base = "light"
primaryColor = "#0e7490"
backgroundColor = "#e9eff5"
secondaryBackgroundColor = "#dbe5ee"
textColor = "#0f172a"
font = "sans serif"
"""
_cfg = Path(".streamlit/config.toml")
_new_cfg = not _cfg.exists()
if _new_cfg:
    _cfg.parent.mkdir(exist_ok=True)
    _cfg.write_text(CONFIG)

st.set_page_config(page_title="Alexandria Shoreline", page_icon="🌊", layout="wide", initial_sidebar_state="collapsed")

ORDER = ["VERY_LOW", "LOW", "MODERATE", "HIGH", "VERY_HIGH"]
COLOR = {"VERY_LOW": "#0e9f6e", "LOW": "#84cc16", "MODERATE": "#eab308", "HIGH": "#f97316", "VERY_HIGH": "#dc2626"}
LABEL = {"VERY_LOW": "Very low", "LOW": "Low", "MODERATE": "Moderate", "HIGH": "High", "VERY_HIGH": "Very high"}
BANDS = ["LOW", "MEDIUM", "HIGH"]
ALT_YEARS = {2024, 2025, 2026}
TEAL = "#0e7490"  # accent
NAVY = "#0b2545"
SAT_URL = "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"

st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap');
html,body,[class*="css"]{font-family:'Segoe UI',Inter,sans-serif}
[data-testid="stHeader"],footer,#MainMenu{display:none}
.stApp{background:#e9eff5;color:#0f172a}
.block-container{padding:0 1.5rem 2rem;max-width:1500px}
.top{background:#0b2545;border-bottom:4px solid #22d3ee;margin:0 -1.5rem 18px;padding:16px 1.5rem;display:flex;justify-content:space-between;align-items:center}
.tt{color:#fff;font-size:24px;font-weight:700}.top small{color:#cfe3ef;font-size:13px}
.tag{background:#b91c1c;color:#fff;border-radius:4px;padding:6px 12px;font-size:12px;font-weight:700;letter-spacing:.06em}
[class*="st-key-card"]{background:#fff;border:1px solid #b8c6d6;border-radius:10px;padding:16px 18px;box-shadow:0 1px 3px rgba(15,23,42,.12)}
.ct{font-size:16px;font-weight:700;color:#0b2545}.cs{font-size:13px;color:#475569;margin:2px 0 10px}
.kpi{background:#fff;border:1px solid #b8c6d6;border-top:5px solid var(--c);border-radius:10px;padding:14px 18px;box-shadow:0 1px 3px rgba(15,23,42,.12)}
.kpi span{font-size:13px;font-weight:700;color:#334155}.kpi b{display:block;font-size:36px;line-height:1.15;color:#0b2545}
.kpi i{display:block;font-size:12.5px;color:#475569;font-style:normal}
.lg{display:inline-flex;align-items:center;gap:5px;margin-right:12px;font-size:12.5px;color:#0f172a}.lg i{width:11px;height:11px;border-radius:50%}
.note{font-size:12.5px;color:#475569;margin-top:4px}
label p,[data-testid="stWidgetLabel"] p{color:#0f172a!important;font-weight:700!important;font-size:13px!important}
[data-testid="stSliderThumbValue"]{color:#0e7490!important;font-weight:700}
.stTabs [data-baseweb="tab-list"]{gap:12px;border-bottom:1px solid #b8c6d6}
.stTabs [data-baseweb="tab"] p{color:#334155!important;font-size:16px!important;font-weight:600!important}
.stTabs [aria-selected="true"] p{color:#0e7490!important;font-weight:700!important}
[data-baseweb="tab-highlight"]{background:#0e7490!important;height:3px!important}
table.t{border-collapse:collapse;width:100%;font-size:13px;color:#0f172a}.t th{text-align:left;font-size:12px;color:#475569;padding:6px;border-bottom:2px solid #b8c6d6}
.t td{padding:8px 6px;border-bottom:1px solid #e2e8f0}
</style>""", unsafe_allow_html=True)

if _new_cfg:
    st.info("Colour theme file created. Stop the app (Ctrl+C) and run it again to apply it.")

try:
    sectors, years, tr = da.load_sectors(), da.load_years(), da.load_transects()
except Exception as exc:
    st.error(f"Could not load the data: {exc}. Check the connection and reload the page.")
    st.stop()

st.markdown('<div class="top"><div><div class="tt">Alexandria shoreline change</div>'
            f'<small>Sentinel-2 imagery · 2018–2026 · three coastal sectors · Data: {da.source_label()}</small></div></div>',
            unsafe_allow_html=True)
if da.SOURCE == "mock":
    st.warning("These are SAMPLE numbers for design work. Do not use them as results.")

# ---------- slicers (no selection = everything, like Power BI) ----------
names = [f["properties"]["sector_name"] for f in sectors["features"]]
note_col, pop_col = st.columns([8.5, 1.5])
note_col.markdown('<div class="note" style="margin:0">Risk shows how big the change is; confidence shows how much to trust it. '
                  'Rates use the five study years (2018, 2020, 2022, 2024, 2026), so markers do not change with the year slider.</div>', unsafe_allow_html=True)
with pop_col.popover("ⓘ Provisional results"):
    st.markdown("""**What does provisional mean?**

- Shorelines come from 10 m satellite images and are **not checked against survey data**.
- A rate is an apparent trend, not a measured fact.
- After correction for many tests, no transect has a statistically significant trend, so none reaches high confidence.
- A high-risk transect is a place to check, not a finding.
- 2024, 2025 and 2026 come from alternative scenes and may not compare fully with 2018–2023.

Numbers can change after validation.""")

with st.container(key="card_filters"):
    r1 = st.columns([4.4, 4.8, 2.8], gap="large")
    chosen = r1[0].pills("Sector", names, selection_mode="multi", default=names) or names
    risks = r1[1].pills("Risk class", ORDER, selection_mode="multi", default=ORDER, format_func=LABEL.get) or ORDER
    bands = r1[2].pills("Confidence", BANDS, selection_mode="multi", default=BANDS, format_func=str.title) or BANDS
    r2 = st.columns([4.4, 2.4, 2.4, 2.8], gap="large", vertical_alignment="bottom")
    year = r2[0].select_slider("Shoreline year", options=years, value=years[-1])
    compare = r2[1].toggle(f"Compare with {years[0]}", value=False)
    show_markers = r2[2].toggle("Transect markers", value=True)
st.write("")

flt = tr[tr.sector_name.isin(chosen) & tr.risk_class.isin(risks) & tr.confidence_band.isin(bands)]
n = len(flt)
hi = flt[flt.risk_class.isin(["HIGH", "VERY_HIGH"])]
trusted = hi[hi.confidence_band.isin(["MEDIUM", "HIGH"])]
pct = f"{100 * len(hi) / n:.0f}% of transects" if n else "–"
kpis = [("Transects", n, f"in {flt.sector_name.nunique()} sector(s)", TEAL),
        ("Median rate", f"{flt.rate_m_per_year.median():+.2f}" if n else "–", "metres per year · positive = seaward", TEAL),
        ("High or very high risk", len(hi), pct, COLOR["HIGH"]),
        ("…with medium+ confidence", len(trusted), "places to check first", COLOR["VERY_HIGH"]),
        ("Flagged for review", int(flt.review_flag.notna().sum()), "kept in the results, look again", TEAL)]
for col, (lbl, val, sub, c) in zip(st.columns(5), kpis):
    col.markdown(f'<div class="kpi" style="--c:{c}"><span>{lbl}</span><b>{val}</b><i>{sub}</i></div>', unsafe_allow_html=True)
st.write("")

legend = "".join(f'<span class="lg"><i style="background:{COLOR[k]}"></i>{LABEL[k]}</span>' for k in ORDER)


def style(ch, h):
    return (ch.properties(height=h, width="container", background="transparent")
            .configure_axis(labelFontSize=11, titleFontSize=12, labelColor="#334155", titleColor="#334155", gridColor="#e2e8f0", domain=False, tickColor="#e2e8f0")
            .configure_view(stroke=None))


scale = alt.Scale(domain=ORDER, range=[COLOR[k] for k in ORDER])


def _coords(g):
    t, c = g["type"], g["coordinates"]
    if t == "Point":
        yield c
    elif t == "LineString":
        yield from c
    elif t == "MultiLineString":
        for part in c:
            yield from part
    elif t == "Polygon":
        for ring in c:
            yield from ring
    elif t == "MultiPolygon":
        for poly in c:
            for ring in poly:
                yield from ring


def _bounds(fc):
    p = [q for ft in fc["features"] for q in _coords(ft["geometry"])]
    return [[min(q[1] for q in p), min(q[0] for q in p)], [max(q[1] for q in p), max(q[0] for q in p)]] if p else None


def _only(fc):
    return {"type": "FeatureCollection", "features": [x for x in fc["features"] if x["properties"]["sector_name"] in chosen]}


def _clean(v):
    v = v.item() if hasattr(v, "item") else v
    return None if isinstance(v, float) and v != v else v


def _popup(r):
    return (f"<b>Transect {r.transect_code}</b> · {r.sector_name}<br>Rate: {r.rate_m_per_year:+.2f} m/yr<br>"
            f"Risk: {LABEL[r.risk_class]}<br>Confidence: {r.confidence_score:.2f} ({r.confidence_band.title()})<br>"
            f"R²: {r.r_squared:.2f} · Years: {int(r.observed_years)}"
            f"{'<br>' + str(r.reliability_class) if pd.notna(r.reliability_class) else ''}"
            f"<br>End-point rate: {r.epr_m_per_year:+.2f} m/yr"
            f"{'<br>Review: ' + str(r.review_flag).replace(';', ', ') if pd.notna(r.review_flag) else ''}")


t_over, t_rel, t_data, t_about = st.tabs(["Overview", "Risk and confidence", "Data and export", "About the data"])

# ================= Overview =================
with t_over:
    left, right = st.columns([6.2, 3.8])
    shore = _only(da.load_shorelines(year))
    with left, st.container(key="card_map"):
        st.markdown(f'<div class="ct">Shoreline and risk map</div><div class="cs">Shoreline of {year}'
                    f'{" against " + str(years[0]) if compare and year != years[0] else ""}</div>{legend}'
                    '<span class="lg"><i style="background:transparent;border:1px solid #475569"></i>Faded = low confidence</span>',
                    unsafe_allow_html=True)
        _b0 = _bounds(shore) or _bounds(sectors)
        if _b0:
            _span = max(_b0[1][1] - _b0[0][1], (_b0[1][0] - _b0[0][0]) * 1.6, 1e-4)
            _zoom = max(1, min(16, int(math.log2(360 * 3 / _span)) - 1))
            m = folium.Map(location=[(_b0[0][0] + _b0[1][0]) / 2, (_b0[0][1] + _b0[1][1]) / 2], zoom_start=_zoom,
                           tiles="OpenStreetMap", name="Street map", control_scale=True)
        else:
            m = folium.Map(tiles="OpenStreetMap", name="Street map", control_scale=True)
        folium.TileLayer(tiles=SAT_URL, attr="Esri, Maxar, Earthstar Geographics", name="Satellite", show=False).add_to(m)
        folium.GeoJson(_only(sectors), name="Sectors", style_function=lambda x: {"color": TEAL, "weight": 1.5, "fillOpacity": 0.05, "dashArray": "5 5"},
                       tooltip=folium.GeoJsonTooltip(["sector_name"], labels=False)).add_to(m)
        if compare and year != years[0]:
            folium.GeoJson(_only(da.load_shorelines(years[0])), name=f"Shoreline {years[0]}", style_function=lambda x: {"color": "#475569", "weight": 2.5, "dashArray": "6 5"},
                           tooltip=f"Shoreline {years[0]}").add_to(m)
        folium.GeoJson(shore, control=False, style_function=lambda x: {"color": "#ffffff", "weight": 8, "opacity": 0.9}).add_to(m)
        folium.GeoJson(shore, name=f"Shoreline {year}", style_function=lambda x: {"color": NAVY, "weight": 4},
                       tooltip=folium.GeoJsonTooltip(["sector_name", "obs_year", "dataset_source"], aliases=["Sector", "Year", "Scene"])).add_to(m)
        if show_markers and n:
            pos = flt.dropna(subset=["lat", "lon"])
            if len(pos):
                for r in pos.itertuples():
                    ok = r.confidence_band in ("MEDIUM", "HIGH")
                    folium.CircleMarker([r.lat, r.lon], radius=7 if ok else 5, color="#ffffff", weight=1.5, fill=True,
                                        fill_color=COLOR[r.risk_class], fill_opacity=0.95 if ok else 0.4,
                                        popup=folium.Popup(_popup(r), max_width=260)).add_to(m)
            else:
                st.info("The database has no transect locations yet, so the map shows one marker per sector.")
                for ft in _only(sectors)["features"]:
                    nm = ft["properties"]["sector_name"]
                    sub = flt[flt.sector_name == nm]
                    lines = [g for g in shore["features"] if g["properties"]["sector_name"] == nm]
                    b = _bounds({"features": lines or [ft]})
                    if sub.empty or not b:
                        continue
                    worst = max(sub.risk_class, key=ORDER.index)
                    cnt = sub.risk_class.value_counts()
                    html = f"<b>{nm}</b><br>" + "<br>".join(f"{LABEL[k]}: {cnt.get(k, 0)}" for k in ORDER[::-1])
                    folium.CircleMarker([(b[0][0] + b[1][0]) / 2, (b[0][1] + b[1][1]) / 2], radius=12, color="#ffffff", weight=2, fill=True,
                                        fill_color=COLOR[worst], fill_opacity=0.85, popup=folium.Popup(html, max_width=220)).add_to(m)
        folium.LayerControl(collapsed=True).add_to(m)
        b = _bounds(shore) or _bounds(sectors)
        if b:
            m.fit_bounds(b)
        st_folium(m, height=470, use_container_width=True, returned_objects=[])
        if year in ALT_YEARS:
            st.markdown(f'<div class="note">{year} comes from an alternative scene, so it may not be fully comparable with 2018–2023.</div>',
                        unsafe_allow_html=True)
    with right:
        with st.container(key="card_sectors"):
            st.markdown('<div class="ct">Risk class by sector</div><div class="cs">Number of transects</div>', unsafe_allow_html=True)
            rows = ""
            for s in chosen:
                d = flt[flt.sector_name == s]
                segs = "".join(f'<div title="{LABEL[k]}: {c}" style="width:{100 * c / len(d):.1f}%;background:{COLOR[k]}"></div>'
                               for k in ORDER if (c := int((d.risk_class == k).sum()))) if len(d) else ""
                rows += (f'<div style="display:flex;align-items:center;gap:10px;margin:9px 0"><div style="width:115px;font-size:13px">{s}</div>'
                         f'<div style="flex:1;display:flex;height:20px;border-radius:3px;overflow:hidden;background:#e2e8f0">{segs}</div>'
                         f'<div style="width:30px;text-align:right;font-size:13px;font-weight:600">{len(d)}</div></div>')
            st.markdown(rows + f'<div style="margin-top:8px">{legend}</div>', unsafe_allow_html=True)
        st.write("")
        with st.container(key="card_hist"):
            st.markdown('<div class="ct">How fast is the shoreline moving?</div><div class="cs">Transects by rate of change, coloured by risk class</div>',
                        unsafe_allow_html=True)
            if n:
                h = alt.Chart(flt).mark_bar().encode(
                    x=alt.X("rate_m_per_year:Q", bin=alt.Bin(maxbins=24), title="Rate of change (m/yr)"), y=alt.Y("count()", title="Transects"),
                    color=alt.Color("risk_class:N", scale=scale, legend=None), tooltip=["count()"])
                st.altair_chart(style(h, 215))
            else:
                st.info("No transects match these filters. Widen the risk class or confidence filter.")

# ================= Risk and confidence =================
with t_rel:
    a, b2 = st.columns([5.5, 4.5])
    with a, st.container(key="card_scatter"):
        st.markdown('<div class="ct">Which results can we trust?</div><div class="cs">Each dot is a transect. Retreating transects (left) '
                    'with high confidence (top) are the ones to act on.</div>', unsafe_allow_html=True)
        if n:
            sc = alt.Chart(flt).mark_circle().encode(
                x=alt.X("rate_m_per_year:Q", title="Rate of change (m/yr)"),
                y=alt.Y("confidence_score:Q", title="Confidence score", scale=alt.Scale(domain=[0, 1])),
                color=alt.Color("risk_class:N", scale=scale, legend=None),
                size=alt.Size("confidence_band:N", scale=alt.Scale(domain=BANDS, range=[40, 90, 160]), legend=None),
                opacity=alt.condition(alt.datum.confidence_band == "LOW", alt.value(0.35), alt.value(0.9)),
                tooltip=["transect_code", "sector_name", "rate_m_per_year", "risk_class", "confidence_score", "confidence_band"])
            st.altair_chart(style(sc, 400))
            st.markdown(f'<div style="margin-top:6px">{legend}</div>', unsafe_allow_html=True)
    with b2, st.container(key="card_top"):
        st.markdown('<div class="ct">Ten fastest-retreating transects</div><div class="cs">Lowest rate first, with confidence</div>',
                    unsafe_allow_html=True)
        body = ""
        for r in flt.sort_values("rate_m_per_year").head(10).itertuples():
            body += (f'<tr><td><b>{r.transect_code}</b></td><td>{r.sector_name}</td><td>{r.rate_m_per_year:+.2f}</td>'
                     f'<td><span class="lg"><i style="background:{COLOR[r.risk_class]}"></i>{LABEL[r.risk_class]}</span></td>'
                     f'<td><div style="display:flex;align-items:center;gap:6px"><div style="width:60px;height:8px;background:#e2e8f0;border-radius:4px">'
                     f'<div style="width:{100 * r.confidence_score:.0f}%;height:8px;background:{TEAL};border-radius:4px"></div></div>'
                     f'{r.confidence_score:.2f}</div></td></tr>')
        st.markdown('<table class="t"><tr><th>Code</th><th>Sector</th><th>m/yr</th><th>Risk</th><th>Confidence</th></tr>' + body + "</table>",
                    unsafe_allow_html=True)

with t_rel:
    st.write("")
    with st.container(key="card_why"):
        st.markdown('<div class="ct">Why this confidence score?</div><div class="cs">Six parts, each from 0 (no support) to 1 (full support). '
                    'Pick a transect.</div>', unsafe_allow_html=True)
        if n:
            codes = dict(zip(flt.transect_id, flt.transect_code))
            tid = st.selectbox("Transect", flt.sort_values("rate_m_per_year").transect_id.tolist(), format_func=lambda i: codes[i])
            r = flt[flt.transect_id == tid].iloc[0]
            parts = [("Statistical evidence", "part_statistical"), ("Line fit (R²)", "part_fit"), ("Years observed", "part_years"),
                     ("Stable without 2024", "part_stability"), ("Shoreline quality of the sector", "part_geometry"),
                     ("Agreement with Landsat 9", "part_validation")]
            bars = "".join(
                f'<div style="display:flex;align-items:center;gap:10px;margin:7px 0"><div style="width:230px;font-size:13px">{lbl}</div>'
                f'<div style="flex:1;height:14px;background:#e2e8f0;border-radius:7px"><div style="width:{100 * float(r[col]):.0f}%;height:14px;'
                f'background:{TEAL};border-radius:7px"></div></div><div style="width:40px;text-align:right;font-size:13px;font-weight:600">'
                f'{float(r[col]):.2f}</div></div>' for lbl, col in parts)
            st.markdown(f'<div style="font-size:14px;margin-bottom:4px"><b>Score {r.confidence_score:.2f}</b> · {r.confidence_band.title()} confidence · '
                        f'{LABEL[r.risk_class]} risk · {r.rate_m_per_year:+.2f} m/yr</div>{bars}', unsafe_allow_html=True)

# ================= Data and export =================
with t_data:
    with st.container(key="card_data"):
        e = st.columns(4)
        e[0].download_button(f"Shoreline {year} (GeoJSON)", json.dumps(shore), f"shoreline_{year}.geojson", "application/geo+json")
        pts = flt.dropna(subset=["lat", "lon"])
        if len(pts):
            gj = {"type": "FeatureCollection", "features": [
                {"type": "Feature", "geometry": {"type": "Point", "coordinates": [r["lon"], r["lat"]]},
                 "properties": {k: _clean(v) for k, v in r.items() if k not in ("lat", "lon", "line_geojson")}}
                for _, r in pts.iterrows()]}
            e[1].download_button("Transects (GeoJSON)", json.dumps(gj), "transects.geojson", "application/geo+json")
        else:
            e[1].caption("Transect GeoJSON needs transect locations, which the database does not have yet.")
        e[2].download_button("Transects (CSV)", flt.drop(columns=["lat", "lon", "line_geojson"], errors="ignore").to_csv(index=False), "transects.csv", "text/csv")
        ln = flt.dropna(subset=["line_geojson"])
        if len(ln):
            e[3].download_button("Transect lines (GeoJSON)", json.dumps({"type": "FeatureCollection", "features": [
                {"type": "Feature", "geometry": json.loads(r.line_geojson),
                 "properties": {"transect_code": r.transect_code, "risk_class": r.risk_class,
                                "rate_m_per_year": float(r.rate_m_per_year), "confidence_score": float(r.confidence_score)}}
                for r in ln.itertuples()]}), "transect_lines.geojson", "application/geo+json")
        st.write("")
        cols = ["transect_code", "sector_name", "rate_m_per_year", "epr_m_per_year", "risk_class", "confidence_score", "confidence_band",
                "r_squared", "adjusted_p_value", "observed_years", "trend", "review_flag"]
        st.dataframe(flt[cols].sort_values("rate_m_per_year"), hide_index=True)

# ================= About =================
with t_about:
    with st.container(key="card_about"):
        st.markdown("""
**Risk class** uses the rate of shoreline change (metres per year): very low above +2, low +1 to +2, moderate −1 to +1,
high −2 to −1, very high below −2. Positive means the shoreline moved seaward. The trend label uses the same limits:
Accretion above +1, Stable from −1 to +1, Erosion below −1.

**Rate.** The main rate is the least-squares slope of the shoreline position over the five study years (2018, 2020, 2022,
2024 and 2026). The end-point rate, (2026 − 2018) / 8, is shown next to it for comparison.

**Confidence** (0 to 1) combines six parts: statistical evidence, fit of the line, years observed (out of five), stability
without the 2024 scene, line quality of the sector and Landsat 9 agreement. *High* needs a significant trend.

**Transects.** 157 transects were drawn every 100 m; the 142 that could be assessed get a rate, a risk class and a confidence
score. The other 15 are kept in the database with the reason they were left out. Codes run from T0001 to T0157.

**Review flags.** A flagged transect stays in the results. SUSPECT_2024 means the 2024 line looks displaced,
ORIENTATION_REVIEWED means the team recovered the side of the line that is land, and LARGE_CHANGE means a net shift of 35 m or
more between 2018 and 2026.

**Limits.** Five points per transect leave little statistical power: after correction for many tests no transect has a
significant trend, so none reaches high confidence. A Sentinel-2 pixel is 10 m, so a one-pixel shift over eight years equals
1.25 m per year, more than the ±1 m per year class limit; sector results are more reliable than single transects.
Reclamation, breakwaters and piers can look like erosion or accretion. Landsat 9 was compared for 2026 only.
High-risk transects are places to check, not findings.
""")
