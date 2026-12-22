-- Load the CSVs into PostgreSQL. Run from the project folder with psql:
--   createdb food_delivery
--   psql -d food_delivery -f sql/schema.sql
--   psql -d food_delivery -f sql/load_postgres.sql
--   psql -d food_delivery -f sql/analytics_queries.sql
-- \copy reads the files client-side, so no superuser rights are needed.

\copy customers   FROM 'data/customers.csv'   WITH (FORMAT csv, HEADER true)
\copy restaurants FROM 'data/restaurants.csv' WITH (FORMAT csv, HEADER true)
\copy orders      FROM 'data/orders.csv'      WITH (FORMAT csv, HEADER true)

ANALYZE customers;
ANALYZE restaurants;
ANALYZE orders;
