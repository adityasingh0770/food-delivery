# Power BI Dashboard Guide

## 1. Load the data

Run `python src/analytics_pipeline.py`, then in Power BI choose **Get Data → Text/CSV** and load:

| Table | Use |
|---|---|
| `outputs/orders_enriched.csv` | **Main fact table.** One row per order with every dimension, so all slicers work |
| `outputs/kpi_summary.csv` | Static KPI reference / tooltip values |
| `outputs/restaurant_bottlenecks.csv` | Restaurant ranking page |
| `outputs/delay_drivers.csv` | Driver-impact bar chart (minutes added per factor) |

Set `order_date` to type *Date*, and sort `day_of_week` by a Monday-first index column.

## 2. DAX measures (on `orders_enriched`)

```DAX
Total Orders        = COUNTROWS(orders_enriched)
Avg Delivery Min    = AVERAGE(orders_enriched[delivery_time_min])
Delay Rate %        = DIVIDE(SUM(orders_enriched[delay_flag]), [Total Orders]) * 100
Severe Delay Rate % = DIVIDE(SUM(orders_enriched[severe_delay_flag]), [Total Orders]) * 100
Cancellation Rate % = DIVIDE(SUM(orders_enriched[cancellation_flag]), [Total Orders]) * 100
Avg Minutes Over SLA = AVERAGE(orders_enriched[minutes_over_sla])
Gross Order Value   = SUM(orders_enriched[order_value])
```

## Page 1: Operations overview

- KPI cards: Total Orders, Avg Delivery Min, Delay Rate %, Severe Delay Rate %, Cancellation Rate %, Gross Order Value
- Line: Avg Delivery Min by `order_hour`, with Total Orders as columns
- Line: Avg Delivery Min by `order_month`
- Map or bar: orders and Avg Delivery Min by `city`

## Page 2: Delay drivers

- Matrix heat map: `traffic_level` × `weather` → Avg Delivery Min (conditional formatting)
- Bar: Avg Delivery Min and Severe Delay Rate % by `distance_bucket`
- Clustered bar: Peak vs Off-peak (`hour_type`)
- Bar: `delay_drivers.csv` `factor` vs `minutes_effect` (exclude `intercept`)

## Page 3: Restaurant and zone bottlenecks

- Table: `restaurant_bottlenecks.csv` sorted by delay rate, with data bars
- Bar: Avg Delivery Min by `cuisine`
- Bar: Cancellation Rate % by `zone`
- Scatter: restaurants by orders (x) vs Avg Delivery Min (y), sized by Cancellation Rate %

**Recommended slicers:** `order_date`, `city`, `zone`, `cuisine`, `traffic_level`, `weather`, `customer_segment`, `hour_type`.
