import pandas as pd
import numpy as np
import os
from datetime import datetime, timedelta
import random

os.makedirs("data/processed", exist_ok=True)

now = datetime.now()

# ---- INVENTORY DATA (5 PRODUCTS) ----
inventory = []
for pid in range(1, 6):
    inventory.append({
        "product_id": pid,
        "product_name": f"Product {pid}",
        "quantity": random.randint(0, 200),
        "warehouse": "WH1",
        "unit_cost": random.randint(50, 500),
        "timestamp": now,
        "reorder_point": random.randint(30, 80),
        "stock_status": "low" if random.random() < 0.3 else "normal"
    })

pd.DataFrame(inventory).to_parquet("data/processed/inventory")

# ---- ORDERS (90 DAYS HISTORY) ----
orders_list = []
for pid in range(1, 6):
    for day in range(90):
        date = now - timedelta(days=day)
        orders_list.append({
            "product_id": pid,
            "quantity": random.randint(5, 40),
            "timestamp": date
        })

pd.DataFrame(orders_list).to_parquet("data/processed/orders")

# ---- VENDORS (3 VENDORS) ----
vendors = []
for vid in range(1, 4):
    vendors.append({
        "vendor_id": vid,
        "vendor_name": f"Vendor {vid}",
        "vendor_rating": random.uniform(2.5, 5.0),
        "on_time_delivery_rate": random.uniform(0.5, 0.99),
        "avg_lead_time_days": random.randint(3, 14),
        "defect_rate": random.uniform(0.01, 0.1),
        "cost_variance": random.uniform(-0.1, 0.1),
        "timestamp": now
    })

pd.DataFrame(vendors).to_parquet("data/processed/vendors")

# ---- LOGISTICS (DELAY RISKS) ----
logistics = []
for i in range(10):
    logistics.append({
        "shipment_id": f"S{i}",
        "origin": "Mumbai",
        "destination": "Hyderabad",
        "delay_hours": random.randint(0, 120),
        "estimated_cost_impact": random.randint(1000, 10000),
        "timestamp": now - timedelta(hours=i * 6),
        "carrier": "BlueDart"
    })

pd.DataFrame(logistics).to_parquet("data/processed/logistics")

print("✔ Full realistic sample data generated!")
