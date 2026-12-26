
from pathlib import Path

import pandas as pd
import streamlit as st


# =========================================================
# 1. PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Zippto Night Owl Analytics",
    page_icon="🌙",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "outputs"
SQL_DIR = OUTPUT_DIR / "sql_results"


# =========================================================
# 2. CUSTOM CSS
# =========================================================

st.markdown("""
<style>
.main-title {
    font-size: 34px;
    font-weight: 800;
    color: #26345c;
}
.subtitle {
    color: #64748b;
    font-size: 16px;
}
.section-title {
    font-size: 23px;
    font-weight: 700;
    color: #26345c;
}
div[data-testid="stMetric"] {
    background: #f4f6fb;
    padding: 15px;
    border-radius: 10px;
    border: 1px solid #e4e8f0;
}
</style>
""", unsafe_allow_html=True)


# =========================================================
# 3. FILE PATHS
# =========================================================

FILES = {
    "Final Unit Economics":
        OUTPUT_DIR / "contribution_margin.csv",

    "City Night Economics":
        OUTPUT_DIR / "city_night_margin.csv",

    "Night Store Costs":
        OUTPUT_DIR / "night_store_cost_by_city.csv",

    "Experiment Results":
        OUTPUT_DIR / "experiment_results.csv",

    "Refund Summary":
        SQL_DIR / "Q13_Overall_Refund_Summary.csv",

    "Refund by Period":
        SQL_DIR / "Q14_Refund_By_Period.csv",

    "Refund by City":
        SQL_DIR / "Q15_Refund_By_City.csv"
}


# =========================================================
# 4. LOAD DATA
# =========================================================

@st.cache_data
def load_csv(path):

    if not path.exists():
        return None

    try:
        return pd.read_csv(path)

    except Exception as error:
        st.error(f"Unable to read {path.name}: {error}")
        return None


data = {
    name: load_csv(path)
    for name, path in FILES.items()
}


# =========================================================
# 5. HELPER FUNCTIONS
# =========================================================

def clean_name(value):

    return (
        str(value)
        .strip()
        .lower()
        .replace(" ", "_")
        .replace("-", "_")
        .replace("/", "_")
        .replace("(", "")
        .replace(")", "")
    )


def get_column(df, possible_names):

    if df is None:
        return None

    lookup = {
        clean_name(col): col
        for col in df.columns
    }

    for name in possible_names:

        key = clean_name(name)

        if key in lookup:
            return lookup[key]

    return None


def money(value):
    return f"₹{value:,.2f}"


def percent(value):
    return f"{value:.2f}%"


def row_value(row, possible_names, default=0):

    if row is None:
        return default

    lookup = {
        clean_name(col): col
        for col in row.index
    }

    for name in possible_names:

        key = clean_name(name)

        if key in lookup:

            value = pd.to_numeric(
                pd.Series([row[lookup[key]]]),
                errors="coerce"
            ).iloc[0]

            if pd.notna(value):
                return float(value)

    return default


def find_period_row(df, period):

    if df is None:
        return None

    col = get_column(
        df,
        ["period", "order_period", "day_night", "time_period"]
    )

    if col is None:
        return None

    values = df[col].astype(str).str.lower().str.strip()

    matches = values.isin([
        period.lower(),
        period.lower() + " orders"
    ])

    if not matches.any():
        return None

    return df.loc[matches].iloc[0]


def show_table(df):

    if df is None:
        st.warning("This data file is not available.")
        return

    st.write(f"Rows: {len(df):,}")
    st.write(f"Columns: {len(df.columns):,}")

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )


def download_csv(label, df, filename):

    if df is None:
        st.warning(f"{label} is not available.")
        return

    st.download_button(
        label=f"⬇️ Download {label}",
        data=df.to_csv(index=False).encode("utf-8"),
        file_name=filename,
        mime="text/csv",
        use_container_width=True
    )


def show_missing_files():

    missing = [
        name
        for name, df in data.items()
        if df is None
    ]

    if missing:

        st.warning(
            "Some data files are missing or could not be read: "
            + ", ".join(missing)
        )


def get_summary_values(df):

    values = {}

    if df is None:
        return values

    metric_col = get_column(df, ["metric", "name"])
    value_col = get_column(df, ["value", "metric_value"])

    if metric_col is None or value_col is None:
        return values

    for _, row in df.iterrows():

        key = clean_name(row[metric_col])

        value = pd.to_numeric(
            pd.Series([row[value_col]]),
            errors="coerce"
        ).iloc[0]

        if pd.notna(value):
            values[key] = float(value)

    return values


def summary_lookup(values, names, default=0):

    for name in names:

        key = clean_name(name)

        if key in values:
            return values[key]

    return default


# =========================================================
# 6. COMMON DATA REFERENCES
# =========================================================

unit = data["Final Unit Economics"]
city = data["City Night Economics"]
store = data["Night Store Costs"]
experiment = data["Experiment Results"]

refund_summary = data["Refund Summary"]
refund_period = data["Refund by Period"]
refund_city = data["Refund by City"]


# Unit economics

night_row = find_period_row(unit, "night")
day_row = find_period_row(unit, "day")

night_orders = row_value(
    night_row,
    ["orders", "total_orders", "order_count"]
)

day_orders = row_value(
    day_row,
    ["orders", "total_orders", "order_count"]
)

night_contribution = row_value(
    night_row,
    [
        "final_contribution",
        "contribution_after_store_cost",
        "net_contribution"
    ]
)

day_contribution = row_value(
    day_row,
    [
        "final_contribution",
        "contribution_after_store_cost",
        "net_contribution"
    ]
)

night_margin = row_value(
    night_row,
    [
        "margin_per_order",
        "contribution_per_order",
        "final_margin_per_order"
    ]
)

day_margin = row_value(
    day_row,
    [
        "margin_per_order",
        "contribution_per_order",
        "final_margin_per_order"
    ]
)

fixed_cost = row_value(
    night_row,
    [
        "fixed_night_store_cost",
        "fixed_store_cost",
        "store_cost"
    ]
)

total_orders = night_orders + day_orders

night_share = (
    night_orders / total_orders * 100
    if total_orders > 0 else 0
)


# Refund summary

refund_metrics = get_summary_values(refund_summary)

delivered_refunds = summary_lookup(
    refund_metrics,
    ["delivered_orders", "total_delivered_orders"]
)

matched_refunds = summary_lookup(
    refund_metrics,
    ["matched_refund_records", "matched_refunds"]
)

unmatched_refunds = summary_lookup(
    refund_metrics,
    ["unmatched_refund_records", "unmatched_refunds"]
)

total_refund_amount = abs(summary_lookup(
    refund_metrics,
    ["total_refund_amount", "refund_amount"]
))


# =========================================================
# 7. SIDEBAR
# =========================================================

st.sidebar.title("🌙 Zippto Analytics")

st.sidebar.caption("Night Owl Business Intelligence")

page = st.sidebar.radio(
    "Navigation",
    [
        "Business Overview",
        "Night vs Day",
        "City Analysis",
        "Experiment Analysis",
        "Refund Analysis",
        "Business Insights",
        "Data Tables",
        "Download Reports"
    ]
)

st.sidebar.divider()

st.sidebar.info(
    "Analysis period: September 28, 2026 onwards\n\n"
    "Night = 12 AM to before 4 AM IST"
)

st.sidebar.caption("Zippto Night Owl Analytics")


# =========================================================
# 8. BUSINESS OVERVIEW
# =========================================================

if page == "Business Overview":

    st.markdown(
        '<div class="main-title">🌙 Zippto Night Owl Analytics</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">'
        'Late-night orders: Are they making or losing money?'
        '</div>',
        unsafe_allow_html=True
    )

    st.divider()

    st.subheader("📊 Business Overview")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Delivered Orders", f"{total_orders:,.0f}")
    c2.metric("Night Orders", f"{night_orders:,.0f}")
    c3.metric("Day Orders", f"{day_orders:,.0f}")
    c4.metric("Night Order Share", percent(night_share))

    st.divider()

    st.subheader("📌 Key Business Numbers")

    c1, c2 = st.columns(2)

    c1.metric(
        "Night Final Contribution",
        money(night_contribution)
    )

    c2.metric(
        "Day Final Contribution",
        money(day_contribution)
    )

    st.subheader("🌙 Day vs Night Order Distribution")

    distribution = pd.DataFrame({
        "Period": ["Day", "Night"],
        "Orders": [day_orders, night_orders]
    })

    st.bar_chart(
        distribution.set_index("Period")
    )

    st.info(
        "Night orders represent orders placed from "
        "12 AM to before 4 AM IST."
    )

    st.caption(
        "Analysis period: September 28, 2026 onwards."
    )

    if unit is None:
        show_missing_files()


# =========================================================
# 9. NIGHT VS DAY
# =========================================================

elif page == "Night vs Day":

    st.title("🌙 Night vs Day Analysis")

    st.write(
        "Compare order contribution and unit economics "
        "between daytime and late-night orders."
    )

    st.divider()

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Night Margin / Order", money(night_margin))
    c2.metric("Day Margin / Order", money(day_margin))
    c3.metric("Night Contribution", money(night_contribution))
    c4.metric("Night Store Cost", money(fixed_cost))

    st.divider()

    st.subheader("📊 Contribution Comparison")

    contribution_chart = pd.DataFrame({
        "Period": ["Day", "Night"],
        "Contribution": [
            day_contribution,
            night_contribution
        ]
    })

    st.bar_chart(
        contribution_chart.set_index("Period")
    )

    st.subheader("📄 Unit Economics")

    show_table(unit)

    st.info(
        "Fixed night-store cost assumption: "
        "16 night-enabled stores operated for 56 nights. "
        "Total fixed cost = ₹20,60,800."
    )

    if night_contribution < 0:

        st.error(
            "Night orders are currently loss-making after "
            "refund adjustments and fixed night-store costs."
        )


# =========================================================
# 10. CITY ANALYSIS
# =========================================================

elif page == "City Analysis":

    st.title("🏙️ City Night Economics")

    st.write(
        "Compare night-order profitability across cities."
    )

    st.divider()

    if city is None:

        st.warning("City night economics file is missing.")

    else:

        city_name_col = get_column(
            city,
            ["city", "city_name"]
        )

        margin_col = get_column(
            city,
            [
                "margin_per_order",
                "contribution_per_order",
                "night_margin_per_order"
            ]
        )

        if city_name_col and margin_col:

            city_view = city.copy()

            city_view[margin_col] = pd.to_numeric(
                city_view[margin_col],
                errors="coerce"
            )

            city_view = city_view.dropna(
                subset=[margin_col]
            )

            if len(city_view) > 0:

                best = city_view.loc[
                    city_view[margin_col].idxmax()
                ]

                worst = city_view.loc[
                    city_view[margin_col].idxmin()
                ]

                c1, c2 = st.columns(2)

                c1.metric(
                    "Best Night Margin City",
                    str(best[city_name_col]),
                    money(best[margin_col])
                )

                c2.metric(
                    "Lowest Night Margin City",
                    str(worst[city_name_col]),
                    money(worst[margin_col])
                )

                st.subheader("📊 Night Margin per Order")

                chart_data = city_view[
                    [city_name_col, margin_col]
                ].set_index(city_name_col)

                st.bar_chart(chart_data)

                st.subheader("📄 City Economics Table")

                show_table(city)

                if (city_view[margin_col] < 0).all():

                    st.warning(
                        "All four cities currently have negative "
                        "night margin per order. Bengaluru is the "
                        "best-performing city comparatively, but "
                        "it is not yet profitable."
                    )

        else:

            st.warning(
                "City name or margin-per-order column was not found."
            )

            show_table(city)

    st.subheader("🏪 Night Store Costs")

    show_table(store)


# =========================================================
# 11. EXPERIMENT ANALYSIS
# =========================================================

elif page == "Experiment Analysis":

    st.title("🧪 Experiment Analysis")

    st.write(
        "Compare the control group with the free-delivery group."
    )

    st.divider()

    if experiment is None:

        st.warning("Experiment results file is missing.")

    else:

        group_col = get_column(
            experiment,
            ["experiment_group", "group", "variant"]
        )

        mean_col = get_column(
            experiment,
            ["mean", "conversion_rate", "average"]
        )

        count_col = get_column(
            experiment,
            ["count", "orders", "sample_size"]
        )

        if group_col and mean_col:

            exp = experiment.copy()

            exp[mean_col] = pd.to_numeric(
                exp[mean_col],
                errors="coerce"
            )

            exp[group_col] = (
                exp[group_col].astype(str).str.lower().str.strip()
            )

            control = exp[
                exp[group_col] == "control"
            ]

            treatment = exp[
                exp[group_col].isin(
                    ["free_delivery", "free delivery", "treatment"]
                )
            ]

            if len(control) and len(treatment):

                control_mean = float(control.iloc[0][mean_col])
                treatment_mean = float(treatment.iloc[0][mean_col])

                lift = (
                    (treatment_mean - control_mean)
                    / control_mean * 100
                    if control_mean else 0
                )

                control_count = (
                    float(control.iloc[0][count_col])
                    if count_col else 0
                )

                treatment_count = (
                    float(treatment.iloc[0][count_col])
                    if count_col else 0
                )

                c1, c2, c3 = st.columns(3)

                c1.metric(
                    "Control Mean",
                    f"{control_mean:.4f}"
                )

                c2.metric(
                    "Free Delivery Mean",
                    f"{treatment_mean:.4f}"
                )

                c3.metric(
                    "Relative Lift",
                    percent(lift)
                )

                st.subheader("📊 Experiment Group Comparison")

                chart_data = pd.DataFrame({
                    "Group": ["Control", "Free Delivery"],
                    "Mean": [
                        control_mean,
                        treatment_mean
                    ]
                })

                st.bar_chart(
                    chart_data.set_index("Group")
                )

                c1, c2 = st.columns(2)

                c1.metric(
                    "Control Group Count",
                    f"{control_count:,.0f}"
                )

                c2.metric(
                    "Free Delivery Group Count",
                    f"{treatment_count:,.0f}"
                )

                st.subheader("📄 Experiment Results")

                show_table(experiment)

                st.info(
                    "Free delivery increased the experiment's "
                    "measured order metric. This does not automatically "
                    "mean profit increased. Delivery costs and contribution "
                    "margin should also be evaluated."
                )

            else:

                st.warning(
                    "Could not identify both control and free-delivery groups."
                )

                show_table(experiment)

        else:

            st.warning(
                "Experiment group or mean column was not found."
            )

            show_table(experiment)


# =========================================================
# 12. REFUND ANALYSIS
# =========================================================

elif page == "Refund Analysis":

    st.title("💸 Refund Analysis Dashboard")

    st.write(
        "Analyze customer refunds across Day, Night and cities. "
        "Identify refund patterns and operational risks."
    )

    st.divider()

    # Overall Refund Summary

    st.subheader("📊 Overall Refund Summary")

    if refund_summary is None:

        st.warning("Refund summary CSV is missing.")

    else:

        c1, c2, c3, c4 = st.columns(4)

        c1.metric(
            "Delivered Orders",
            f"{delivered_refunds:,.0f}"
        )

        c2.metric(
            "Matched Refund Records",
            f"{matched_refunds:,.0f}"
        )

        c3.metric(
            "Total Refund Amount",
            money(total_refund_amount)
        )

        c4.metric(
            "Unmatched Refund Records",
            f"{unmatched_refunds:,.0f}"
        )

    st.divider()

    # Day vs Night Refund Analysis

    st.subheader("🌙 Day vs Night Refund Analysis")

    if refund_period is None:

        st.warning("Refund by Period CSV is missing.")

    else:

        period_col = get_column(
            refund_period,
            ["order_period", "period"]
        )

        rate_col = get_column(
            refund_period,
            ["refund_rate_pct", "refund_rate"]
        )

        amount_col = get_column(
            refund_period,
            ["refund_amount", "total_refund_amount"]
        )

        refund_orders_col = get_column(
            refund_period,
            ["refund_orders", "refunded_orders"]
        )

        if period_col:

            period_data = refund_period.copy()

            period_data[period_col] = (
                period_data[period_col]
                .astype(str)
                .str.strip()
                .str.lower()
            )

            for col in [
                rate_col,
                amount_col,
                refund_orders_col
            ]:

                if col:

                    period_data[col] = pd.to_numeric(
                        period_data[col],
                        errors="coerce"
                    ).fillna(0)

            day_data = period_data[
                period_data[period_col] == "day"
            ]

            night_data = period_data[
                period_data[period_col] == "night"
            ]

            if len(day_data) and len(night_data):

                day_row = day_data.iloc[0]
                night_row = night_data.iloc[0]

                if rate_col:

                    day_rate = float(day_row[rate_col])
                    night_rate = float(night_row[rate_col])

                    difference = night_rate - day_rate

                    c1, c2, c3 = st.columns(3)

                    c1.metric(
                        "Day Refund Rate",
                        percent(day_rate)
                    )

                    c2.metric(
                        "Night Refund Rate",
                        percent(night_rate)
                    )

                    c3.metric(
                        "Night - Day Difference",
                        f"{difference:.2f} pp"
                    )

                    rate_chart_data = pd.DataFrame({
                        "Period": ["Day", "Night"],
                        "Refund Rate": [
                            day_rate,
                            night_rate
                        ]
                    })

                    st.subheader("📊 Refund Rate Comparison")

                    st.bar_chart(
                        rate_chart_data.set_index("Period")
                    )

                if amount_col:

                    amount_chart_data = pd.DataFrame({
                        "Period": ["Day", "Night"],
                        "Refund Amount": [
                            float(day_row[amount_col]),
                            float(night_row[amount_col])
                        ]
                    })

                    st.subheader("💰 Refund Amount Comparison")

                    st.bar_chart(
                        amount_chart_data.set_index("Period")
                    )

                if refund_orders_col:

                    orders_chart_data = pd.DataFrame({
                        "Period": ["Day", "Night"],
                        "Refund Orders": [
                            float(day_row[refund_orders_col]),
                            float(night_row[refund_orders_col])
                        ]
                    })

                    st.subheader("📦 Refund Orders Comparison")

                    st.bar_chart(
                        orders_chart_data.set_index("Period")
                    )

                st.subheader("📄 Period Refund Details")

                show_table(refund_period)

                if rate_col and night_rate > day_rate:

                    st.warning(
                        "Night refund rate is higher than Day. "
                        "Investigate night-order refund reasons."
                    )

            else:

                st.warning(
                    "Day and Night rows could not be identified."
                )

                show_table(refund_period)

        else:

            st.warning(
                "Period column was not found in refund data."
            )

            show_table(refund_period)

    st.divider()

    # City-wise Refund Analysis

    st.subheader("🏙️ City-wise Refund Analysis")

    if refund_city is None:

        st.warning("Refund by City CSV is missing.")

    else:

        city_name_col = get_column(
            refund_city,
            ["city", "city_name"]
        )

        city_rate_col = get_column(
            refund_city,
            ["refund_rate_pct", "refund_rate"]
        )

        city_amount_col = get_column(
            refund_city,
            ["refund_amount", "total_refund_amount"]
        )

        city_orders_col = get_column(
            refund_city,
            ["refund_orders", "refunded_orders"]
        )

        city_data = refund_city.copy()

        for col in [
            city_rate_col,
            city_amount_col,
            city_orders_col
        ]:

            if col:

                city_data[col] = pd.to_numeric(
                    city_data[col],
                    errors="coerce"
                ).fillna(0)

        if city_name_col and city_rate_col:

            st.subheader("📊 Refund Rate by City")

            rate_data = city_data[
                [city_name_col, city_rate_col]
            ].set_index(city_name_col)

            st.bar_chart(rate_data)

        if city_name_col and city_amount_col:

            st.subheader("💰 Refund Amount by City")

            amount_data = city_data[
                [city_name_col, city_amount_col]
            ].set_index(city_name_col)

            st.bar_chart(amount_data)

        if city_name_col and city_orders_col:

            st.subheader("📦 Refund Orders by City")

            orders_data = city_data[
                [city_name_col, city_orders_col]
            ].set_index(city_name_col)

            st.bar_chart(orders_data)

        st.subheader("📄 Complete City Refund Details")

        show_table(refund_city)

    st.divider()

    st.info(
        "Matched refund records and unique refunded orders "
        "are different measures. Unmatched refund records "
        "must be reconciled separately."
    )


# =========================================================
# 13. BUSINESS INSIGHTS
# =========================================================

elif page == "Business Insights":

    st.title("💡 Business Insights & Recommendations")

    st.write(
        "Key findings from night-order economics, city performance, "
        "refunds and the experiment."
    )

    st.divider()

    st.subheader("1. Night Order Profitability")

    st.metric(
        "Night Final Contribution",
        money(night_contribution)
    )

    if night_contribution < 0:

        st.error(
            "Night orders are loss-making after refunds and "
            "fixed night-store costs."
        )

    else:

        st.success(
            "Night orders show positive final contribution."
        )

    st.write(
        f"Day final contribution: {money(day_contribution)}"
    )

    st.write(
        f"Night margin per order: {money(night_margin)}"
    )

    st.write(
        f"Day margin per order: {money(day_margin)}"
    )

    st.divider()

    st.subheader("2. City Performance")

    if city is not None:

        city_name_col = get_column(
            city,
            ["city", "city_name"]
        )

        margin_col = get_column(
            city,
            [
                "margin_per_order",
                "contribution_per_order",
                "night_margin_per_order"
            ]
        )

        if city_name_col and margin_col:

            city_view = city.copy()

            city_view[margin_col] = pd.to_numeric(
                city_view[margin_col],
                errors="coerce"
            )

            city_view = city_view.dropna(
                subset=[margin_col]
            )

            if len(city_view):

                best = city_view.loc[
                    city_view[margin_col].idxmax()
                ]

                worst = city_view.loc[
                    city_view[margin_col].idxmin()
                ]

                st.write(
                    f"Best relative performer: "
                    f"{best[city_name_col]} "
                    f"({money(best[margin_col])} per order)."
                )

                st.write(
                    f"Lowest performer: "
                    f"{worst[city_name_col]} "
                    f"({money(worst[margin_col])} per order)."
                )

                if (city_view[margin_col] < 0).all():

                    st.warning(
                        "All four cities have negative night "
                        "margin per order. The best city is not "
                        "necessarily a profitable city."
                    )

    st.divider()

    st.subheader("3. Refund Risk")

    if refund_period is not None:

        period_col = get_column(
            refund_period,
            ["order_period", "period"]
        )

        rate_col = get_column(
            refund_period,
            ["refund_rate_pct", "refund_rate"]
        )

        if period_col and rate_col:

            for _, row in refund_period.iterrows():

                st.write(
                    f"{row[period_col]} refund rate: "
                    f"{row[rate_col]}%"
                )

    st.write(
        "Review night-order delivery quality, cancellation reasons "
        "and refund causes before changing operating policies."
    )

    st.divider()

    st.subheader("4. Experiment Finding")

    if experiment is not None:

        group_col = get_column(
            experiment,
            ["experiment_group", "group", "variant"]
        )

        mean_col = get_column(
            experiment,
            ["mean", "conversion_rate", "average"]
        )

        if group_col and mean_col:

            exp = experiment.copy()

            exp[group_col] = (
                exp[group_col].astype(str).str.lower().str.strip()
            )

            exp[mean_col] = pd.to_numeric(
                exp[mean_col],
                errors="coerce"
            )

            control = exp[
                exp[group_col] == "control"
            ]

            treatment = exp[
                exp[group_col].isin(
                    ["free_delivery", "free delivery", "treatment"]
                )
            ]

            if len(control) and len(treatment):

                a = float(control.iloc[0][mean_col])
                b = float(treatment.iloc[0][mean_col])

                lift = (
                    (b - a) / a * 100
                    if a else 0
                )

                st.metric(
                    "Free Delivery Relative Lift",
                    percent(lift)
                )

                st.info(
                    "Order uplift alone is not proof of profit uplift. "
                    "Compare incremental delivery cost and contribution."
                )

    st.divider()

    st.subheader("5. Refund Summary")

    st.write(
        f"Matched refund records: {matched_refunds:,.0f}"
    )

    st.write(
        f"Unmatched refund records: {unmatched_refunds:,.0f}"
    )

    st.write(
        f"Total matched refund amount: {money(total_refund_amount)}"
    )

    st.divider()

    st.subheader("6. Recommended Business Actions")

    st.markdown("""
    - Review night-store operating costs and store utilisation.
    - Investigate night refund causes and delivery issues.
    - Compare city-level night contribution before expanding operations.
    - Evaluate free-delivery experiments using profit, not orders alone.
    - Reconcile unmatched refund records before final reporting.
    """)

    st.caption(
        "Fixed store cost assumption: 16 stores × 56 nights. "
        "Recommendations are investigation priorities, not proven causes."
    )


# =========================================================
# 14. DATA TABLES
# =========================================================

elif page == "Data Tables":

    st.title("📋 Data Tables")

    st.write(
        "Explore the aggregate analysis results."
    )

    st.divider()

    available_tables = [
        name
        for name, df in data.items()
        if df is not None
    ]

    if not available_tables:

        st.warning("No CSV data files were found.")

    else:

        selected = st.selectbox(
            "Select a dataset",
            available_tables
        )

        selected_df = data[selected]

        st.subheader(f"📄 {selected}")

        show_table(selected_df)

        st.download_button(
            label="⬇️ Download Selected Table",
            data=selected_df.to_csv(index=False).encode("utf-8"),
            file_name=selected.lower().replace(" ", "_") + ".csv",
            mime="text/csv"
        )


# =========================================================
# 15. DOWNLOAD REPORTS
# =========================================================

elif page == "Download Reports":

    st.title("📥 Download Project Reports")

    st.write(
        "Download individual aggregate CSV reports generated by the project."
    )

    st.divider()

    report_names = [
        "Final Unit Economics",
        "City Night Economics",
        "Night Store Costs",
        "Experiment Results",
        "Refund Summary",
        "Refund by Period",
        "Refund by City"
    ]

    for name in report_names:

        df = data[name]

        st.markdown(f"### 📄 {name}")

        if df is not None:

            filename = (
                name.lower()
                .replace(" ", "_")
                + ".csv"
            )

            download_csv(
                name,
                df,
                filename
            )

        else:

            st.warning(
                f"{name} file was not found. "
                "Check the project output folder."
            )

        st.divider()


# =========================================================
# 16. FOOTER
# =========================================================

st.markdown("---")

st.caption(
    "🌙 Zippto Night Owl | Business Analytics Project"
)

st.caption(
    "Analysis period: September 28, 2026 onwards | "
    "Night = 12 AM to before 4 AM IST"
)
