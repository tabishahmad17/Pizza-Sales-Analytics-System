"""Reproducible EDA of a SQLite snapshot; no customer PII exported."""
import argparse
import sqlite3
from pathlib import Path
import pandas as pd

def run(db, output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(Path(db).resolve().as_uri() + "?mode=ro", uri=True) as con:
        df = pd.read_sql_query("""
        SELECT d.order_details_id,d.order_id,o.order_date,o.order_time,o.status,
        p.price,d.quantity,t.pizza_type_id,t.pizza_name,t.pizza_category,p.size
        FROM order_details d LEFT JOIN orders o ON d.order_id=o.order_id
        LEFT JOIN pizzas p ON d.pizza_id=p.pizza_id
        LEFT JOIN pizza_types t ON p.pizza_type_id=t.pizza_type_id
        """, con)
    df["order_date"] = pd.to_datetime(df.order_date, errors="coerce")
    for col in ["price", "quantity"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    invalid = df.isna().any(axis=1) | df.quantity.le(0) | df.price.lt(0) | df.order_details_id.duplicated(keep=False)
    pd.DataFrame({"missing":df.isna().sum()}).to_csv(output/"missing_values.csv")
    pd.DataFrame({"rows":[len(df)],"invalid_rows":[int(invalid.sum())]}).to_csv(output/"quality.csv",index=False)
    clean = df.loc[~invalid & df.status.eq("Completed")].copy()
    clean["revenue"] = clean.price * clean.quantity
    clean["month"] = clean.order_date.dt.to_period("M")
    monthly = clean.groupby("month").agg(revenue=("revenue","sum"),orders=("order_id","nunique"),units=("quantity","sum"))
    if not monthly.empty:
        monthly = monthly.reindex(pd.period_range(monthly.index.min(),monthly.index.max(),freq="M"),fill_value=0)
    monthly["mom_pct"] = monthly.revenue.pct_change(fill_method=None).mul(100).where(monthly.revenue.shift().ne(0))
    monthly["cumulative_revenue"] = monthly.revenue.cumsum()
    monthly.to_csv(output/"monthly.csv",index_label="month")
    products = clean.groupby(["pizza_type_id","pizza_name"]).agg(revenue=("revenue","sum"),units=("quantity","sum")).sort_values("revenue",ascending=False)
    products["cumulative_share_pct"] = products.revenue.cumsum()/products.revenue.sum()*100 if products.revenue.sum() else 0
    products.to_csv(output/"products.csv")
    clean.groupby("pizza_category").revenue.sum().to_csv(output/"categories.csv")
    orders = clean.order_id.nunique()
    pd.DataFrame([{"gross_sales":clean.revenue.sum(),"orders":orders,"units":clean.quantity.sum(),"aov":clean.revenue.sum()/orders if orders else 0}]).to_csv(output/"kpis.csv",index=False)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--db",default="db.sqlite3")
    parser.add_argument("--output",default="analysis_output")
    args = parser.parse_args()
    run(args.db,args.output)
