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

-- Headline KPIs (delay = delivered in more than 45 minutes)
SELECT COUNT(*) AS total_orders,
       ROUND(AVG(delivery_time_min), 2) AS avg_delivery_minutes,
       ROUND(100.0 * AVG(delay_flag), 2) AS delay_rate_pct,
       ROUND(100.0 * AVG(cancellation_flag), 2) AS cancellation_rate_pct,
       ROUND(SUM(order_value), 2) AS gross_order_value
FROM orders;

-- Delay rate by distance bucket
SELECT CASE
           WHEN distance_km < 3 THEN '0-3 km'
           WHEN distance_km < 6 THEN '3-6 km'
           WHEN distance_km < 9 THEN '6-9 km'
           WHEN distance_km < 12 THEN '9-12 km'
           ELSE '12+ km'
       END AS distance_bucket,
       COUNT(*) AS orders,
       ROUND(AVG(delivery_time_min), 2) AS avg_delivery_minutes,
       ROUND(100.0 * AVG(delay_flag), 2) AS delay_rate_pct
FROM orders
GROUP BY distance_bucket
ORDER BY MIN(distance_km);

-- Peak (12-13h, 19-21h) vs off-peak
SELECT CASE WHEN order_hour IN (12, 13, 19, 20, 21) THEN 'Peak' ELSE 'Off-peak' END AS hour_type,
       COUNT(*) AS orders,
       ROUND(AVG(delivery_time_min), 2) AS avg_delivery_minutes,
       ROUND(100.0 * AVG(delay_flag), 2) AS delay_rate_pct,
       ROUND(100.0 * AVG(cancellation_flag), 2) AS cancellation_rate_pct
FROM orders
GROUP BY hour_type;

-- Traffic x weather interaction
SELECT traffic_level, weather,
       COUNT(*) AS orders,
       ROUND(AVG(delivery_time_min), 2) AS avg_delivery_minutes,
       ROUND(100.0 * AVG(delay_flag), 2) AS delay_rate_pct
FROM orders
GROUP BY traffic_level, weather
ORDER BY avg_delivery_minutes DESC;

-- Zone and cuisine performance
SELECT r.zone, r.cuisine,
       COUNT(*) AS orders,
       ROUND(AVG(o.delivery_time_min), 2) AS avg_delivery_minutes,
       ROUND(100.0 * AVG(o.delay_flag), 2) AS delay_rate_pct,
       ROUND(100.0 * AVG(o.cancellation_flag), 2) AS cancellation_rate_pct
FROM orders o
JOIN restaurants r USING (restaurant_id)
GROUP BY r.zone, r.cuisine
ORDER BY avg_delivery_minutes DESC;

-- Customer segment and city
SELECT c.customer_segment, c.city,
       COUNT(*) AS orders,
       ROUND(AVG(o.delivery_time_min), 2) AS avg_delivery_minutes,
       ROUND(100.0 * AVG(o.cancellation_flag), 2) AS cancellation_rate_pct,
       ROUND(AVG(o.order_value), 2) AS avg_order_value
FROM orders o
JOIN customers c USING (customer_id)
GROUP BY c.customer_segment, c.city
ORDER BY c.customer_segment, avg_delivery_minutes DESC;
