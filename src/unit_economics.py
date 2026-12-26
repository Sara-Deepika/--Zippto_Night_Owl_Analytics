
import pandas as pd
import json
from pathlib import Path

# ----------------------------------
# 1. LOAD DATA
# ----------------------------------

orders = pd.read_csv(
    "data/processed/clean_delivered_orders.csv"
)

refunds = pd.read_csv(
    "data/processed/refunds.csv"
)

stores = pd.read_csv(
    "data/raw/stores.csv"
)

rider_cost = pd.read_csv(
    "data/raw/cost_rider_by_hour.csv"
)

with open("data/raw/cost_sheet.json", "r") as f:
    costs = json.load(f)


# ----------------------------------
# 2. FILTER ORDERS SINCE LAUNCH
# ----------------------------------

orders["created_ist"] = pd.to_datetime(
    orders["created_ist"]
)

launch_date = pd.Timestamp("2026-09-28")

orders = orders[
    orders["created_ist"] >= launch_date
].copy()

if orders.empty:
    raise ValueError("No delivered orders found after launch date.")

# Ensure correct hour and order period
orders["hour"] = orders["created_ist"].dt.hour

orders["order_period"] = orders["hour"].apply(
    lambda hour: "Night" if 0 <= hour <= 3 else "Day"
)


# ----------------------------------
# 3. ADD RIDER COST
# ----------------------------------

orders = orders.merge(
    rider_cost,
    on="hour",
    how="left"
)

if orders["rider_cost_per_order"].isna().any():
    raise ValueError("Some orders do not have rider cost information.")


# ----------------------------------
# 4. CALCULATE ORIGINAL NET REVENUE
# ----------------------------------

gross_margin = costs["gross_margin_on_goods"]
packaging_cost = costs["packaging_cost_per_order"]

orders["net_revenue"] = (
    gross_margin * (orders["gmv"] - orders["discount"])
    + orders["delivery_fee"]
)

orders["packaging_cost"] = packaging_cost

orders["base_contribution"] = (
    orders["net_revenue"]
    - orders["rider_cost_per_order"]
    - orders["packaging_cost"]
)


# ----------------------------------
# 5. CONNECT REFUNDS TO PARENT ORDERS
# ----------------------------------

# Example: O0000008-R becomes O0000008
refunds["parent_order_id"] = (
    refunds["order_id"].astype(str).str.replace(
        r"-R$", "", regex=True
    )
)

# Only consider refunds linked to orders in this analysis
valid_order_ids = set(orders["order_id"].astype(str))

refunds = refunds[
    refunds["parent_order_id"].isin(valid_order_ids)
].copy()

refunds["refund_net_revenue"] = (
    gross_margin * (refunds["gmv"] - refunds["discount"])
    + refunds["delivery_fee"]
)

refund_summary = (
    refunds.groupby("parent_order_id")["refund_net_revenue"]
    .sum()
    .reset_index()
)

refund_summary.rename(
    columns={
        "parent_order_id": "order_id",
        "refund_net_revenue": "refund_adjustment"
    },
    inplace=True
)

orders = orders.merge(
    refund_summary,
    on="order_id",
    how="left"
)

orders["refund_adjustment"] = (
    orders["refund_adjustment"].fillna(0)
)

orders["contribution_after_refunds"] = (
    orders["base_contribution"]
    + orders["refund_adjustment"]
)


# ----------------------------------
# 6. CALCULATE NIGHT STORE FIXED COST
# ----------------------------------

stores["night_enabled"] = (
    stores["night_enabled"]
    .astype(str)
    .str.strip()
    .str.lower()
    .isin(["true", "1", "yes"])
)

night_stores = stores[
    stores["night_enabled"]
].copy()

last_date = orders["created_ist"].max().normalize()

calendar_nights = pd.date_range(
    start=launch_date,
    end=last_date,
    freq="D"
)

night_cost_per_store = costs[
    "night_store_cost_per_store_per_night_inr"
]

number_of_nights = len(calendar_nights)

store_cost_by_city = (
    night_stores.groupby("city")["store_id"]
    .nunique()
    .reset_index(name="night_enabled_stores")
)

store_cost_by_city["calendar_nights"] = number_of_nights

store_cost_by_city["fixed_night_store_cost"] = (
    store_cost_by_city["night_enabled_stores"]
    * number_of_nights
    * night_cost_per_store
)

total_night_store_cost = (
    store_cost_by_city["fixed_night_store_cost"].sum()
)


# ----------------------------------
# 7. NIGHT VS DAY FINAL UNIT ECONOMICS
# ----------------------------------

result = (
    orders.groupby("order_period")
    .agg(
        total_orders=("order_id", "count"),
        total_revenue=("net_revenue", "sum"),
        rider_cost=("rider_cost_per_order", "sum"),
        packaging_cost=("packaging_cost", "sum"),
        refund_adjustment=("refund_adjustment", "sum"),
        contribution_before_store_cost=(
            "contribution_after_refunds", "sum"
        )
    )
    .reset_index()
)

result["fixed_night_store_cost"] = 0.0

night_mask = result["order_period"] == "Night"

result.loc[
    night_mask, "fixed_night_store_cost"
] = total_night_store_cost

result["final_contribution"] = (
    result["contribution_before_store_cost"]
    - result["fixed_night_store_cost"]
)

result["margin_per_order"] = (
    result["final_contribution"]
    / result["total_orders"]
)

result["profit_or_loss"] = result[
    "final_contribution"
].apply(
    lambda value: "Positive" if value >= 0 else "Negative"
)


# ----------------------------------
# 8. CITY-WISE NIGHT ECONOMICS
# ----------------------------------

city_night = (
    orders[orders["order_period"] == "Night"]
    .groupby("city")
    .agg(
        night_orders=("order_id", "count"),
        revenue=("net_revenue", "sum"),
        contribution_after_refunds=(
            "contribution_after_refunds", "sum"
        )
    )
    .reset_index()
)

city_night = city_night.merge(
    store_cost_by_city[
        ["city", "night_enabled_stores", "fixed_night_store_cost"]
    ],
    on="city",
    how="left"
)

city_night["fixed_night_store_cost"] = (
    city_night["fixed_night_store_cost"].fillna(0)
)

city_night["final_contribution"] = (
    city_night["contribution_after_refunds"]
    - city_night["fixed_night_store_cost"]
)

city_night["margin_per_order"] = (
    city_night["final_contribution"]
    / city_night["night_orders"]
)


# ----------------------------------
# 9. SAVE OUTPUT FILES
# ----------------------------------

Path("outputs").mkdir(exist_ok=True)

result.to_csv(
    "outputs/contribution_margin.csv",
    index=False
)

city_night.to_csv(
    "outputs/city_night_margin.csv",
    index=False
)

store_cost_by_city.to_csv(
    "outputs/night_store_cost_by_city.csv",
    index=False
)


# ----------------------------------
# 10. DISPLAY RESULTS
# ----------------------------------

print("\n========== NIGHT VS DAY FINAL ECONOMICS ==========")

print(result.to_string(index=False))

print("\n========== CITY-WISE NIGHT ECONOMICS ==========")

print(city_night.to_string(index=False))

print("\n========== STORE COST SUMMARY ==========")

print("Calendar nights:", number_of_nights)
print("Night-enabled stores:", len(night_stores))
print("Total fixed night-store cost: ₹",
      round(total_night_store_cost, 2))

print("\nAll final economics files saved successfully.")
