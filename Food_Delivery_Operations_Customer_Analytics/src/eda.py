from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
orders = pd.read_csv(ROOT / "data/orders.csv", parse_dates=["order_date"])
customers = pd.read_csv(ROOT / "data/customers.csv")
restaurants = pd.read_csv(ROOT / "data/restaurants.csv")

df = orders.merge(customers, on="customer_id").merge(restaurants, on="restaurant_id")

print("Total Orders:", df.order_id.nunique())
print("Average Delivery Time:", round(df.delivery_time_min.mean(), 2), "minutes")
print("Delay Rate:", round(100 * df.delay_flag.mean(), 2), "%")
print("Cancellation Rate:", round(100 * df.cancellation_flag.mean(), 2), "%")

traffic = df.groupby("traffic_level").delay_flag.mean().mul(100).sort_values(ascending=False)
traffic.plot(kind="bar", figsize=(8,5), title="Delay Rate by Traffic Level")
plt.ylabel("Delay Rate (%)")
plt.tight_layout()
plt.savefig(ROOT / "dashboard" / "delay_by_traffic.png", dpi=160)
plt.close()

hour = df.groupby("order_hour").delivery_time_min.mean()
hour.plot(figsize=(10,5), title="Average Delivery Time by Hour")
plt.xlabel("Order Hour")
plt.ylabel("Minutes")
plt.tight_layout()
plt.savefig(ROOT / "dashboard" / "delivery_time_by_hour.png", dpi=160)
plt.close()
