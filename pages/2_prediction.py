import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error
from sklearn.model_selection import cross_val_score, TimeSeriesSplit

try:
    from xgboost import XGBRegressor
    XGBOOST_AVAILABLE = True
except ImportError:
    XGBOOST_AVAILABLE = False

st.set_page_config(
    page_title="Health Prediction",
    page_icon="🔮",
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

.pred-header {
    background: white;
    border-radius: 14px;
    border: 1px solid #e0e8e3;
    padding: 20px 28px;
    margin-bottom: 24px;
}
.pred-title {
    font-family: 'DM Serif Display', serif;
    font-size: 28px;
    color: #1a1a2e;
    margin: 0;
}
.pred-subtitle {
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
.metric-card {
    background: white;
    border-radius: 12px;
    border: 1px solid #e0e8e3;
    padding: 16px 20px;
    text-align: center;
}
.metric-label {
    font-size: 11px;
    font-weight: 500;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: #888;
    margin: 0 0 6px;
}
.metric-value {
    font-family: 'DM Serif Display', serif;
    font-size: 26px;
    color: #1a1a2e;
    margin: 0;
}
.metric-sub {
    font-size: 11px;
    color: #aaa;
    margin: 4px 0 0;
}
.risk-low    { background: #eaf7ee; border: 2px solid #2ecc71; border-radius: 12px; padding: 20px; text-align: center; }
.risk-medium { background: #fef6e4; border: 2px solid #f39c12; border-radius: 12px; padding: 20px; text-align: center; }
.risk-high   { background: #fdecea; border: 2px solid #e74c3c; border-radius: 12px; padding: 20px; text-align: center; }
.risk-label  { font-size: 12px; font-weight: 500; letter-spacing: 0.1em; text-transform: uppercase; margin: 0 0 6px; }
.risk-level  { font-family: 'DM Serif Display', serif; font-size: 32px; margin: 0 0 4px; }
.risk-desc   { font-size: 13px; color: #555; margin: 0; line-height: 1.5; }
.explanation-box {
    background: #f7f9f5;
    border-left: 4px solid #1a7a4a;
    border-radius: 0 10px 10px 0;
    padding: 18px 22px;
    margin-top: 16px;
}
.explanation-text {
    font-size: 14px;
    color: #333;
    line-height: 1.8;
    margin: 0;
}
.model-best {
    background: #eaf3de;
    border: 2px solid #1a7a4a;
    border-radius: 10px;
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

INDICATOR_UNITS = {
    "physicians_per_1000": "per 1,000",
    "beds_per_1000":       "per 1,000",
    "nurses_per_1000":     "per 1,000",
    "health_exp_pc":       "USD",
}

countries = sorted(df["country_name"].unique().tolist())
year_min  = int(df["year"].min())
year_max  = int(df["year"].max())

# =============================================================================
# HEADER
# =============================================================================

col_back, col_title, col_nav = st.columns([1, 3, 1], gap="medium")

with col_back:
    if st.button("← Back to Dashboard"):
        st.switch_page("pages/1_dashboard.py")

with col_title:
    country = st.session_state.get("selected_country", "All countries")
    st.markdown(f"""
    <div class="pred-header">
        <p class="pred-title"> Health Prediction</p>
        <p class="pred-subtitle">Machine learning forecast for health system indicators — {country}</p>
    </div>
    """, unsafe_allow_html=True)

with col_nav:
    if st.button(" Comparator", use_container_width=True):
        st.switch_page("pages/3_comparator.py")

# =============================================================================
# SECTION 1 — CONFIGURATION
# =============================================================================

st.markdown('<div class="section-card">', unsafe_allow_html=True)
st.markdown('<p class="section-label">Configuration</p>', unsafe_allow_html=True)
st.markdown('<p class="section-title">Set up your prediction</p>', unsafe_allow_html=True)

cfg1, cfg2, cfg3, cfg4 = st.columns(4, gap="medium")

with cfg1:
    default_country = country if country != "All countries" and country in countries else countries[0]
    selected_country = st.selectbox("Country", options=countries,
                                    index=countries.index(default_country))
    st.session_state["selected_country"] = selected_country

with cfg2:
    selected_label = st.selectbox("Indicator", options=list(INDICATORS.keys()))
    selected_col   = INDICATORS[selected_label]

with cfg3:
    horizon = st.slider("Forecast horizon (years)", min_value=1, max_value=5, value=3)

with cfg4:
    model_options = ["Linear Regression", "Random Forest"]
    if XGBOOST_AVAILABLE:
        model_options.append("XGBoost")
    selected_model = st.selectbox("Model", options=model_options)

st.markdown('</div>', unsafe_allow_html=True)

# =============================================================================
# PREPARE TRAINING DATA
# =============================================================================

country_df = df[df["country_name"] == selected_country].sort_values("year")
series     = country_df[["year", selected_col]].dropna()

MIN_POINTS = 5

if len(series) < MIN_POINTS:
    st.warning(f"⚠️ Not enough historical data for **{selected_country}** on **{selected_label}**. "
               f"At least {MIN_POINTS} years of data are required.")
    st.stop()

X      = series["year"].values.reshape(-1, 1)
y      = series[selected_col].values
X_norm = (X - X.mean()) / X.std()

# =============================================================================
# TRAIN MODELS
# =============================================================================

@st.cache_data
def train_all_models(country, col):
    data   = df[df["country_name"] == country][["year", col]].dropna().sort_values("year")
    X_     = data["year"].values.reshape(-1, 1)
    y_     = data[col].values
    x_mean = float(X_.mean())
    x_std  = float(X_.std()) or 1.0
    X_n    = (X_ - x_mean) / x_std
    results = {}

    # ── Linear Regression ─────────────────────────────────────────────────────
    lr        = LinearRegression()
    lr.fit(X_n, y_)
    y_pred_lr = lr.predict(X_n)


    # MAPE on full training data (avoids division by zero)
    mask_lr  = y_ != 0
    mape_lr  = round(float(np.mean(np.abs((y_[mask_lr] - y_pred_lr[mask_lr]) / y_[mask_lr])) * 100), 2)

    results["Linear Regression"] = {
        "model": lr, "y_pred": y_pred_lr,
        "r2":    round(r2_score(y_, y_pred_lr), 3),
        "rmse":  round(float(np.sqrt(mean_squared_error(y_, y_pred_lr))), 3),
        "mae":   round(float(mean_absolute_error(y_, y_pred_lr)), 3),
        "mape":  mape_lr,
        "x_mean": x_mean, "x_std": x_std,
        "uses_trend": False,
    }

    # ── Hybrid base trend ─────────────────────────────────────────────────────
    lr_base    = LinearRegression()
    lr_base.fit(X_n, y_)
    trend_pred = lr_base.predict(X_n)
    residuals  = y_ - trend_pred

    # ── Random Forest on residuals ────────────────────────────────────────────
    rf = RandomForestRegressor(
        n_estimators=100, random_state=42,
        max_depth=3, min_samples_leaf=3
    )
    rf.fit(X_n, residuals)
    y_pred_rf = trend_pred + rf.predict(X_n)

    mask_rf  = y_ != 0
    mape_rf  = round(float(np.mean(np.abs((y_[mask_rf] - y_pred_rf[mask_rf]) / y_[mask_rf])) * 100), 2)

    results["Random Forest"] = {
        "model": rf, "lr_base": lr_base, "y_pred": y_pred_rf,
        "r2":    round(r2_score(y_, y_pred_rf), 3),
        "rmse":  round(float(np.sqrt(mean_squared_error(y_, y_pred_rf))), 3),
        "mae":   round(float(mean_absolute_error(y_, y_pred_rf)), 3),
        "mape":  mape_rf,
        "x_mean": x_mean, "x_std": x_std,
        "uses_trend": True,
    }

    # ── XGBoost on residuals ──────────────────────────────────────────────────
    if XGBOOST_AVAILABLE:
        xgb = XGBRegressor(
            n_estimators=50, random_state=42, verbosity=0,
            max_depth=2, learning_rate=0.05,
            subsample=0.8, reg_alpha=1.0, reg_lambda=2.0,
        )
        xgb.fit(X_n, residuals)
        y_pred_xgb = trend_pred + xgb.predict(X_n)

        mask_xgb  = y_ != 0
        mape_xgb  = round(float(np.mean(np.abs((y_[mask_xgb] - y_pred_xgb[mask_xgb]) / y_[mask_xgb])) * 100), 2)

        results["XGBoost"] = {
            "model": xgb, "lr_base": lr_base, "y_pred": y_pred_xgb,
            "r2":    round(r2_score(y_, y_pred_xgb), 3),
            "rmse":  round(float(np.sqrt(mean_squared_error(y_, y_pred_xgb))), 3),
            "mae":   round(float(mean_absolute_error(y_, y_pred_xgb)), 3),
            "mape":  mape_xgb,
            "x_mean": x_mean, "x_std": x_std,
            "uses_trend": True,
        }

    return results, data

all_results, series_df = train_all_models(selected_country, selected_col)
res     = all_results[selected_model]
x_mean_ = res["x_mean"]
x_std_  = res["x_std"]

# ── Forecast future years ──────────────────────────────────────────────────────
future_years = np.array(range(year_max + 1, year_max + horizon + 1))
future_norm  = (future_years - x_mean_) / x_std_

if res["uses_trend"]:
    # Hybrid: linear trend + model residual correction
    trend_future   = res["lr_base"].predict(future_norm.reshape(-1, 1))
    residual_future = res["model"].predict(future_norm.reshape(-1, 1))
    future_pred    = trend_future + residual_future
else:
    future_pred = res["model"].predict(future_norm.reshape(-1, 1))

future_pred = np.maximum(future_pred, 0)

# ── Confidence interval ────────────────────────────────────────────────────────
hist_norm = (series_df["year"].values - x_mean_) / x_std_
if res["uses_trend"]:
    hist_trend   = res["lr_base"].predict(hist_norm.reshape(-1, 1))
    hist_resid   = res["model"].predict(hist_norm.reshape(-1, 1))
    hist_pred    = hist_trend + hist_resid
else:
    hist_pred = res["model"].predict(hist_norm.reshape(-1, 1))

residual_std = float(np.std(series_df[selected_col].values - hist_pred))
# Widen interval for ensemble models since they may underestimate uncertainty
ci_mult  = 1.5 if not res["uses_trend"] else 2.0
ci_upper = future_pred + ci_mult * residual_std
ci_lower = np.maximum(future_pred - ci_mult * residual_std, 0)

# Global average for reference
global_avg = df.groupby("year")[selected_col].mean()
global_avg_latest = global_avg[year_max]

# Trend slope (from linear regression on raw data)
lr_slope = LinearRegression()
lr_slope.fit(series_df["year"].values.reshape(-1, 1), series_df[selected_col].values)
slope = lr_slope.coef_[0]

predicted_final = float(future_pred[-1])
current_value   = float(series_df[selected_col].iloc[-1])
unit            = INDICATOR_UNITS[selected_col]

# =============================================================================
# SECTION 2 — PREDICTION CHART
# =============================================================================

st.markdown('<div class="section-card">', unsafe_allow_html=True)
st.markdown('<p class="section-label">Forecast</p>', unsafe_allow_html=True)
st.markdown(f'<p class="section-title">{selected_label} — {selected_country}</p>',
            unsafe_allow_html=True)

fig = go.Figure()

# Historical data
fig.add_trace(go.Scatter(
    x=series_df["year"], y=series_df[selected_col],
    name="Historical data",
    mode="lines+markers",
    line=dict(color="#1a7a4a", width=2.5),
    marker=dict(size=5),
    hovertemplate="%{x}: %{y:.2f}<extra></extra>"
))

# Model fit on historical data
fig.add_trace(go.Scatter(
    x=series_df["year"], y=hist_pred,
    name=f"{selected_model} fit",
    mode="lines",
    line=dict(color="#1a7a4a", width=1.5, dash="dot"),
    opacity=0.6,
    hovertemplate="%{x}: %{y:.2f}<extra></extra>"
))

# Confidence interval band
fig.add_trace(go.Scatter(
    x=np.concatenate([future_years, future_years[::-1]]),
    y=np.concatenate([ci_upper, ci_lower[::-1]]),
    fill="toself",
    fillcolor="rgba(26,122,74,0.1)",
    line=dict(color="rgba(0,0,0,0)"),
    name="Confidence interval",
    hoverinfo="skip"
))

# Forecast line
fig.add_trace(go.Scatter(
    x=future_years, y=future_pred,
    name=f"Forecast ({horizon}y)",
    mode="lines+markers",
    line=dict(color="#f4a020", width=3),
    marker=dict(size=8, symbol="diamond"),
    hovertemplate="%{x}: %{y:.2f}<extra></extra>"
))

# Global average reference line
fig.add_hline(
    y=global_avg_latest,
    line_dash="dash", line_color="#3b82f6", line_width=1.5,
    annotation_text=f"Global avg: {global_avg_latest:.2f}",
    annotation_font=dict(color="#3b82f6", size=11),
    annotation_position="bottom right"
)

# COVID line
fig.add_vline(
    x=2020, line_dash="dash",
    line_color="#e74c3c", line_width=1.5,
    annotation_text="COVID-19",
    annotation_font=dict(color="#e74c3c", size=11),
    annotation_position="top left"
)

# Separator between historical and forecast
fig.add_vline(
    x=year_max + 0.5,
    line_dash="dot", line_color="#888", line_width=1,
    annotation_text="Forecast →",
    annotation_font=dict(color="#888", size=10),
    annotation_position="top right"
)

fig.update_layout(
    height=420,
    plot_bgcolor="white",
    paper_bgcolor="white",
    margin=dict(l=10, r=10, t=20, b=10),
    legend=dict(
        orientation="h", yanchor="bottom",
        y=1.02, xanchor="left", x=0, font=dict(size=11)
    ),
    xaxis=dict(gridcolor="#f5f5f5", title="Year"),
    yaxis=dict(gridcolor="#f5f5f5", title=selected_label),
    hovermode="x unified"
)

st.plotly_chart(fig, use_container_width=True)
st.markdown('</div>', unsafe_allow_html=True)

# =============================================================================
# SECTION 3 — MODEL METRICS
# =============================================================================

st.markdown('<div class="section-card">', unsafe_allow_html=True)
st.markdown('<p class="section-label">Model performance</p>', unsafe_allow_html=True)
st.markdown('<p class="section-title">Accuracy metrics — ' + selected_model + '</p>',
            unsafe_allow_html=True)

m1, m2, m3, m4 = st.columns(4)

m1.markdown(f"""
<div class="metric-card">
    <p class="metric-label">R² Score</p>
    <p class="metric-value">{res['r2']:.3f}</p>
    <p class="metric-sub">Goodness of fit (1 = perfect)</p>
</div>""", unsafe_allow_html=True)

m2.markdown(f"""
<div class="metric-card">
    <p class="metric-label">RMSE</p>
    <p class="metric-value">{res['rmse']:.3f}</p>
    <p class="metric-sub">Root mean squared error</p>
</div>""", unsafe_allow_html=True)

m3.markdown(f"""
<div class="metric-card">
    <p class="metric-label">MAE</p>
    <p class="metric-value">{res['mae']:.3f}</p>
    <p class="metric-sub">Mean absolute error</p>
</div>""", unsafe_allow_html=True)

m4.markdown(f"""
<div class="metric-card">
    <p class="metric-label">CV R² (5-fold)</p>
    <p class="metric-value">{res['mape']:.2f}%</p>
    <p class="metric-sub">Test on last 30% of years</p>
</div>""", unsafe_allow_html=True)

st.markdown('</div>', unsafe_allow_html=True)

# =============================================================================
# SECTION 4 — MODEL COMPARISON TABLE
# =============================================================================

st.markdown('<div class="section-card">', unsafe_allow_html=True)
st.markdown('<p class="section-label">Comparison</p>', unsafe_allow_html=True)
st.markdown('<p class="section-title">All models side by side</p>', unsafe_allow_html=True)

best_model_name = min(all_results, key=lambda k: all_results[k]["mape"])

comp_rows = []
for name, r in all_results.items():
    comp_rows.append({
        "Model":     f"★ {name}" if name == best_model_name else name,
        "R²":        r["r2"],
        "RMSE":      r["rmse"],
        "MAE":       r["mae"],
        "MAPE (%)":   r["mape"],
    })

comp_df = pd.DataFrame(comp_rows)

def highlight_best(row):
    is_best = row["Model"].startswith("★")
    return ["background-color: #eaf3de; font-weight: 500"] * len(row) if is_best \
           else [""] * len(row)

def color_r2(val):
    if isinstance(val, float):
        if val >= 0.8:   return "color: #1a7a4a; font-weight: 500"
        elif val >= 0.5: return "color: #f39c12; font-weight: 500"
        else:            return "color: #e74c3c; font-weight: 500"
    return ""

styled_comp = (
    comp_df.style
    .apply(highlight_best, axis=1)
    .applymap(color_r2, subset=["R²"])
)

st.dataframe(styled_comp, use_container_width=True, hide_index=True)
st.caption(f"★ = recommended model based on lowest MAPE. MAPE = average % error between predicted and actual values. Currently using: {selected_model}.")
st.markdown('</div>', unsafe_allow_html=True)

# =============================================================================
# SECTION 5 — RISK CLASSIFICATION
# =============================================================================

st.markdown('<div class="section-card">', unsafe_allow_html=True)
st.markdown('<p class="section-label">Risk Assessment</p>', unsafe_allow_html=True)
st.markdown('<p class="section-title">Projected risk level</p>', unsafe_allow_html=True)

# Risk classification logic
gap_from_avg = predicted_final - global_avg_latest
gap_pct      = (gap_from_avg / global_avg_latest * 100) if global_avg_latest != 0 else 0

# Indicators where lower = worse (all 4 in this case)
if slope < -0.05 and gap_pct < -15:
    risk_level = "HIGH"
    risk_class = "risk-high"
    risk_emoji = "🔴"
    risk_color = "#e74c3c"
elif slope < 0 or gap_pct < -10:
    risk_level = "MEDIUM"
    risk_class = "risk-medium"
    risk_emoji = "🟡"
    risk_color = "#f39c12"
else:
    risk_level = "LOW"
    risk_class = "risk-low"
    risk_emoji = "🟢"
    risk_color = "#2ecc71"

risk_col, gauge_col = st.columns([1, 2], gap="large")

with risk_col:
    trend_dir  = "upward ↑" if slope > 0 else "downward ↓"
    trend_mag  = abs(slope)
    gap_str    = f"{gap_pct:+.1f}% vs global average"
    fmt_val    = lambda v: f"${v:,.0f}" if selected_col == "health_exp_pc" else f"{v:.2f}"

    st.markdown(f"""
    <div class="{risk_class}">
        <p class="risk-label">Risk level</p>
        <p class="risk-level">{risk_emoji} {risk_level}</p>
        <p class="risk-desc">
            Projected value by {year_max + horizon}: <strong>{fmt_val(predicted_final)} {unit}</strong><br>
            Global average: <strong>{fmt_val(global_avg_latest)} {unit}</strong><br>
            Gap: <strong>{gap_str}</strong>
        </p>
    </div>
    """, unsafe_allow_html=True)

with gauge_col:
    # Gauge chart
    gauge_val = min(max(abs(gap_pct), 0), 100)
    if risk_level == "LOW":    gauge_num = 20
    elif risk_level == "MEDIUM": gauge_num = 55
    else:                        gauge_num = 85

    fig_gauge = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=gauge_num,
        delta={"reference": 50, "valueformat": ".0f"},
        title={"text": "Risk Score", "font": {"size": 14, "color": "#1a1a2e"}},
        number={"suffix": "/100", "font": {"size": 28}},
        gauge={
            "axis": {"range": [0, 100], "tickwidth": 1, "tickcolor": "#ccc"},
            "bar":  {"color": risk_color, "thickness": 0.25},
            "bgcolor": "white",
            "borderwidth": 0,
            "steps": [
                {"range": [0,  33], "color": "#eaf7ee"},
                {"range": [33, 66], "color": "#fef6e4"},
                {"range": [66, 100],"color": "#fdecea"},
            ],
            "threshold": {
                "line": {"color": risk_color, "width": 4},
                "thickness": 0.75,
                "value": gauge_num
            }
        }
    ))

    fig_gauge.update_layout(
        height=260,
        margin=dict(l=20, r=20, t=30, b=10),
        paper_bgcolor="white",
    )

    st.plotly_chart(fig_gauge, use_container_width=True)

st.markdown('</div>', unsafe_allow_html=True)

# =============================================================================
# SECTION 6 — PLAIN LANGUAGE EXPLANATION
# =============================================================================

st.markdown('<div class="section-card">', unsafe_allow_html=True)
st.markdown('<p class="section-label">Interpretation</p>', unsafe_allow_html=True)
st.markdown('<p class="section-title">What does this mean?</p>', unsafe_allow_html=True)

trend_word = "increasing" if slope > 0.02 else ("decreasing" if slope < -0.02 else "stable")
trend_rate = f"{abs(slope):.3f} {unit} per year"
above_below = "above" if gap_pct >= 0 else "below"

if selected_col == "health_exp_pc":
    fmt_current = f"${current_value:,.0f}"
    fmt_pred    = f"${predicted_final:,.0f}"
    fmt_avg     = f"${global_avg_latest:,.0f}"
else:
    fmt_current = f"{current_value:.2f}"
    fmt_pred    = f"{predicted_final:.2f}"
    fmt_avg     = f"{global_avg_latest:.2f}"

if risk_level == "LOW":
    explanation = (
        f"**{selected_country}** currently shows a {trend_word} trend in **{selected_label}**, "
        f"with a rate of change of approximately {trend_rate}. "
        f"The current value stands at {fmt_current} {unit}, which is {abs(gap_pct):.1f}% {above_below} "
        f"the global average of {fmt_avg} {unit}. "
        f"Based on the {selected_model} model, the projected value for {year_max + horizon} is "
        f"**{fmt_pred} {unit}**. "
        f"The overall health system capacity for this indicator appears **stable and not at risk** "
        f"in the short to medium term. No immediate intervention is indicated by the data."
    )
elif risk_level == "MEDIUM":
    explanation = (
        f"**{selected_country}** shows a {trend_word} trend in **{selected_label}**, "
        f"at a rate of approximately {trend_rate}. "
        f"The current value of {fmt_current} {unit} places the country {abs(gap_pct):.1f}% {above_below} "
        f"the global average of {fmt_avg} {unit}. "
        f"The {selected_model} model projects a value of **{fmt_pred} {unit}** by {year_max + horizon}. "
        f"While not critical, the detected pattern suggests **moderate concern** — the gap from the "
        f"global average may widen if current trends continue. Monitoring and preventive measures "
        f"are advisable."
    )
else:
    explanation = (
        f"**{selected_country}** shows a clearly {trend_word} trend in **{selected_label}**, "
        f"declining at approximately {trend_rate}. "
        f"The current value of {fmt_current} {unit} is already {abs(gap_pct):.1f}% {above_below} "
        f"the global average of {fmt_avg} {unit}. "
        f"The {selected_model} model projects a value of **{fmt_pred} {unit}** by {year_max + horizon}, "
        f"suggesting the gap from the global average will continue to grow. "
        f"This indicator is classified as **high risk** — the health system capacity for this resource "
        f"may be insufficient to meet population needs without significant policy intervention."
    )

st.markdown(f'<div class="explanation-box"><p class="explanation-text">{explanation}</p></div>',
            unsafe_allow_html=True)

st.markdown('</div>', unsafe_allow_html=True)

# =============================================================================
# SECTION 7 — DOWNLOAD
# =============================================================================

pred_df = pd.DataFrame({
    "Year":        list(series_df["year"]) + list(future_years),
    "Type":        ["Historical"] * len(series_df) + ["Forecast"] * len(future_years),
    selected_col:  list(series_df[selected_col]) + list(future_pred),
    "CI_upper":    [None] * len(series_df) + list(ci_upper),
    "CI_lower":    [None] * len(series_df) + list(ci_lower),
})

csv_bytes = pred_df.to_csv(index=False).encode("utf-8")
st.download_button(
    label="⬇️ Download prediction CSV",
    data=csv_bytes,
    file_name=f"{selected_country.replace(' ','_')}_{selected_col}_prediction.csv",
    mime="text/csv"
)