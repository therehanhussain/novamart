CREATE DATABASE IF NOT EXISTS novamart_dw CHARACTER SET utf8mb4;
USE novamart_dw;
CREATE TABLE IF NOT EXISTS Dim_Date (
 date_key INT PRIMARY KEY,
 full_date DATE NOT NULL UNIQUE,
 day INT NOT NULL,
 month INT NOT NULL,
 quarter INT NOT NULL,
 year INT NOT NULL,
 is_weekend BOOLEAN NOT NULL
);
CREATE TABLE IF NOT EXISTS Dim_Customer (
 customer_key INT AUTO_INCREMENT PRIMARY KEY,
 customer_id INT NOT NULL UNIQUE,
 full_name VARCHAR(150) NOT NULL,
 email VARCHAR(254) NOT NULL,
 city VARCHAR(100) NOT NULL,
 loyalty_tier VARCHAR(30) NOT NULL,
 signup_date DATE NOT NULL
);
CREATE TABLE IF NOT EXISTS Dim_Product (
 product_key INT AUTO_INCREMENT PRIMARY KEY,
 product_id INT NOT NULL UNIQUE,
 product_name VARCHAR(150) NOT NULL,
 category_name VARCHAR(80) NOT NULL,
 department VARCHAR(60) NOT NULL,
 price DECIMAL(10,2) NOT NULL
);
CREATE TABLE IF NOT EXISTS Dim_Store (
 store_key INT AUTO_INCREMENT PRIMARY KEY,
 store_id INT NOT NULL UNIQUE,
 city VARCHAR(100) NOT NULL,
 region VARCHAR(30) NOT NULL,
 manager VARCHAR(150) NOT NULL,
 store_type VARCHAR(30) NOT NULL
);
CREATE TABLE IF NOT EXISTS Fact_Sales (
 sales_key BIGINT AUTO_INCREMENT PRIMARY KEY,
 item_id INT NOT NULL UNIQUE,
 order_id INT NOT NULL,
 date_key INT NOT NULL,
 customer_key INT NOT NULL,
 product_key INT NOT NULL,
 store_key INT NOT NULL,
 quantity_sold INT NOT NULL CHECK(quantity_sold>0),
 unit_price DECIMAL(10,2) NOT NULL CHECK(unit_price>0),
 discount_amount DECIMAL(12,2) NOT NULL CHECK(discount_amount>=0),
 total_revenue DECIMAL(14,2) NOT NULL,
 CHECK(total_revenue>=0 AND total_revenue=quantity_sold*unit_price-discount_amount),
 INDEX ix_order(order_id),
 INDEX ix_date(date_key),
 INDEX ix_customer(customer_key),
 INDEX ix_product(product_key),
 INDEX ix_store(store_key),
 FOREIGN KEY(date_key) REFERENCES Dim_Date(date_key),
 FOREIGN KEY(customer_key) REFERENCES Dim_Customer(customer_key),
 FOREIGN KEY(product_key) REFERENCES Dim_Product(product_key),
 FOREIGN KEY(store_key) REFERENCES Dim_Store(store_key)
);
