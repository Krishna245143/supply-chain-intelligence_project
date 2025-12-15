import pandas as pd
import numpy as np
import os
from datetime import datetime, timedelta

os.makedirs("data/processed", exist_ok=True)

# ---------------- INVENTORY ----------------
inventory = []
for pid in range(1, 6):
    inventory.append({
        "product_id": pid,
        "product_name": f"Product {pid}",
        "quantity": np.random.randint(20, 80),   # some low, some risky
        "warehouse": "WH1",
        "unit_cost": np.random.randint(100, 500),
        "reorder_point": 50,
        "timestamp": datetime.now()
    })

pd.DataFrame(inventory).to_parquet("data/processed/inventory")

# ---------------- ORDERS (90 DAYS) ----------------
orders = []
start_date = datetime.now() - timedelta(days=90)

for pid in range(1, 6):
    for i in range(90):
        orders.append({
            "product_id": pid,
            "quantity": np.random.randint(5, 20),
            "timestamp": start_date + timedelta(days=i)
        })

pd.DataFrame(orders).to_parquet("data/processed/orders")

# ---------------- VENDORS ----------------
vendors = []
for vid in range(1, 6):
    vendors.append({
        "vendor_id": vid,
        "vendor_name": f"Vendor {vid}",
        "vendor_rating": round(np.random.uniform(2.5, 4.5), 2),
        "on_time_delivery_rate": round(np.random.uniform(0.7, 0.95), 2),
        "defect_rate": round(np.random.uniform(0.02, 0.12), 3),
        "timestamp": datetime.now()
    })

pd.DataFrame(vendors).to_parquet("data/processed/vendors")

print("✅ DEMO DATA GENERATED (ML + OPT READY)")
