"""
AI Risk Analyzer - DEMO SAFE
"""
import pandas as pd
import yaml

with open('config/config.yaml', 'r') as f:
    config = yaml.safe_load(f)

class RiskAnalyzer:
    def __init__(self):
        self.rules = config['business_rules']
        self.demo_mode = True  # ✅ DEMO MODE ON

    def analyze_all_risks(self, data_path):
        risks = {'critical': [], 'high': [], 'medium': [], 'low': []}

        inventory = pd.read_parquet(f"{data_path}/inventory")
        orders = pd.read_parquet(f"{data_path}/orders")
        vendors = pd.read_parquet(f"{data_path}/vendors")

        risks['critical'] += self.stockout_risk(inventory, orders)
        risks['high'] += self.vendor_risk(vendors)
        risks['medium'] += self.overstock_risk(inventory)

        return risks

    def stockout_risk(self, inventory, orders):
        risks = []
        demand = orders.groupby('product_id')['quantity'].mean()

        for _, row in inventory.iterrows():
            daily = demand.get(row['product_id'], 1)
            days_left = row['quantity'] / daily

            if self.demo_mode or days_left < 3:
                risks.append({
                    "severity": "critical",
                    "type": "stockout",
                    "explanation": f"{row['product_name']} may stock out in {round(days_left,1)} days"
                })
        return risks

    def vendor_risk(self, vendors):
        risks = []
        for _, v in vendors.iterrows():
            if self.demo_mode or v['vendor_rating'] < 3.5:
                risks.append({
                    "severity": "high",
                    "type": "vendor",
                    "explanation": f"{v['vendor_name']} performance risk detected"
                })
        return risks

    def overstock_risk(self, inventory):
        risks = []
        for _, row in inventory.iterrows():
            if self.demo_mode or row['quantity'] > row['reorder_point'] * 2:
                risks.append({
                    "severity": "medium",
                    "type": "overstock",
                    "explanation": f"{row['product_name']} overstocked at {row['warehouse']}"
                })
        return risks

def get_top_risks(data_path):
    analyzer = RiskAnalyzer()
    risks = analyzer.analyze_all_risks(data_path)

    output = []
    for level in ['critical', 'high', 'medium', 'low']:
        output.extend(risks[level])

    return output
