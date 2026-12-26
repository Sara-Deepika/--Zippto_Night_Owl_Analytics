
import pandas as pd
import numpy as np
import os

RAW_PATH = "data/raw"
OUTPUT_PATH = "data/processed"

os.makedirs(OUTPUT_PATH, exist_ok=True)


def clean_orders():

    print("Loading Orders Dataset...")

    df = pd.read_csv(
        f"{RAW_PATH}/orders.csv"
    )

    print("Original Shape:", df.shape)

    # 1. Duplicate identification
    duplicates = df["order_id"].duplicated().sum()

    print("Duplicate Rows:", duplicates)

    # Prefer app source when duplicate order IDs exist
    df["priority"] = df["source_system"].map(
        {"app": 0, "legacy_pos": 1}
    ).fillna(2)

    df = df.sort_values(
        ["order_id", "priority"]
    )

    df = df.drop_duplicates(
        subset="order_id",
        keep="first"
    )

    df = df.drop(columns=["priority"])

    # 2. City standardization
    city_mapping = {
        "mumbai": "Mumbai",
        "bombay": "Mumbai",
        "bengaluru": "Bengaluru",
        "bangalore": "Bengaluru",
        "blr": "Bengaluru",
        "gurugram": "Gurugram",
        "gurgaon": "Gurugram",
        "hyderabad": "Hyderabad",
        "hyd": "Hyderabad"
    }

    df["city"] = (
        df["city"]
        .astype(str)
        .str.strip()
        .str.lower()
        .map(city_mapping)
    )

    # 3. UTC to IST conversion
    legacy = df["source_system"] == "legacy_pos"

    df["created_ist"] = pd.NaT

    df.loc[legacy, "created_ist"] = (
        pd.to_datetime(
            df.loc[legacy, "created_at"],
            utc=True
        )
        .dt.tz_convert("Asia/Kolkata")
        .dt.tz_localize(None)
    )

    # App timestamps are already IST
    df.loc[~legacy, "created_ist"] = (
        pd.to_datetime(
            df.loc[~legacy, "created_at"],
            format="mixed"
        )
    )

    # 4. Separate refunds
    refunds = df[
        df["status"] == "REFUNDED"
    ].copy()

    # 5. Delivered orders only
    delivered = df[
        (df["status"] == "DELIVERED") &
        (df["is_test"] == False)
    ].copy()

    # 6. Remove test refunds too
    refunds = refunds[
        refunds["is_test"] == False
    ].copy()

    # 7. Night and Day classification
    delivered["hour"] = (
        delivered["created_ist"].dt.hour
    )

    delivered["order_period"] = np.where(
        delivered["hour"].between(0, 3),
        "Night",
        "Day"
    )

    # 8. On-time calculation
    delivered["on_time"] = (
        delivered["delivered_minutes"] <=
        delivered["promised_minutes"]
    )

    # 9. Save files
    delivered.to_csv(
        f"{OUTPUT_PATH}/clean_delivered_orders.csv",
        index=False
    )

    refunds.to_csv(
        f"{OUTPUT_PATH}/refunds.csv",
        index=False
    )

    print("\nCleaning Completed!")
    print("Duplicate Rows Removed:", duplicates)
    print("Delivered Orders:", len(delivered))
    print("Refund Rows:", len(refunds))

    return delivered, refunds


if __name__ == "__main__":

    clean_orders()
