# Food Delivery Operations & Customer Analytics

**Data Analytics | Self Project | Aug '26**

## Objective
Analyze customer, order, time, location, restaurant, traffic, and weather data to identify delivery bottlenecks and the drivers of delays and cancellations.

## Tech Stack
Python, Pandas, NumPy, SQL, PostgreSQL, Power BI, Matplotlib

## Workflow
1. Load and combine customer, restaurant, and order data.
2. Clean and transform operational data using Pandas and NumPy.
3. Perform EDA on delivery time, delays, cancellations, traffic, weather, distance, and peak hours.
4. Use SQL to calculate operational KPIs and bottleneck metrics.
5. Export dashboard-ready analytical tables.
6. Build a Power BI dashboard to identify delay and cancellation drivers.

## Data
Included CSV files are synthetic portfolio/demo data:
- data/customers.csv
- data/restaurants.csv
- data/orders.csv

## Run
pip install -r requirements.txt
python src/analytics_pipeline.py
python src/eda.py

## Key Business Questions
- Which traffic conditions create the highest delays?
- How does weather affect delivery performance?
- Which hours have the highest delay and cancellation rates?
- Which restaurants are operational bottlenecks?
- Which zones/cuisines show weaker delivery performance?
- How can operations prioritize interventions?

## Dashboard
Import files from `outputs/` into Power BI and follow `dashboard/POWER_BI_GUIDE.md`.
