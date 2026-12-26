
import pandas as pd
import numpy as np
from scipy import stats

# Load cleaned orders
orders = pd.read_csv(
    "data/processed/clean_delivered_orders.csv"
)

# Load experiment assignments
assignments = pd.read_csv(
    "data/raw/experiment_assignment.csv"
)

orders["created_ist"] = pd.to_datetime(
    orders["created_ist"]
)

launch_date = pd.Timestamp("2026-09-28")

# Launch period
orders = orders[
    orders["created_ist"] >= launch_date
]

# Night orders
night_orders = orders[
    orders["order_period"] == "Night"
]

# Count night orders per customer
customer_orders = (
    night_orders.groupby("customer_id")
    .size()
    .reset_index(name="night_orders")
)

# Keep all assigned users, including zero-order users
users = assignments[
    ["customer_id", "experiment_group"]
].drop_duplicates("customer_id")

users = users.merge(
    customer_orders,
    on="customer_id",
    how="left"
)

users["night_orders"] = (
    users["night_orders"].fillna(0)
)

# Group analysis
result = users.groupby(
    "experiment_group"
)["night_orders"].agg(
    ["count", "sum", "mean", "std"]
)

print("\nExperiment Results")
print(result)

control = users.loc[
    users["experiment_group"] == "control",
    "night_orders"
]

treatment = users.loc[
    users["experiment_group"] == "free_delivery",
    "night_orders"
]

# Percentage lift
lift = (
    (treatment.mean() / control.mean()) - 1
) * 100

# Statistical significance
test = stats.ttest_ind(
    treatment,
    control,
    equal_var=False
)

print("\nFree Delivery Lift:", round(lift, 2), "%")
print("P-value:", test.pvalue)

if test.pvalue < 0.05:
    print("Statistically significant difference")
else:
    print("Not statistically significant")

# Save results
result.to_csv(
    "outputs/experiment_results.csv"
)

print("\nExperiment Analysis Completed!")
