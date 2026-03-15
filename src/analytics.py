"""Python analytics engine executing SQL and computing KPIs."""
import sqlite3
import pandas as pd
import numpy as np
from pathlib import Path

class EcommerceAnalytics:
    def __init__(self, db_path="data/ecommerce.db"):
        self.db_path = db_path

    def _query(self, sql):
        conn = sqlite3.connect(self.db_path)
        df = pd.read_sql_query(sql, conn)
        conn.close()
        return df

    def revenue_summary(self) -> dict:
        df = self._query("SELECT SUM(total_amount) as revenue, SUM(profit) as profit, COUNT(*) as orders FROM fact_orders")
        row = df.iloc[0]
        return {"total_revenue": round(float(row["revenue"]), 2),
                "total_profit": round(float(row["profit"]), 2),
                "total_orders": int(row["orders"]),
                "avg_order_value": round(float(row["revenue"]) / int(row["orders"]), 2)}

    def monthly_trends(self) -> pd.DataFrame:
        return self._query("""
            SELECT strftime('%Y-%m', order_date) AS month,
                   COUNT(*) AS orders, SUM(total_amount) AS revenue, SUM(profit) AS profit
            FROM fact_orders GROUP BY 1 ORDER BY 1""")

    def segment_analysis(self) -> pd.DataFrame:
        return self._query("""
            SELECT c.segment, COUNT(DISTINCT o.order_id) AS orders,
                   SUM(o.total_amount) AS revenue, AVG(o.total_amount) AS avg_order,
                   COUNT(DISTINCT c.customer_id) AS customers
            FROM fact_orders o JOIN dim_customers c ON o.customer_id = c.customer_id
            GROUP BY c.segment ORDER BY revenue DESC""")

    def top_products(self, limit=10) -> pd.DataFrame:
        return self._query(f"""
            SELECT p.product_name, p.category, SUM(oi.quantity) AS units,
                   SUM(oi.line_total) AS revenue, SUM(oi.profit) AS profit
            FROM fact_order_items oi JOIN dim_products p ON oi.product_id = p.product_id
            GROUP BY p.product_id ORDER BY revenue DESC LIMIT {limit}""")

    def rfm_segments(self) -> pd.DataFrame:
        df = self._query("""
            SELECT c.customer_id, c.customer_name, c.segment,
                   MAX(o.order_date) AS last_order, COUNT(DISTINCT o.order_id) AS frequency,
                   SUM(o.total_amount) AS monetary
            FROM dim_customers c JOIN fact_orders o ON c.customer_id = o.customer_id
            GROUP BY c.customer_id""")
        df["last_order"] = pd.to_datetime(df["last_order"])
        ref = df["last_order"].max()
        df["recency_days"] = (ref - df["last_order"]).dt.days
        for col, asc in [("recency_days", True), ("frequency", False), ("monetary", False)]:
            df[f"{col[0]}_score"] = pd.qcut(df[col], 5, labels=[1,2,3,4,5], duplicates="drop").astype(int)
            if asc: df[f"{col[0]}_score"] = 6 - df[f"{col[0]}_score"]
        return df

    def category_performance(self) -> pd.DataFrame:
        return self._query("""
            SELECT p.category, p.sub_category, SUM(oi.line_total) AS revenue,
                   SUM(oi.profit) AS profit, SUM(oi.quantity) AS units,
                   ROUND(SUM(oi.profit)*100.0/SUM(oi.line_total), 1) AS margin_pct
            FROM fact_order_items oi JOIN dim_products p ON oi.product_id = p.product_id
            GROUP BY p.category, p.sub_category ORDER BY revenue DESC""")
