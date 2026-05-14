import streamlit as st

st.set_page_config(
    page_title="About — Global Health Resources",
    page_icon="🏥",
    layout="wide"
)

# =============================================================================
# CSS
# =============================================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display&family=DM+Sans:wght@300;400;500&display=swap');

html, body, [data-testid="stAppViewContainer"] {
    background-color: #f7f9f5;
    font-family: 'DM Sans', sans-serif;
}
#MainMenu { visibility: hidden; }
footer    { visibility: hidden; }
header    { visibility: hidden; }

.about-hero {
    background: #1a7a4a;
    border-radius: 16px;
    padding: 52px 48px;
    margin-bottom: 40px;
    position: relative;
    overflow: hidden;
}
.about-hero::before {
    content: '';
    position: absolute;
    top: -60px; right: -60px;
    width: 240px; height: 240px;
    border-radius: 50%;
    background: rgba(255,255,255,0.06);
}
.about-hero::after {
    content: '';
    position: absolute;
    bottom: -40px; left: 30%;
    width: 160px; height: 160px;
    border-radius: 50%;
    background: rgba(255,255,255,0.04);
}
.hero-label {
    font-family: 'DM Sans', sans-serif;
    font-size: 11px;
    font-weight: 500;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    color: rgba(255,255,255,0.6);
    margin: 0 0 12px;
}
.hero-title {
    font-family: 'DM Serif Display', serif;
    font-size: 42px;
    color: white;
    margin: 0 0 16px;
    line-height: 1.15;
}
.hero-sub {
    font-size: 16px;
    color: rgba(255,255,255,0.8);
    margin: 0;
    max-width: 620px;
    line-height: 1.7;
}
.stat-row {
    display: flex;
    gap: 32px;
    margin-top: 32px;
    flex-wrap: wrap;
}
.stat-item {
    display: flex;
    flex-direction: column;
    gap: 2px;
}
.stat-number {
    font-family: 'DM Serif Display', serif;
    font-size: 28px;
    color: white;
    line-height: 1;
}
.stat-label {
    font-size: 12px;
    color: rgba(255,255,255,0.6);
    letter-spacing: 0.05em;
}

.section-label {
    font-size: 11px;
    font-weight: 500;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    color: #1a7a4a;
    margin: 0 0 8px;
}
.section-title {
    font-family: 'DM Serif Display', serif;
    font-size: 26px;
    color: #1a1a2e;
    margin: 0 0 20px;
}
.section-body {
    font-size: 15px;
    color: #444;
    line-height: 1.8;
    margin: 0 0 12px;
}

.indicator-card {
    background: white;
    border-radius: 12px;
    border: 1px solid #e8ede9;
    padding: 20px 22px;
    height: 100%;
}
.indicator-icon {
    font-size: 24px;
    margin-bottom: 10px;
}
.indicator-name {
    font-family: 'DM Serif Display', serif;
    font-size: 17px;
    color: #1a1a2e;
    margin: 0 0 6px;
}
.indicator-code {
    font-size: 11px;
    font-weight: 500;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: #1a7a4a;
    margin: 0 0 10px;
}
.indicator-desc {
    font-size: 13px;
    color: #666;
    line-height: 1.65;
    margin: 0;
}

.source-card {
    background: white;
    border-radius: 12px;
    border: 1px solid #e8ede9;
    padding: 28px 32px;
    display: flex;
    gap: 24px;
    align-items: flex-start;
}
.source-logo {
    width: 48px;
    height: 48px;
    border-radius: 10px;
    background: #eaf3de;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    font-size: 22px;
}
.source-title {
    font-family: 'DM Serif Display', serif;
    font-size: 18px;
    color: #1a1a2e;
    margin: 0 0 6px;
}
.source-desc {
    font-size: 14px;
    color: #666;
    line-height: 1.7;
    margin: 0;
}

.risk-row {
    display: flex;
    gap: 12px;
    margin-top: 16px;
    flex-wrap: wrap;
}
.risk-badge {
    display: flex;
    align-items: center;
    gap: 8px;
    background: white;
    border-radius: 8px;
    border: 1px solid #e8ede9;
    padding: 10px 16px;
    font-size: 13px;
    color: #444;
}
.risk-dot {
    width: 10px;
    height: 10px;
    border-radius: 50%;
    flex-shrink: 0;
}

.model-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 14px;
    margin-top: 16px;
}
.model-card {
    background: white;
    border-radius: 10px;
    border: 1px solid #e8ede9;
    padding: 16px 18px;
}
.model-name {
    font-weight: 500;
    font-size: 14px;
    color: #1a1a2e;
    margin: 0 0 4px;
}
.model-desc {
    font-size: 12px;
    color: #888;
    line-height: 1.5;
    margin: 0;
}

.divider-line {
    height: 1px;
    background: #e8ede9;
    margin: 40px 0;
}

.context-box {
    background: white;
    border-radius: 12px;
    border-left: 4px solid #1a7a4a;
    border-top: 1px solid #e8ede9;
    border-right: 1px solid #e8ede9;
    border-bottom: 1px solid #e8ede9;
    padding: 24px 28px;
}
.context-quote {
    font-family: 'DM Serif Display', serif;
    font-size: 18px;
    color: #1a1a2e;
    line-height: 1.6;
    margin: 0 0 12px;
    font-style: italic;
}
.context-desc {
    font-size: 14px;
    color: #666;
    line-height: 1.7;
    margin: 0;
}

.tech-pill {
    display: inline-block;
    background: #eaf3de;
    color: #27500a;
    font-size: 12px;
    font-weight: 500;
    padding: 4px 12px;
    border-radius: 20px;
    margin: 3px;
}
</style>
""", unsafe_allow_html=True)

# =============================================================================
# BACK BUTTON
# =============================================================================

if st.button("← Back to Map", key="back_btn"):
    st.switch_page("app.py")

# =============================================================================
# HERO
# =============================================================================

st.markdown("""
<div class="about-hero">
    <p class="hero-label">About this project</p>
    <p class="hero-title">Global Health<br>Resources Dashboard</p>
    <p class="hero-sub">
        An interactive platform for visualising, analysing and forecasting
        the evolution of health system capacity across the world —
        built on open data from the World Bank.
    </p>
    <div class="stat-row">
        <div class="stat-item">
            <span class="stat-number">50</span>
            <span class="stat-label">Countries</span>
        </div>
        <div class="stat-item">
            <span class="stat-number">25</span>
            <span class="stat-label">Years of data</span>
        </div>
        <div class="stat-item">
            <span class="stat-number">4</span>
            <span class="stat-label">Health indicators</span>
        </div>
        <div class="stat-item">
            <span class="stat-number">3</span>
            <span class="stat-label">Prediction models</span>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# =============================================================================
# WHAT IS THIS
# =============================================================================

st.markdown('<p class="section-label">Overview</p>', unsafe_allow_html=True)
st.markdown('<p class="section-title">What is this dashboard?</p>', unsafe_allow_html=True)
st.markdown("""
<p class="section-body">
    This dashboard was developed as a Final Degree Project in Computer Engineering.
    Its purpose is to provide an accessible, data-driven tool for exploring the state
    of health systems around the world — with a particular focus on human and
    infrastructural resources.
</p>
<p class="section-body">
    Users can explore an interactive world map, dive into detailed country dashboards,
    compare two countries side by side, and generate short-term predictions for any
    health indicator using machine learning models. All results are accompanied by
    plain-language explanations so that anyone — regardless of technical background —
    can interpret them.
</p>
""", unsafe_allow_html=True)

st.markdown('<div class="divider-line"></div>', unsafe_allow_html=True)

# =============================================================================
# INDICATORS
# =============================================================================

st.markdown('<p class="section-label">Data</p>', unsafe_allow_html=True)
st.markdown('<p class="section-title">The four health indicators</p>', unsafe_allow_html=True)

c1, c2, c3, c4 = st.columns(4)

with c1:
    st.markdown("""
    <div class="indicator-card">
        <div class="indicator-icon">🩺</div>
        <p class="indicator-name">Physicians</p>
        <p class="indicator-code">per 1,000 people</p>
        <p class="indicator-desc">
            Number of medical doctors actively practising per 1,000 inhabitants.
            A key measure of primary healthcare access and medical workforce capacity.
        </p>
    </div>
    """, unsafe_allow_html=True)

with c2:
    st.markdown("""
    <div class="indicator-card">
        <div class="indicator-icon">🛏️</div>
        <p class="indicator-name">Hospital beds</p>
        <p class="indicator-code">per 1,000 people</p>
        <p class="indicator-desc">
            Total inpatient beds available in hospitals and clinics per 1,000 people.
            Reflects the capacity to respond to acute illness and health emergencies.
        </p>
    </div>
    """, unsafe_allow_html=True)

with c3:
    st.markdown("""
    <div class="indicator-card">
        <div class="indicator-icon">💊</div>
        <p class="indicator-name">Nurses & midwives</p>
        <p class="indicator-code">per 1,000 people</p>
        <p class="indicator-desc">
            Nursing and midwifery personnel per 1,000 inhabitants. Often the first
            point of contact in health systems and essential for day-to-day care delivery.
        </p>
    </div>
    """, unsafe_allow_html=True)

with c4:
    st.markdown("""
    <div class="indicator-card">
        <div class="indicator-icon">💰</div>
        <p class="indicator-name">Health expenditure</p>
        <p class="indicator-code">per capita (USD)</p>
        <p class="indicator-desc">
            Current health expenditure per person in US dollars. Captures the financial
            resources a country dedicates to its health system each year.
        </p>
    </div>
    """, unsafe_allow_html=True)

st.markdown('<div class="divider-line"></div>', unsafe_allow_html=True)

# =============================================================================
# DATA SOURCE
# =============================================================================

st.markdown('<p class="section-label">Source</p>', unsafe_allow_html=True)
st.markdown('<p class="section-title">Where does the data come from?</p>', unsafe_allow_html=True)

st.markdown("""
<div class="source-card">
    <div class="source-logo">🏦</div>
    <div>
        <p class="source-title">World Bank — World Development Indicators</p>
        <p class="source-desc">
            All data used in this dashboard was sourced from the World Bank's
            <strong>World Development Indicators (WDI)</strong> database — one of the most
            comprehensive and widely cited sources of global development statistics.
            The dataset covers 50 countries across Europe, Asia, the Middle East and
            the Americas, spanning the period from <strong>2000 to 2024</strong>.<br><br>
            Missing values were handled using linear interpolation and trend-based
            extrapolation to ensure a complete time series for every country and indicator.
            All data processing was performed in R and Python prior to loading into the app.
        </p>
    </div>
</div>
""", unsafe_allow_html=True)

st.markdown('<div class="divider-line"></div>', unsafe_allow_html=True)

# =============================================================================
# PREDICTION MODEL
# =============================================================================

st.markdown('<p class="section-label">Methodology</p>', unsafe_allow_html=True)
st.markdown('<p class="section-title">How does the prediction work?</p>', unsafe_allow_html=True)

st.markdown("""
<p class="section-body">
    The prediction module uses historical data to estimate the future evolution of a
    selected indicator for a chosen country. Three machine learning models are available,
    each with different strengths depending on the data pattern.
</p>
""", unsafe_allow_html=True)

st.markdown("""
<div class="model-grid">
    <div class="model-card">
        <p class="model-name"> Linear Regression</p>
        <p class="model-desc">Fits a straight trend line to historical data. Best for indicators with a consistent upward or downward trajectory.</p>
    </div>
    <div class="model-card">
        <p class="model-name"> Random Forest</p>
        <p class="model-desc">Ensemble method that captures non-linear patterns. More robust to outliers and sudden changes in trend.</p>
    </div>
    <div class="model-card">
        <p class="model-name"> XGBoost</p>
        <p class="model-desc">Gradient boosting algorithm. Often achieves the best accuracy on complex patterns with sufficient historical data.</p>
    </div>
</div>
""", unsafe_allow_html=True)

st.markdown("""
<p class="section-body" style="margin-top: 20px;">
    Model performance is evaluated using three standard metrics: <strong>R²</strong> (goodness of fit),
    <strong>RMSE</strong> (root mean squared error) and <strong>MAE</strong> (mean absolute error).
    The prediction result is accompanied by a confidence interval and automatically classified
    into one of three risk levels based on the projected trend and its deviation from the global mean.
</p>
""", unsafe_allow_html=True)

st.markdown("""
<div class="risk-row">
    <div class="risk-badge">
        <div class="risk-dot" style="background: #2ecc71;"></div>
        <strong>Low risk</strong> — indicator is stable or improving, close to or above the global average
    </div>
    <div class="risk-badge">
        <div class="risk-dot" style="background: #f39c12;"></div>
        <strong>Medium risk</strong> — moderate decline detected or significant gap from the global average
    </div>
    <div class="risk-badge">
        <div class="risk-dot" style="background: #e74c3c;"></div>
        <strong>High risk</strong> — strong downward trend or critical gap from the global average
    </div>
</div>
""", unsafe_allow_html=True)

st.markdown('<div class="divider-line"></div>', unsafe_allow_html=True)

# =============================================================================
# CONTEXT & TECH
# =============================================================================

st.markdown('<p class="section-label">Context</p>', unsafe_allow_html=True)
st.markdown('<p class="section-title">Project background</p>', unsafe_allow_html=True)

col_ctx, col_tech = st.columns([3, 2], gap="large")

with col_ctx:
    st.markdown("""
    <div class="context-box">
        <p class="context-quote">
            "Understanding where health systems are under strain — before a crisis hits —
            is one of the most valuable things data can do."
        </p>
        <p class="context-desc">
            This project was motivated by the visible impact of the COVID-19 pandemic on
            health system capacity worldwide. The shortage of hospital beds, medical staff
            and public health investment that became apparent during 2020–2021 highlighted
            the need for accessible tools that make health resource data understandable
            to a broad audience — not just specialists.<br><br>
            The dashboard is designed to be used by data analysts, researchers, students
            and policy-interested citizens who want to explore and understand global
            health system dynamics without needing technical expertise.
        </p>
    </div>
    """, unsafe_allow_html=True)

with col_tech:
    st.markdown('<p style="font-weight: 500; color: #1a1a2e; margin-bottom: 12px;">Built with</p>',
                unsafe_allow_html=True)
    st.markdown("""
    <div>
        <span class="tech-pill">Python</span>
        <span class="tech-pill">Streamlit</span>
        <span class="tech-pill">Folium</span>
        <span class="tech-pill">Plotly</span>
        <span class="tech-pill">scikit-learn</span>
        <span class="tech-pill">XGBoost</span>
        <span class="tech-pill">Pandas</span>
        <span class="tech-pill">NumPy</span>
        <span class="tech-pill">R</span>
        <span class="tech-pill">World Bank API</span>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("")
    st.markdown('<p style="font-weight: 500; color: #1a1a2e; margin: 16px 0 12px;">Data coverage</p>',
                unsafe_allow_html=True)
    st.markdown("""
    <div>
        <span class="tech-pill">50 countries</span>
        <span class="tech-pill">2000 – 2024</span>
        <span class="tech-pill">Europe</span>
        <span class="tech-pill">Asia</span>
        <span class="tech-pill">Middle East</span>
        <span class="tech-pill">Americas</span>
    </div>
    """, unsafe_allow_html=True)

st.markdown('<div class="divider-line"></div>', unsafe_allow_html=True)
st.markdown("""
<p style="text-align: center; font-size: 13px; color: #aaa; margin-bottom: 32px;">
    Data source: World Bank — World Development Indicators &nbsp;·&nbsp;
    Built with Streamlit &nbsp;·&nbsp; Final Degree Project in Computer Engineering
</p>
""", unsafe_allow_html=True)