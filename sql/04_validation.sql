USE novamart_oltp;
SELECT COUNT(*) customers,SUM(email IS NULL) missing_email,SUM(LEFT(full_name,1)=' ') dirty_names FROM Customers;
SELECT COUNT(*) products,SUM(LEFT(product_name,1)=' ') dirty_products FROM Products;
SELECT LOWER(TRIM(full_name)) customer,LOWER(TRIM(email)) contact,COUNT(*) copies
FROM Customers WHERE email IS NOT NULL GROUP BY 1,2 HAVING COUNT(*)>1;
SELECT COUNT(*) line_count,COUNT(DISTINCT order_id) orders_count,SUM(discount_amount<0) negative_discounts,
SUM(quantity*unit_price-GREATEST(discount_amount,0)) expected_revenue FROM Order_Items;
USE novamart_dw;
SELECT COUNT(*) dates,DATEDIFF(MAX(full_date),MIN(full_date))+1 expected_days FROM Dim_Date;
SELECT COUNT(*) customers,SUM(email='unknown@novamart.local') placeholders FROM Dim_Customer;
SELECT COUNT(*) line_count,COUNT(DISTINCT order_id) orders_count,SUM(discount_amount<0) negative_discounts,
SUM(total_revenue) actual_revenue FROM Fact_Sales;
