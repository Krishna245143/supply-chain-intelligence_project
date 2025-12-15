💎 AI-Powered Supply Chain Intelligence System

A production-style supply chain analytics platform that combines
data processing, ML demand forecasting, AI-driven risk analysis, and optimization, presented through an interactive dashboard.

🚀 What This Project Does

This system helps answer real business questions:

Which products are at risk of stockout?

Where is capital locked due to overstock?

Which vendors are underperforming?

How much should we reorder and when?

What will future demand look like?

All answers are generated automatically and visualized in real time.

🏗️ System Components
1️⃣ Data Simulation

Generates realistic inventory, orders, vendors, and logistics data

90 days of historical demand

Multiple products and vendors

Delay and risk scenarios included

📁 full_sample_data.py

2️⃣ ML Demand Forecasting

Time-series demand forecasting per product

Uses:

LSTM when enough data exists

Statistical baseline fallback otherwise

Predicts 30-day future demand

📁 demand_forecaster.py

3️⃣ AI Risk Analyzer

Automatically detects:

Stockout risks

Vendor performance risks

Shipment delay risks

Overstock situations

Each risk includes:

Severity (Critical / High / Medium / Low)

Natural-language explanation

📁 risk_analyzer.py

4️⃣ Reorder Optimization Engine

Calculates:

Economic Order Quantity (EOQ)

Reorder points with safety stock

Selects best vendor using multi-metric scoring

Estimates financial savings

📁 reorder_optimizer.py

5️⃣ Interactive Dashboard

Built using Dash + Plotly:

Tabs:

📊 Overview (KPIs, inventory, vendors)

🤖 AI Risk Analysis

🔮 ML Forecasting

⚙️ Optimization Recommendations

Auto-refreshes every 30 seconds.

📁 app.py

🛠️ Tech Stack

Python

Pandas, NumPy

TensorFlow (LSTM)

SciPy, PuLP (Optimization)

Dash, Plotly

YAML configuration