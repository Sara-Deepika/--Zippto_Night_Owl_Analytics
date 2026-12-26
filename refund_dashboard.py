
import streamlit as st
import pandas as pd
import altair as alt
from pathlib import Path

# ==========================================
# PAGE CONFIG
# ==========================================

st.set_page_config(
    page_title="Zippto Night Owl Analytics",
    page_icon="🌙",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# CUSTOM CSS
# ==========================================

st.markdown("""
<style>
.stApp {
    background-color: #F4F7FB;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #172554, #312E81);
}

[data-testid="stSidebar"] * {
    color: white !important;
}

.main-title {
    font-size: 34px;
    font-weight: 800;
    color: #172554;
}

.sub-title {
    color: #64748B;
    font-size: 15px;
}

.kpi-card {
    padding: 22px;
    border-radius: 15px;
    color: white;
    min-height: 125px;
    box-shadow: 0 4px 12px rgba(0,0,0,0.08);
}

.kpi-label {
    font-size: 14px;
    font-weight: 600;
    opacity: 0.95;
}

.kpi-value {
    font-size: 27px;
    font-weight: 800;
    margin-top: 12px;
}

.section-title {
    color: #172554;
    font-size: 23px;
    font-weight: 750;
}

.insight-card {
    background: white;
    padding: 18px;
    border-radius: 12px;
    border-left: 5px solid #6366F1;
    margin-bottom: 12px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.05);
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

OUTPUT_DIR = BASE_DIR / "outputs" / "sql_results"


# ==========================================
# LOAD DATA
# ==========================================

@st.cache_data
def load_data():

    overall = pd.read_csv(
        OUTPUT_DIR / "Q13_Overall_Refund_Summary.csv"
    )

    period = pd.read_csv(
        OUTPUT_DIR / "Q14_Refund_By_Period.csv"
    )

    city = pd.read_csv(
        OUTPUT_DIR / "Q15_Refund_By_City.csv"
    )

    return overall, period, city


try:

    overall, period, city = load_data()

except FileNotFoundError as e:

    st.error(f"Required CSV file not found: {e}")
    st.stop()


# ==========================================
# CLEAN DATA
# ==========================================

overall["metric"] = overall["metric"].astype(str).str.strip()

period["order_period"] = (
    period["order_period"].astype(str).str.strip()
)

city["city"] = city["city"].astype(str).str.strip()

numeric_columns = [
    "refund_orders",
    "refund_amount",
    "delivered_orders",
    "refund_rate_pct"
]

for col in numeric_columns:

    if col in period.columns:
        period[col] = pd.to_numeric(
            period[col], errors="coerce"
        ).fillna(0)

    if col in city.columns:
        city[col] = pd.to_numeric(
            city[col], errors="coerce"
        ).fillna(0)


# ==========================================
# KPI VALUES
# ==========================================

metrics = dict(
    zip(overall["metric"], overall["value"])
)

total_delivered = int(
    metrics.get("Delivered Orders", 0)
)

matched_refunds = int(
    metrics.get("Matched Refund Records", 0)
)

unmatched_refunds = int(
    metrics.get("Unmatched Refund Records", 0)
)

total_refund_amount = float(
    metrics.get("Refund Amount", 0)
)


# ==========================================
# PERIOD VALUES
# ==========================================

day_data = period[
    period["order_period"].str.lower() == "day"
]

night_data = period[
    period["order_period"].str.lower() == "night"
]

day_rate = (
    float(day_data.iloc[0]["refund_rate_pct"])
    if not day_data.empty else 0
)

night_rate = (
    float(night_data.iloc[0]["refund_rate_pct"])
    if not night_data.empty else 0
)

difference = night_rate - day_rate


# ==========================================
# SIDEBAR
# ==========================================

st.sidebar.markdown("# 🌙 Zippto")
st.sidebar.markdown("### Night Owl Analytics")
st.sidebar.markdown("---")

page = st.sidebar.radio(
    "NAVIGATION",
    [
        "🏠 Overview",
        "🌙 Day vs Night",
        "🏙️ City Analysis",
        "💡 Business Insights",
        "📥 Download Reports"
    ]
)

st.sidebar.markdown("---")
st.sidebar.caption("Refund Analytics Project")
st.sidebar.caption("Launch: 28 September 2026")


# ==========================================
# COMMON HEADER
# ==========================================

st.markdown(
    '<div class="main-title">🌙 Zippto Night Owl Analytics</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="sub-title">Refund Analysis Dashboard | '
    'Understand customer refund patterns and operational risks</div>',
    unsafe_allow_html=True
)

st.divider()


# ==========================================
# KPI CARD FUNCTION
# ==========================================

def kpi_card(label, value, color):

    st.markdown(
        f"""
        <div class="kpi-card" style="background:{color}">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


# ==========================================
# PAGE 1: OVERVIEW
# ==========================================

if page == "🏠 Overview":

    st.markdown(
        '<div class="section-title">📊 Overall Refund Overview</div>',
        unsafe_allow_html=True
    )

    st.write("Complete summary of refund performance.")

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        kpi_card(
            "Delivered Orders",
            f"{total_delivered:,}",
            "linear-gradient(135deg,#2563EB,#60A5FA)"
        )

    with c2:
        kpi_card(
            "Matched Refunds",
            f"{matched_refunds:,}",
            "linear-gradient(135deg,#7C3AED,#A78BFA)"
        )

    with c3:
        kpi_card(
            "Refund Amount",
            f"₹{total_refund_amount:,.0f}",
            "linear-gradient(135deg,#DB2777,#F472B6)"
        )

    with c4:
        kpi_card(
            "Unmatched Records",
            f"{unmatched_refunds:,}",
            "linear-gradient(135deg,#EA580C,#FB923C)"
        )

    st.divider()

    st.subheader("🌙 Refund Rate Comparison")

    overview_chart = alt.Chart(period).mark_bar(
        cornerRadiusTopLeft=8,
        cornerRadiusTopRight=8
    ).encode(

        x=alt.X(
            "order_period:N",
            title="Period",
            sort=["Day", "Night"]
        ),

        y=alt.Y(
            "refund_rate_pct:Q",
            title="Refund Rate (%)",
            scale=alt.Scale(domainMin=0)
        ),

        color=alt.Color(
            "order_period:N",
            scale=alt.Scale(
                domain=["Day", "Night"],
                range=["#3B82F6", "#8B5CF6"]
            ),
            legend=None
        ),

        tooltip=[
            "order_period",
            "refund_rate_pct"
        ]

    ).properties(height=350)

    st.altair_chart(
        overview_chart,
        use_container_width=True
    )

    st.info(
        f"Night refund rate is {difference:.2f} percentage points "
        "higher than Day refund rate."
    )

    st.subheader("📌 Quick City Summary")

    st.dataframe(
        city[
            [
                "city",
                "refund_orders",
                "refund_amount",
                "refund_rate_pct"
            ]
        ],
        use_container_width=True,
        hide_index=True
    )


# ==========================================
# PAGE 2: DAY VS NIGHT
# ==========================================

elif page == "🌙 Day vs Night":

    st.markdown(
        '<div class="section-title">🌙 Day vs Night Analysis</div>',
        unsafe_allow_html=True
    )

    st.write(
        "Compare refund rates, refund orders and refund amounts."
    )

    c1, c2, c3 = st.columns(3)

    with c1:
        kpi_card(
            "Day Refund Rate",
            f"{day_rate:.2f}%",
            "linear-gradient(135deg,#2563EB,#60A5FA)"
        )

    with c2:
        kpi_card(
            "Night Refund Rate",
            f"{night_rate:.2f}%",
            "linear-gradient(135deg,#7C3AED,#A78BFA)"
        )

    with c3:
        kpi_card(
            "Difference",
            f"{difference:.2f} pp",
            "linear-gradient(135deg,#DB2777,#F472B6)"
        )

    st.divider()

    st.subheader("📊 Refund Rate")

    rate_chart = alt.Chart(period).mark_bar(
        cornerRadiusTopLeft=8,
        cornerRadiusTopRight=8
    ).encode(

        x=alt.X(
            "order_period:N",
            title="Period",
            sort=["Day", "Night"]
        ),

        y=alt.Y(
            "refund_rate_pct:Q",
            title="Refund Rate (%)",
            scale=alt.Scale(domainMin=0)
        ),

        color=alt.Color(
            "order_period:N",
            scale=alt.Scale(
                domain=["Day", "Night"],
                range=["#2563EB", "#8B5CF6"]
            ),
            legend=None
        ),

        tooltip=[
            "order_period",
            "refund_rate_pct"
        ]

    ).properties(height=350)

    st.altair_chart(rate_chart, use_container_width=True)

    st.subheader("💰 Refund Amount")

    amount_chart = alt.Chart(period).mark_bar(
        cornerRadiusTopLeft=8,
        cornerRadiusTopRight=8
    ).encode(

        x=alt.X(
            "order_period:N",
            title="Period",
            sort=["Day", "Night"]
        ),

        y=alt.Y(
            "refund_amount:Q",
            title="Refund Amount (₹)",
            scale=alt.Scale(domainMin=0)
        ),

        color=alt.Color(
            "order_period:N",
            scale=alt.Scale(
                domain=["Day", "Night"],
                range=["#0D9488", "#F59E0B"]
            ),
            legend=None
        ),

        tooltip=[
            "order_period",
            alt.Tooltip(
                "refund_amount:Q",
                format=",.2f"
            )
        ]

    ).properties(height=350)

    st.altair_chart(amount_chart, use_container_width=True)

    st.subheader("📦 Refund Orders")

    orders_chart = alt.Chart(period).mark_bar(
        cornerRadiusTopLeft=8,
        cornerRadiusTopRight=8
    ).encode(

        x=alt.X(
            "order_period:N",
            title="Period",
            sort=["Day", "Night"]
        ),

        y=alt.Y(
            "refund_orders:Q",
            title="Refund Orders",
            scale=alt.Scale(domainMin=0)
        ),

        color=alt.Color(
            "order_period:N",
            scale=alt.Scale(
                domain=["Day", "Night"],
                range=["#0EA5E9", "#9333EA"]
            ),
            legend=None
        ),

        tooltip=[
            "order_period",
            "refund_orders"
        ]

    ).properties(height=350)

    st.altair_chart(orders_chart, use_container_width=True)


# ==========================================
# PAGE 3: CITY ANALYSIS
# ==========================================

elif page == "🏙️ City Analysis":

    st.markdown(
        '<div class="section-title">🏙️ City-wise Refund Analysis</div>',
        unsafe_allow_html=True
    )

    st.write("Compare refund performance across four cities.")

    st.dataframe(
        city,
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    st.subheader("📊 Refund Rate by City")

    city_rate_chart = alt.Chart(city).mark_bar(
        cornerRadiusTopRight=8,
        cornerRadiusBottomRight=8
    ).encode(

        y=alt.Y(
            "city:N",
            title="City",
            sort="-x"
        ),

        x=alt.X(
            "refund_rate_pct:Q",
            title="Refund Rate (%)",
            scale=alt.Scale(domainMin=0)
        ),

        color=alt.Color(
            "refund_rate_pct:Q",
            scale=alt.Scale(
                scheme="purples"
            ),
            legend=None
        ),

        tooltip=[
            "city",
            "refund_rate_pct"
        ]

    ).properties(height=350)

    st.altair_chart(city_rate_chart, use_container_width=True)

    st.subheader("💰 Refund Amount by City")

    city_amount_chart = alt.Chart(city).mark_bar(
        cornerRadiusTopRight=8,
        cornerRadiusBottomRight=8
    ).encode(

        y=alt.Y(
            "city:N",
            title="City",
            sort="-x"
        ),

        x=alt.X(
            "refund_amount:Q",
            title="Refund Amount (₹)",
            scale=alt.Scale(domainMin=0)
        ),

        color=alt.Color(
            "refund_amount:Q",
            scale=alt.Scale(
                scheme="teals"
            ),
            legend=None
        ),

        tooltip=[
            "city",
            alt.Tooltip(
                "refund_amount:Q",
                format=",.2f"
            )
        ]

    ).properties(height=350)

    st.altair_chart(city_amount_chart, use_container_width=True)

    st.subheader("📦 Refund Orders by City")

    city_orders_chart = alt.Chart(city).mark_bar(
        cornerRadiusTopRight=8,
        cornerRadiusBottomRight=8
    ).encode(

        y=alt.Y(
            "city:N",
            title="City",
            sort="-x"
        ),

        x=alt.X(
            "refund_orders:Q",
            title="Refund Orders",
            scale=alt.Scale(domainMin=0)
        ),

        color=alt.Color(
            "refund_orders:Q",
            scale=alt.Scale(
                scheme="oranges"
            ),
            legend=None
        ),

        tooltip=[
            "city",
            "refund_orders"
        ]

    ).properties(height=350)

    st.altair_chart(city_orders_chart, use_container_width=True)


# ==========================================
# PAGE 4: BUSINESS INSIGHTS
# ==========================================

elif page == "💡 Business Insights":

    st.markdown(
        '<div class="section-title">💡 Business Insights</div>',
        unsafe_allow_html=True
    )

    st.write(
        "Important findings from refund analysis."
    )

    st.markdown(
        f"""
        <div class="insight-card">
            <h4>🌙 Night Refund Risk</h4>
            <p>Night refund rate is <b>{night_rate:.2f}%</b>,
            compared with Day refund rate of <b>{day_rate:.2f}%</b>.</p>
            <p>Difference: <b>{difference:.2f} percentage points</b>.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    highest_city = city.loc[
        city["refund_rate_pct"].idxmax()
    ]

    lowest_city = city.loc[
        city["refund_rate_pct"].idxmin()
    ]

    st.markdown(
        f"""
        <div class="insight-card" style="border-left-color:#DB2777">
            <h4>🏙️ Highest Refund Rate</h4>
            <p><b>{highest_city['city']}</b> has the highest
            refund rate of <b>{highest_city['refund_rate_pct']:.2f}%</b>.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        f"""
        <div class="insight-card" style="border-left-color:#0D9488">
            <h4>📍 Lowest Refund Rate</h4>
            <p><b>{lowest_city['city']}</b> has the lowest
            refund rate of <b>{lowest_city['refund_rate_pct']:.2f}%</b>.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        f"""
        <div class="insight-card" style="border-left-color:#F59E0B">
            <h4>💰 Financial Impact</h4>
            <p>Total matched refund amount:
            <b>₹{total_refund_amount:,.2f}</b>.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        f"""
        <div class="insight-card" style="border-left-color:#6366F1">
            <h4>🔍 Unmatched Records</h4>
            <p><b>{unmatched_refunds:,}</b> refund records
            could not be matched to launch-period delivered orders.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.subheader("🎯 Recommended Areas to Investigate")

    st.markdown("""
    1. Investigate why Night refund rate is higher than Day.
    2. Review refund reasons in Mumbai.
    3. Check order quality and delivery issues across cities.
    4. Investigate unmatched refund records separately.
    """)

    st.caption(
        "These are investigation priorities, not proven causes "
        "of the observed refund differences."
    )


# ==========================================
# PAGE 5: DOWNLOAD REPORTS
# ==========================================

elif page == "📥 Download Reports":

    st.markdown(
        '<div class="section-title">📥 Download Refund Reports</div>',
        unsafe_allow_html=True
    )

    st.write(
        "Download the CSV reports for further analysis."
    )

    st.divider()

    c1, c2, c3 = st.columns(3)

    with c1:

        st.markdown("### 📊 Overall Summary")

        st.write("Complete refund KPI summary.")

        st.download_button(
            "Download Overall CSV",
            overall.to_csv(index=False).encode("utf-8"),
            "overall_refund_summary.csv",
            "text/csv",
            use_container_width=True
        )

    with c2:

        st.markdown("### 🌙 Period Analysis")

        st.write("Day vs Night refund comparison.")

        st.download_button(
            "Download Period CSV",
            period.to_csv(index=False).encode("utf-8"),
            "refund_by_period.csv",
            "text/csv",
            use_container_width=True
        )

    with c3:

        st.markdown("### 🏙️ City Analysis")

        st.write("City-wise refund comparison.")

        st.download_button(
            "Download City CSV",
            city.to_csv(index=False).encode("utf-8"),
            "refund_by_city.csv",
            "text/csv",
            use_container_width=True
        )

    st.divider()

    st.subheader("📋 Report Preview")

    selected_report = st.selectbox(
        "Select report to preview",
        [
            "Overall Summary",
            "Period Analysis",
            "City Analysis"
        ]
    )

    if selected_report == "Overall Summary":

        st.dataframe(
            overall,
            use_container_width=True,
            hide_index=True
        )

    elif selected_report == "Period Analysis":

        st.dataframe(
            period,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.dataframe(
            city,
            use_container_width=True,
            hide_index=True
        )


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.markdown(
    """
    <div style="text-align:center;color:#64748B;padding:15px">
        <b>🌙 Zippto Night Owl Analytics</b><br>
        Refund Analysis Dashboard | Business Analytics Project
    </div>
    """,
    unsafe_allow_html=True
)
