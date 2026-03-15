"""Generate realistic e-commerce data for analytics."""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import sqlite3

def generate_ecommerce_data(n_customers=2000, n_orders=15000):
    np.random.seed(42)

    # Customers
    segments = np.random.choice(["Consumer", "Corporate", "Enterprise"], n_customers, p=[0.5, 0.3, 0.2])
    regions = np.random.choice(["East", "West", "Central", "South"], n_customers)
    customers = pd.DataFrame({
        "customer_id": range(1, n_customers + 1),
        "customer_name": [f"Customer_{i}" for i in range(1, n_customers + 1)],
        "segment": segments,
        "region": regions,
        "signup_date": [datetime(2023, 1, 1) + timedelta(days=np.random.randint(0, 700)) for _ in range(n_customers)],
    })

    # Products
    categories = {
        "Technology": ["Laptops", "Phones", "Accessories", "Software"],
        "Furniture": ["Chairs", "Desks", "Bookcases", "Storage"],
        "Office Supplies": ["Paper", "Pens", "Binders", "Labels"],
    }
    products = []
    pid = 1
    for cat, subs in categories.items():
        for sub in subs:
            for j in range(5):
                cost = np.random.uniform(10, 500)
                products.append({
                    "product_id": pid, "product_name": f"{sub}_{j+1}",
                    "category": cat, "sub_category": sub,
                    "unit_cost": round(cost, 2),
                    "unit_price": round(cost * np.random.uniform(1.2, 2.5), 2),
                })
                pid += 1
    products_df = pd.DataFrame(products)

    # Orders
    orders, items = [], []
    for i in range(n_orders):
        oid = f"ORD-{i+1:06d}"
        cid = np.random.randint(1, n_customers + 1)
        odate = datetime(2023, 6, 1) + timedelta(days=np.random.randint(0, 600))
        sdate = odate + timedelta(days=np.random.randint(1, 14))
        n_items = np.random.randint(1, 6)
        order_total, order_profit = 0, 0

        for _ in range(n_items):
            prod = products_df.sample(1).iloc[0]
            qty = np.random.randint(1, 10)
            disc = np.random.choice([0, 0.05, 0.1, 0.15, 0.2], p=[0.4, 0.2, 0.2, 0.1, 0.1])
            line = round(prod["unit_price"] * qty * (1 - disc), 2)
            profit = round((prod["unit_price"] - prod["unit_cost"]) * qty * (1 - disc), 2)
            items.append({"order_id": oid, "product_id": prod["product_id"],
                         "quantity": qty, "unit_price": prod["unit_price"],
                         "discount_pct": disc, "line_total": line, "profit": profit})
            order_total += line
            order_profit += profit

        orders.append({"order_id": oid, "customer_id": cid, "order_date": odate.date(),
                       "ship_date": sdate.date(),
                       "ship_mode": np.random.choice(["Standard", "Express", "Same-Day"]),
                       "total_amount": round(order_total, 2), "profit": round(order_profit, 2)})

    return customers, products_df, pd.DataFrame(orders), pd.DataFrame(items)

def save_to_sqlite(db_path="data/ecommerce.db"):
    customers, products, orders, items = generate_ecommerce_data()
    conn = sqlite3.connect(db_path)
    customers.to_sql("dim_customers", conn, if_exists="replace", index=False)
    products.to_sql("dim_products", conn, if_exists="replace", index=False)
    orders.to_sql("fact_orders", conn, if_exists="replace", index=False)
    items.to_sql("fact_order_items", conn, if_exists="replace", index=False)
    conn.close()
    print(f"Saved: {len(customers)} customers, {len(products)} products, {len(orders)} orders, {len(items)} items")

if __name__ == "__main__":
    save_to_sqlite()
