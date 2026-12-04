-- Facts used in context/olist.md. Run them and compare.

-- 1. People vs customer ids
SELECT COUNT(*) AS customer_ids, COUNT(DISTINCT customer_unique_id) AS people FROM customers;

-- 2. Order status values
SELECT order_status, COUNT(*) FROM orders GROUP BY order_status ORDER BY 2 DESC;

-- 3. Date range
SELECT MIN(order_purchase_timestamp), MAX(order_purchase_timestamp) FROM orders;

-- 4. Payment types
SELECT payment_type, COUNT(*) FROM order_payments GROUP BY payment_type ORDER BY 2 DESC;

-- 5. Categories without English name
SELECT DISTINCT p.product_category_name
FROM products p
LEFT JOIN product_category_name_translation t USING (product_category_name)
WHERE p.product_category_name IS NOT NULL AND t.product_category_name IS NULL;

-- 6. Zip prefixes repeated in geolocation
SELECT COUNT(*) AS rows, COUNT(DISTINCT geolocation_zip_code_prefix) AS prefixes FROM geolocation;

-- 7. Same review for several orders
SELECT COUNT(*) FROM (SELECT review_id FROM order_reviews GROUP BY review_id HAVING COUNT(*) > 1) x;
