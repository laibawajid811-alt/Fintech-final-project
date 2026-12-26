
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="PortfolioGuard PK",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================================================
# DESIGN / CSS
# =========================================================

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
        color: #172B4D !important;
    }

    .stApp {
        background-color: #F5F7FB;
    }

    [data-testid="stSidebar"] {
        background-color: #FFFFFF;
        border-right: 1px solid #E5EAF1;
    }

    [data-testid="stSidebar"] * {
        color: #172B4D !important;
    }

    [data-testid="stHeader"] {
        background-color: #F5F7FB;
    }

    h1, h2, h3, h4, p, label {
        color: #172B4D !important;
    }

    h1 {
        font-weight: 800 !important;
        letter-spacing: -1px;
    }

    h2 {
        font-weight: 700 !important;
    }

    h3 {
        font-weight: 650 !important;
    }

    .hero {
        background: linear-gradient(120deg, #E8F0FF, #F0F6FF);
        padding: 30px;
        border-radius: 18px;
        border: 1px solid #DCE7FA;
        margin-bottom: 25px;
    }

    .hero h1 {
        font-size: 34px;
        margin-bottom: 8px;
    }

    .hero p {
        font-size: 15px;
        color: #53657D !important;
    }

    .metric-card {
        background: #FFFFFF;
        border: 1px solid #E6EAF0;
        border-radius: 14px;
        padding: 19px;
        min-height: 115px;
        box-shadow: 0 3px 12px rgba(30, 50, 80, 0.035);
    }

    .metric-label {
        color: #718096 !important;
        font-size: 13px;
        font-weight: 600;
    }

    .metric-value {
        color: #172B4D !important;
        font-size: 25px;
        font-weight: 800;
        margin-top: 8px;
    }

    .metric-caption {
        color: #64748B !important;
        font-size: 12px;
        margin-top: 4px;
    }

    .section-card {
        background: #FFFFFF;
        border: 1px solid #E6EAF0;
        border-radius: 15px;
        padding: 22px;
        margin-bottom: 18px;
    }

    .tag {
        display: inline-block;
        background: #E8F0FF;
        color: #2456A6 !important;
        padding: 6px 12px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 700;
    }

    .info-box {
        background: #EEF4FF;
        border-left: 4px solid #4779C7;
        padding: 15px;
        border-radius: 8px;
        margin: 12px 0;
        color: #263D5C !important;
    }

    .success-box {
        background: #EAF7F0;
        border-left: 4px solid #239B68;
        padding: 15px;
        border-radius: 8px;
        color: #185B42 !important;
        margin: 12px 0;
    }

    .stButton > button {
        background: #2456A6;
        color: white !important;
        border-radius: 9px;
        border: none;
        font-weight: 600;
        padding: 10px 22px;
    }

    .stButton > button:hover {
        background: #173F83;
        color: white !important;
    }

    div[data-testid="stMetric"] {
        background: white;
        padding: 15px;
        border: 1px solid #E6EAF0;
        border-radius: 12px;
    }

    .footer {
        text-align: center;
        color: #8793A5 !important;
        font-size: 12px;
        padding: 25px 0;
    }

    [data-testid="stDataFrame"] {
        background: white;
    }

</style>
""", unsafe_allow_html=True)


# =========================================================
# ASSET DATA
# Illustrative assumptions, not live market forecasts
# =========================================================

ASSETS = {
    "Equities": {
        "return": 0.14,
        "risk": 0.25,
        "color": "#3776C5"
    },
    "Government Sukuk": {
        "return": 0.11,
        "risk": 0.09,
        "color": "#21A179"
    },
    "Money Market Funds": {
        "return": 0.09,
        "risk": 0.035,
        "color": "#F2A541"
    },
    "Gold": {
        "return": 0.10,
        "risk": 0.17,
        "color": "#D9AC38"
    },
    "REITs": {
        "return": 0.12,
        "risk": 0.18,
        "color": "#8765C7"
    },
    "Cash Reserves": {
        "return": 0.05,
        "risk": 0.005,
        "color": "#8494A7"
    }
}

STRATEGIES = {
    "Conservative": {
        "Equities": 10,
        "Government Sukuk": 35,
        "Money Market Funds": 30,
        "Gold": 10,
        "REITs": 5,
        "Cash Reserves": 10
    },

    "Balanced": {
        "Equities": 30,
        "Government Sukuk": 25,
        "Money Market Funds": 15,
        "Gold": 10,
        "REITs": 10,
        "Cash Reserves": 10
    },

    "Growth": {
        "Equities": 50,
        "Government Sukuk": 15,
        "Money Market Funds": 5,
        "Gold": 10,
        "REITs": 15,
        "Cash Reserves": 5
    },

    "Aggressive": {
        "Equities": 65,
        "Government Sukuk": 5,
        "Money Market Funds": 5,
        "Gold": 5,
        "REITs": 20,
        "Cash Reserves": 0
    }
}


# =========================================================
# SESSION STATE
# =========================================================

defaults = {
    "user_name": "Investor",
    "risk_profile": "Balanced",
    "risk_score": 50,
    "risk_completed": False,
    "portfolio": STRATEGIES["Balanced"].copy(),
    "capital": 100000,
    "strategy": "Balanced",
    "portfolio_created": False
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# =========================================================
# HELPER FUNCTIONS
# =========================================================

def money(value):
    return f"Rs. {value:,.0f}"


def calculate_return(weights):
    return sum(
        (weights.get(asset, 0) / 100) * ASSETS[asset]["return"]
        for asset in ASSETS
    )


def calculate_risk(weights):
    # Weighted volatility proxy, not a covariance-based model.
    return sum(
        (weights.get(asset, 0) / 100) * ASSETS[asset]["risk"]
        for asset in ASSETS
    )


def calculate_allocation(weights):
    return pd.DataFrame({
        "Asset": list(ASSETS.keys()),
        "Allocation": [weights.get(a, 0) for a in ASSETS]
    })


def future_value(principal, rate, years):
    return principal * ((1 + rate) ** years)


def monthly_saving(target, rate, years):
    months = years * 12
    monthly_rate = rate / 12

    if months <= 0:
        return 0

    if monthly_rate == 0:
        return target / months

    return target * monthly_rate / (
        ((1 + monthly_rate) ** months) - 1
    )


def make_allocation_chart(weights):
    df = calculate_allocation(weights)
    df = df[df["Allocation"] > 0]

    fig = px.pie(
        df,
        names="Asset",
        values="Allocation",
        hole=0.60,
        color="Asset",
        color_discrete_map={
            a: ASSETS[a]["color"] for a in ASSETS
        }
    )

    fig.update_traces(
        textposition="inside",
        textinfo="percent",
        marker=dict(line=dict(color="white", width=3))
    )

    fig.update_layout(
        height=350,
        showlegend=True,
        legend=dict(orientation="h", y=-0.15),
        margin=dict(t=15, b=35, l=10, r=10),
        paper_bgcolor="white",
        plot_bgcolor="white",
        font=dict(color="#172B4D")
    )

    return fig


def metric_card(label, value, caption=""):
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
        <div class="metric-caption">{caption}</div>
    </div>
    """, unsafe_allow_html=True)


def get_profile(score):
    if score <= 30:
        return "Conservative"
    elif score <= 55:
        return "Balanced"
    elif score <= 75:
        return "Growth"
    else:
        return "Aggressive"


def get_profile_description(profile):
    descriptions = {
        "Conservative":
            "Prioritises capital preservation and relatively stable assets. "
            "Suitable as an educational example for investors with lower loss tolerance.",

        "Balanced":
            "Combines growth-oriented assets with relatively stable investments. "
            "Balances potential growth and risk.",

        "Growth":
            "Places greater emphasis on long-term capital appreciation. "
            "It may experience larger short-term fluctuations.",

        "Aggressive":
            "Uses a higher allocation to growth-oriented assets. "
            "It may experience substantial losses during market declines."
    }
    return descriptions[profile]


# =========================================================
# SIDEBAR NAVIGATION
# =========================================================

with st.sidebar:

    st.markdown("""
    <div style="padding: 12px 5px 22px 5px;">
        <h2 style="color:#2456A6 !important; margin-bottom:0;">
        🛡️ PortfolioGuard
        </h2>
        <p style="font-size:12px; color:#718096 !important;">
        PK | Wealth Intelligence Platform
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### MAIN MENU")

    page = st.radio(
        "Navigation",
        [
            "Overview",
            "Risk DNA Assessment",
            "Robo-Advisor",
            "Portfolio Builder",
            "Wealth Dashboard",
            "Wealth Intelligence Lab",
            "Goal Planner",
            "Portfolio Rebalancer",
            "Financial Health & Coach",
            "Business Simulator"
        ],
        label_visibility="collapsed"
    )

    st.divider()

    st.markdown("### YOUR PROFILE")

    name = st.text_input(
        "Display name",
        value=st.session_state.user_name
    )

    st.session_state.user_name = name

    st.markdown(
        f"**Risk profile:** {st.session_state.risk_profile}"
    )

    st.caption("Educational prototype | PKR")

    st.divider()

    st.markdown("### QUICK INFORMATION")
    st.caption("Your portfolio uses illustrative financial assumptions.")
    st.caption("No real investments or transactions are made.")


# =========================================================
# PAGE 1: OVERVIEW
# =========================================================

if page == "Overview":

    st.markdown("""
    <div class="hero">
        <span class="tag">WEALTH TECHNOLOGY • PAKISTAN</span>
        <h1>Welcome to PortfolioGuard PK</h1>
        <p>
        Understand your investments. Measure your risks.
        Plan your financial future with confidence.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.subheader(f"Welcome back, {st.session_state.user_name} 👋")

    st.write(
        "Your personal workspace for portfolio analysis, "
        "financial planning and investment education."
    )

    weights = st.session_state.portfolio
    capital = st.session_state.capital

    expected = calculate_return(weights)
    risk = calculate_risk(weights)
    projected = future_value(capital, expected, 5)

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        metric_card("Investment Capital", money(capital), "Hypothetical capital")

    with c2:
        metric_card("Expected Annual Return", f"{expected*100:.2f}%", "Illustrative assumption")

    with c3:
        metric_card("Risk Indicator", f"{risk*100:.2f}%", "Volatility proxy")

    with c4:
        metric_card("5-Year Projection", money(projected), "Before fees and taxes")

    st.write("")

    left, right = st.columns([1.15, 0.85])

    with left:
        st.markdown("### Your Portfolio Allocation")
        st.plotly_chart(
            make_allocation_chart(weights),
            use_container_width=True
        )

    with right:
        st.markdown("### Your Investment Profile")

        st.markdown(f"""
        <div class="section-card">
            <span class="tag">{st.session_state.risk_profile.upper()} PROFILE</span>
            <h3 style="margin-top:15px;">Risk DNA</h3>
            <p>{get_profile_description(st.session_state.risk_profile)}</p>
            <hr>
            <p><b>Current Strategy:</b> {st.session_state.strategy}</p>
            <p><b>Assessment Status:</b>
            {"Completed" if st.session_state.risk_completed else "Not completed"}
            </p>
        </div>
        """, unsafe_allow_html=True)

        if st.button("Take Risk Assessment", use_container_width=True):
            st.session_state["go_to_risk"] = True
            st.rerun()

    st.markdown("### Explore Your Wealth Tools")

    features = [
        ("🧬", "Risk DNA", "Understand your investment personality."),
        ("🤖", "Robo-Advisor", "Explore an illustrative investment strategy."),
        ("📊", "Portfolio Builder", "Build and customise your portfolio."),
        ("🌍", "Stress Testing", "Understand how markets may affect your wealth."),
        ("🎯", "Goal Planner", "Calculate your monthly savings target."),
        ("🔄", "Rebalancer", "Compare your portfolio with a target strategy.")
    ]

    cols = st.columns(3)

    for i, (emoji, title, description) in enumerate(features):
        with cols[i % 3]:
            st.markdown(f"""
            <div class="section-card" style="min-height:135px;">
                <h2>{emoji}</h2>
                <b>{title}</b>
                <p style="font-size:13px; color:#718096 !important;">
                {description}
                </p>
            </div>
            """, unsafe_allow_html=True)

    st.info(
        "Start with Risk DNA Assessment to explore an illustrative "
        "strategy based on your investment preferences."
    )


# =========================================================
# PAGE 2: RISK DNA ASSESSMENT
# =========================================================

elif page == "Risk DNA Assessment":

    st.title("🧬 Smart Risk DNA Assessment")

    st.write(
        "Answer the following questions to understand your "
        "investment risk preferences."
    )

    st.markdown("""
    <div class="info-box">
    This assessment is an educational risk-awareness exercise.
    It is not a professional suitability assessment.
    </div>
    """, unsafe_allow_html=True)

    with st.form("risk_form"):

        st.subheader("1. Investment Time Horizon")

        horizon = st.selectbox(
            "How long do you plan to keep your investment?",
            [
                "Less than 1 year",
                "1–3 years",
                "3–5 years",
                "More than 5 years"
            ]
        )

        st.subheader("2. Loss Tolerance")

        loss = st.select_slider(
            "If your portfolio temporarily loses value, how would you react?",
            options=[
                "Sell immediately",
                "Feel uncomfortable",
                "Wait and observe",
                "Stay invested",
                "Invest more if appropriate"
            ]
        )

        st.subheader("3. Investment Experience")

        experience = st.selectbox(
            "How familiar are you with investing?",
            [
                "Complete beginner",
                "Basic knowledge",
                "Some experience",
                "Experienced investor"
            ]
        )

        st.subheader("4. Income Stability")

        income = st.selectbox(
            "How would you describe your financial stability?",
            [
                "Irregular income",
                "Somewhat stable",
                "Stable monthly income",
                "Stable income with emergency savings"
            ]
        )

        st.subheader("5. Investment Objective")

        objective = st.radio(
            "What is your primary investment objective?",
            [
                "Protect my capital",
                "Balance growth and stability",
                "Grow wealth over time",
                "Maximise long-term growth"
            ]
        )

        submitted = st.form_submit_button(
            "Generate My Risk DNA",
            use_container_width=True
        )

    if submitted:

        horizon_scores = {
            "Less than 1 year": 5,
            "1–3 years": 12,
            "3–5 years": 20,
            "More than 5 years": 25
        }

        loss_scores = {
            "Sell immediately": 0,
            "Feel uncomfortable": 5,
            "Wait and observe": 12,
            "Stay invested": 18,
            "Invest more if appropriate": 25
        }

        experience_scores = {
            "Complete beginner": 3,
            "Basic knowledge": 7,
            "Some experience": 12,
            "Experienced investor": 15
        }

        income_scores = {
            "Irregular income": 3,
            "Somewhat stable": 7,
            "Stable monthly income": 11,
            "Stable income with emergency savings": 15
        }

        objective_scores = {
            "Protect my capital": 0,
            "Balance growth and stability": 5,
            "Grow wealth over time": 10,
            "Maximise long-term growth": 20
        }

        score = (
            horizon_scores[horizon]
            + loss_scores[loss]
            + experience_scores[experience]
            + income_scores[income]
            + objective_scores[objective]
        )

        profile = get_profile(score)

        st.session_state.risk_score = score
        st.session_state.risk_profile = profile
        st.session_state.risk_completed = True

        st.session_state.strategy = profile
        st.session_state.portfolio = STRATEGIES[profile].copy()

        st.success("Your Risk DNA assessment is complete!")

    if st.session_state.risk_completed:

        score = st.session_state.risk_score
        profile = st.session_state.risk_profile

        st.markdown("### Your Risk DNA Results")

        c1, c2 = st.columns(2)

        with c1:
            st.metric("Risk DNA Score", f"{score}/100")

        with c2:
            st.metric("Risk Category", profile)

        st.progress(score / 100)

        st.markdown(f"""
        <div class="section-card">
            <span class="tag">{profile.upper()} INVESTOR</span>
            <h2>Your investment personality</h2>
            <p>{get_profile_description(profile)}</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("### Suggested Starting Allocation")

        st.plotly_chart(
            make_allocation_chart(STRATEGIES[profile]),
            use_container_width=True
        )

        st.info(
            "Your profile has been used to set an illustrative starting "
            "strategy. You can customise it in Portfolio Builder."
        )


# =========================================================
# PAGE 3: ROBO ADVISOR
# =========================================================

elif page == "Robo-Advisor":

    st.title("🤖 Explainable Robo-Advisor")

    st.write(
        "Explore how an automated investment model can translate "
        "risk preferences into a starting portfolio strategy."
    )

    st.markdown("### Your Investment Profile")

    profile = st.session_state.risk_profile

    st.markdown(f"""
    <div class="section-card">
        <span class="tag">CURRENT PROFILE: {profile.upper()}</span>
        <h3>Suggested strategy: {profile}</h3>
        <p>{get_profile_description(profile)}</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### Strategy Comparison")

    strategy_data = []

    for strategy, allocation in STRATEGIES.items():

        strategy_data.append({
            "Strategy": strategy,
            "Expected Return": round(calculate_return(allocation)*100, 2),
            "Risk Indicator": round(calculate_risk(allocation)*100, 2)
        })

    comparison = pd.DataFrame(strategy_data)

    st.dataframe(
        comparison,
        use_container_width=True,
        hide_index=True
    )

    fig = px.scatter(
        comparison,
        x="Risk Indicator",
        y="Expected Return",
        text="Strategy",
        size="Expected Return",
        color="Strategy",
        title="Illustrative Risk vs Return Comparison"
    )

    fig.update_traces(textposition="top center")
    fig.update_layout(
        height=420,
        paper_bgcolor="white",
        plot_bgcolor="white",
        font=dict(color="#172B4D")
    )

    st.plotly_chart(fig, use_container_width=True)

    st.markdown("### Why this strategy?")

    reasons = {
        "Conservative": [
            "Higher emphasis on relatively stable assets.",
            "Lower illustrative equity exposure.",
            "Greater allocation to Sukuk and money market funds."
        ],
        "Balanced": [
            "Combines growth and stability-oriented investments.",
            "Diversifies exposure across multiple asset classes.",
            "Balances equities with Sukuk and liquid investments."
        ],
        "Growth": [
            "Higher allocation to equities and REITs.",
            "Greater emphasis on long-term capital appreciation.",
            "Accepts higher potential fluctuations."
        ],
        "Aggressive": [
            "Highest equity allocation among the model strategies.",
            "Greater exposure to growth-oriented assets.",
            "May experience substantial market declines."
        ]
    }

    for reason in reasons[profile]:
        st.markdown(f"✓ {reason}")

    selected = st.selectbox(
        "Explore another strategy",
        list(STRATEGIES.keys()),
        index=list(STRATEGIES.keys()).index(profile)
    )

    st.plotly_chart(
        make_allocation_chart(STRATEGIES[selected]),
        use_container_width=True
    )

    if st.button("Apply Selected Strategy"):
        st.session_state.strategy = selected
        st.session_state.portfolio = STRATEGIES[selected].copy()
        st.session_state.portfolio_created = True
        st.success(f"{selected} strategy applied to your portfolio.")


# =========================================================
# PAGE 4: PORTFOLIO BUILDER
# =========================================================

elif page == "Portfolio Builder":

    st.title("📊 Smart Portfolio Builder")

    st.write(
        "Create a hypothetical investment portfolio by distributing "
        "your capital across different asset classes."
    )

    capital = st.number_input(
        "Your hypothetical investment capital (PKR)",
        min_value=1000,
        max_value=100000000,
        value=int(st.session_state.capital),
        step=5000
    )

    st.session_state.capital = capital

    strategy = st.selectbox(
        "Choose a starting strategy",
        list(STRATEGIES.keys()),
        index=list(STRATEGIES.keys()).index(
            st.session_state.strategy
            if st.session_state.strategy in STRATEGIES
            else "Balanced"
        )
    )

    if st.button("Load Strategy Allocation"):
        st.session_state.portfolio = STRATEGIES[strategy].copy()
        st.session_state.strategy = strategy
        st.rerun()

    st.markdown("### Customise Asset Allocation")

    st.caption(
        "Adjust the percentages below. The application will "
        "automatically normalise them to 100% when saved."
    )

    current = st.session_state.portfolio

    allocations = {}

    cols = st.columns(2)

    for i, asset in enumerate(ASSETS):

        with cols[i % 2]:

            allocations[asset] = st.slider(
                asset,
                min_value=0,
                max_value=100,
                value=int(current.get(asset, 0)),
                key=f"builder_{asset}"
            )

    total = sum(allocations.values())

    st.markdown(f"### Total allocation: {total}%")

    if total != 100:
        st.warning(
            "Your allocation does not equal 100%. "
            "The values will be proportionally adjusted when saved."
        )
    else:
        st.success("Your allocation is balanced at 100%.")

    if st.button("Save My Portfolio", use_container_width=True):

        if total <= 0:
            st.error("Please allocate at least some capital.")
        else:

            normalised = {
                asset: (value / total) * 100
                for asset, value in allocations.items()
            }

            st.session_state.portfolio = normalised
            st.session_state.strategy = strategy
            st.session_state.portfolio_created = True

            st.success("Your portfolio has been saved!")

    weights = st.session_state.portfolio

    st.divider()

    st.markdown("### Portfolio Preview")

    left, right = st.columns(2)

    with left:
        st.plotly_chart(
            make_allocation_chart(weights),
            use_container_width=True
        )

    with right:

        expected = calculate_return(weights)
        risk = calculate_risk(weights)

        st.metric("Expected Annual Return", f"{expected*100:.2f}%")
        st.metric("Illustrative Risk Indicator", f"{risk*100:.2f}%")

        st.metric(
            "Expected Annual Gain",
            money(capital * expected)
        )

        st.metric(
            "Estimated Value After One Year",
            money(capital * (1 + expected))
        )

    rows = []

    for asset in ASSETS:

        weight = weights.get(asset, 0)

        rows.append({
            "Asset Class": asset,
            "Allocation": f"{weight:.2f}%",
            "Investment Amount": money(capital * weight / 100),
            "Illustrative Return": f"{ASSETS[asset]['return']*100:.1f}%"
        })

    st.dataframe(
        pd.DataFrame(rows),
        use_container_width=True,
        hide_index=True
    )


# =========================================================
# PAGE 5: WEALTH DASHBOARD
# =========================================================

elif page == "Wealth Dashboard":

    st.title("📈 Wealth Intelligence Dashboard")

    st.write("A consolidated view of your hypothetical portfolio.")

    weights = st.session_state.portfolio
    capital = st.session_state.capital

    expected = calculate_return(weights)
    risk = calculate_risk(weights)

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        metric_card("Total Capital", money(capital))

    with col2:
        metric_card("Expected Return", f"{expected*100:.2f}%")

    with col3:
        metric_card("Risk Indicator", f"{risk*100:.2f}%")

    with col4:
        metric_card("5-Year Value", money(future_value(capital, expected, 5)))

    st.write("")

    left, right = st.columns(2)

    with left:
        st.markdown("### Asset Allocation")
        st.plotly_chart(
            make_allocation_chart(weights),
            use_container_width=True
        )

    with right:
        st.markdown("### Projected Portfolio Growth")

        years = np.arange(0, 11)

        projection = [
            future_value(capital, expected, int(year))
            for year in years
        ]

        projection_df = pd.DataFrame({
            "Year": years,
            "Portfolio Value": projection
        })

        fig = px.area(
            projection_df,
            x="Year",
            y="Portfolio Value",
            title="10-Year Illustrative Projection"
        )

        fig.update_layout(
            height=350,
            paper_bgcolor="white",
            plot_bgcolor="white",
            font=dict(color="#172B4D")
        )

        st.plotly_chart(fig, use_container_width=True)

    st.markdown("### Asset-Level Analysis")

    asset_rows = []

    for asset in ASSETS:

        weight = weights.get(asset, 0)

        asset_rows.append({
            "Asset": asset,
            "Weight": f"{weight:.2f}%",
            "Capital": money(capital * weight / 100),
            "Expected Return": f"{ASSETS[asset]['return']*100:.1f}%",
            "Risk Proxy": f"{ASSETS[asset]['risk']*100:.1f}%"
        })

    st.dataframe(
        pd.DataFrame(asset_rows),
        use_container_width=True,
        hide_index=True
    )

    st.markdown("### Investment Outlook")

    if risk < 0.09:
        st.success("Your model portfolio has a relatively low volatility proxy.")
    elif risk < 0.15:
        st.info("Your model portfolio has a moderate volatility proxy.")
    else:
        st.warning("Your model portfolio has a higher volatility proxy.")

    st.caption(
        "Projection assumes a constant annual return and excludes fees, "
        "taxes, inflation and market fluctuations. It is not a forecast."
    )

    export_df = pd.DataFrame(asset_rows)

    st.download_button(
        "⬇️ Download Portfolio Report",
        data=export_df.to_csv(index=False),
        file_name="PortfolioGuard_Report.csv",
        mime="text/csv"
    )


# =========================================================
# PAGE 6: WEALTH INTELLIGENCE LAB
# =========================================================

elif page == "Wealth Intelligence Lab":

    st.title("🌍 Wealth Intelligence Lab")

    st.write(
        "Explore how hypothetical economic shocks may affect "
        "your portfolio."
    )

    weights = st.session_state.portfolio
    capital = st.session_state.capital

    scenarios = {
        "Equity Market Correction": {
            "Equities": -25,
            "Government Sukuk": -2,
            "Money Market Funds": 0,
            "Gold": 5,
            "REITs": -15,
            "Cash Reserves": 0
        },

        "Severe Market Decline": {
            "Equities": -40,
            "Government Sukuk": -7,
            "Money Market Funds": -1,
            "Gold": 8,
            "REITs": -25,
            "Cash Reserves": 0
        },

        "Inflation Shock": {
            "Equities": -5,
            "Government Sukuk": -8,
            "Money Market Funds": -3,
            "Gold": 15,
            "REITs": -4,
            "Cash Reserves": -2
        },

        "Currency Depreciation": {
            "Equities": -8,
            "Government Sukuk": -5,
            "Money Market Funds": -2,
            "Gold": 12,
            "REITs": -5,
            "Cash Reserves": -3
        }
    }

    scenario = st.selectbox(
        "Select a hypothetical market scenario",
        list(scenarios.keys())
    )

    st.markdown("### Scenario Assumptions")

    shock = scenarios[scenario]

    shock_df = pd.DataFrame([
        {
            "Asset": asset,
            "Illustrative Shock": f"{shock[asset]}%"
        }
        for asset in ASSETS
    ])

    st.dataframe(
        shock_df,
        use_container_width=True,
        hide_index=True
    )

    weighted_impact = sum(
        weights.get(asset, 0) / 100 * shock[asset] / 100
        for asset in ASSETS
    )

    loss_amount = capital * weighted_impact
    stressed_value = capital + loss_amount

    st.divider()

    st.markdown("### Stress Test Results")

    c1, c2, c3 = st.columns(3)

    with c1:
        metric_card("Original Portfolio", money(capital))

    with c2:
        metric_card("Estimated Impact", f"{weighted_impact*100:.2f}%")

    with c3:
        metric_card("Stressed Portfolio", money(stressed_value))

    if weighted_impact < 0:
        st.error(
            f"Your hypothetical portfolio loses {money(abs(loss_amount))} "
            f"under this scenario."
        )
    else:
        st.success(
            f"Your hypothetical portfolio increases by "
            f"{money(loss_amount)} under this scenario."
        )

    fig = go.Figure()

    fig.add_trace(go.Bar(
        x=["Before Scenario", "After Scenario"],
        y=[capital, stressed_value],
        text=[money(capital), money(stressed_value)],
        textposition="auto"
    ))

    fig.update_layout(
        title="Portfolio Value Before and After Scenario",
        height=400,
        paper_bgcolor="white",
        plot_bgcolor="white",
        font=dict(color="#172B4D")
    )

    st.plotly_chart(fig, use_container_width=True)

    st.markdown("### Understanding the Result")

    st.write(
        "Stress testing does not predict what will happen. "
        "It helps investors examine how their asset allocation "
        "could respond to hypothetical changes in market conditions."
    )


# =========================================================
# PAGE 7: GOAL-BASED WEALTH PLANNER
# =========================================================

elif page == "Goal Planner":

    st.title("🎯 Goal-Based Wealth Planner")

    st.write(
        "Plan your financial goals and estimate how much "
        "you may need to save every month."
    )

    goal = st.selectbox(
        "Choose your financial goal",
        [
            "Higher Education",
            "Buying a House",
            "Buying a Car",
            "Starting a Business",
            "Building Retirement Savings",
            "Custom Goal"
        ]
    )

    target = st.number_input(
        "Target amount (PKR)",
        min_value=10000,
        max_value=1000000000,
        value=1000000,
        step=50000
    )

    current_savings = st.number_input(
        "Current savings (PKR)",
        min_value=0,
        max_value=1000000000,
        value=100000,
        step=10000
    )

    years = st.slider(
        "Time horizon (years)",
        1, 40, 5
    )

    rate = st.slider(
        "Illustrative annual return (%)",
        0.0, 25.0, 10.0, 0.5
    ) / 100

    future_savings = current_savings * ((1 + rate) ** years)

    remaining_target = max(target - future_savings, 0)

    monthly = monthly_saving(
        remaining_target,
        rate,
        years
    )

    st.divider()

    st.markdown("### Your Financial Plan")

    c1, c2, c3 = st.columns(3)

    with c1:
        metric_card("Goal Amount", money(target))

    with c2:
        metric_card("Projected Existing Savings", money(future_savings))

    with c3:
        metric_card("Required Monthly Saving", money(monthly))

    st.markdown("### Goal Progress")

    progress = min(future_savings / target, 1.0)

    st.progress(progress)

    st.write(f"Projected goal coverage: {progress*100:.1f}%")

    if remaining_target == 0:
        st.success(
            "Under these assumptions, your existing savings "
            "may already be sufficient for the target."
        )
    else:
        st.info(
            f"You would need to save approximately {money(monthly)} "
            "per month under the selected assumptions."
        )

    st.markdown("### Savings Growth Projection")

    monthly_rate = rate / 12

    rows = []

    for year in range(years + 1):

        accumulated = current_savings * ((1 + rate) ** year)

        rows.append({
            "Year": year,
            "Existing Savings Value": accumulated
        })

    fig = px.line(
        pd.DataFrame(rows),
        x="Year",
        y="Existing Savings Value",
        markers=True,
        title="Growth of Existing Savings"
    )

    fig.update_layout(
        height=350,
        paper_bgcolor="white",
        plot_bgcolor="white",
        font=dict(color="#172B4D")
    )

    st.plotly_chart(fig, use_container_width=True)

    st.caption(
        "The calculation assumes regular end-of-month contributions "
        "and a constant annual effective return converted to a monthly rate. "
        "Inflation and taxes are excluded."
    )


# =========================================================
# PAGE 8: PORTFOLIO REBALANCER
# =========================================================

elif page == "Portfolio Rebalancer":

    st.title("🔄 Smart Portfolio Rebalancer")

    st.write(
        "Compare your existing portfolio with a target strategy "
        "and calculate the allocation adjustments required."
    )

    capital = st.session_state.capital
    current = st.session_state.portfolio

    target_strategy = st.selectbox(
        "Select your target strategy",
        list(STRATEGIES.keys())
    )

    target_weights = STRATEGIES[target_strategy]

    st.markdown("### Current vs Target Allocation")

    comparison_rows = []

    for asset in ASSETS:

        current_weight = current.get(asset, 0)
        target_weight = target_weights.get(asset, 0)

        comparison_rows.append({
            "Asset": asset,
            "Current Allocation": current_weight,
            "Target Allocation": target_weight
        })

    df = pd.DataFrame(comparison_rows)

    fig = go.Figure()

    fig.add_trace(go.Bar(
        name="Current",
        x=df["Asset"],
        y=df["Current Allocation"]
    ))

    fig.add_trace(go.Bar(
        name="Target",
        x=df["Asset"],
        y=df["Target Allocation"]
    ))

    fig.update_layout(
        barmode="group",
        title="Allocation Comparison",
        height=420,
        paper_bgcolor="white",
        plot_bgcolor="white",
        font=dict(color="#172B4D")
    )

    st.plotly_chart(fig, use_container_width=True)

    st.markdown("### Required Adjustments")

    adjustments = []

    for asset in ASSETS:

        current_amount = capital * current.get(asset, 0) / 100
        target_amount = capital * target_weights.get(asset, 0) / 100

        difference = target_amount - current_amount

        if difference > 0:
            action = "Increase"
        elif difference < 0:
            action = "Decrease"
        else:
            action = "No Change"

        adjustments.append({
            "Asset": asset,
            "Current Value": money(current_amount),
            "Target Value": money(target_amount),
            "Adjustment": money(abs(difference)),
            "Suggested Action": action
        })

    st.dataframe(
        pd.DataFrame(adjustments),
        use_container_width=True,
        hide_index=True
    )

    if st.button("Apply Target Allocation"):

        st.session_state.portfolio = target_weights.copy()
        st.session_state.strategy = target_strategy
        st.session_state.portfolio_created = True

        st.success(
            f"{target_strategy} allocation has been applied "
            "to your simulated portfolio."
        )

    st.caption(
        "The rebalancer only calculates hypothetical allocation changes. "
        "It does not buy or sell actual investments."
    )


# =========================================================
# PAGE 9: FINANCIAL HEALTH AND WEALTH COACH
# =========================================================

elif page == "Financial Health & Coach":

    st.title("💡 Financial Health & Wealth Coach")

    st.write(
        "Explore your portfolio's diversification, risk alignment "
        "and financial planning habits."
    )

    weights = st.session_state.portfolio

    capital = st.session_state.capital

    profile = st.session_state.risk_profile

    expected = calculate_return(weights)
    risk = calculate_risk(weights)

    positive_weights = [
        value / 100
        for value in weights.values()
        if value > 0
    ]

    # Herfindahl concentration index
    concentration = sum(w ** 2 for w in positive_weights)

    diversification_score = min(
        100,
        max(0, int((1 - concentration) * 125))
    )

    horizon_score = {
        "Conservative": 90,
        "Balanced": 85,
        "Growth": 80,
        "Aggressive": 70
    }.get(profile, 75)

    if risk < 0.10:
        risk_score = 90
    elif risk < 0.15:
        risk_score = 80
    elif risk < 0.20:
        risk_score = 65
    else:
        risk_score = 50

    financial_score = int(
        diversification_score * 0.40
        + horizon_score * 0.25
        + risk_score * 0.35
    )

    st.markdown("### Your Financial Health Score")

    c1, c2 = st.columns([1, 2])

    with c1:
        st.markdown(f"""
        <div class="section-card" style="text-align:center;">
            <h1 style="font-size:48px; color:#2456A6 !important;">
            {financial_score}
            </h1>
            <p>OUT OF 100</p>
            <span class="tag">ILLUSTRATIVE SCORE</span>
        </div>
        """, unsafe_allow_html=True)

    with c2:

        st.markdown("#### Score Breakdown")

        st.write("Portfolio Diversification")
        st.progress(diversification_score / 100)

        st.write("Planning Horizon Indicator")
        st.progress(horizon_score / 100)

        st.write("Portfolio Risk Indicator")
        st.progress(risk_score / 100)

    if financial_score >= 80:
        st.success("Your simulated portfolio demonstrates relatively strong diversification indicators.")
    elif financial_score >= 60:
        st.info("Your portfolio has room for improvement in some areas.")
    else:
        st.warning("Consider reviewing your asset allocation and risk preferences.")

    st.divider()

    st.markdown("### Wealth Coach Insights")

    insights = []

    if max(weights.values()) >= 50:
        insights.append(
            "Concentration Alert: More than half of your portfolio "
            "is allocated to one asset class. Consider exploring diversification."
        )

    if weights.get("Cash Reserves", 0) == 0:
        insights.append(
            "Liquidity Awareness: Your model portfolio has no cash allocation. "
            "Consider learning about the role of liquidity."
        )

    if weights.get("Equities", 0) > 50:
        insights.append(
            "Equity Exposure: A high equity allocation may create "
            "larger fluctuations during market downturns."
        )

    if not insights:
        insights.append(
            "Your current allocation is distributed across multiple "
            "asset classes. Continue reviewing your goals and assumptions."
        )

    for insight in insights:
        st.markdown(f"""
        <div class="info-box">{insight}</div>
        """, unsafe_allow_html=True)

    st.markdown("### Common Investing Mistakes")

    mistakes = [
        ("Ignoring Inflation", "Inflation can reduce the purchasing power of future savings."),
        ("Overlooking Fees", "Fees and expenses can reduce long-term investment returns."),
        ("Concentration Risk", "Investing heavily in one company or asset class increases exposure."),
        ("Emotional Investing", "Fear and excitement can lead to poorly timed decisions."),
        ("Unrealistic Expectations", "Past returns do not guarantee future performance.")
    ]

    for title, description in mistakes:

        with st.expander(title):
            st.write(description)

    st.caption(
        "The Financial Health Score is a demonstration metric, "
        "not a validated financial health or investment suitability assessment."
    )


# =========================================================
# PAGE 10: BUSINESS MODEL SIMULATOR
# =========================================================

elif page == "Business Simulator":

    st.title("🏢 PortfolioGuard Business Simulator")

    st.write(
        "Explore the proposed freemium subscription model "
        "and its illustrative financial sustainability."
    )

    st.markdown("### Business Model")

    c1, c2 = st.columns(2)

    with c1:

        st.markdown("""
        <div class="section-card">
            <span class="tag">FREE PLAN</span>
            <h3>Basic Access</h3>
            <p>Basic portfolio creation</p>
            <p>Simple allocation charts</p>
            <p>Basic risk indicators</p>
            <p>Limited stress testing</p>
            <p>Financial education</p>
            <h2>Rs. 0</h2>
        </div>
        """, unsafe_allow_html=True)

    with c2:

        st.markdown("""
        <div class="section-card">
            <span class="tag">PREMIUM PLAN</span>
            <h3>Advanced Access</h3>
            <p>Multiple saved portfolios</p>
            <p>Advanced comparisons</p>
            <p>Additional stress scenarios</p>
            <p>Goal planning reports</p>
            <p>Detailed analytics</p>
            <h2>Rs. 300 / month</h2>
        </div>
        """, unsafe_allow_html=True)

    st.divider()

    st.markdown("### Revenue Calculator")

    subscribers = st.slider(
        "Number of premium subscribers",
        min_value=0,
        max_value=10000,
        value=1000,
        step=100
    )

    price = st.number_input(
        "Monthly subscription price (PKR)",
        min_value=50,
        max_value=5000,
        value=300,
        step=50
    )

    hosting = st.number_input(
        "Cloud and hosting expenses",
        min_value=0,
        value=40000,
        step=5000
    )

    development = st.number_input(
        "Development and maintenance",
        min_value=0,
        value=60000,
        step=5000
    )

    support = st.number_input(
        "Customer support and administration",
        min_value=0,
        value=35000,
        step=5000
    )

    marketing = st.number_input(
        "Marketing expenses",
        min_value=0,
        value=25000,
        step=5000
    )

    revenue = subscribers * price

    expenses = hosting + development + support + marketing

    surplus = revenue - expenses

    st.divider()

    st.markdown("### Financial Performance")

    c1, c2, c3 = st.columns(3)

    with c1:
        metric_card("Monthly Revenue", money(revenue))

    with c2:
        metric_card("Monthly Expenses", money(expenses))

    with c3:
        metric_card("Operating Surplus", money(surplus))

    if surplus >= 0:
        st.success("The current assumptions indicate a monthly operating surplus.")
    else:
        st.error("The current assumptions indicate an operating deficit.")

    break_even = np.ceil(expenses / price) if price > 0 else 0

    st.metric(
        "Break-Even Subscribers",
        f"{break_even:,.0f}"
    )

    st.markdown("### Revenue Scenarios")

    scenario_rows = []

    for label, count in [
        ("Low Adoption", 500),
        ("Expected Adoption", 1000),
        ("High Adoption", 1500)
    ]:

        scenario_revenue = count * price

        scenario_rows.append({
            "Scenario": label,
            "Subscribers": count,
            "Monthly Revenue": money(scenario_revenue),
            "Monthly Expenses": money(expenses),
            "Surplus / Deficit": money(scenario_revenue - expenses)
        })

    st.dataframe(
        pd.DataFrame(scenario_rows),
        use_container_width=True,
        hide_index=True
    )

    st.markdown("### Annual Business Projection")

    annual_df = pd.DataFrame({
        "Category": ["Revenue", "Operating Expenses", "Operating Surplus"],
        "Annual Amount": [
            revenue * 12,
            expenses * 12,
            surplus * 12
        ]
    })

    fig = px.bar(
        annual_df,
        x="Category",
        y="Annual Amount",
        title="Annualised Financial Performance"
    )

    fig.update_layout(
        height=350,
        paper_bgcolor="white",
        plot_bgcolor="white",
        font=dict(color="#172B4D")
    )

    st.plotly_chart(fig, use_container_width=True)

    st.caption(
        "These figures are hypothetical classroom assumptions, "
        "not verified revenue or expense forecasts."
    )


# =========================================================
# GLOBAL FOOTER
# =========================================================

st.divider()

st.markdown("""
<div class="footer">
    <b>PortfolioGuard PK</b> | Wealth Intelligence & Investment Education
    <br><br>
    Educational prototype only. Not financial advice.
    No actual investments, transactions or custody of funds.
    <br>
    All asset returns, risk measures and market scenarios are illustrative.
</div>
""", unsafe_allow_html=True)
