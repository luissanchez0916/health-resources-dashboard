import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go

st.set_page_config(
    page_title="Country Comparator",
    page_icon="🔁",
    layout="wide"
)

# =============================================================================
# CSS
# =============================================================================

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

.comp-header {
    background: white;
    border-radius: 14px;
    border: 1px solid #e0e8e3;
    padding: 22px 28px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 24px;
    flex-wrap: wrap;
    gap: 12px;
}
.comp-title {
    font-family: 'DM Serif Display', serif;
    font-size: 28px;
    color: #1a1a2e;
    margin: 0;
}
.comp-subtitle {
    font-size: 13px;
    color: #888;
    margin: 4px 0 0;
}

.vs-banner {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 0;
    margin-bottom: 24px;
}
.vs-country {
    flex: 1;
    border-radius: 14px;
    padding: 20px 24px;
    text-align: center;
}
.vs-country-1 { background: #eaf3de; border: 2px solid #1a7a4a; border-radius: 14px 0 0 14px; }
.vs-country-2 { background: #e8f0fb; border: 2px solid #3b82f6; border-radius: 0 14px 14px 0; }
.vs-badge {
    background: white;
    border: 2px solid #e0e8e3;
    border-radius: 50%;
    width: 48px;
    height: 48px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 16px;
    font-weight: 700;
    color: #888;
    flex-shrink: 0;
    z-index: 1;
}
.vs-name {
    font-family: 'DM Serif Display', serif;
    font-size: 20px;
    margin: 0 0 2px;
}
.vs-name-1 { color: #1a7a4a; }
.vs-name-2 { color: #3b82f6; }
.vs-label {
    font-size: 11px;
    font-weight: 500;
    letter-spacing: 0.1em;
    text-transform: uppercase;
}
.vs-label-1 { color: #1a7a4a; }
.vs-label-2 { color: #3b82f6; }

.section-card {
    background: white;
    border-radius: 14px;
    border: 1px solid #e0e8e3;
    padding: 24px 28px;
    margin-bottom: 20px;
}
.section-label {
    font-size: 11px;
    font-weight: 500;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    color: #1a7a4a;
    margin: 0 0 4px;
}
.section-title {
    font-family: 'DM Serif Display', serif;
    font-size: 20px;
    color: #1a1a2e;
    margin: 0 0 20px;
}

.stat-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 13px;
}
.stat-table th {
    text-align: left;
    padding: 10px 14px;
    background: #f7f9f5;
    color: #555;
    font-weight: 500;
    border-bottom: 2px solid #e0e8e3;
}
.stat-table td {
    padding: 10px 14px;
    border-bottom: 1px solid #f0f0f0;
    color: #333;
}
.stat-table tr:last-child td { border-bottom: none; }
.above-avg { color: #1a7a4a; font-weight: 500; }
.below-avg { color: #e74c3c; font-weight: 500; }
.trend-up   { color: #1a7a4a; }
.trend-down { color: #e74c3c; }
</style>
""", unsafe_allow_html=True)

# =============================================================================
# LOAD DATA
# =============================================================================

@st.cache_data
def load_data():
    return pd.read_csv("data/processed/health_resources.csv")

df = load_data()

countries  = sorted(df["country_name"].unique().tolist())
year_min   = int(df["year"].min())
year_max   = int(df["year"].max())

INDICATORS = {
    "Physicians per 1,000":     "physicians_per_1000",
    "Hospital beds per 1,000":  "beds_per_1000",
    "Nurses per 1,000":         "nurses_per_1000",
    "Health expenditure (USD)": "health_exp_pc",
}
IND_COLS   = list(INDICATORS.values())
IND_LABELS = list(INDICATORS.keys())

COLOR_1 = "#1a7a4a"
COLOR_2 = "#3b82f6"
COLOR_G = "#f4a020"

# =============================================================================
# HEADER
# =============================================================================

col_back, col_title = st.columns([1, 4], gap="medium")

with col_back:
    if st.button("← Back to Map"):
        st.switch_page("app.py")

with col_title:
    st.markdown("""
    <p class="comp-title">Country Comparator</p>
    <p class="comp-subtitle">Compare health system indicators between two countries</p>
    """, unsafe_allow_html=True)

st.divider()

# =============================================================================
# SECTION 1 — FILTERS
# =============================================================================

st.markdown('<div class="section-card">', unsafe_allow_html=True)
st.markdown('<p class="section-label">Configuration</p>', unsafe_allow_html=True)
st.markdown('<p class="section-title">Select countries and indicator</p>', unsafe_allow_html=True)

session_country = st.session_state.get("selected_country", "All countries")
default_1 = session_country if session_country != "All countries" and session_country in countries else countries[0]
default_2 = countries[1] if default_1 == countries[0] else countries[0]

fc1, fc2, fc3 = st.columns(3, gap="medium")

with fc1:
    country_1 = st.selectbox(
        "Country 1",
        options=countries,
        index=countries.index(default_1),
        key="comp_country_1"
    )

with fc2:
    country_2 = st.selectbox(
        "Country 2",
        options=countries,
        index=countries.index(default_2),
        key="comp_country_2"
    )

with fc3:
    selected_indicator_label = st.selectbox(
        "Indicator",
        options=IND_LABELS,
        index=0,
        key="comp_indicator"
    )

selected_col = INDICATORS[selected_indicator_label]

year_range = st.slider(
    "Year range",
    min_value=year_min,
    max_value=year_max,
    value=(2000, year_max),
    step=1,
    key="comp_years"
)

st.markdown('</div>', unsafe_allow_html=True)

# ── VS BANNER ────────────────────────────────────────────────────────────────
st.markdown(f"""
<div class="vs-banner">
    <div class="vs-country vs-country-1">
        <p class="vs-label vs-label-1">Country 1</p>
        <p class="vs-name vs-name-1">{country_1}</p>
    </div>
    <div class="vs-badge">VS</div>
    <div class="vs-country vs-country-2">
        <p class="vs-label vs-label-2">Country 2</p>
        <p class="vs-name vs-name-2">{country_2}</p>
    </div>
</div>
""", unsafe_allow_html=True)

# =============================================================================
# PREPARE DATA
# =============================================================================

df1 = df[(df["country_name"] == country_1) &
         (df["year"].between(year_range[0], year_range[1]))].sort_values("year")

df2 = df[(df["country_name"] == country_2) &
         (df["year"].between(year_range[0], year_range[1]))].sort_values("year")

df_global = df[df["year"].between(year_range[0], year_range[1])]
global_avg = df_global.groupby("year")[selected_col].mean()

# =============================================================================
# SECTION 2 — LINE CHART
# =============================================================================

st.markdown('<div class="section-card">', unsafe_allow_html=True)
st.markdown('<p class="section-label">Comparison</p>', unsafe_allow_html=True)
st.markdown(f'<p class="section-title">{selected_indicator_label} over time</p>',
            unsafe_allow_html=True)

fig = go.Figure()

fig.add_trace(go.Scatter(
    x=df1["year"], y=df1[selected_col],
    name=country_1,
    mode="lines+markers",
    line=dict(color=COLOR_1, width=3),
    marker=dict(size=6),
    hovertemplate=f"{country_1} — %{{x}}: %{{y:.2f}}<extra></extra>"
))

fig.add_trace(go.Scatter(
    x=df2["year"], y=df2[selected_col],
    name=country_2,
    mode="lines+markers",
    line=dict(color=COLOR_2, width=3),
    marker=dict(size=6),
    hovertemplate=f"{country_2} — %{{x}}: %{{y:.2f}}<extra></extra>"
))

fig.add_trace(go.Scatter(
    x=global_avg.index, y=global_avg.values,
    name="Global average",
    mode="lines",
    line=dict(color=COLOR_G, width=1.5, dash="dot"),
    opacity=0.6,
    hovertemplate="Global avg — %{x}: %{y:.2f}<extra></extra>"
))

if year_range[0] <= 2020 <= year_range[1]:
    fig.add_vline(
        x=2020, line_dash="dash",
        line_color="#e74c3c", line_width=1.5,
        annotation_text="COVID-19",
        annotation_font=dict(color="#e74c3c", size=11),
        annotation_position="top right"
    )

fig.update_layout(
    height=380,
    plot_bgcolor="white",
    paper_bgcolor="white",
    margin=dict(l=10, r=10, t=20, b=10),
    legend=dict(
        orientation="h", yanchor="bottom",
        y=1.02, xanchor="left", x=0,
        font=dict(size=12)
    ),
    xaxis=dict(gridcolor="#f5f5f5", title="Year"),
    yaxis=dict(gridcolor="#f5f5f5", title=selected_indicator_label),
    hovermode="x unified"
)

st.plotly_chart(fig, use_container_width=True)
st.markdown('</div>', unsafe_allow_html=True)

# =============================================================================
# SECTION 3 — STATS TABLE
# =============================================================================

st.markdown('<div class="section-card">', unsafe_allow_html=True)
st.markdown('<p class="section-label">Statistics</p>', unsafe_allow_html=True)
st.markdown('<p class="section-title">Summary comparison</p>', unsafe_allow_html=True)

def get_trend(series):
    s = series.dropna()
    if len(s) < 2:
        return "—"
    return "↑ Rising" if s.iloc[-1] > s.iloc[0] else "↓ Falling"

# Build stats dataframe
rows = []
for label, col in INDICATORS.items():
    s1  = df1[col].dropna()
    s2  = df2[col].dropna()
    gav = df_global[col].mean()

    def fmt(v, c=col):
        if pd.isna(v): return "—"
        return f"${v:,.0f}" if c == "health_exp_pc" else f"{v:.2f}"

    def vs_avg(v, avg):
        if pd.isna(v): return "—"
        return f"{fmt(v)} ▲" if v >= avg else f"{fmt(v)} ▼"

    rows.append({
        "Indicator":  label,
        "Country":    country_1,
        "Min":        fmt(s1.min())     if not s1.empty else "—",
        "Max":        fmt(s1.max())     if not s1.empty else "—",
        "Avg (vs global)": vs_avg(s1.mean(), gav) if not s1.empty else "—",
        "Latest":     fmt(s1.iloc[-1]) if not s1.empty else "—",
        "Trend":      get_trend(df1[col]),
    })
    rows.append({
        "Indicator":  label,
        "Country":    country_2,
        "Min":        fmt(s2.min())     if not s2.empty else "—",
        "Max":        fmt(s2.max())     if not s2.empty else "—",
        "Avg (vs global)": vs_avg(s2.mean(), gav) if not s2.empty else "—",
        "Latest":     fmt(s2.iloc[-1]) if not s2.empty else "—",
        "Trend":      get_trend(df2[col]),
    })

stats_df = pd.DataFrame(rows)

# Color rows by country
def style_rows(row):
    if row["Country"] == country_1:
        return ["background-color: #f2faf5"] * len(row)
    else:
        return ["background-color: #eff5ff"] * len(row)

def style_avg(val):
    if isinstance(val, str) and "▲" in val:
        return "color: #1a7a4a; font-weight: 500"
    elif isinstance(val, str) and "▼" in val:
        return "color: #e74c3c; font-weight: 500"
    return ""

def style_trend(val):
    if isinstance(val, str) and "↑" in val:
        return "color: #1a7a4a; font-weight: 500"
    elif isinstance(val, str) and "↓" in val:
        return "color: #e74c3c; font-weight: 500"
    return ""

styled = (
    stats_df.style
    .apply(style_rows, axis=1)
    .applymap(style_avg, subset=["Avg (vs global)"])
    .applymap(style_trend, subset=["Trend"])
)

st.dataframe(styled, use_container_width=True, hide_index=True)
st.caption("▲ = above global average   ▼ = below global average   |   Green rows = Country 1   Blue rows = Country 2")
st.markdown('</div>', unsafe_allow_html=True)

# =============================================================================
# SECTION 4 — BAR CHART COMPARISON
# =============================================================================

st.markdown('<div class="section-card">', unsafe_allow_html=True)
st.markdown('<p class="section-label">Indicators comparison</p>', unsafe_allow_html=True)
st.markdown('<p class="section-title">All indicators side by side</p>', unsafe_allow_html=True)

bar_animate = st.toggle(
    "▶ Animate (2000–2024)",
    value=False,
    help="Animate the bar chart across all years",
    key="bar_animate"
)

import plotly.express as px

if not bar_animate:
    bar_year = st.slider(
        "Reference year",
        min_value=year_min,
        max_value=year_max,
        value=year_max,
        key="bar_year"
    )

    df1_b = df[(df["country_name"] == country_1) & (df["year"] == bar_year)]
    df2_b = df[(df["country_name"] == country_2) & (df["year"] == bar_year)]
    dfg_b = df[df["year"] == bar_year]

    def make_bar(label, col):
        v1 = round(float(df1_b.iloc[0][col]), 2) if not df1_b.empty and not pd.isna(df1_b.iloc[0][col]) else 0
        v2 = round(float(df2_b.iloc[0][col]), 2) if not df2_b.empty and not pd.isna(df2_b.iloc[0][col]) else 0
        vg = round(float(dfg_b[col].mean()), 2)
        fmt = lambda v: f"${v:,.0f}" if col == "health_exp_pc" else f"{v:.2f}"

        fig = go.Figure()
        for name, val, color in [
            (country_1,    v1, COLOR_1),
            (country_2,    v2, COLOR_2),
            ("Global avg", vg, COLOR_G),
        ]:
            fig.add_trace(go.Bar(
                x=[name], y=[val],
                name=name,
                marker_color=color,
                text=[fmt(val)],
                textposition="outside",
                textfont=dict(size=12),
                showlegend=False,
            ))

        fig.update_layout(
            title=dict(text=label, font=dict(size=13, color="#1a1a2e"), x=0),
            height=260,
            plot_bgcolor="white",
            paper_bgcolor="white",
            margin=dict(l=10, r=10, t=36, b=10),
            yaxis=dict(gridcolor="#f5f5f5", range=[0, max(v1, v2, vg) * 1.25 or 1]),
            xaxis=dict(tickfont=dict(size=12)),
            bargap=0.35,
        )
        return fig

    r1c1, r1c2 = st.columns(2, gap="medium")
    r2c1, r2c2 = st.columns(2, gap="medium")

    ind_items = list(INDICATORS.items())
    with r1c1:
        st.plotly_chart(make_bar(ind_items[0][0], ind_items[0][1]), use_container_width=True)
    with r1c2:
        st.plotly_chart(make_bar(ind_items[1][0], ind_items[1][1]), use_container_width=True)
    with r2c1:
        st.plotly_chart(make_bar(ind_items[2][0], ind_items[2][1]), use_container_width=True)
    with r2c2:
        st.plotly_chart(make_bar(ind_items[3][0], ind_items[3][1]), use_container_width=True)

    # Legend
    st.markdown(
        f"<div style='display:flex;gap:20px;font-size:13px;margin-top:4px;'>"
        f"<span><span style='display:inline-block;width:12px;height:12px;border-radius:3px;background:{COLOR_1};margin-right:5px;'></span>{country_1}</span>"
        f"<span><span style='display:inline-block;width:12px;height:12px;border-radius:3px;background:{COLOR_2};margin-right:5px;'></span>{country_2}</span>"
        f"<span><span style='display:inline-block;width:12px;height:12px;border-radius:3px;background:{COLOR_G};margin-right:5px;'></span>Global avg</span>"
        f"</div>",
        unsafe_allow_html=True
    )
    st.caption(f"Values for {bar_year}.")

else:
    import time as _time

    # ── Session state for animation ───────────────────────────────────────────
    if "anim_playing"  not in st.session_state: st.session_state["anim_playing"]  = False
    if "anim_year"     not in st.session_state: st.session_state["anim_year"]     = year_min

    # Precompute fixed y-axis max per indicator
    ind_ymaxes = {}
    for label, col in INDICATORS.items():
        vals = df[df["country_name"].isin([country_1, country_2])][col].dropna()
        ind_ymaxes[col] = float(vals.max()) * 1.25 if not vals.empty else 1

    def make_anim_bar(label, col, yr):
        df1_y = df[(df["country_name"] == country_1) & (df["year"] == yr)]
        df2_y = df[(df["country_name"] == country_2) & (df["year"] == yr)]
        dfg_y = df[df["year"] == yr]
        v1 = round(float(df1_y.iloc[0][col]), 2) if not df1_y.empty and not pd.isna(df1_y.iloc[0][col]) else 0
        v2 = round(float(df2_y.iloc[0][col]), 2) if not df2_y.empty and not pd.isna(df2_y.iloc[0][col]) else 0
        vg = round(float(dfg_y[col].mean()), 2)
        fmt = lambda v: f"${v:,.0f}" if col == "health_exp_pc" else f"{v:.2f}"

        fig = go.Figure()
        for name, val, color in [
            (country_1,    v1, COLOR_1),
            (country_2,    v2, COLOR_2),
            ("Global avg", vg, COLOR_G),
        ]:
            fig.add_trace(go.Bar(
                x=[name], y=[val],
                marker_color=color,
                text=[fmt(val)],
                textposition="outside",
                textfont=dict(size=12),
                showlegend=False,
            ))
        fig.update_layout(
            title=dict(text=f"{label} — {yr}", font=dict(size=13, color="#1a1a2e"), x=0),
            height=260,
            plot_bgcolor="white", paper_bgcolor="white",
            margin=dict(l=10, r=10, t=36, b=10),
            yaxis=dict(gridcolor="#f5f5f5", range=[0, ind_ymaxes[col]]),
            xaxis=dict(tickfont=dict(size=12)),
            bargap=0.35,
        )
        return fig

    # ── Controls ──────────────────────────────────────────────────────────────
    ctrl1, ctrl2, ctrl3 = st.columns([1, 1, 4])
    with ctrl1:
        if st.button("▶ Play", use_container_width=True, key="play_btn"):
            st.session_state["anim_playing"] = True
            st.session_state["anim_year"]    = year_min
    with ctrl2:
        if st.button("⏹ Stop", use_container_width=True, key="stop_btn"):
            st.session_state["anim_playing"] = False

    # Manual slider (only when not playing)
    if not st.session_state["anim_playing"]:
        st.session_state["anim_year"] = st.slider(
            "Year",
            min_value=year_min, max_value=year_max,
            value=st.session_state["anim_year"],
            step=1, key="manual_year_slider"
        )

    # ── Chart containers ──────────────────────────────────────────────────────
    ind_items  = list(INDICATORS.items())
    row1 = st.columns(2, gap="medium")
    row2 = st.columns(2, gap="medium")
    containers = [
        row1[0].empty(), row1[1].empty(),
        row2[0].empty(), row2[1].empty(),
    ]

    def render_charts(yr):
        for i, (label, col) in enumerate(ind_items):
            containers[i].plotly_chart(
                make_anim_bar(label, col, yr),
                use_container_width=True
            )

    # Legend
    st.markdown(
        f"<div style='display:flex;gap:20px;font-size:13px;margin-top:8px;'>"
        f"<span><span style='display:inline-block;width:12px;height:12px;border-radius:3px;"
        f"background:{COLOR_1};margin-right:5px;'></span>{country_1}</span>"
        f"<span><span style='display:inline-block;width:12px;height:12px;border-radius:3px;"
        f"background:{COLOR_2};margin-right:5px;'></span>{country_2}</span>"
        f"<span><span style='display:inline-block;width:12px;height:12px;border-radius:3px;"
        f"background:{COLOR_G};margin-right:5px;'></span>Global avg</span>"
        f"</div>", unsafe_allow_html=True
    )

    # ── Animation loop ────────────────────────────────────────────────────────
    if st.session_state["anim_playing"]:
        for yr in range(st.session_state["anim_year"], year_max + 1):
            st.session_state["anim_year"] = yr
            render_charts(yr)
            _time.sleep(0.6)
        st.session_state["anim_playing"] = False
        st.rerun()
    else:
        render_charts(st.session_state["anim_year"])

st.markdown('</div>', unsafe_allow_html=True)

# =============================================================================
# DOWNLOAD CSV
# =============================================================================

df_download = pd.concat([
    df1[["country_name", "year"] + IND_COLS],
    df2[["country_name", "year"] + IND_COLS]
]).sort_values(["country_name", "year"])

csv_bytes = df_download.to_csv(index=False).encode("utf-8")

st.download_button(
    label="⬇️ Download CSV — both countries",
    data=csv_bytes,
    file_name=f"{country_1}_vs_{country_2}_comparison.csv".replace(" ", "_"),
    mime="text/csv"
)