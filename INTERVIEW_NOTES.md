# 🎓 Pizza Sales & Analytics System — Interview Preparation Guide & Cheat Sheet

> **Author**: Tabish Ahmad  
> **Project**: Pizza Restaurant E-Commerce & Executive PowerBI-Style Analytics Dashboard  
> **Tech Stack**: Python 3.14, Django 4.2+, SQL (SQLite/MySQL), Chart.js, WhiteNoise, Vercel  

---

## 📌 1. Resume Bullet Points (Copy & Paste to Your Resume)

**Full-Stack & Data Analytics Engineer** | *Pizza Sales Analytics System*
- Designed and built an enterprise-grade **Pizza E-Commerce Portal & Executive Analytics Dashboard** using Django, SQL, and Chart.js.
- Engineered a normalized **10-table relational database schema** (`orders`, `order_details`, `pizzas`, `pizza_types`, `cart`, `payments`, `reviews`, etc.) with FK integrity and check constraints.
- Developed an interactive **PowerBI-style Sales Analytics Engine** executing raw SQL queries to aggregate 5 core KPIs (*Total Revenue, AOV, Pizzas Sold, Total Orders, Avg Pizzas/Order*) and 5 visual charts with dynamic date & category filtering.
- Implemented real-time e-commerce workflows including crust/size customization, promo coupon engine, 5-star customer review system, and animated **4-step live order status tracking**.
- Optimized production deployment on **Vercel** with WhiteNoise static asset compression, achieving fast initial page load times and zero-downtime serverless architecture.

---

## 🗣️ 2. The Project Elevator Pitch (What to Say in an Interview)

### 30-Second Pitch:
> *"I built a full-stack Pizza Sales E-Commerce & Analytics Platform using Django and SQL. On the customer side, users can customize pizza sizes and crusts, apply promo discounts, leave ratings, and track live order progress. On the admin side, I built an executive PowerBI-style analytics dashboard powered by optimized SQL queries that calculates 5 real-time sales KPIs and renders interactive daily/monthly sales trends and product category distributions."*

### 2-Minute Deep Dive:
> *"The project addresses two core business needs: seamless customer ordering and data-driven executive analytics.*
> 
> *Architecturally, the system uses Django for the backend MVC structure and a normalized 10-table SQL relational model. One of the key highlights is the Analytics Engine (`dashboard/views.py`): instead of relying solely on standard ORM queries for complex reporting, I wrote optimized raw SQL aggregations using `COUNT(DISTINCT)`, `COALESCE(SUM(...))`, and date-formatting functions like `strftime` to group data by day of the week and month.*
> 
> *I also solved critical real-world engineering challenges during development. For instance, I resolved floating-point precision issues by standardizing financial calculations to Python's `Decimal` type, handled SQL string interpolation escaping in Django ORM, and configured WhiteNoise static middleware for seamless serverless deployment on Vercel.*
> 
> *The end result is a production-ready application that processes high-volume transactional data and presents actionable business insights in real time."*

---

## 🏗️ 3. System Architecture & Technical Stack Q&A

### Q1: Why did you choose Django for this project?
**Answer**:  
*"Django follows the 'batteries-included' philosophy, offering a built-in authentication system, security protections (CSRF, XSS, SQL Injection prevention), and a powerful ORM while still allowing raw SQL execution when high-performance aggregation is needed."*

### Q2: Why did you use Raw SQL alongside Django ORM?
**Answer**:  
*"While Django ORM is excellent for standard CRUD operations like cart management and profile updates, executive analytical reporting requires multi-table JOINs, conditional aggregations, and date-truncation functions (`strftime('%w')`, `strftime('%m')`). Writing raw SQL for the analytics engine gave me maximum query optimization control, reduced memory overhead, and matched exact business logic queries."*

### Q3: How is the database schema structured?
**Answer**:  
*"The database consists of 10 normalized tables divided into three domains:*
1. **Catalog Domain**: `pizza_types` (1) ➔ `pizzas` (N) (size/price variants).
2. **Customer & Order Domain**: `users` (1) ➔ `orders` (N) ➔ `order_details` (N).
3. **Engagement Domain**: `cart` & `cart_items`, `payments`, `addresses`, and `reviews`.*
*This structure enforces 3rd Normal Form (3NF), eliminating redundant string attributes while supporting foreign key cascade rules."*

---

## 💡 4. Deep-Dive Feature Explanations

### Feature 1: Executive Sales Analytics Engine (`dashboard/views.py`)
- **How it works**: When an admin accesses `/dashboard/analytics/` or changes a category/date filter, the view extracts filter parameters (`category`, `start_date`, `end_date`) and constructs a parameterized dynamic SQL query.
- **KPI Metrics Calculated**:
  - **Total Revenue**: `SUM(p.price * od.quantity)`
  - **AOV (Average Order Value)**: `Total Revenue / Total Orders`
  - **Total Pizzas Sold**: `SUM(od.quantity)`
  - **Total Orders**: `COUNT(DISTINCT o.order_id)`
  - **Avg Pizzas per Order**: `Total Pizzas Sold / Total Orders`

### Feature 2: Dynamic AJAX Dashboard Filters
- **How it works**: When a user changes the category dropdown or date range pickers, JavaScript triggers `applyPowerBiFilters()`, fetching JSON from `/dashboard/analytics/api/`. Chart.js instances update their data arrays dynamically without full page reloads.

### Feature 3: E-Commerce Cart & Discount Engine (`cart/views.py`)
- Supports session-based carts for guest users and database-bound carts for logged-in users.
- Validates promo codes (`PIZZA20` for 20% discount, `WELCOME10` for $10 flat discount) using strict `Decimal` precision.

---

## ⚡ 5. Real-World Challenges & How You Solved Them (STAR Method)

### Challenge 1: Financial Precision & Float Addition Error (`TypeError`)
- **Situation**: Cart total calculation threw a `TypeError: unsupported operand type(s) for +: 'decimal.Decimal' and 'float'` when calculating Cheese Burst extra charges ($2.50).
- **Task**: Enforce strict financial calculation accuracy across all models and views.
- **Action**: Converted all floating-point constants to Python `Decimal('2.50')` objects across `cart/models.py`, `orders/models.py`, and `cart/views.py`.
- **Result**: Zero calculation rounding errors and full compliance with financial software standards.

### Challenge 2: Django Raw SQL String Interpolation (`ValueError`)
- **Situation**: Executing SQLite date formatting `strftime('%w', order_date)` in `cursor.execute()` caused Django to throw `ValueError: unsupported format character 'w'`.
- **Task**: Fix SQL formatting without breaking raw SQL query execution.
- **Action**: Identified that Django passes raw SQL through Python `%` string formatting during query logging. Escaped all percent signs as `%%w` and `%%m`.
- **Result**: Daily and monthly aggregations executed cleanly.

### Challenge 3: Historical Order Seeding Date Overrides
- **Situation**: Initially, all 1,600 generated orders received the current date (`2026-08-05`), collapsing monthly trend charts into a single month.
- **Task**: Distribute historical order records realistically across all 12 months.
- **Action**: Discovered `auto_now_add=True` on `Order.order_date` was overriding custom dates passed during model instantiation. Changed `auto_now_add=True` to `default=datetime.date.today` and re-seeded 2,135 orders across all 12 months.
- **Result**: Rich, realistic monthly line charts matching executive PowerBI reports.

---

## 🎯 6. Quick Answer Cheatsheet for Common Interview Questions

| Question | Short Answer / Talking Point |
|---|---|
| **What was your role?** | *"I built the entire full-stack system end-to-end — from database modeling and raw SQL analytics queries to Django views, HTML templates, and Vercel cloud deployment."* |
| **How did you handle security?** | *"Utilized Django's built-in CSRF protection, parameterized SQL queries (`%s`) to prevent SQL Injection, password hashing via PBKDF2, and environment variables for secrets."* |
| **How do you handle guest users?** | *"Using Django's session key system (`request.session.session_key`) to link guest carts, which automatically bind to user accounts upon login."* |
| **How did you host it?** | *"Deployed on Vercel using `@vercel/python` WSGI serverless functions and WhiteNoise middleware for static asset compression."* |

---

<div align="center">
  💡 <em>Keep this guide handy during technical interview rounds for your resume projects!</em>
</div>
