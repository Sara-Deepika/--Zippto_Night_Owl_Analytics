
import pandas as pd
import sqlite3
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent

ORDERS_FILE = BASE_DIR / "data" / "processed" / "clean_delivered_orders.csv"
REFUNDS_FILE = BASE_DIR / "data" / "processed" / "refunds.csv"

OUTPUT_DIR = BASE_DIR / "outputs" / "sql_results"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

DB_FILE = BASE_DIR / "outputs" / "zippto_analysis.sqlite"

LAUNCH_DATE = pd.Timestamp("2026-09-28")

# 1. Load datasets
orders = pd.read_csv(ORDERS_FILE)
refunds = pd.read_csv(REFUNDS_FILE)

orders["created_ist"] = pd.to_datetime(orders["created_ist"])

# 2. Filter launch-period delivered orders
orders = orders[
    orders["created_ist"] >= LAUNCH_DATE
].copy()

# 3. Exclude test refunds
refunds = refunds[
    ~refunds["is_test"].astype(str).str.lower().isin(
        ["true", "1"]
    )
].copy()

# 4. Create parent order ID
refunds["parent_order_id"] = (
    refunds["order_id"].str.replace("-R", "", regex=False)
)

# 5. Match refunds with delivered orders
order_details = orders[
    ["order_id", "city", "order_period"]
].rename(
    columns={
        "order_id": "parent_order_id",
        "city": "delivered_city"
    }
)

matched = refunds.merge(
    order_details,
    on="parent_order_id",
    how="inner"
)

# 6. Prepare refund amount
matched["refund_amount"] = -matched["gmv"]

# 7. Overall refund summary
overall = pd.DataFrame({
    "metric": [
        "Delivered Orders",
        "Matched Refund Records",
        "Unmatched Refund Records",
        "Refund Amount"
    ],
    "value": [
        len(orders),
        len(matched),
        len(refunds) - len(matched),
        round(matched["refund_amount"].sum(), 2)
    ]
})

overall.to_csv(
    OUTPUT_DIR / "Q13_Overall_Refund_Summary.csv",
    index=False
)

# 8. Day vs Night refund analysis
period = matched.groupby("order_period").agg(
    refund_orders=("parent_order_id", "nunique"),
    refund_amount=("refund_amount", "sum")
).reset_index()

delivered = orders.groupby("order_period").size()

period["delivered_orders"] = period["order_period"].map(
    delivered
)

period["refund_rate_pct"] = (
    period["refund_orders"] /
    period["delivered_orders"] * 100
).round(2)

period.to_csv(
    OUTPUT_DIR / "Q14_Refund_By_Period.csv",
    index=False
)

# 9. City-wise refund analysis
city_refunds = matched.groupby("delivered_city").agg(
    refund_orders=("parent_order_id", "nunique"),
    refund_amount=("refund_amount", "sum")
)

city_refunds.index.name = "city"

city_orders = orders.groupby("city").size()

city_refunds["delivered_orders"] = city_orders

city_refunds["refund_rate_pct"] = (
    city_refunds["refund_orders"] /
    city_refunds["delivered_orders"] * 100
).round(2)

city_refunds = city_refunds.reset_index()

city_refunds.to_csv(
    OUTPUT_DIR / "Q15_Refund_By_City.csv",
    index=False
)

# 10. Save matched refund data into SQLite
with sqlite3.connect(DB_FILE) as conn:
    matched.to_sql(
        "matched_refunds",
        conn,
        if_exists="replace",
        index=False
    )

# 11. Display results
print("\n========== OVERALL REFUND SUMMARY ==========")
print(overall.to_string(index=False))

print("\n========== REFUND BY PERIOD ==========")
print(period.to_string(index=False))

print("\n========== REFUND BY CITY ==========")
print(city_refunds.to_string(index=False))

print("\nMatched refund records:", len(matched))
print("Unmatched refund records:", len(refunds) - len(matched))

print("\nRefund analysis completed successfully!")
print("Output folder:", OUTPUT_DIR)
