-- Run against data/retail_ops.db. All data is fictional.
-- 1. Order value and delivery reliability by region.
SELECT region, COUNT(*) AS orders, SUM(units * unit_price_inr) AS order_value_inr,
       ROUND(100.0 * SUM(CASE WHEN delivered_at > due_at THEN 1 ELSE 0 END) / COUNT(*), 1) AS late_delivery_pct
FROM orders GROUP BY region ORDER BY order_value_inr DESC;

-- 2. Product performance. Revenue before taxes, discounts, and returns.
SELECT product, SUM(units) AS units_sold, SUM(units * unit_price_inr) AS order_value_inr
FROM orders GROUP BY product ORDER BY order_value_inr DESC;

-- 3. Average process stage length, using event log timestamps.
WITH events_with_previous AS (
    SELECT order_id, activity, event_at,
           LAG(event_at) OVER (PARTITION BY order_id ORDER BY event_at) AS previous_event
    FROM order_events
)
SELECT activity, ROUND(AVG((julianday(event_at)-julianday(previous_event))*24),1) AS average_stage_hours
FROM events_with_previous WHERE previous_event IS NOT NULL
GROUP BY activity ORDER BY average_stage_hours DESC;

-- 4. Monthly sales and late order trend.
SELECT substr(placed_at, 1, 7) AS month, COUNT(*) AS orders,
       SUM(units * unit_price_inr) AS order_value_inr,
       SUM(CASE WHEN delivered_at > due_at THEN 1 ELSE 0 END) AS late_orders
FROM orders GROUP BY month ORDER BY month;

-- 5. Retailers by total order value, joining retailer names.
SELECT r.retailer_name, r.region, COUNT(*) AS orders, SUM(o.units * o.unit_price_inr) AS order_value_inr
FROM orders o JOIN retailers r ON o.retailer_id = r.retailer_id
GROUP BY r.retailer_id, r.retailer_name, r.region ORDER BY order_value_inr DESC LIMIT 10;
