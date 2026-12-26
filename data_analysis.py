
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

# Project paths
DATA_PATH = "data/processed/clean_delivered_orders.csv"
OUTPUT_PATH = "outputs"

os.makedirs(OUTPUT_PATH, exist_ok=True)

# Load cleaned dataset
df = pd.read_csv(DATA_PATH)

print("Dataset Shape:", df.shape)
print("\nDataset Information:")
print(df.info())

print("\nMissing Values:")
print(df.isnull().sum())

# --------------------------------
# 1. Night vs Day Order Analysis
# --------------------------------

period_orders = df["order_period"].value_counts()

print("\nNight vs Day Orders:")
print(period_orders)

plt.figure(figsize=(8, 5))
period_orders.plot(kind="bar")

plt.title("Night vs Day Orders")
plt.xlabel("Order Period")
plt.ylabel("Number of Orders")

plt.tight_layout()
plt.savefig(f"{OUTPUT_PATH}/night_day_orders.png")
plt.show()

# --------------------------------
# 2. City-wise Order Analysis
# --------------------------------

city_orders = df.groupby("city")["order_id"].count()

print("\nCity-wise Orders:")
print(city_orders)

plt.figure(figsize=(9, 5))
city_orders.plot(kind="bar")

plt.title("City-wise Orders")
plt.xlabel("City")
plt.ylabel("Orders")

plt.tight_layout()
plt.savefig(f"{OUTPUT_PATH}/city_orders.png")
plt.show()

# --------------------------------
# 3. Average Order Value
# --------------------------------

aov = df.groupby("order_period")["gmv"].mean()

print("\nAverage Order Value:")
print(aov)

plt.figure(figsize=(7, 5))
aov.plot(kind="bar")

plt.title("Average Order Value: Night vs Day")
plt.ylabel("Average GMV (INR)")

plt.tight_layout()
plt.savefig(f"{OUTPUT_PATH}/average_order_value.png")
plt.show()

# --------------------------------
# 4. On-time Delivery Analysis
# --------------------------------

ontime = df.groupby("order_period")["on_time"].mean() * 100

print("\nOn-time Delivery Percentage:")
print(ontime)

plt.figure(figsize=(7, 5))
ontime.plot(kind="bar")

plt.title("On-time Delivery Percentage")
plt.ylabel("On-time %")

plt.tight_layout()
plt.savefig(f"{OUTPUT_PATH}/on_time_delivery.png")
plt.show()

# --------------------------------
# 5. Hourly Order Analysis
# --------------------------------

hourly_orders = df.groupby("hour")["order_id"].count()

plt.figure(figsize=(10, 5))
hourly_orders.plot(kind="line", marker="o")

plt.title("Hourly Order Distribution")
plt.xlabel("Hour")
plt.ylabel("Number of Orders")

plt.xticks(range(24))
plt.grid()

plt.tight_layout()
plt.savefig(f"{OUTPUT_PATH}/hourly_orders.png")
plt.show()

print("\nEDA Analysis Completed Successfully!")
