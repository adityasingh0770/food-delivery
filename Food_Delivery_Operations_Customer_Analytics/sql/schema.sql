CREATE TABLE customers (
    customer_id INT PRIMARY KEY,
    customer_age INT,
    customer_segment VARCHAR(20),
    city VARCHAR(40)
);

CREATE TABLE restaurants (
    restaurant_id INT PRIMARY KEY,
    restaurant_name VARCHAR(100),
    cuisine VARCHAR(50),
    zone VARCHAR(30)
);

CREATE TABLE orders (
    order_id INT PRIMARY KEY,
    customer_id INT REFERENCES customers(customer_id),
    restaurant_id INT REFERENCES restaurants(restaurant_id),
    order_date DATE,
    order_hour INT,
    distance_km NUMERIC(8,2),
    weather VARCHAR(20),
    traffic_level VARCHAR(20),
    order_value NUMERIC(12,2),
    delivery_time_min INT,
    cancellation_flag INT,
    delay_flag INT
);
