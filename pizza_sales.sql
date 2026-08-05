/*===========================================================
                PIZZA SALES SQL PROJECT
                  Author : Tabish Ahmad
=============================================================*/

-- ==========================================================
-- STEP 1 : CREATE DATABASE
-- ==========================================================

CREATE DATABASE IF NOT EXISTS pizza_sales;

USE pizza_sales;

-- ==========================================================
-- STEP 2 : CREATE TABLES
-- ==========================================================

-- TABLE : pizza_types
CREATE TABLE IF NOT EXISTS pizza_types (
    pizza_type_id VARCHAR(50) PRIMARY KEY,
    pizza_name VARCHAR(100) NOT NULL,
    pizza_category VARCHAR(50) NOT NULL,
    ingredients TEXT,
    description TEXT,
    image_url VARCHAR(500)
);

-- TABLE : pizzas
CREATE TABLE IF NOT EXISTS pizzas (
    pizza_id VARCHAR(50) PRIMARY KEY,
    pizza_type_id VARCHAR(50) NOT NULL,
    size VARCHAR(10) NOT NULL,
    price DECIMAL(6,2) NOT NULL,
    FOREIGN KEY (pizza_type_id) REFERENCES pizza_types(pizza_type_id) ON DELETE CASCADE
);

-- TABLE : users
CREATE TABLE IF NOT EXISTS users (
    user_id INT PRIMARY KEY AUTO_INCREMENT,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    phone VARCHAR(15),
    role ENUM('Admin','Customer') DEFAULT 'Customer',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- TABLE : orders
CREATE TABLE IF NOT EXISTS orders (
    order_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NULL,
    order_date DATE NOT NULL,
    order_time TIME NOT NULL,
    total_amount DECIMAL(10,2) DEFAULT 0.00,
    status VARCHAR(30) DEFAULT 'Pending',
    customer_name VARCHAR(100),
    customer_email VARCHAR(100),
    customer_phone VARCHAR(20),
    delivery_address TEXT,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE SET NULL
);

-- TABLE : order_details
CREATE TABLE IF NOT EXISTS order_details (
    order_details_id INT PRIMARY KEY AUTO_INCREMENT,
    order_id INT NOT NULL,
    pizza_id VARCHAR(50) NOT NULL,
    quantity INT NOT NULL DEFAULT 1,
    crust_type VARCHAR(50) DEFAULT 'Hand Tossed',
    special_instructions TEXT,
    FOREIGN KEY (order_id) REFERENCES orders(order_id) ON DELETE CASCADE,
    FOREIGN KEY (pizza_id) REFERENCES pizzas(pizza_id) ON DELETE CASCADE
);

-- TABLE : cart
CREATE TABLE IF NOT EXISTS cart (
    cart_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NULL,
    session_key VARCHAR(40) NULL,
    discount_code VARCHAR(30),
    discount_amount DECIMAL(8,2) DEFAULT 0.00,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);

-- TABLE : cart_items
CREATE TABLE IF NOT EXISTS cart_items (
    cart_item_id INT PRIMARY KEY AUTO_INCREMENT,
    cart_id INT NOT NULL,
    pizza_id VARCHAR(50) NOT NULL,
    quantity INT NOT NULL DEFAULT 1,
    crust_type VARCHAR(50) DEFAULT 'Hand Tossed',
    special_instructions TEXT,
    FOREIGN KEY (cart_id) REFERENCES cart(cart_id) ON DELETE CASCADE,
    FOREIGN KEY (pizza_id) REFERENCES pizzas(pizza_id) ON DELETE CASCADE
);

-- TABLE : payments
CREATE TABLE IF NOT EXISTS payments (
    payment_id INT PRIMARY KEY AUTO_INCREMENT,
    order_id INT NOT NULL,
    payment_method VARCHAR(50) NOT NULL,
    payment_status VARCHAR(30) NOT NULL DEFAULT 'Completed',
    amount DECIMAL(10,2) NOT NULL,
    payment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (order_id) REFERENCES orders(order_id) ON DELETE CASCADE
);

-- TABLE : addresses
CREATE TABLE IF NOT EXISTS addresses (
    address_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL,
    house_no VARCHAR(50),
    street VARCHAR(100),
    city VARCHAR(50),
    state VARCHAR(50),
    pincode VARCHAR(10),
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);

-- TABLE : reviews
CREATE TABLE IF NOT EXISTS reviews (
    review_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL,
    pizza_id VARCHAR(50) NOT NULL,
    rating INT NOT NULL CHECK (rating >= 1 AND rating <= 5),
    review TEXT,
    review_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (pizza_id) REFERENCES pizzas(pizza_id) ON DELETE CASCADE
);

-- ==========================================================
-- STEP 3 : DATA VALIDATION QUERIES
-- ==========================================================

-- Count total number of orders
SELECT COUNT(*) AS orders_count FROM orders;

-- View sample order details & pizza types
SELECT * FROM order_details LIMIT 10;
SELECT * FROM pizza_types LIMIT 5;

-- Check NULL values in order dates
SELECT * FROM orders WHERE order_date IS NULL;

-- Check duplicate Order IDs
SELECT order_id, COUNT(*) FROM orders GROUP BY order_id HAVING COUNT(*) > 1;

-- ==========================================================
-- STEP 4 : BUSINESS ANALYSIS QUERIES
-- ==========================================================

-- BUSINESS QUESTION 1: Total Revenue
SELECT SUM(p.price * od.quantity) AS total_revenue
FROM order_details od
JOIN pizzas p ON od.pizza_id = p.pizza_id;

-- BUSINESS QUESTION 2: Average Revenue per Order Line
SELECT AVG(od.quantity * p.price) AS average_revenue
FROM order_details od
JOIN pizzas p ON od.pizza_id = p.pizza_id;

-- BUSINESS QUESTION 3: Quantity Distribution
SELECT quantity, COUNT(*) AS total
FROM order_details
GROUP BY quantity
ORDER BY quantity;

-- BUSINESS QUESTION 4: Highest Priced Pizza
SELECT p.pizza_id, pt.pizza_name, p.size, p.price
FROM pizzas p
JOIN pizza_types pt ON p.pizza_type_id = pt.pizza_type_id
ORDER BY p.price DESC
LIMIT 1;

-- BUSINESS QUESTION 5: Most Ordered Pizza Size
SELECT p.size, SUM(od.quantity) AS total_orders
FROM order_details od
JOIN pizzas p ON od.pizza_id = p.pizza_id
GROUP BY p.size
ORDER BY total_orders DESC;

-- BUSINESS QUESTION 6: Top 5 Best Selling Pizzas
SELECT od.pizza_id, pt.pizza_name, SUM(od.quantity) AS total_sold
FROM order_details od
JOIN pizzas p ON od.pizza_id = p.pizza_id
JOIN pizza_types pt ON p.pizza_type_id = pt.pizza_type_id
GROUP BY od.pizza_id, pt.pizza_name
ORDER BY total_sold DESC
LIMIT 5;

-- BUSINESS QUESTION 7: Revenue by Pizza Category
SELECT pt.pizza_category, SUM(od.quantity * p.price) AS total_revenue
FROM order_details od
JOIN pizzas p ON od.pizza_id = p.pizza_id
JOIN pizza_types pt ON p.pizza_type_id = pt.pizza_type_id
GROUP BY pt.pizza_category
ORDER BY total_revenue DESC;

-- BUSINESS QUESTION 8: Orders by Hour
SELECT HOUR(order_time) AS order_hour, COUNT(order_id) AS total_orders
FROM orders
GROUP BY order_hour
ORDER BY order_hour;

-- BUSINESS QUESTION 9: Orders by Month
SELECT MONTH(order_date) AS order_month, COUNT(order_id) AS total_orders
FROM orders
GROUP BY order_month
ORDER BY order_month;
