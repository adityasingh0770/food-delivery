"""Exploratory charts for delivery delays and cancellations.

Run from the project folder:  python src/eda.py
PNG charts are written to dashboard/figures/.
"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from common import FIGURES, SLA_MINUTES, load_orders, performance

COLOR = "#2f6db5"
ACCENT = "#d1495b"


def _save(fig, name):
    fig.tight_layout()
    fig.savefig(FIGURES / f"{name}.png", dpi=150)
    plt.close(fig)


def bar(table, x, y, title, ylabel, name, color=COLOR, rotate=0):
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.bar(table[x].astype(str), table[y], color=color)
    ax.set_title(title)
    ax.set_ylabel(ylabel)
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(axis="x", rotation=rotate)
    for i, v in enumerate(table[y]):
        ax.text(i, v, f"{v:.1f}", ha="center", va="bottom", fontsize=8)
    _save(fig, name)


def main():
    FIGURES.mkdir(parents=True, exist_ok=True)
    df = load_orders()

    print("Total orders:", len(df))
    print("Average delivery time:", round(df.delivery_time_min.mean(), 2), "minutes")
    print(f"Delay rate (> {SLA_MINUTES} min):", round(100 * df.delay_flag.mean(), 2), "%")
    print("Cancellation rate:", round(100 * df.cancellation_flag.mean(), 2), "%")

    # Delivery-time distribution against the SLA.
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.hist(df["delivery_time_min"], bins=40, color=COLOR, alpha=0.85)
    ax.axvline(SLA_MINUTES, color=ACCENT, linestyle="--", label=f"{SLA_MINUTES}-min SLA")
    ax.set_title("Delivery Time Distribution")
    ax.set_xlabel("Minutes")
    ax.set_ylabel("Orders")
    ax.legend()
    ax.spines[["top", "right"]].set_visible(False)
    _save(fig, "delivery_time_distribution")

    traffic = performance(df, "traffic_level").set_index("traffic_level").loc[["Low", "Medium", "High"]].reset_index()
    bar(traffic, "traffic_level", "avg_delivery_minutes", "Avg Delivery Time by Traffic Level", "Minutes", "delivery_time_by_traffic")
    bar(traffic, "traffic_level", "delay_rate", "Delay Rate by Traffic Level", "Delay rate (%)", "delay_by_traffic", ACCENT)

    weather = performance(df, "weather").sort_values("avg_delivery_minutes")
    bar(weather, "weather", "avg_delivery_minutes", "Avg Delivery Time by Weather", "Minutes", "delivery_time_by_weather")

    dist = performance(df, "distance_bucket")
    bar(dist, "distance_bucket", "avg_delivery_minutes", "Avg Delivery Time by Distance", "Minutes", "delivery_time_by_distance")

    hourly = performance(df, "order_hour")
    fig, ax1 = plt.subplots(figsize=(10, 4.5))
    ax1.plot(hourly["order_hour"], hourly["avg_delivery_minutes"], marker="o", color=COLOR, label="Avg delivery time")
    ax1.set_xticks(hourly["order_hour"])
    ax1.set_xlabel("Order hour")
    ax1.set_ylabel("Minutes", color=COLOR)
    ax2 = ax1.twinx()
    ax2.bar(hourly["order_hour"], hourly["orders"], alpha=0.2, color="grey", label="Orders")
    ax2.set_ylabel("Orders")
    ax1.set_zorder(ax2.get_zorder() + 1)
    ax1.patch.set_visible(False)
    ax1.set_title("Delivery Time and Volume by Hour")
    _save(fig, "delivery_time_by_hour")

    traffic_weather = performance(df, ["traffic_level", "weather"]).pivot(
        index="traffic_level", columns="weather", values="avg_delivery_minutes"
    ).loc[["Low", "Medium", "High"]]
    fig, ax = plt.subplots(figsize=(7, 4))
    im = ax.imshow(traffic_weather.values, cmap="Reds")
    ax.set_xticks(range(len(traffic_weather.columns)), traffic_weather.columns)
    ax.set_yticks(range(len(traffic_weather.index)), traffic_weather.index)
    for i in range(traffic_weather.shape[0]):
        for j in range(traffic_weather.shape[1]):
            ax.text(j, i, f"{traffic_weather.values[i, j]:.0f}", ha="center", va="center")
    ax.set_title("Avg Delivery Minutes: Traffic x Weather")
    fig.colorbar(im, ax=ax, label="Minutes")
    _save(fig, "traffic_weather_heatmap")

    zone = performance(df, "zone").sort_values("avg_delivery_minutes")
    bar(zone, "zone", "avg_delivery_minutes", "Avg Delivery Time by Zone", "Minutes", "delivery_time_by_zone")

    rest = performance(df, ["restaurant_name"], min_orders=20).sort_values("delay_rate", ascending=False).head(10)
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.barh(rest["restaurant_name"][::-1], rest["delay_rate"][::-1], color=ACCENT)
    ax.set_title("Top 10 Restaurant Bottlenecks (Delay Rate, >= 20 orders)")
    ax.set_xlabel("Delay rate (%)")
    ax.spines[["top", "right"]].set_visible(False)
    _save(fig, "top_restaurant_bottlenecks")

    print(f"Charts saved to {FIGURES}")


if __name__ == "__main__":
    main()
