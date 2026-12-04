-- MySQL 8+; run after pizza_sales.sql and data import.
USE pizza_sales;
-- Grain: one valid completed order line. Gross catalog sales, not net receipts.
CREATE OR REPLACE VIEW analytics_sales AS
SELECT od.order_details_id, o.order_id, o.order_date, o.order_time,
pt.pizza_type_id, pt.pizza_name, pt.pizza_category, p.size,
od.quantity, p.price, od.quantity*p.price AS revenue
FROM order_details od JOIN orders o USING(order_id)
JOIN pizzas p USING(pizza_id) JOIN pizza_types pt USING(pizza_type_id)
WHERE o.status='Completed' AND od.quantity>0 AND p.price>=0;
SELECT SUM(revenue) AS gross_sales, COUNT(DISTINCT order_id) AS orders,
SUM(quantity) AS units, SUM(revenue)/NULLIF(COUNT(DISTINCT order_id),0) AS aov
FROM analytics_sales;
WITH monthly AS (
 SELECT DATE_FORMAT(order_date,'%Y-%m') AS month, SUM(revenue) AS revenue
 FROM analytics_sales GROUP BY 1
), prior AS (
 SELECT *, LAG(revenue) OVER(ORDER BY month) AS previous_revenue,
 LAG(month) OVER(ORDER BY month) AS previous_month FROM monthly
)
SELECT *, CASE WHEN PERIOD_DIFF(REPLACE(month,'-',''),REPLACE(previous_month,'-',''))=1
 THEN 100*(revenue-previous_revenue)/NULLIF(previous_revenue,0) END AS mom_pct,
 SUM(revenue) OVER(ORDER BY month ROWS UNBOUNDED PRECEDING) AS cumulative_revenue
FROM prior;
SELECT DAYNAME(order_date) AS weekday, HOUR(order_time) AS hour,
COUNT(DISTINCT order_id) AS orders FROM analytics_sales GROUP BY 1,2 ORDER BY orders DESC;
SELECT pizza_category, SUM(revenue) AS revenue,
100*SUM(revenue)/NULLIF(SUM(SUM(revenue)) OVER(),0) AS share_pct
FROM analytics_sales GROUP BY 1;
WITH products AS (
 SELECT pizza_type_id,pizza_name,SUM(revenue) AS revenue,SUM(quantity) AS units
 FROM analytics_sales GROUP BY 1,2
), ranked AS (
 SELECT *, ROW_NUMBER() OVER(ORDER BY revenue DESC,pizza_type_id) AS revenue_top,
 ROW_NUMBER() OVER(ORDER BY revenue ASC,pizza_type_id) AS revenue_bottom,
 ROW_NUMBER() OVER(ORDER BY units DESC,pizza_type_id) AS units_top,
 ROW_NUMBER() OVER(ORDER BY units ASC,pizza_type_id) AS units_bottom,
 100*SUM(revenue) OVER(ORDER BY revenue DESC,pizza_type_id ROWS UNBOUNDED PRECEDING)
 /NULLIF(SUM(revenue) OVER(),0) AS cumulative_share FROM products
)
SELECT * FROM ranked ORDER BY revenue_top;
-- Data quality: each count should be zero.
SELECT 'invalid quantity' AS check_name, COUNT(*) AS failures FROM order_details WHERE quantity IS NULL OR quantity<=0
UNION ALL SELECT 'invalid price',COUNT(*) FROM pizzas WHERE price IS NULL OR price<0
UNION ALL SELECT 'orphan order',COUNT(*) FROM order_details d LEFT JOIN orders o USING(order_id) WHERE o.order_id IS NULL
UNION ALL SELECT 'orphan pizza',COUNT(*) FROM order_details d LEFT JOIN pizzas p USING(pizza_id) WHERE p.pizza_id IS NULL
UNION ALL SELECT 'missing date',COUNT(*) FROM orders WHERE order_date IS NULL;
