<div align="center">

  # 🍕 Slice & Dice | Pizza Sales System & Analytics Web App

  [![Python](https://img.shields.io/badge/Python-3.14-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
  [![Django](https://img.shields.io/badge/Django-4.2+-092E20?style=for-the-badge&logo=django&logoColor=white)](https://djangoproject.com)
  [![SQL](https://img.shields.io/badge/SQL-MySQL%2FSQLite-4479A1?style=for-the-badge&logo=sqlite&logoColor=white)](https://sqlite.org)
  [![Vercel](https://img.shields.io/badge/Vercel-Deployed-000000?style=for-the-badge&logo=vercel&logoColor=white)](https://vercel.com)
  [![License](https://img.shields.io/badge/License-MIT-green.svg?style=for-the-badge)](LICENSE)

  **A SQL and Python sales analytics portfolio with a Django demonstration storefront**

  *Designed & Developed by **Tabish Ahmad***

</div>

---

## Data analyst portfolio workflow

- [Advanced MySQL analysis](analytics/advanced_mysql.sql): CTEs, window functions, rankings, Pareto, growth and validation.
- [Python EDA](analytics/eda.py): missing values, invalid rows, monthly trends, product rankings and KPI exports.
- [Metric definitions and limitations](analytics/README.md).

After local setup, run:

```bash
pip install -r analytics/requirements.txt
python analytics/eda.py --db db.sqlite3 --output analysis_output
```

The dashboard measures gross catalog sales for valid completed order lines, not net receipts or profit. The dataset is a demo; example KPI values are illustrative, not verified results. Vercel temporary SQLite is not durable.

## 📌 Table of Contents
- [✨ Key Features](#-key-features)
- [📊 PowerBI Sales Analytics Dashboard](#-powerbi-sales-analytics-dashboard)
- [🗄️ Database Architecture & Schema](#️-database-architecture--schema)
- [📁 Directory Structure](#-directory-structure)
- [🚀 Quick Start & Local Setup](#-quick-start--local-setup)
- [☁️ Vercel Cloud Deployment](#️-vercel-cloud-deployment)
- [👨‍💻 Author & Credits](#-author--credits)

---

## ✨ Key Features

### 🛒 Customer E-Commerce Experience
- **Gourmet Pizza Catalog**: Browse pizzas categorized by **Classic**, **Supreme**, **Veggie**, and **Chicken**.
- **Pizza Customizations**: Choose sizes (*Regular, Medium, Large, X-Large, XX-Large*) and crust varieties (*Hand Tossed, Pan Crust, Thin & Crispy, Cheese Burst*).
- **Special Preparation Notes**: Add custom instructions per line item (e.g. *Extra Cheese*, *No Jalapenos*).
- **Interactive 5-Star Reviews**: Customer ratings & feedback engine with average rating calculation.
- **Promo Coupon Engine**: Instant discount application at checkout (e.g., `PIZZA20` for 20% off, `WELCOME10` for $10 off).
- **Multi-Method Checkout Payments**: Choose payment method (*Credit/Debit Card, PayPal, Cash on Delivery*) with automated receipt and `Payment` logs.
- **Live Order Status Tracker**: Animated 4-step progress stepper (**Order Placed** ➔ **Preparing in Oven** ➔ **Out for Delivery** ➔ **Delivered**) with ETA countdown timer.

### 👤 Customer Profile & Loyalty
- **Loyalty Reward Points**: Earn points on purchases visible on user profiles.
- **Saved Crust Preferences**: Save default preferred crust style and delivery addresses.
- **Password Security**: In-profile password update with Django authentication hash updates.

---

## 📊 PowerBI Sales Analytics Dashboard

The **Admin Analytics Dashboard** (`/dashboard/analytics/`) provides a **Power BI-inspired Chart.js report**, featuring real-time aggregated metrics and interactive charts powered by raw SQL queries:

### 📈 Executive KPI Metrics Row
1. **Total Revenue** (e.g. `$817.86K`) ➔ `SUM(p.price * od.quantity)`
2. **Average Order Value (AOV)** ➔ `Total Revenue / Total Orders`
3. **Total Pizzas Sold** ➔ `SUM(od.quantity)`
4. **Total Number of Orders** ➔ `COUNT(DISTINCT order_id)`
5. **Avg Pizzas per Order** ➔ `Total Pizzas Sold / Total Orders`

### 📊 5 Visual Analytics Charts
- 📊 **Daily Trend for Total Orders**: Bar chart grouped by day of week (`SUN` to `SAT`) highlighting weekend peak sales.
- 📈 **Monthly Trend for Total Orders**: Smooth line chart with blue area fill spanning all 12 months (`JAN` to `DEC`).
- 🍩 **% of Sales by pizza_category**: Donut chart displaying revenue share across categories.
- 🍕 **% of Sales by pizza_size**: Donut chart displaying percentage contribution by size variant.
- 📊 **Total Pizzas Sold by pizza_category**: Horizontal bar chart showing item counts per category.

---

## 🗄️ Database Architecture & Schema

The project includes the standalone database script **[`pizza_sales.sql`](pizza_sales.sql)** containing DDL schema definitions, constraints, and business analysis queries across 10 tables:

```
                  ┌───────────────┐
                  │  pizza_types  │
                  └───────┬───────┘
                          │ 1
                          │ N
                  ┌───────┴───────┐
                  │    pizzas     │
                  └───────┬───────┘
                          │ 1
                          │ N
  ┌───────────┐   ┌───────┴───────┐   ┌───────────┐
  │   users   ├───┤ order_details ├───┤   orders  │
  └─────┬─────┘   └───────────────┘   └─────┬─────┘
        │ 1                                 │ 1
        ├─────────────────┐                 │ N
        │ N               │ N         ┌─────┴─────┐
  ┌─────┴─────┐     ┌─────┴─────┐     │  payments │
  │ addresses │     │  reviews  │     └───────────┘
  └───────────┘     └───────────┘
```

### Table Definitions:
1. `pizza_types`: `pizza_type_id` (PK), `pizza_name`, `pizza_category`, `ingredients`, `description`, `image_url`
2. `pizzas`: `pizza_id` (PK), `pizza_type_id` (FK), `size`, `price`
3. `users`: `user_id` (PK), `first_name`, `last_name`, `email`, `password`, `phone`, `role`
4. `orders`: `order_id` (PK), `user_id` (FK), `order_date`, `order_time`, `total_amount`, `status`, `customer_name`, `customer_email`, `customer_phone`, `delivery_address`
5. `order_details`: `order_details_id` (PK), `order_id` (FK), `pizza_id` (FK), `quantity`, `crust_type`, `special_instructions`
6. `cart`: `cart_id` (PK), `user_id` (FK), `session_key`, `discount_code`, `discount_amount`
7. `cart_items`: `cart_item_id` (PK), `cart_id` (FK), `pizza_id` (FK), `quantity`, `crust_type`, `special_instructions`
8. `payments`: `payment_id` (PK), `order_id` (FK), `payment_method`, `payment_status`, `amount`, `payment_date`
9. `addresses`: `address_id` (PK), `user_id` (FK), `house_no`, `street`, `city`, `state`, `pincode`
10. `reviews`: `review_id` (PK), `user_id` (FK), `pizza_type_id` (FK), `rating`, `review`, `review_date`

---

## 📁 Directory Structure

```
Pizza-Sales-System/
├── manage.py
├── requirements.txt
├── README.md
├── pizza_sales.sql           # Standalone MySQL/SQLite DDL Script
├── vercel.json               # Vercel Deployment Configuration
├── build_files.sh            # Vercel Production Build Script
│
├── pizza_sales/              # Main Django Configuration
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
├── accounts/                 # User Profiles, Addresses & Auth
│   ├── models.py
│   ├── views.py
│   └── templates/accounts/
│
├── menu/                     # Pizza Catalog, Reviews & Seeding Command
│   ├── models.py
│   ├── views.py
│   └── management/commands/seed_pizza_data.py
│
├── cart/                     # Dynamic Cart, Coupons & Checkout
│   ├── models.py
│   ├── views.py
│   └── templates/cart/
│
├── orders/                   # Order Receipts & Live Tracker
│   ├── models.py
│   ├── views.py
│   └── templates/orders/
│
├── dashboard/                # PowerBI Analytics & SQL Engine
│   ├── views.py
│   └── templates/dashboard/analytics.html
│
├── static/
│   └── css/style.css         # Gourmet Dark Theme Design System
│
└── templates/
    └── base.html             # Master Layout & Top Navigation
```

---

## 🚀 Quick Start & Local Setup

### 1. Clone & Install Dependencies
```bash
git clone https://github.com/tabishahmad17/Pizza-Sales-Analytics-System.git
cd Pizza-Sales-Analytics-System
pip install -r requirements.txt
```

### 2. Apply Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### 3. Seed High-Volume Sales Dataset
Populate the database with pizza varieties, historical sales records, customer reviews, and payment logs:
```bash
python manage.py seed_pizza_data
```
**Local demo only:** the seed command creates a demo administrator. Do not expose this account publicly.

### 4. Start Development Server
```bash
python manage.py runserver
```

Open `http://127.0.0.1:8000/` in your browser.

---

## ☁️ Vercel Cloud Deployment

This repository is pre-configured for 1-click serverless hosting on **Vercel**:

### Build Settings on Vercel Dashboard:
- **Framework Preset**: `Other`
- **Build Command**: `bash build_files.sh`
- **Output Directory**: `staticfiles`

### Terminal Deployment:
```bash
npm install -g vercel
vercel --prod
```

---

## 👨‍💻 Author & Credits

Developed with ❤️ by **Tabish Ahmad**.

- **GitHub**: [@tabishahmad17](https://github.com/tabishahmad17)
- **Framework**: Django 4.2+ & Python 3.14
- **Styling**: Vanilla CSS, FontAwesome 6, Chart.js 4.4, Google Fonts (*Outfit* & *Inter*)

---

<div align="center">
  ⭐ <strong>Star this repository if you find it helpful!</strong>
</div>
