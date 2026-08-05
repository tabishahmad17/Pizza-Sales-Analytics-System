import json
import csv
from django.shortcuts import render
from django.db import connection
from django.http import HttpResponse, JsonResponse
from orders.models import Order, OrderDetail
from menu.models import Pizza, PizzaType

def dictfetchall(cursor):
    """Return all rows from a cursor as a dict"""
    columns = [col[0] for col in cursor.description]
    return [
        dict(zip(columns, row))
        for row in cursor.fetchall()
    ]

def compute_powerbi_dashboard(category_filter='All', start_date=None, end_date=None):
    """Core calculation engine matching PowerBI Pizza Sales Report visual specifications"""
    where_clauses = ["1=1"]
    params = []

    if category_filter and category_filter != 'All':
        where_clauses.append("pt.pizza_category = %s")
        params.append(category_filter)
    
    if start_date and start_date.strip():
        where_clauses.append("o.order_date >= %s")
        params.append(start_date.strip())

    if end_date and end_date.strip():
        where_clauses.append("o.order_date <= %s")
        params.append(end_date.strip())

    where_str = " WHERE " + " AND ".join(where_clauses)

    with connection.cursor() as cursor:
        # 1. KPI 1: Total Revenue & Total Pizzas Sold
        sql_kpi1 = f"""
            SELECT 
                COALESCE(SUM(p.price * od.quantity), 0) AS total_revenue,
                COALESCE(SUM(od.quantity), 0) AS total_pizzas_sold,
                COUNT(DISTINCT o.order_id) AS total_orders
            FROM order_details od
            JOIN orders o ON od.order_id = o.order_id
            JOIN pizzas p ON od.pizza_id = p.pizza_id
            JOIN pizza_types pt ON p.pizza_type_id = pt.pizza_type_id
            {where_str}
        """
        cursor.execute(sql_kpi1, params)
        kpi_row = cursor.fetchone()
        total_revenue = float(kpi_row[0] or 0)
        total_pizzas_sold = int(kpi_row[1] or 0)
        total_orders = int(kpi_row[2] or 0)

        aov = round(total_revenue / total_orders, 2) if total_orders > 0 else 0.00
        avg_pizzas_per_order = round(total_pizzas_sold / total_orders, 2) if total_orders > 0 else 0.00

        # Formatted Revenue string matching PowerBI card format (e.g. 817.86K)
        if total_revenue >= 1000000:
            formatted_revenue = f"{round(total_revenue / 1000000, 2)}M"
        elif total_revenue >= 1000:
            formatted_revenue = f"{round(total_revenue / 1000, 2)}K"
        else:
            formatted_revenue = f"{round(total_revenue, 2)}"

        # 2. Daily Trend for Total Orders (SUN, MON, TUE, WED, THU, FRI, SAT)
        # Note: Escaped %%w for Django DB backend raw SQL parameter formatting
        sql_daily = f"""
            SELECT CAST(strftime('%%w', o.order_date) AS INTEGER) AS day_num, COUNT(DISTINCT o.order_id) AS total_orders
            FROM order_details od
            JOIN orders o ON od.order_id = o.order_id
            JOIN pizzas p ON od.pizza_id = p.pizza_id
            JOIN pizza_types pt ON p.pizza_type_id = pt.pizza_type_id
            {where_str}
            GROUP BY day_num
            ORDER BY day_num
        """
        cursor.execute(sql_daily, params)
        daily_rows = cursor.fetchall()
        
        day_map = {0: 'SUN', 1: 'MON', 2: 'TUE', 3: 'WED', 4: 'THU', 5: 'FRI', 6: 'SAT'}
        daily_counts = {code: 0 for code in ['SUN', 'MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT']}
        for dnum, count in daily_rows:
            dcode = day_map.get(dnum, 'SUN')
            daily_counts[dcode] = count

        # 3. Monthly Trend for Total Orders (JAN to DEC)
        # Note: Escaped %%m for Django DB backend raw SQL parameter formatting
        sql_monthly = f"""
            SELECT CAST(strftime('%%m', o.order_date) AS INTEGER) AS month_num, COUNT(DISTINCT o.order_id) AS total_orders
            FROM order_details od
            JOIN orders o ON od.order_id = o.order_id
            JOIN pizzas p ON od.pizza_id = p.pizza_id
            JOIN pizza_types pt ON p.pizza_type_id = pt.pizza_type_id
            {where_str}
            GROUP BY month_num
            ORDER BY month_num
        """
        cursor.execute(sql_monthly, params)
        monthly_rows = cursor.fetchall()

        month_map = {1: 'JAN', 2: 'FEB', 3: 'MAR', 4: 'APR', 5: 'MAY', 6: 'JUN',
                     7: 'JUL', 8: 'AUG', 9: 'SEP', 10: 'OCT', 11: 'NOV', 12: 'DEC'}
        monthly_counts = {mcode: 0 for mcode in ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC']}
        for mnum, count in monthly_rows:
            mcode = month_map.get(mnum, 'JAN')
            monthly_counts[mcode] = count

        # 4. % of Sales by pizza_category
        sql_cat_sales = f"""
            SELECT pt.pizza_category, SUM(p.price * od.quantity) AS cat_revenue
            FROM order_details od
            JOIN orders o ON od.order_id = o.order_id
            JOIN pizzas p ON od.pizza_id = p.pizza_id
            JOIN pizza_types pt ON p.pizza_type_id = pt.pizza_type_id
            {where_str}
            GROUP BY pt.pizza_category
            ORDER BY cat_revenue DESC
        """
        cursor.execute(sql_cat_sales, params)
        cat_sales_rows = cursor.fetchall()
        
        cat_labels = []
        cat_percentages = []
        cat_revenues = []
        for cat_name, rev in cat_sales_rows:
            r = float(rev or 0)
            pct = round((r / total_revenue * 100), 2) if total_revenue > 0 else 0
            cat_labels.append(cat_name)
            cat_percentages.append(pct)
            cat_revenues.append(round(r, 2))

        # 5. % of Sales by pizza_size
        sql_size_sales = f"""
            SELECT p.size, SUM(p.price * od.quantity) AS size_revenue
            FROM order_details od
            JOIN orders o ON od.order_id = o.order_id
            JOIN pizzas p ON od.pizza_id = p.pizza_id
            JOIN pizza_types pt ON p.pizza_type_id = pt.pizza_type_id
            {where_str}
            GROUP BY p.size
            ORDER BY size_revenue DESC
        """
        cursor.execute(sql_size_sales, params)
        size_sales_rows = cursor.fetchall()

        size_labels = []
        size_percentages = []
        for size_name, rev in size_sales_rows:
            r = float(rev or 0)
            pct = round((r / total_revenue * 100), 2) if total_revenue > 0 else 0
            size_labels.append(size_name)
            size_percentages.append(pct)

        # 6. Total Pizzas Sold by pizza_category (Horizontal Bar Chart)
        sql_cat_qty = f"""
            SELECT pt.pizza_category, SUM(od.quantity) AS cat_qty
            FROM order_details od
            JOIN orders o ON od.order_id = o.order_id
            JOIN pizzas p ON od.pizza_id = p.pizza_id
            JOIN pizza_types pt ON p.pizza_type_id = pt.pizza_type_id
            {where_str}
            GROUP BY pt.pizza_category
            ORDER BY cat_qty DESC
        """
        cursor.execute(sql_cat_qty, params)
        cat_qty_rows = cursor.fetchall()

        cat_qty_labels = [row[0] for row in cat_qty_rows]
        cat_qty_data = [int(row[1] or 0) for row in cat_qty_rows]

    top_category = cat_labels[0] if cat_labels else 'Classic'
    top_size = size_labels[0] if size_labels else 'Large'

    return {
        'total_revenue': total_revenue,
        'formatted_revenue': formatted_revenue,
        'aov': aov,
        'total_pizzas_sold': total_pizzas_sold,
        'total_orders': total_orders,
        'avg_pizzas_per_order': avg_pizzas_per_order,
        
        # Highlights
        'top_category': top_category,
        'top_size': top_size,

        # Chart Datasets
        'daily_labels': list(daily_counts.keys()),
        'daily_data': list(daily_counts.values()),

        'monthly_labels': list(monthly_counts.keys()),
        'monthly_data': list(monthly_counts.values()),

        'cat_sales_labels': cat_labels,
        'cat_sales_percentages': cat_percentages,

        'size_sales_labels': size_labels,
        'size_sales_percentages': size_percentages,

        'cat_qty_labels': cat_qty_labels,
        'cat_qty_data': cat_qty_data,
    }


def dashboard_overview(request):
    """Overview dashboard page"""
    data = compute_powerbi_dashboard()
    recent_orders = Order.objects.all().order_by('-order_date', '-order_time')[:8]

    context = {
        'total_revenue': data['total_revenue'],
        'formatted_revenue': data['formatted_revenue'],
        'avg_revenue_line': data['aov'],
        'total_orders': data['total_orders'],
        'aov': data['aov'],
        'recent_orders': recent_orders,
    }
    return render(request, 'dashboard/dashboard.html', context)


def analytics_view(request):
    """PowerBI Pizza Sales Report Dashboard View"""
    category_filter = request.GET.get('category', 'All')
    start_date = request.GET.get('start_date', '2026-01-01')
    end_date = request.GET.get('end_date', '2026-12-31')

    data = compute_powerbi_dashboard(
        category_filter=category_filter,
        start_date=start_date if start_date else None,
        end_date=end_date if end_date else None
    )

    context = {
        'data': data,
        'selected_category': category_filter,
        'start_date': start_date,
        'end_date': end_date,
        'categories': ['All', 'Classic', 'Supreme', 'Veggie', 'Chicken'],

        # JSON Stringified datasets for chart.js
        'json_daily_labels': json.dumps(data['daily_labels']),
        'json_daily_data': json.dumps(data['daily_data']),

        'json_monthly_labels': json.dumps(data['monthly_labels']),
        'json_monthly_data': json.dumps(data['monthly_data']),

        'json_cat_sales_labels': json.dumps(data['cat_sales_labels']),
        'json_cat_sales_percentages': json.dumps(data['cat_sales_percentages']),

        'json_size_sales_labels': json.dumps(data['size_sales_labels']),
        'json_size_sales_percentages': json.dumps(data['size_sales_percentages']),

        'json_cat_qty_labels': json.dumps(data['cat_qty_labels']),
        'json_cat_qty_data': json.dumps(data['cat_qty_data']),
    }
    return render(request, 'dashboard/analytics.html', context)


def analytics_api(request):
    """AJAX endpoint for instant dashboard filter refreshes"""
    category_filter = request.GET.get('category', 'All')
    start_date = request.GET.get('start_date', '2026-01-01')
    end_date = request.GET.get('end_date', '2026-12-31')

    data = compute_powerbi_dashboard(
        category_filter=category_filter,
        start_date=start_date if start_date else None,
        end_date=end_date if end_date else None
    )
    return JsonResponse(data)


def reports_view(request):
    """Reports page with table filters & CSV export"""
    category_filter = request.GET.get('category', 'All')
    export_csv = request.GET.get('export', '')

    with connection.cursor() as cursor:
        query = """
            SELECT 
                od.order_details_id,
                o.order_id,
                o.order_date,
                o.order_time,
                pt.pizza_name,
                pt.pizza_category,
                p.size,
                p.price,
                od.quantity,
                (p.price * od.quantity) AS line_total
            FROM order_details od
            JOIN orders o ON od.order_id = o.order_id
            JOIN pizzas p ON od.pizza_id = p.pizza_id
            JOIN pizza_types pt ON p.pizza_type_id = pt.pizza_type_id
        """
        params = []
        if category_filter != 'All':
            query += " WHERE pt.pizza_category = %s"
            params.append(category_filter)

        query += " ORDER BY o.order_date DESC, o.order_time DESC LIMIT 100"
        cursor.execute(query, params)
        report_data = dictfetchall(cursor)

    if export_csv == 'true':
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="pizza_sales_report.csv"'
        writer = csv.writer(response)
        writer.writerow(['Detail ID', 'Order ID', 'Date', 'Time', 'Pizza Name', 'Category', 'Size', 'Price', 'Quantity', 'Line Total'])
        for row in report_data:
            writer.writerow([row['order_details_id'], row['order_id'], row['order_date'], row['order_time'], row['pizza_name'], row['pizza_category'], row['size'], row['price'], row['quantity'], row['line_total']])
        return response

    categories = ['All', 'Classic', 'Supreme', 'Veggie', 'Chicken']
    return render(request, 'dashboard/reports.html', {
        'report_data': report_data,
        'categories': categories,
        'selected_category': category_filter,
    })


def customers_view(request):
    """Customer analytics and ordering history"""
    orders_with_customers = Order.objects.filter(customer_name__isnull=False).order_by('-order_date')[:50]
    return render(request, 'dashboard/customers.html', {
        'customers': orders_with_customers
    })
