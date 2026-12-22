"""Builds dashboard-ready KPI tables from the raw order, customer and restaurant data.

Run from the project folder:  python src/analytics_pipeline.py
All tables are written to outputs/ and can be imported directly into Power BI.
"""
import numpy as np
import pandas as pd

from common import OUTPUTS, SLA_MINUTES, load_orders, performance


def kpi_summary(df: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame([
        ("total_orders", len(df)),
        ("unique_customers", df["customer_id"].nunique()),
        ("unique_restaurants", df["restaurant_id"].nunique()),
        ("avg_delivery_minutes", df["delivery_time_min"].mean()),
        ("median_delivery_minutes", df["delivery_time_min"].median()),
        ("p90_delivery_minutes", df["delivery_time_min"].quantile(0.9)),
        ("sla_minutes", SLA_MINUTES),
        ("delay_rate_pct", 100 * df["delay_flag"].mean()),
        ("severe_delay_rate_pct", 100 * df["severe_delay_flag"].mean()),
        ("cancellation_rate_pct", 100 * df["cancellation_flag"].mean()),
        ("avg_order_value", df["order_value"].mean()),
        ("gross_order_value", df["order_value"].sum()),
    ], columns=["metric", "value"]).round(2)


def delay_drivers(df: pd.DataFrame) -> pd.DataFrame:
    """OLS on delivery time: how many minutes each factor adds, holding the others fixed.

    Baseline levels: Low traffic, Clear weather, Off-peak hour. Distance is per km.
    Implemented with numpy least squares to keep the dependency list small.
    """
    X = pd.get_dummies(
        df[["traffic_level", "weather", "hour_type"]].astype(str), drop_first=False, dtype=float
    ).drop(columns=["traffic_level_Low", "weather_Clear", "hour_type_Off-peak"])
    X["distance_km"] = df["distance_km"]
    X.insert(0, "intercept", 1.0)
    y = df["delivery_time_min"].to_numpy(dtype=float)
    coef, *_ = np.linalg.lstsq(X.to_numpy(), y, rcond=None)
    pred = X.to_numpy() @ coef
    r2 = 1 - ((y - pred) ** 2).sum() / ((y - y.mean()) ** 2).sum()
    out = pd.DataFrame({"factor": X.columns, "minutes_effect": coef})
    out["model_r2"] = r2
    return out.round(3).sort_values("minutes_effect", ascending=False)


def main():
    df = load_orders()
    OUTPUTS.mkdir(exist_ok=True)

    tables = {
        "kpi_summary": kpi_summary(df),
        "delay_by_traffic": performance(df, "traffic_level").sort_values("delay_rate", ascending=False),
        "delay_by_weather": performance(df, "weather").sort_values("delay_rate", ascending=False),
        "traffic_weather_matrix": performance(df, ["traffic_level", "weather"]),
        "hourly_performance": performance(df, "order_hour"),
        "peak_vs_offpeak": performance(df, "hour_type"),
        "day_of_week_performance": performance(df, "day_of_week"),
        "monthly_trend": performance(df, "order_month"),
        "delay_by_distance_bucket": performance(df, "distance_bucket"),
        "zone_performance": performance(df, "zone").sort_values("avg_delivery_minutes", ascending=False),
        "cuisine_performance": performance(df, "cuisine").sort_values("avg_delivery_minutes", ascending=False),
        "city_performance": performance(df, "city").sort_values("avg_delivery_minutes", ascending=False),
        "customer_segment_performance": performance(df, "customer_segment"),
        "restaurant_bottlenecks": performance(df, ["restaurant_name", "cuisine", "zone"], min_orders=20)
            .sort_values(["delay_rate", "avg_delivery_minutes"], ascending=False),
        "delay_drivers": delay_drivers(df),
    }
    for name, table in tables.items():
        table.to_csv(OUTPUTS / f"{name}.csv", index=False)

    # Flat fact table for Power BI, so slicers work on every dimension.
    df.to_csv(OUTPUTS / "orders_enriched.csv", index=False)

    print(f"Analytics pipeline completed: {len(tables) + 1} tables written to {OUTPUTS}")
    print(tables["kpi_summary"].to_string(index=False))


if __name__ == "__main__":
    main()
