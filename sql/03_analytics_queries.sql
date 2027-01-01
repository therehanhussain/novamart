USE novamart_dw;
-- 1. Include months with no sales. Growth is undefined after zero revenue.
WITH monthly AS (
 SELECT d.year,d.month,COALESCE(SUM(total_revenue),0) revenue
 FROM Dim_Date d LEFT JOIN Fact_Sales f USING(date_key)
 GROUP BY d.year,d.month
), changes AS (
 SELECT monthly.*,LAG(revenue) OVER(ORDER BY year,month) previous_revenue FROM monthly
)
SELECT *,ROUND(100*(revenue-previous_revenue)/NULLIF(previous_revenue,0),2) growth_pct
FROM changes ORDER BY year,month;

-- 2. Rank by units sold and retain all ties.
WITH units AS (
 SELECT region,category_name,product_id,product_name,SUM(quantity_sold) units_sold
 FROM Fact_Sales JOIN Dim_Product USING(product_key) JOIN Dim_Store USING(store_key)
 GROUP BY region,category_name,product_id,product_name
), ranked AS (
 SELECT units.*,DENSE_RANK() OVER(PARTITION BY region,category_name ORDER BY units_sold DESC) position_in_category FROM units
)
SELECT * FROM ranked WHERE position_in_category<=3
ORDER BY region,category_name,position_in_category,product_id;

-- 3. Active means at least one order. Spend tiers are independent of loyalty.
WITH spend AS (
 SELECT customer_id,full_name,COUNT(DISTINCT order_id) orders_placed,
 SUM(CASE WHEN total_revenue>0 THEN total_revenue ELSE 0 END) lifetime_spend
 FROM Dim_Customer JOIN Fact_Sales USING(customer_key)
 GROUP BY customer_id,full_name
)
SELECT *,CASE WHEN lifetime_spend>=10000 THEN 'Gold'
 WHEN lifetime_spend>=4000 THEN 'Silver' ELSE 'Bronze' END spending_tier
FROM spend ORDER BY lifetime_spend DESC,customer_id;

-- 4. Count each order once even when it contains several products.
SELECT CASE WHEN is_weekend=1 THEN 'Weekend' ELSE 'Weekday' END day_type,
 COUNT(DISTINCT order_id) order_volume,SUM(quantity_sold) units_sold,
 SUM(total_revenue) revenue,ROUND(SUM(total_revenue)/COUNT(DISTINCT order_id),2) aov
FROM Fact_Sales JOIN Dim_Date USING(date_key)
GROUP BY is_weekend ORDER BY is_weekend;
