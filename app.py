import streamlit as st
import folium
import pandas as pd
import requests
import json
import time
import numpy as np
import plotly.express as px
from streamlit_folium import st_folium

# =============================================================================
# PAGE CONFIG: streamlit run app.py
# =============================================================================

st.set_page_config(
    page_title="Global Health Resources",
    page_icon="🏥",
    layout="wide"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display&family=DM+Sans:wght@300;400;500&display=swap');

html, body, [data-testid="stAppViewContainer"] {
    background-color: #f0f4f8;
    font-family: 'DM Sans', sans-serif;
}
#MainMenu { visibility: hidden; }
footer    { visibility: hidden; }
header    { visibility: hidden; }

/* ── Map card ── */
.map-card {
    background: white;
    border-radius: 14px;
    border: 1px solid #e0e8e3;
    padding: 16px 16px 12px;
    box-shadow: 0 2px 8px rgba(26,122,74,0.06);
}

/* ── Map legend ── */
.legend-bar {
    display: flex;
    align-items: center;
    gap: 20px;
    flex-wrap: wrap;
    padding: 10px 4px 2px;
}
.legend-item {
    display: flex;
    align-items: center;
    gap: 7px;
    font-size: 13px;
    color: #444;
    font-family: 'DM Sans', sans-serif;
}
.legend-swatch {
    width: 14px;
    height: 14px;
    border-radius: 4px;
    flex-shrink: 0;
}
.legend-divider {
    width: 1px;
    height: 16px;
    background: #ddd;
}
.legend-year {
    margin-left: auto;
    font-size: 12px;
    color: #999;
    font-family: 'DM Sans', sans-serif;
}

/* ── Spotlight cards ── */
.spotlight-section {
    margin-top: 32px;
}
.spotlight-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 14px;
    margin-top: 16px;
}
.spotlight-card {
    background: white;
    border-radius: 12px;
    border: 1px solid #e0e8e3;
    padding: 16px 18px;
    position: relative;
    overflow: hidden;
}
.spotlight-card-best {
    border-left: 4px solid #1a7a4a;
}
.spotlight-card-worst {
    border-left: 4px solid #e74c3c;
}
.spotlight-badge {
    font-size: 10px;
    font-weight: 500;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    padding: 3px 8px;
    border-radius: 20px;
    display: inline-block;
    margin-bottom: 8px;
}
.badge-best  { background: #eaf3de; color: #1a7a4a; }
.badge-worst { background: #fdecea; color: #e74c3c; }
.spotlight-indicator {
    font-size: 11px;
    color: #999;
    margin: 0 0 4px;
    letter-spacing: 0.05em;
}
.spotlight-country {
    font-family: 'DM Serif Display', serif;
    font-size: 18px;
    color: #1a1a2e;
    margin: 0 0 4px;
    line-height: 1.2;
}
.spotlight-value {
    font-size: 22px;
    font-weight: 500;
    color: #1a7a4a;
    margin: 0 0 6px;
    line-height: 1;
}
.spotlight-value-worst {
    color: #e74c3c;
}
.spotlight-desc {
    font-size: 12px;
    color: #888;
    line-height: 1.5;
    margin: 0;
}

/* ── Spotlight cards ── */
.spotlight-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 14px;
    margin-top: 16px;
}
.spotlight-card {
    background: white;
    border-radius: 12px;
    padding: 16px 18px;
}
.spotlight-card-best  { border-left: 4px solid #1a7a4a; border-top:1px solid #e0e8e3; border-right:1px solid #e0e8e3; border-bottom:1px solid #e0e8e3; }
.spotlight-card-worst { border-left: 4px solid #e74c3c; border-top:1px solid #e0e8e3; border-right:1px solid #e0e8e3; border-bottom:1px solid #e0e8e3; }
.spotlight-badge { font-size:10px; font-weight:500; letter-spacing:0.1em; text-transform:uppercase; padding:3px 8px; border-radius:20px; display:inline-block; margin-bottom:8px; }
.badge-best  { background:#eaf3de; color:#1a7a4a; }
.badge-worst { background:#fdecea; color:#e74c3c; }
.spotlight-indicator { font-size:11px; color:#999; margin:0 0 4px; }
.spotlight-country { font-family:'DM Serif Display',serif; font-size:17px; color:#1a1a2e; margin:0 0 4px; line-height:1.2; }
.spotlight-value { font-size:20px; font-weight:500; margin:0 0 6px; line-height:1; }
.spotlight-value-best  { color:#1a7a4a; }
.spotlight-value-worst { color:#e74c3c; }
.spotlight-desc { font-size:12px; color:#888; line-height:1.5; margin:0; }

/* ── Nav cards ── */
.nav-card {
    display: flex;
    align-items: center;
    gap: 12px;
    background: white;
    border: 1px solid #e0e8e3;
    border-radius: 10px;
    padding: 12px 14px;
    margin-bottom: 8px;
    cursor: pointer;
    transition: border-color 0.15s, box-shadow 0.15s;
}
.nav-card:hover {
    border-color: #1a7a4a;
    box-shadow: 0 2px 8px rgba(26,122,74,0.12);
}
.nav-card-disabled {
    opacity: 0.45;
    cursor: not-allowed;
}
.nav-icon {
    width: 38px;
    height: 38px;
    border-radius: 9px;
    background: #eaf3de;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 18px;
    flex-shrink: 0;
}
.nav-icon-disabled {
    background: #f0f0f0;
}
.nav-text-title {
    font-size: 13px;
    font-weight: 500;
    color: #1a1a2e;
    margin: 0 0 2px;
    line-height: 1.2;
}
.nav-text-desc {
    font-size: 11px;
    color: #888;
    margin: 0;
    line-height: 1.3;
}
</style>
""", unsafe_allow_html=True)

# =============================================================================
# SPLASH SCREEN
# =============================================================================

if "splash_shown" not in st.session_state:
    st.session_state["splash_shown"] = False

if not st.session_state["splash_shown"]:
    splash = st.empty()
    with splash.container():
        st.markdown("""
        <div style="
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            height: 80vh;
            text-align: center;
        ">
            <svg width="72" height="72" viewBox="0 0 24 24" fill="none"
                 stroke="#1a7a4a" stroke-width="1.5" style="margin-bottom: 24px;">
                <circle cx="12" cy="12" r="10"/>
                <line x1="2" y1="12" x2="22" y2="12"/>
                <path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10
                         15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/>
            </svg>
            <p style="font-size: 36px; font-weight: 700; color: #1a1a2e; margin: 0;">
                Global Health Resources Dashboard
            </p>
            <p style="font-size: 16px; color: #555; margin: 12px 0 32px;">
                Explore, analyse and predict the evolution of health system resources
                across 50 countries from 2000 to 2024.
            </p>
            <div style="display: flex; gap: 32px; flex-wrap: wrap; justify-content: center;">
                <div style="display: flex; flex-direction: column; align-items: center; gap: 8px;">
                    <div style="width: 48px; height: 48px; border-radius: 12px; background: #eaf3de;
                                display: flex; align-items: center; justify-content: center;">
                        <svg width="22" height="22" viewBox="0 0 24 24" fill="none"
                             stroke="#1a7a4a" stroke-width="2">
                            <circle cx="12" cy="12" r="10"/>
                            <line x1="2" y1="12" x2="22" y2="12"/>
                            <path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10
                                     15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/>
                        </svg>
                    </div>
                    <span style="font-size: 13px; font-weight: 500; color: #1a1a2e;">Explore map</span>
                </div>
                <div style="display: flex; flex-direction: column; align-items: center; gap: 8px;">
                    <div style="width: 48px; height: 48px; border-radius: 12px; background: #eaf3de;
                                display: flex; align-items: center; justify-content: center;">
                        <svg width="22" height="22" viewBox="0 0 24 24" fill="none"
                             stroke="#1a7a4a" stroke-width="2">
                            <line x1="18" y1="20" x2="18" y2="10"/>
                            <line x1="12" y1="20" x2="12" y2="4"/>
                            <line x1="6" y1="20" x2="6" y2="14"/>
                        </svg>
                    </div>
                    <span style="font-size: 13px; font-weight: 500; color: #1a1a2e;">View dashboard</span>
                </div>
                <div style="display: flex; flex-direction: column; align-items: center; gap: 8px;">
                    <div style="width: 48px; height: 48px; border-radius: 12px; background: #eaf3de;
                                display: flex; align-items: center; justify-content: center;">
                        <svg width="22" height="22" viewBox="0 0 24 24" fill="none"
                             stroke="#1a7a4a" stroke-width="2">
                            <polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/>
                        </svg>
                    </div>
                    <span style="font-size: 13px; font-weight: 500; color: #1a1a2e;">Predict trends</span>
                </div>
                <div style="display: flex; flex-direction: column; align-items: center; gap: 8px;">
                    <div style="width: 48px; height: 48px; border-radius: 12px; background: #eaf3de;
                                display: flex; align-items: center; justify-content: center;">
                        <svg width="22" height="22" viewBox="0 0 24 24" fill="none"
                             stroke="#1a7a4a" stroke-width="2">
                            <path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/>
                            <circle cx="9" cy="7" r="4"/>
                            <path d="M23 21v-2a4 4 0 0 0-3-3.87"/>
                            <path d="M16 3.13a4 4 0 0 1 0 7.75"/>
                        </svg>
                    </div>
                    <span style="font-size: 13px; font-weight: 500; color: #1a1a2e;">Compare countries</span>
                </div>
            </div>
            <p style="font-size: 12px; color: #aaa; margin-top: 48px;">Loading...</p>
        </div>
        """, unsafe_allow_html=True)

    time.sleep(3)
    st.session_state["splash_shown"] = True
    splash.empty()
    st.rerun()

# =============================================================================
# LOAD DATA
# =============================================================================

@st.cache_data
def load_data():
    return pd.read_csv("data/processed/health_resources.csv")

@st.cache_data
def load_geojson():
    url = "https://raw.githubusercontent.com/python-visualization/folium/master/examples/data/world-countries.json"
    response = requests.get(url)
    return response.json()

df = load_data()

if "geojson" not in st.session_state:
    with st.spinner("⏳ Loading map data, please wait..."):
        st.session_state["geojson"] = load_geojson()

geojson   = st.session_state["geojson"]
countries = sorted(df["country_name"].unique().tolist())

# Map GeoJSON country names to CSV country names
# This solves the problem of countries not appearing colored on the map
COUNTRY_NAME_MAPPING = {
    # Old names → Modern names (for old GeoJSON versions)
    "Czech Republic": "Czechia",
    "Russian Federation": "Russia",
    "Republic of Korea": "South Korea",
    "Republic of Moldova": "Moldova",
    "Macedonia": "North Macedonia",
    "The former Yugoslav Republic of Macedonia": "North Macedonia",
    "Korea, Rep.": "South Korea",
    "Korea, Republic of": "South Korea",
    "Türkiye": "Turkey",
    "United Kingdom of Great Britain and Northern Ireland": "United Kingdom",
    
    # Identity mappings (for modern GeoJSON versions that already use modern names)
    "Czechia": "Czechia",
    "North Macedonia": "North Macedonia",
    "Malta": "Malta",
    "Russia": "Russia",
    "Turkey": "Turkey",
    "South Korea": "South Korea",
    "Moldova": "Moldova",
}

if "selected_country" not in st.session_state:
    st.session_state["selected_country"] = "All countries"

INDICATORS = {
    "Physicians per 1,000":     "physicians_per_1000",
    "Hospital beds per 1,000":  "beds_per_1000",
    "Nurses per 1,000":         "nurses_per_1000",
    "Health expenditure (USD)": "health_exp_pc",
}

INDICATOR_UNITS = {
    "physicians_per_1000": "/1k",
    "beds_per_1000":       "/1k",
    "nurses_per_1000":     "/1k",
    "health_exp_pc":       "$",
}

COLOR_AVAILABLE          = "#1a7a4a"
COLOR_AVAILABLE_BORDER   = "#0d4a2a"
COLOR_HIGHLIGHT          = "#4dba7a"
COLOR_SELECTED           = "#f4a020"
COLOR_SELECTED_BORDER    = "#b87010"
COLOR_UNAVAILABLE        = "#d3d3d3"
COLOR_UNAVAILABLE_BORDER = "#aaaaaa"

# =============================================================================
# HEADER
# =============================================================================

st.markdown("""
<div style="
    background: #1a7a4a;
    border-radius: 12px;
    padding: 28px 36px;
    text-align: center;
    margin-bottom: 24px;
">
    <svg width="40" height="40" viewBox="0 0 24 24" fill="none"
         stroke="white" stroke-width="2" style="margin-bottom: 10px;">
        <circle cx="12" cy="12" r="10"/>
        <line x1="2" y1="12" x2="22" y2="12"/>
        <path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10
                 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/>
    </svg>
    <p style="font-size: 28px; font-weight: 700; color: white; margin: 0;">
        Global Health Resources Dashboard
    </p>
    <p style="font-size: 14px; color: rgba(255,255,255,0.75); margin: 8px 0 0;">
        World Bank data — 2000 to 2024
    </p>
</div>
""", unsafe_allow_html=True)

# =============================================================================
# LAYOUT
# =============================================================================

col_filters, col_map = st.columns([1, 3], gap="large")

# ── FILTERS ──────────────────────────────────────────────────────────────────
with col_filters:
    st.subheader("FILTERS")

    country_options = ["All countries"] + countries
    current_index   = country_options.index(st.session_state["selected_country"]) \
                      if st.session_state["selected_country"] in country_options else 0

    selected_country = st.selectbox(
        "Country",
        options=country_options,
        index=current_index,
        key="country_selectbox"
    )
    st.session_state["selected_country"] = selected_country

    st.markdown("")

    # Store year range in session_state for other pages
    if "year_range" not in st.session_state:
        st.session_state["year_range"] = (2024, 2024)

    selected_labels = st.multiselect(
        "Indicators",
        options=list(INDICATORS.keys()),
        default=list(INDICATORS.keys()),
    )
    selected_indicators = {label: INDICATORS[label] for label in selected_labels}

    st.markdown("")

    year_min = int(df["year"].min())
    year_max = int(df["year"].max())

    year_range = st.slider(
        "Year range",
        min_value=year_min,
        max_value=year_max,
        value=(year_max, year_max),
        step=1,
    )
    year_start, year_end = year_range
    st.session_state["year_range"] = year_range

    if year_start == year_end:
        st.caption(f"📅 Selected year: **{year_start}**")
    else:
        st.caption(f"📅 Selected range: **{year_start} – {year_end}**")

    st.markdown("")

    st.markdown("---")
    st.markdown("**Navigate**")

    country_ready = st.session_state["selected_country"] != "All countries"
    country_name  = st.session_state["selected_country"]

    if country_ready:
        st.success(f"✅ Selected: **{country_name}**")
    else:
        st.caption("Select a country to access its dashboard.")

    if st.button("📊 Country Dashboard",
                 use_container_width=True,
                 disabled=not country_ready,
                 key="btn_dashboard",
                 help="Select a country first" if not country_ready else f"Go to {country_name} dashboard"):
        st.switch_page("pages/1_dashboard.py")

    if st.button("🔁 Country Comparator",
                 use_container_width=True,
                 key="btn_comparator"):
        st.switch_page("pages/3_comparator.py")

    if st.button("ℹ️ About the Website",
                 use_container_width=True,
                 key="btn_about"):
        st.switch_page("pages/4_about.py")

    st.markdown("---")
    st.caption("Source of data: World Bank")
    st.caption(f" {len(countries)} countries available")

# =============================================================================
# PREPARE DATA FOR MAP
# =============================================================================

df_range = df[df["year"].between(year_start, year_end)]

agg_cols = list(selected_indicators.values()) if selected_indicators else []
if agg_cols:
    df_agg = df_range.groupby("country_name")[agg_cols].mean().reset_index()
else:
    df_agg = df_range[["country_name"]].drop_duplicates()

value_lookup = {}
for _, row in df_agg.iterrows():
    value_lookup[row["country_name"]] = {
        col: row[col] for col in agg_cols
    }

# Pick first selected indicator for choropleth coloring
choropleth_col = agg_cols[0] if agg_cols else None

# Compute min/max for color scale
if choropleth_col:
    vals = [value_lookup[c].get(choropleth_col) for c in value_lookup
            if value_lookup[c].get(choropleth_col) is not None]
    val_min = float(np.nanmin(vals)) if vals else 0
    val_max = float(np.nanmax(vals)) if vals else 1

def value_to_green(val, vmin, vmax):
    """Map a value to a green hex color: light green (low) → dark green (high)."""
    if vmax == vmin:
        t = 0.5
    else:
        t = (val - vmin) / (vmax - vmin)
    t = max(0.0, min(1.0, t))
    r = int(230 - t * 180)
    g = int(240 - t * 100)
    b = int(220 - t * 160)
    return f"#{r:02x}{g:02x}{b:02x}"

geojson_copy = json.loads(json.dumps(geojson))

for feature in geojson_copy["features"]:
    name_geojson = feature["properties"]["name"]  # Original name from GeoJSON
    # Map to CSV name if different
    name = COUNTRY_NAME_MAPPING.get(name_geojson, name_geojson)
    # Update feature name to mapped name for tooltip consistency
    feature["properties"]["name"] = name
    
    is_selected = (
        st.session_state["selected_country"] != "All countries"
        and name == st.session_state["selected_country"]
    )

    if name in value_lookup:
        feature["properties"]["available"]   = True
        feature["properties"]["is_selected"] = is_selected
        for label, col in selected_indicators.items():
            val  = value_lookup[name].get(col)
            unit = INDICATOR_UNITS[col]
            if val is None or pd.isna(val):
                feature["properties"][label] = "No data"
            elif col == "health_exp_pc":
                feature["properties"][label] = f"${val:,.0f}"
            else:
                feature["properties"][label] = f"{val:.1f} {unit}"
        pop_row = df_range[df_range["country_name"] == name]["population"].mean()
        feature["properties"]["Population"] = f"{int(pop_row):,}" if not pd.isna(pop_row) else "No data"
        # Store raw value for choropleth
        if choropleth_col:
            feature["properties"]["_choropleth_val"] = value_lookup[name].get(choropleth_col)
        else:
            feature["properties"]["_choropleth_val"] = None
    else:
        feature["properties"]["available"]   = False
        feature["properties"]["is_selected"] = False
        for label in selected_indicators:
            feature["properties"][label] = "No data"
        feature["properties"]["Population"]       = "No data"
        feature["properties"]["_choropleth_val"]  = None

features_normal = {
    "type": "FeatureCollection",
    "features": [f for f in geojson_copy["features"]
                 if f["properties"]["available"] and not f["properties"]["is_selected"]]
}
features_selected_fc = {
    "type": "FeatureCollection",
    "features": [f for f in geojson_copy["features"] if f["properties"]["is_selected"]]
}

tooltip_fields  = ["name"] + list(selected_indicators.keys()) + ["Population"]
tooltip_aliases = ["🌍 Country:"] + [f"📊 {l}:" for l in selected_indicators.keys()] + ["👥 Population:"]

# =============================================================================
# BUILD MAP
# =============================================================================

with col_map:
    st.markdown('<div class="map-card">', unsafe_allow_html=True)

    # ── TOGGLE ────────────────────────────────────────────────────────────────
    tcol1, tcol2 = st.columns([3, 1])
    with tcol1:
        st.markdown("")
    with tcol2:
        choropleth_mode = st.toggle(
            "Choropleth",
            value=False,
            help="Color countries by indicator intensity instead of uniform green"
        )

    if choropleth_mode and choropleth_col:
        first_label = list(selected_indicators.keys())[0]
        st.caption(f" Color intensity based on: **{first_label}**  —  lighter = lower / darker = higher")

    # ── MAP ───────────────────────────────────────────────────────────────────
    m = folium.Map(
        location=[35, 15],
        zoom_start=2,
        min_zoom=2,
        max_zoom=8,
        tiles="https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png",
        attr='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/">CARTO</a>',
        zoom_control=True,
        scrollWheelZoom=True,
        doubleClickZoom=True,
        dragging=True,
        max_bounds=True,
    )

    m.fit_bounds([[-60, -140], [75, 160]])

    # Grey — no data
    folium.GeoJson(
        geojson_copy,
        style_function=lambda f: {
            "fillColor":   COLOR_UNAVAILABLE        if not f["properties"]["available"] else "transparent",
            "color":       COLOR_UNAVAILABLE_BORDER if not f["properties"]["available"] else "transparent",
            "fillOpacity": 0.4 if not f["properties"]["available"] else 0,
            "weight":      0.5 if not f["properties"]["available"] else 0,
        }
    ).add_to(m)

    # Available countries — green uniform OR choropleth
    if choropleth_mode and choropleth_col:
        def choropleth_style(f):
            val = f["properties"].get("_choropleth_val")
            if val is None or pd.isna(val):
                color = COLOR_UNAVAILABLE
            else:
                color = value_to_green(val, val_min, val_max)
            return {
                "fillColor":   color,
                "color":       COLOR_AVAILABLE_BORDER,
                "fillOpacity": 0.8,
                "weight":      1.0,
            }
        folium.GeoJson(
            features_normal,
            style_function=choropleth_style,
            highlight_function=lambda f: {
                "fillColor":   COLOR_HIGHLIGHT,
                "color":       COLOR_AVAILABLE_BORDER,
                "fillOpacity": 0.95,
                "weight":      2.5,
            },
            tooltip=folium.GeoJsonTooltip(
                fields=tooltip_fields,
                aliases=tooltip_aliases,
                style="font-size: 13px; font-family: Arial; padding: 8px;",
                sticky=True
            )
        ).add_to(m)
    else:
        folium.GeoJson(
            features_normal,
            style_function=lambda f: {
                "fillColor":   COLOR_AVAILABLE,
                "color":       COLOR_AVAILABLE_BORDER,
                "fillOpacity": 0.7,
                "weight":      1.5,
            },
            highlight_function=lambda f: {
                "fillColor":   COLOR_HIGHLIGHT,
                "color":       COLOR_AVAILABLE_BORDER,
                "fillOpacity": 0.9,
                "weight":      2.5,
            },
            tooltip=folium.GeoJsonTooltip(
                fields=tooltip_fields,
                aliases=tooltip_aliases,
                style="font-size: 13px; font-family: Arial; padding: 8px;",
                sticky=True
            )
        ).add_to(m)

    # Amber — selected country
    if features_selected_fc["features"]:
        folium.GeoJson(
            features_selected_fc,
            style_function=lambda f: {
                "fillColor":   COLOR_SELECTED,
                "color":       COLOR_SELECTED_BORDER,
                "fillOpacity": 0.85,
                "weight":      2.5,
            },
            highlight_function=lambda f: {
                "fillColor":   "#f7c060",
                "color":       COLOR_SELECTED_BORDER,
                "fillOpacity": 1.0,
                "weight":      3,
            },
            tooltip=folium.GeoJsonTooltip(
                fields=tooltip_fields,
                aliases=tooltip_aliases,
                style="font-size: 13px; font-family: Arial; padding: 8px;",
                sticky=True
            )
        ).add_to(m)

    st_folium(m, width="100%", height=500, returned_objects=[])

    # ── LEGEND ────────────────────────────────────────────────────────────────
    year_label  = f"Year: {year_start}" if year_start == year_end else f"Range: {year_start}–{year_end}"
    current_sel = st.session_state["selected_country"]

    n_leg = 4 if current_sel != "All countries" else 3
    leg_cols = st.columns(n_leg)

    if choropleth_mode and choropleth_col:
        leg_cols[0].markdown(
            "<span style='display:inline-flex;align-items:center;gap:6px;font-size:13px;'>"
            "<span style='display:inline-block;width:28px;height:13px;border-radius:3px;"
            "background:linear-gradient(to right,#c8e6c9,#1a7a4a);'></span>"
            " Low → High</span>", unsafe_allow_html=True)
    else:
        leg_cols[0].markdown(
            "<span style='display:inline-flex;align-items:center;gap:6px;font-size:13px;'>"
            "<span style='display:inline-block;width:13px;height:13px;border-radius:3px;"
            "background:#1a7a4a;'></span> Data available</span>", unsafe_allow_html=True)

    leg_cols[1].markdown(
        "<span style='display:inline-flex;align-items:center;gap:6px;font-size:13px;'>"
        "<span style='display:inline-block;width:13px;height:13px;border-radius:3px;"
        "background:#d3d3d3;'></span> No data</span>", unsafe_allow_html=True)

    if current_sel != "All countries":
        leg_cols[2].markdown(
            f"<span style='display:inline-flex;align-items:center;gap:6px;font-size:13px;'>"
            f"<span style='display:inline-block;width:13px;height:13px;border-radius:3px;"
            f"background:#f4a020;'></span> {current_sel}</span>", unsafe_allow_html=True)
        leg_cols[3].markdown(f"<span style='font-size:12px;color:#999;'>📅 {year_label}</span>",
                             unsafe_allow_html=True)
    else:
        leg_cols[2].markdown(f"<span style='font-size:12px;color:#999;'>📅 {year_label}</span>",
                             unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)  # close map-card

# =============================================================================
# RANKING CHART (below map)
# =============================================================================

st.divider()
st.subheader(" COUNTRY RANKING")

rank_col1, rank_col2 = st.columns([1, 3])

with rank_col1:
    rank_indicator_label = st.selectbox(
        "Indicator",
        options=list(INDICATORS.keys()),
        index=0,
        key="rank_indicator"
    )
    rank_indicator_col = INDICATORS[rank_indicator_label]

    animate_ranking = st.toggle(
        "▶ Animate (2000–2024)",
        value=False,
        help="Show animated bar chart race across all years"
    )

    if not animate_ranking:
        rank_year = st.slider(
            "Year",
            min_value=year_min,
            max_value=year_max,
            value=year_max,
            step=1,
            key="rank_year"
        )
    else:
        rank_year = year_max

with rank_col2:
    # ── STATIC RANKING ────────────────────────────────────────────────────────
    if not animate_ranking:
        df_rank = df[df["year"] == rank_year][["country_name", rank_indicator_col]].dropna()
        df_rank = df_rank.sort_values(rank_indicator_col, ascending=True)

        fig_rank = px.bar(
            df_rank,
            x=rank_indicator_col,
            y="country_name",
            orientation="h",
            color=rank_indicator_col,
            color_continuous_scale=["#c8e6c9", "#1a7a4a"],
            labels={rank_indicator_col: rank_indicator_label, "country_name": "Country"},
            title=f"{rank_indicator_label} — {rank_year}",
        )

        fig_rank.update_layout(
            height=600,
            showlegend=False,
            coloraxis_showscale=False,
            plot_bgcolor="white",
            paper_bgcolor="white",
            margin=dict(l=10, r=20, t=40, b=20),
            yaxis=dict(tickfont=dict(size=11)),
            xaxis=dict(gridcolor="#eeeeee"),
            title_font=dict(size=14, color="#1a1a2e"),
        )

        if current_sel != "All countries" and current_sel in df_rank["country_name"].values:
            fig_rank.add_annotation(
                x=df_rank[df_rank["country_name"] == current_sel][rank_indicator_col].values[0],
                y=current_sel,
                text=f"  ◀ {current_sel}",
                showarrow=False,
                font=dict(color=COLOR_SELECTED, size=11, family="Arial"),
                xanchor="left"
            )

        st.plotly_chart(fig_rank, use_container_width=True)

    # ── ANIMATED RANKING (bar chart race) ─────────────────────────────────────
    else:
        # Build full dataset for all years
        df_anim = df[["country_name", "year", rank_indicator_col]].dropna()

        # For each year, sort countries and assign rank
        frames = []
        for y in sorted(df_anim["year"].unique()):
            df_y = df_anim[df_anim["year"] == y].copy()
            df_y = df_y.sort_values(rank_indicator_col, ascending=True)
            df_y["rank"] = range(1, len(df_y) + 1)
            frames.append(df_y)

        df_race = pd.concat(frames, ignore_index=True)

        fig_race = px.bar(
            df_race,
            x=rank_indicator_col,
            y="country_name",
            orientation="h",
            animation_frame="year",
            animation_group="country_name",
            color=rank_indicator_col,
            color_continuous_scale=["#c8e6c9", "#1a7a4a"],
            range_x=[0, df_race[rank_indicator_col].max() * 1.1],
            labels={rank_indicator_col: rank_indicator_label, "country_name": "Country"},
            title=f"{rank_indicator_label} — Evolution 2000 to 2024",
        )

        fig_race.update_layout(
            height=650,
            showlegend=False,
            coloraxis_showscale=False,
            plot_bgcolor="white",
            paper_bgcolor="white",
            margin=dict(l=10, r=20, t=40, b=20),
            yaxis=dict(tickfont=dict(size=11), categoryorder="total ascending"),
            xaxis=dict(gridcolor="#eeeeee"),
            title_font=dict(size=14, color="#1a1a2e"),
            updatemenus=[{
                "type": "buttons",
                "showactive": False,
                "y": -0.08,
                "x": 0.5,
                "xanchor": "center",
                "buttons": [
                    {
                        "label": "▶  Play",
                        "method": "animate",
                        "args": [None, {
                            "frame": {"duration": 600, "redraw": True},
                            "fromcurrent": True,
                            "transition": {"duration": 400, "easing": "linear"}
                        }]
                    },
                    {
                        "label": "⏸  Pause",
                        "method": "animate",
                        "args": [[None], {
                            "frame": {"duration": 0, "redraw": False},
                            "mode": "immediate",
                            "transition": {"duration": 0}
                        }]
                    }
                ]
            }]
        )

        fig_race.layout.sliders[0].update(
            currentvalue={"prefix": "Year: ", "font": {"size": 13, "color": "#1a1a2e"}},
            pad={"t": 50}
        )

        st.plotly_chart(fig_race, use_container_width=True)
        st.caption("▶ Press Play to animate the ranking from 2000 to 2024. Use the slider to jump to a specific year.")

# =============================================================================
# SPOTLIGHT CARDS — best & worst per indicator
# =============================================================================

st.divider()
st.markdown(
    "<p style='font-size:11px;font-weight:500;letter-spacing:0.15em;"
    "text-transform:uppercase;color:#1a7a4a;margin:0 0 4px;'>Spotlight</p>"
    "<p style='font-family:DM Serif Display,serif;font-size:22px;"
    "color:#1a1a2e;margin:0 0 16px;'>COUNTRY HIGHLIGHTS</p>",
    unsafe_allow_html=True
)

spot_year = st.slider(
    "Year",
    min_value=year_min,
    max_value=year_max,
    value=year_max,
    step=1,
    key="spotlight_year"
)

df_spot = df[df["year"] == spot_year]

SPOT_INDICATORS = {
    "Physicians per 1,000":     ("physicians_per_1000", "/1k",  "medical doctors"),
    "Hospital beds per 1,000":  ("beds_per_1000",       "/1k",  "hospital beds"),
    "Nurses per 1,000":         ("nurses_per_1000",     "/1k",  "nurses & midwives"),
    "Health expenditure (USD)": ("health_exp_pc",       "USD",  "health spending per person"),
}

cards_html = '<div class="spotlight-grid">'

for label, (col, unit, desc_txt) in SPOT_INDICATORS.items():
    col_data = df_spot[["country_name", col]].dropna()
    if col_data.empty:
        continue

    best_row  = col_data.loc[col_data[col].idxmax()]
    worst_row = col_data.loc[col_data[col].idxmin()]

    best_val  = f"${best_row[col]:,.0f}"  if col == "health_exp_pc" else f"{best_row[col]:.1f} {unit}"
    worst_val = f"${worst_row[col]:,.0f}" if col == "health_exp_pc" else f"{worst_row[col]:.1f} {unit}"
    n = len(col_data)

    cards_html += f"""
    <div class="spotlight-card spotlight-card-best">
        <span class="spotlight-badge badge-best">&#127942; Highest</span>
        <p class="spotlight-indicator">{label}</p>
        <p class="spotlight-country">{best_row['country_name']}</p>
        <p class="spotlight-value spotlight-value-best">{best_val}</p>
        <p class="spotlight-desc">Leads in {desc_txt} among {n} countries in {spot_year}</p>
    </div>
    <div class="spotlight-card spotlight-card-worst">
        <span class="spotlight-badge badge-worst">&#9888; Lowest</span>
        <p class="spotlight-indicator">{label}</p>
        <p class="spotlight-country">{worst_row['country_name']}</p>
        <p class="spotlight-value spotlight-value-worst">{worst_val}</p>
        <p class="spotlight-desc">Lowest {desc_txt} among {n} countries in {spot_year}</p>
    </div>"""

cards_html += '</div>'
st.markdown(cards_html, unsafe_allow_html=True)
st.caption(f"Best and worst performing countries per indicator in {spot_year}.")