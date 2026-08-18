-- Delay rate by traffic level
SELECT traffic_level,
       COUNT(*) orders,
       ROUND(100.0 * AVG(delay_flag), 2) AS delay_rate_pct,
       ROUND(AVG(delivery_time_min), 2) AS avg_delivery_minutes
FROM orders
GROUP BY traffic_level
ORDER BY delay_rate_pct DESC;

-- Delay rate by weather
SELECT weather,
       COUNT(*) orders,
       ROUND(100.0 * AVG(delay_flag), 2) AS delay_rate_pct,
       ROUND(AVG(delivery_time_min), 2) AS avg_delivery_minutes
FROM orders
GROUP BY weather
ORDER BY delay_rate_pct DESC;

-- Peak-hour performance
SELECT order_hour,
       COUNT(*) orders,
       ROUND(AVG(delivery_time_min), 2) AS avg_delivery_minutes,
       ROUND(100.0 * AVG(delay_flag), 2) AS delay_rate_pct,
       ROUND(100.0 * AVG(cancellation_flag), 2) AS cancellation_rate_pct
FROM orders
GROUP BY order_hour
ORDER BY order_hour;

-- Restaurant bottlenecks
SELECT r.restaurant_name, r.cuisine, r.zone,
       COUNT(o.order_id) orders,
       ROUND(AVG(o.delivery_time_min), 2) avg_delivery_minutes,
       ROUND(100.0 * AVG(o.delay_flag), 2) delay_rate_pct
FROM orders o
JOIN restaurants r USING (restaurant_id)
GROUP BY r.restaurant_name, r.cuisine, r.zone
HAVING COUNT(o.order_id) >= 20
ORDER BY delay_rate_pct DESC;
