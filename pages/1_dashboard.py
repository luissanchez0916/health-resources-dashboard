import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
import io

st.set_page_config(
    page_title="Country Dashboard",
    page_icon="📊",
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

.dash-header {
    background: white;
    border-radius: 14px;
    border: 1px solid #e0e8e3;
    padding: 20px 28px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 24px;
    flex-wrap: wrap;
    gap: 12px;
}
.dash-country {
    font-family: 'DM Serif Display', serif;
    font-size: 28px;
    color: #1a1a2e;
    margin: 0;
    line-height: 1.1;
}
.dash-code {
    display: inline-block;
    background: #eaf3de;
    color: #1a7a4a;
    font-size: 12px;
    font-weight: 500;
    letter-spacing: 0.08em;
    padding: 3px 10px;
    border-radius: 20px;
    margin-left: 10px;
    vertical-align: middle;
}
.dash-subtitle {
    font-size: 13px;
    color: #888;
    margin: 4px 0 0;
}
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
[data-testid="stMetric"] {
    background: white;
    border-radius: 12px;
    border: 1px solid #e0e8e3;
    padding: 16px 20px;
}
</style>
""", unsafe_allow_html=True)

# =============================================================================
# LOAD DATA
# =============================================================================

@st.cache_data
def load_data():
    return pd.read_csv("data/processed/health_resources.csv")

df = load_data()

INDICATORS = {
    "Physicians per 1,000":     "physicians_per_1000",
    "Hospital beds per 1,000":  "beds_per_1000",
    "Nurses per 1,000":         "nurses_per_1000",
    "Health expenditure (USD)": "health_exp_pc",
}
IND_COLS   = list(INDICATORS.values())
IND_LABELS = list(INDICATORS.keys())

COLORS = ["#1a7a4a", "#f4a020", "#3b82f6", "#e74c3c"]

# =============================================================================
# GUARD — need a country selected
# =============================================================================

country = st.session_state.get("selected_country", "All countries")

if country == "All countries":
    st.warning("⚠️ No country selected. Please go back to the map and select one.")
    if st.button("← Back to Map"):
        st.switch_page("app.py")
    st.stop()

country_df   = df[df["country_name"] == country].sort_values("year")
country_code = country_df["country_code"].iloc[0] if not country_df.empty else ""

# =============================================================================
# HEADER BAR
# =============================================================================

col_back, col_title, col_nav = st.columns([1, 3, 2], gap="medium")

with col_back:
    if st.button("← Back to Map", key="back_map"):
        st.switch_page("app.py")

with col_title:
    st.markdown(f"""
    <div style="padding: 8px 0;">
        <p class="dash-country">
            {country}
            <span class="dash-code">{country_code}</span>
        </p>
        <p class="dash-subtitle">Health Resources Dashboard — World Bank 2000–2024</p>
    </div>
    """, unsafe_allow_html=True)

with col_nav:
    nav1, nav2 = st.columns(2)
    with nav1:
        if st.button("Prediction", use_container_width=True):
            st.switch_page("pages/2_prediction.py")
    with nav2:
        if st.button("Comparator", use_container_width=True):
            st.switch_page("pages/3_comparator.py")

st.divider()

# =============================================================================
# SECTION 1 — QUICK METRICS
# =============================================================================

st.markdown('<p class="section-label">Overview</p>', unsafe_allow_html=True)
st.markdown('<p class="section-title">Latest available values</p>', unsafe_allow_html=True)

last_year = country_df["year"].max()
prev_year = last_year - 1

last_row = country_df[country_df["year"] == last_year].iloc[0]
prev_row = country_df[country_df["year"] == prev_year]

m1, m2, m3, m4 = st.columns(4)

def fmt_val(col, val):
    if pd.isna(val):
        return "N/A", None
    if col == "health_exp_pc":
        return f"${val:,.0f}", val
    return f"{val:.1f}", val

def get_delta(col, last_val, prev_row):
    if prev_row.empty or pd.isna(last_val):
        return None
    pv = prev_row.iloc[0][col]
    if pd.isna(pv):
        return None
    delta = last_val - pv
    if col == "health_exp_pc":
        return f"${delta:+,.0f}"
    return f"{delta:+.2f}"

for col_widget, (label, col) in zip([m1, m2, m3, m4], INDICATORS.items()):
    lv = last_row[col] if not pd.isna(last_row[col]) else None
    val_str, val_num = fmt_val(col, lv)
    delta_str = get_delta(col, val_num, prev_row) if val_num else None
    col_widget.metric(label=label, value=val_str, delta=delta_str)

st.caption(f"Values for {last_year}. Delta compared to {prev_year}.")

st.markdown("")

# =============================================================================
# SECTION 2 — HISTORICAL CHART
# =============================================================================

st.markdown('<div class="section-card">', unsafe_allow_html=True)
st.markdown('<p class="section-label">Historical Trend</p>', unsafe_allow_html=True)
st.markdown('<p class="section-title">Evolution over time</p>', unsafe_allow_html=True)

year_range = st.slider(
    "Year range",
    min_value=int(df["year"].min()),
    max_value=int(df["year"].max()),
    value=(2000, int(df["year"].max())),
    step=1,
    key="chart_years"
)

chart_df = country_df[
    (country_df["year"] >= year_range[0]) &
    (country_df["year"] <= year_range[1])
]

def make_indicator_chart(label, col_name, color):
    """Build a single line chart for one indicator."""
    global_avg = df.groupby("year")[col_name].mean()
    avg_df = global_avg[
        (global_avg.index >= year_range[0]) &
        (global_avg.index <= year_range[1])
    ]

    fig = go.Figure()

    # Country line
    fig.add_trace(go.Scatter(
        x=chart_df["year"],
        y=chart_df[col_name],
        name=country,
        mode="lines+markers",
        line=dict(color=color, width=2.5),
        marker=dict(size=5),
        hovertemplate="%{x}: %{y:.2f}<extra></extra>"
    ))

    # Global average line (dashed)
    fig.add_trace(go.Scatter(
        x=avg_df.index,
        y=avg_df.values,
        name="Global avg",
        mode="lines",
        line=dict(color=color, width=1.5, dash="dot"),
        opacity=0.45,
        hovertemplate="%{x}: %{y:.2f}<extra></extra>"
    ))

    # COVID line
    if year_range[0] <= 2020 <= year_range[1]:
        fig.add_vline(
            x=2020,
            line_dash="dash",
            line_color="#e74c3c",
            line_width=1.5,
            annotation_text="COVID-19",
            annotation_font=dict(color="#e74c3c", size=10),
            annotation_position="top right"
        )

    fig.update_layout(
        title=dict(text=label, font=dict(size=13, color="#1a1a2e"), x=0),
        height=280,
        plot_bgcolor="white",
        paper_bgcolor="white",
        margin=dict(l=10, r=10, t=36, b=10),
        legend=dict(
            orientation="h",
            yanchor="bottom", y=1.02,
            xanchor="right", x=1,
            font=dict(size=10)
        ),
        xaxis=dict(gridcolor="#f5f5f5", title=""),
        yaxis=dict(gridcolor="#f5f5f5"),
        hovermode="x unified"
    )
    return fig

# Row 1 — Physicians and Hospital beds
row1_c1, row1_c2 = st.columns(2, gap="medium")
with row1_c1:
    st.plotly_chart(
        make_indicator_chart("Physicians per 1,000", "physicians_per_1000", "#1a7a4a"),
        use_container_width=True
    )
with row1_c2:
    st.plotly_chart(
        make_indicator_chart("Hospital beds per 1,000", "beds_per_1000", "#f4a020"),
        use_container_width=True
    )

# Row 2 — Nurses and Health expenditure
row2_c1, row2_c2 = st.columns(2, gap="medium")
with row2_c1:
    st.plotly_chart(
        make_indicator_chart("Nurses per 1,000", "nurses_per_1000", "#3b82f6"),
        use_container_width=True
    )
with row2_c2:
    st.plotly_chart(
        make_indicator_chart("Health expenditure (USD)", "health_exp_pc", "#8b5cf6"),
        use_container_width=True
    )

st.caption("Solid line = selected country. Dotted line = global average across all 50 countries.")
st.markdown('</div>', unsafe_allow_html=True)

# =============================================================================
# SECTION 3 — RADAR CHART
# =============================================================================

st.markdown('<div class="section-card">', unsafe_allow_html=True)
st.markdown('<p class="section-label">Profile</p>', unsafe_allow_html=True)
st.markdown('<p class="section-title">Country vs global average</p>', unsafe_allow_html=True)

radar_year = st.slider(
    "Reference year for radar",
    min_value=int(df["year"].min()),
    max_value=int(df["year"].max()),
    value=int(df["year"].max()),
    key="radar_year"
)

country_vals = country_df[country_df["year"] == radar_year]
global_vals  = df[df["year"] == radar_year]

if not country_vals.empty:
    # Normalise 0-100 based on global min/max
    norm_country = []
    norm_global  = []
    for col in IND_COLS:
        gmin = df[col].min()
        gmax = df[col].max()
        rng  = gmax - gmin if gmax != gmin else 1
        c_val = country_vals.iloc[0][col]
        g_val = global_vals[col].mean()
        norm_country.append(round((c_val - gmin) / rng * 100, 1) if not pd.isna(c_val) else 0)
        norm_global.append(round((g_val - gmin) / rng * 100, 1) if not pd.isna(g_val) else 0)

    categories = IND_LABELS + [IND_LABELS[0]]
    norm_country_plot = norm_country + [norm_country[0]]
    norm_global_plot  = norm_global  + [norm_global[0]]

    fig_radar = go.Figure()

    fig_radar.add_trace(go.Scatterpolar(
        r=norm_country_plot,
        theta=categories,
        fill="toself",
        fillcolor="rgba(26,122,74,0.15)",
        line=dict(color="#1a7a4a", width=2.5),
        name=country,
        hovertemplate="%{theta}: %{r:.1f}<extra></extra>"
    ))

    fig_radar.add_trace(go.Scatterpolar(
        r=norm_global_plot,
        theta=categories,
        fill="toself",
        fillcolor="rgba(244,160,32,0.1)",
        line=dict(color="#f4a020", width=2, dash="dot"),
        name="Global average",
        hovertemplate="%{theta}: %{r:.1f}<extra></extra>"
    ))

    fig_radar.update_layout(
        polar=dict(
            radialaxis=dict(visible=True, range=[0, 100], tickfont=dict(size=10)),
            angularaxis=dict(tickfont=dict(size=11))
        ),
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=-0.15, xanchor="center", x=0.5),
        height=420,
        margin=dict(l=40, r=40, t=20, b=60),
        paper_bgcolor="white",
    )

    st.plotly_chart(fig_radar, use_container_width=True)
    st.caption("Values normalised 0–100 based on global min/max across all countries and years.")
else:
    st.info(f"No data available for {country} in {radar_year}.")

st.markdown('</div>', unsafe_allow_html=True)

# =============================================================================
# SECTION 4 — DATA TABLE + DOWNLOADS
# =============================================================================

st.markdown('<div class="section-card">', unsafe_allow_html=True)
st.markdown('<p class="section-label">Raw Data</p>', unsafe_allow_html=True)
st.markdown('<p class="section-title">Full historical dataset</p>', unsafe_allow_html=True)

table_range = st.slider(
    "Filter by year",
    min_value=int(df["year"].min()),
    max_value=int(df["year"].max()),
    value=(2000, int(df["year"].max())),
    key="table_years"
)

table_df = country_df[
    (country_df["year"] >= table_range[0]) &
    (country_df["year"] <= table_range[1])
][["year"] + IND_COLS + ["population"]].rename(columns={
    "year":                "Year",
    "physicians_per_1000": "Physicians /1k",
    "beds_per_1000":       "Hospital beds /1k",
    "nurses_per_1000":     "Nurses /1k",
    "health_exp_pc":       "Health exp. (USD)",
    "population":          "Population",
})

st.dataframe(
    table_df.sort_values("Year", ascending=False).reset_index(drop=True),
    use_container_width=True,
    height=300
)

# Download CSV
csv_bytes = table_df.to_csv(index=False).encode("utf-8")
st.download_button(
    label="⬇️ Download CSV",
    data=csv_bytes,
    file_name=f"{country.replace(' ', '_')}_health_data.csv",
    mime="text/csv",
    key="download_csv"
)

st.markdown('</div>', unsafe_allow_html=True)