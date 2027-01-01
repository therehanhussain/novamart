CREATE DATABASE IF NOT EXISTS novamart_oltp CHARACTER SET utf8mb4;
USE novamart_oltp;
CREATE TABLE IF NOT EXISTS Categories (
 category_id INT PRIMARY KEY,
 category_name VARCHAR(80) UNIQUE NOT NULL,
 department VARCHAR(60) NOT NULL
);
CREATE TABLE IF NOT EXISTS Stores (
 store_id INT PRIMARY KEY,
 city VARCHAR(100) NOT NULL,
 region ENUM('North','South','East','West') NOT NULL,
 manager VARCHAR(150) NOT NULL,
 store_type ENUM('Flagship','Express','Online') NOT NULL
);
CREATE TABLE IF NOT EXISTS Products (
 product_id INT PRIMARY KEY,
 product_name VARCHAR(150) NOT NULL,
 category_id INT NOT NULL,
 price DECIMAL(10,2) NOT NULL CHECK(price>0),
 FOREIGN KEY(category_id) REFERENCES Categories(category_id)
);
CREATE TABLE IF NOT EXISTS Customers (
 customer_id INT PRIMARY KEY,
 full_name VARCHAR(150) NOT NULL,
 email VARCHAR(254),
 city VARCHAR(100) NOT NULL,
 loyalty_tier VARCHAR(30) NOT NULL,
 signup_date DATE NOT NULL
);
CREATE TABLE IF NOT EXISTS Orders (
 order_id INT PRIMARY KEY,
 customer_id INT NOT NULL,
 store_id INT NOT NULL,
 order_date DATE NOT NULL,
 FOREIGN KEY(customer_id) REFERENCES Customers(customer_id),
 FOREIGN KEY(store_id) REFERENCES Stores(store_id)
);
CREATE TABLE IF NOT EXISTS Order_Items (
 item_id INT PRIMARY KEY,
 order_id INT NOT NULL,
 product_id INT NOT NULL,
 quantity INT NOT NULL CHECK(quantity BETWEEN 1 AND 10),
 unit_price DECIMAL(10,2) NOT NULL CHECK(unit_price>0),
 discount_amount DECIMAL(12,2) NOT NULL,
 UNIQUE(order_id,product_id),
 FOREIGN KEY(order_id) REFERENCES Orders(order_id),
 FOREIGN KEY(product_id) REFERENCES Products(product_id)
);
