# Food Delivery Operations & Customer Analytics

**Data Analytics · Self Project · Aug 2026**

An end-to-end analytics project that finds the **bottlenecks behind late and cancelled food deliveries**. It covers 4,500 orders from 700 customers and 90 restaurants across 6 cities, analysed with Python (Pandas/NumPy), SQL (PostgreSQL, checked locally on SQLite) and a Power BI dashboard.

> The CSVs in `data/` are **synthetic** portfolio data. An order counts as **delayed** when it is delivered in more than **45 minutes** (`delay_flag = delivery_time_min > 45`).

## Key findings

| Metric | Value |
|---|---|
| Orders analysed | 4,500 (Jan–Jul 2026) |
| Avg / median / P90 delivery time | 66.9 / 67 / 91 min |
| Delay rate (> 45 min SLA) | 86.9% |
| Severe delay rate (> 75 min) | 34.2% |
| Cancellation rate | 7.6% |
| Gross order value | ₹34.35 L |

The 45-minute SLA is missed on most orders, so **average delivery time and severe-delay rate separate the drivers better than the binary delay flag**. A least-squares model of delivery time (`outputs/delay_drivers.csv`) estimates each factor's effect while holding the others fixed. It explains about 23% of the variance (R² = 0.23), so these are average effects, and most order-to-order variation comes from factors not in the data:

| Driver (vs baseline) | Extra minutes per order |
|---|---|
| High traffic (vs low) | **+14.3** |
| Rain (vs clear) | **+9.8** |
| Peak hour (12–13h, 19–21h) | **+6.1** |
| Medium traffic (vs low) | +5.4 |
| Cloudy (vs clear) | +3.3 |
| Each extra km of distance | +1.4 |

- **Traffic and weather compound.** High traffic in rain averages **82 min** with a 100% delay rate; low traffic in clear weather averages 59 min.
- **Distance matters.** Severe delays rise from 19% for orders under 3 km to 48% for orders over 12 km.
- **Peak hours** add about 6 minutes and push the severe-delay rate from 32% to 41%.
- **Zone, cuisine, city and customer segment barely move delivery time** (all within about 2 minutes of each other). Delays are an operational problem of traffic, weather, distance and peak load, not a regional or menu problem.
- **Restaurant-level bottlenecks** (≥ 20 orders) are ranked in `outputs/restaurant_bottlenecks.csv` for targeted follow-up.

**What operations should prioritise:** dynamic delivery-time promises and extra rider capacity at peak hours, a rain surge plan, and a tighter delivery radius or batching for orders over 9 km during high traffic.

| Traffic × weather | Delivery time by distance |
|---|---|
| ![](Food_Delivery_Operations_Customer_Analytics/dashboard/figures/traffic_weather_heatmap.png) | ![](Food_Delivery_Operations_Customer_Analytics/dashboard/figures/delivery_time_by_distance.png) |

| By hour | Distribution vs SLA |
|---|---|
| ![](Food_Delivery_Operations_Customer_Analytics/dashboard/figures/delivery_time_by_hour.png) | ![](Food_Delivery_Operations_Customer_Analytics/dashboard/figures/delivery_time_distribution.png) |

## Tech stack

Python · Pandas · NumPy · Matplotlib · SQL (PostgreSQL / SQLite) · Power BI

## Workflow

1. **Load and join** orders, customers and restaurants (`src/common.py`).
2. **Transform**: day of week, month, peak/off-peak, distance buckets, minutes over SLA, severe-delay flag.
3. **EDA**: delivery time, delays and cancellations by traffic, weather, distance, hour, zone and cuisine (`src/eda.py` → `dashboard/figures/`).
4. **KPI tables and driver model**: 16 dashboard-ready CSVs (`src/analytics_pipeline.py` → `outputs/`).
5. **SQL layer**: the schema, a PostgreSQL loader and 10 KPI/bottleneck queries (`sql/`), checked by `src/run_sql.py`.
6. **Power BI dashboard** built from `outputs/` (see the [dashboard guide](Food_Delivery_Operations_Customer_Analytics/dashboard/POWER_BI_GUIDE.md)).

## Run it

```bash
cd Food_Delivery_Operations_Customer_Analytics
pip install -r requirements.txt

python src/analytics_pipeline.py   # KPI tables + driver model -> outputs/
python src/eda.py                  # charts -> dashboard/figures/
python src/run_sql.py              # runs every query in sql/analytics_queries.sql on SQLite
```

### PostgreSQL

```bash
cd Food_Delivery_Operations_Customer_Analytics
createdb food_delivery
psql -d food_delivery -f sql/schema.sql
psql -d food_delivery -f sql/load_postgres.sql
psql -d food_delivery -f sql/analytics_queries.sql
```

## Project structure

```text
Food_Delivery_Operations_Customer_Analytics/
├── data/                         # synthetic source CSVs
│   ├── customers.csv             # 700 customers: age, segment, city
│   ├── restaurants.csv           # 90 restaurants: cuisine, zone
│   └── orders.csv                # 4,500 orders: time, distance, weather, traffic, value, outcome
├── src/
│   ├── common.py                 # loading, joins, derived columns, KPI helper
│   ├── analytics_pipeline.py     # writes KPI tables + delay-driver model
│   ├── eda.py                    # writes charts
│   └── run_sql.py                # executes the SQL layer on SQLite
├── sql/
│   ├── schema.sql
│   ├── load_postgres.sql
│   └── analytics_queries.sql
├── outputs/                      # dashboard-ready CSVs (incl. orders_enriched.csv fact table)
└── dashboard/
    ├── POWER_BI_GUIDE.md
    └── figures/                  # EDA charts
```

## Business questions answered

| Question | Where |
|---|---|
| Which traffic conditions create the highest delays? | `delay_by_traffic.csv`, `traffic_weather_matrix.csv` |
| How does weather affect delivery performance? | `delay_by_weather.csv`, `delay_drivers.csv` |
| Which hours have the highest delay and cancellation rates? | `hourly_performance.csv`, `peak_vs_offpeak.csv` |
| How much does distance cost? | `delay_by_distance_bucket.csv` |
| Which restaurants are operational bottlenecks? | `restaurant_bottlenecks.csv` |
| Which zones, cuisines or cities perform worse? | `zone_performance.csv`, `cuisine_performance.csv`, `city_performance.csv` |
| How should operations prioritise interventions? | `delay_drivers.csv` and the findings above |
