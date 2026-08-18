from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]

orders = pd.read_csv(ROOT / "data/orders.csv", parse_dates=["order_date"])
customers = pd.read_csv(ROOT / "data/customers.csv")
restaurants = pd.read_csv(ROOT / "data/restaurants.csv")

df = (
    orders.merge(customers, on="customer_id", how="left")
          .merge(restaurants, on="restaurant_id", how="left")
)

df["day_of_week"] = df["order_date"].dt.day_name()
df["is_peak_hour"] = df["order_hour"].isin([12, 13, 19, 20, 21]).astype(int)

delay_by_traffic = (
    df.groupby("traffic_level", as_index=False)
      .agg(orders=("order_id", "count"),
           avg_delivery_minutes=("delivery_time_min", "mean"),
           delay_rate=("delay_flag", "mean"),
           cancellation_rate=("cancellation_flag", "mean"))
)
delay_by_traffic["delay_rate"] *= 100
delay_by_traffic["cancellation_rate"] *= 100

delay_by_weather = (
    df.groupby("weather", as_index=False)
      .agg(orders=("order_id", "count"),
           avg_delivery_minutes=("delivery_time_min", "mean"),
           delay_rate=("delay_flag", "mean"),
           cancellation_rate=("cancellation_flag", "mean"))
)
delay_by_weather["delay_rate"] *= 100
delay_by_weather["cancellation_rate"] *= 100

hourly = (
    df.groupby("order_hour", as_index=False)
      .agg(orders=("order_id", "count"),
           avg_delivery_minutes=("delivery_time_min", "mean"),
           delay_rate=("delay_flag", "mean"),
           cancellation_rate=("cancellation_flag", "mean"))
)
hourly["delay_rate"] *= 100
hourly["cancellation_rate"] *= 100

restaurant_bottlenecks = (
    df.groupby(["restaurant_name", "cuisine", "zone"], as_index=False)
      .agg(orders=("order_id", "count"),
           avg_delivery_minutes=("delivery_time_min", "mean"),
           delay_rate=("delay_flag", "mean"),
           cancellation_rate=("cancellation_flag", "mean"))
)
restaurant_bottlenecks["delay_rate"] *= 100
restaurant_bottlenecks["cancellation_rate"] *= 100
restaurant_bottlenecks = restaurant_bottlenecks[restaurant_bottlenecks["orders"] >= 20].sort_values(
    "delay_rate", ascending=False
)

out = ROOT / "outputs"
out.mkdir(exist_ok=True)

delay_by_traffic.to_csv(out / "delay_by_traffic.csv", index=False)
delay_by_weather.to_csv(out / "delay_by_weather.csv", index=False)
hourly.to_csv(out / "hourly_performance.csv", index=False)
restaurant_bottlenecks.to_csv(out / "restaurant_bottlenecks.csv", index=False)

print("Analytics pipeline completed.")
