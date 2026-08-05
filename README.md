# 🍕 Pizza Sales System & Analytics Web Application

> **Author**: Tabish Ahmad  
> **Framework**: Django 4.2+ / Python 3.14  
> **Database**: SQLite3 / MySQL (SQL Schema Compliant)

---

## 📌 Project Overview
A complete, full-stack **Pizza Restaurant & Sales Analytics Web Application** built with Django. The application seamlessly combines customer-facing e-commerce operations (Menu Browsing, Cart & Checkout, Customer Profiles, Order History) with an **Executive Admin Analytics Dashboard** that visually answers 9 core SQL Business Questions.

---

## 🗂 Project Directory Structure

```
Pizza-Sales-System/
│
├── manage.py
├── requirements.txt
├── README.md
│
├── pizza_sales/              # Django Project Settings & Routing
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
│
├── accounts/                 # User Authentication & Profiles
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   ├── forms.py
│   └── templates/accounts/
│       ├── login.html
│       ├── register.html
│       └── profile.html
│
├── menu/                     # Pizza Menu & Catalog
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   ├── management/
│   │   └── commands/
│   │       └── seed_pizza_data.py
│   └── templates/menu/
│       ├── home.html
│       ├── menu.html
│       └── pizza_detail.html
│
├── cart/                     # Dynamic Shopping Cart & Checkout
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   ├── context_processors.py
│   └── templates/cart/
│       ├── cart.html
│       └── checkout.html
│
├── orders/                   # Customer Orders & Tracking
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   └── templates/orders/
│       ├── orders.html
│       └── order_confirmation.html
│
├── dashboard/                # Admin Analytics & SQL Insights
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   └── templates/dashboard/
│       ├── dashboard.html
│       ├── analytics.html
│       ├── reports.html
│       └── customers.html
│
├── static/
│   └── css/
│       └── style.css         # Gourmet Dark Theme & Glassmorphism UI
│
└── templates/
    └── base.html             # Master Layout & Top Navigation
```

---

## 📊 SQL Business Questions Answered in Dashboard Analytics

The **SQL Analytics Dashboard** (`/dashboard/analytics/`) runs direct SQL aggregation queries matching your exact analysis script:

1. **Total Revenue**: `SELECT SUM(p.price * od.quantity) FROM order_details od JOIN pizzas p ON od.pizza_id = p.pizza_id;`
2. **Average Revenue per Order Detail**: `SELECT AVG(od.quantity * p.price) FROM order_details od JOIN pizzas p ON od.pizza_id = p.pizza_id;`
3. **Quantity Distribution**: `SELECT quantity, COUNT(*) FROM order_details GROUP BY quantity;`
4. **Highest Priced Pizza**: `SELECT MAX(price) FROM pizzas;`
5. **Most Ordered Pizza Size**: `SELECT p.size, SUM(od.quantity) AS total_orders FROM order_details od JOIN pizzas p ON od.pizza_id = p.pizza_id GROUP BY p.size ORDER BY total_orders DESC;`
6. **Top 5 Best Selling Pizzas**: `SELECT od.pizza_id, pt.pizza_name, SUM(od.quantity) AS total_sold FROM order_details od JOIN pizzas p ON od.pizza_id = p.pizza_id JOIN pizza_types pt ON p.pizza_type_id = pt.pizza_type_id GROUP BY od.pizza_id, pt.pizza_name ORDER BY total_sold DESC LIMIT 5;`
7. **Revenue by Pizza Category**: `SELECT pt.pizza_category, SUM(od.quantity * p.price) AS total_revenue FROM order_details od JOIN pizzas p ON od.pizza_id = p.pizza_id JOIN pizza_types pt ON p.pizza_type_id = pt.pizza_type_id GROUP BY pt.pizza_category ORDER BY total_revenue DESC;`
8. **Orders by Hour**: `SELECT HOUR(order_time) AS order_hour, COUNT(order_id) AS total_orders FROM orders GROUP BY order_hour ORDER BY order_hour;`
9. **Orders by Month**: `SELECT MONTH(order_date) AS order_month, COUNT(order_id) AS total_orders FROM orders GROUP BY order_month ORDER BY order_month;`

---

## 🚀 How to Run the Project

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Apply Database Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### 3. Seed Pizza Catalog & Historical Sales Data
Run our automated seeding command to populate pizza varieties, sizes, and historical order records:
```bash
python manage.py seed_pizza_data
```
*(This also creates an admin superuser: username `admin`, password `admin123`)*

### 4. Start the Django Server
```bash
python manage.py runserver
```

Open your browser at `http://127.0.0.1:8000/`.

---

## 🛠 Features
- **Gourmet UI & Dark Mode Aesthetics**: Custom CSS, glassmorphism card styling, responsive layouts, FontAwesome icons, and Google Fonts (`Outfit` & `Inter`).
- **Interactive Chart.js Analytics**: Visual Doughnut, Bar, and Line charts rendering real-time SQL aggregated data.
- **CSV Data Export**: Export itemized sales reports directly from `/dashboard/reports/`.
- **Express Cart & Checkout**: Live item counter badge, quantity adjustment controls, and instant invoice generation.
