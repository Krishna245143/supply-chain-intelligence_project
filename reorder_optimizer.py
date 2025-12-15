import pandas as pd
import numpy as np
from scipy import stats
import yaml

with open('config/config.yaml', 'r') as f:
    config = yaml.safe_load(f)


class ReorderOptimizer:
    def __init__(self):
        self.service_level = 0.95
        self.lead_time_buffer = 2
        self.min_order_qty = 10

    def optimize_reorder_for_product(self, product_id, inventory_df, orders_df, vendors_df):

        inv = inventory_df[inventory_df['product_id'] == product_id].sort_values('timestamp').iloc[-1]

        product_orders = orders_df[orders_df['product_id'] == product_id].copy()
        product_orders['timestamp'] = pd.to_datetime(product_orders['timestamp'])

        if product_orders.empty:
            avg_daily_demand = 2
            demand_std = 1
        else:
            daily = product_orders.groupby(product_orders['timestamp'].dt.date)['quantity'].sum()
            avg_daily_demand = max(daily.mean(), 1)
            demand_std = daily.std() if not np.isnan(daily.std()) else avg_daily_demand * 0.3

        lead_time = 7
        unit_cost = inv['unit_cost']

        z = stats.norm.ppf(self.service_level)
        reorder_point = int((avg_daily_demand * lead_time) + z * demand_std)

        current_qty = inv['quantity']
        should_reorder = current_qty <= reorder_point

        recommended_qty = max(
            self.min_order_qty,
            int(reorder_point - current_qty + avg_daily_demand * 5)
        ) if should_reorder else 0

        urgency = (
            'CRITICAL' if current_qty < avg_daily_demand * 2 else
            'HIGH' if current_qty < reorder_point else
            'LOW'
        )

        return {
            'product_id': product_id,
            'product_name': inv['product_name'],
            'warehouse': inv['warehouse'],
            'current_quantity': int(current_qty),
            'reorder_point': int(reorder_point),
            'recommended_order_quantity': int(recommended_qty),
            'avg_daily_demand': round(avg_daily_demand, 2),
            'lead_time_days': lead_time,
            'unit_cost': round(unit_cost, 2),
            'total_order_cost': round(recommended_qty * unit_cost, 2),
            'potential_savings': round(recommended_qty * unit_cost * 0.2, 2),
            'urgency': urgency,
            'should_reorder': should_reorder,
            'best_vendor': None
        }


def generate_reorder_recommendations(data_path):
    inventory_df = pd.read_parquet(f"{data_path}/inventory")
    orders_df = pd.read_parquet(f"{data_path}/orders")
    vendors_df = pd.read_parquet(f"{data_path}/vendors")

    optimizer = ReorderOptimizer()
    recs = []

    for pid in inventory_df['product_id'].unique():
        recs.append(
            optimizer.optimize_reorder_for_product(pid, inventory_df, orders_df, vendors_df)
        )

    return sorted(recs, key=lambda x: x['urgency'])
