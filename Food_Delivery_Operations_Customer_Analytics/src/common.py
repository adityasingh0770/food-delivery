"""Shared loading and feature preparation for the analytics scripts."""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUTPUTS = ROOT / "outputs"
FIGURES = ROOT / "dashboard" / "figures"

# Orders delivered in more than this many minutes are flagged as delayed
# (delay_flag == 1 in the source data is exactly delivery_time_min > 45).
SLA_MINUTES = 45
PEAK_HOURS = [12, 13, 19, 20, 21]
DISTANCE_BINS = [0, 3, 6, 9, 12, np.inf]
DISTANCE_LABELS = ["0-3 km", "3-6 km", "6-9 km", "9-12 km", "12+ km"]
DAY_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def load_orders() -> pd.DataFrame:
    """Orders joined to customers and restaurants, with derived analysis columns."""
    orders = pd.read_csv(DATA / "orders.csv", parse_dates=["order_date"])
    customers = pd.read_csv(DATA / "customers.csv")
    restaurants = pd.read_csv(DATA / "restaurants.csv")

    df = (
        orders.merge(customers, on="customer_id", how="left", validate="many_to_one")
              .merge(restaurants, on="restaurant_id", how="left", validate="many_to_one")
    )
    df["day_of_week"] = pd.Categorical(df["order_date"].dt.day_name(), categories=DAY_ORDER, ordered=True)
    df["order_month"] = df["order_date"].dt.to_period("M").astype(str)
    df["is_peak_hour"] = df["order_hour"].isin(PEAK_HOURS).astype(int)
    df["hour_type"] = np.where(df["is_peak_hour"] == 1, "Peak", "Off-peak")
    df["distance_bucket"] = pd.cut(df["distance_km"], bins=DISTANCE_BINS, labels=DISTANCE_LABELS, right=False)
    df["minutes_over_sla"] = (df["delivery_time_min"] - SLA_MINUTES).clip(lower=0)
    df["severe_delay_flag"] = (df["delivery_time_min"] > SLA_MINUTES + 30).astype(int)
    return df


def performance(df: pd.DataFrame, by, min_orders: int = 0) -> pd.DataFrame:
    """Standard KPI block (volume, time, delay, cancellation) for any grouping."""
    out = (
        df.groupby(by, as_index=False, observed=True)
          .agg(orders=("order_id", "count"),
               avg_delivery_minutes=("delivery_time_min", "mean"),
               avg_minutes_over_sla=("minutes_over_sla", "mean"),
               delay_rate=("delay_flag", "mean"),
               severe_delay_rate=("severe_delay_flag", "mean"),
               cancellation_rate=("cancellation_flag", "mean"),
               avg_order_value=("order_value", "mean"))
    )
    for col in ["delay_rate", "severe_delay_rate", "cancellation_rate"]:
        out[col] *= 100
    if min_orders:
        out = out[out["orders"] >= min_orders]
    return out.round(2)
