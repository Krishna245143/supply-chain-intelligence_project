"""
Interactive Dashboard - Supply Chain Intelligence (FINAL STABLE VERSION)
"""

# ================== IMPORTS ==================
import dash
from dash import dcc, html, Input, Output
import dash_bootstrap_components as dbc
import plotly.express as px
import plotly.graph_objs as go
import pandas as pd
import yaml
import os
import sys

# ================== PATH SETUP ==================
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(ROOT)

from ml_models.demand_forecaster import generate_forecasts_for_all_products
from ai_agent.risk_analyzer import get_top_risks
from optimization.reorder_optimizer import generate_reorder_recommendations

# ================== CONFIG ==================
with open(os.path.join(ROOT, "config/config.yaml")) as f:
    config = yaml.safe_load(f)

DATA_PATH = config["database"]["path"]

# ================== SAFE LOADERS ==================
def load_parquet_safe(name):
    path = os.path.join(DATA_PATH, f"{name}.parquet")
    if not os.path.exists(path):
        return pd.DataFrame()
    return pd.read_parquet(path)

def latest(df, keys):
    if df.empty:
        return df
    if "timestamp" in df.columns:
        return df.sort_values("timestamp").groupby(keys).last().reset_index()
    return df.groupby(keys).last().reset_index()

# ================== DASH APP ==================
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])
app.title = "Supply Chain Intelligence"

# ================== LAYOUT ==================
app.layout = dbc.Container(fluid=True, children=[

    html.H1("🎯 AI-Powered Supply Chain Intelligence", className="text-center mt-3"),
    html.H6("Analytics | ML Forecasting | AI Risk Detection | Optimization",
            className="text-center text-muted mb-4"),

    # -------- KPIs --------
    dbc.Row([
        dbc.Col(dbc.Card(dbc.CardBody([
            html.H6("Total Inventory Value"),
            html.H3(id="kpi-inventory", className="text-primary")
        ])), width=3),

        dbc.Col(dbc.Card(dbc.CardBody([
            html.H6("Critical Risks"),
            html.H3(id="kpi-risks", className="text-danger")
        ])), width=3),

        dbc.Col(dbc.Card(dbc.CardBody([
            html.H6("Potential Savings"),
            html.H3(id="kpi-savings", className="text-success")
        ])), width=3),

        dbc.Col(dbc.Card(dbc.CardBody([
            html.H6("Active Orders (24h)"),
            html.H3(id="kpi-orders", className="text-info")
        ])), width=3),
    ], className="mb-4"),

    # -------- TABS --------
    dbc.Tabs([

        # ===== OVERVIEW =====
        dbc.Tab(label="📊 Overview", children=[
            dbc.Row([
                dbc.Col(dcc.Graph(id="inv-warehouse"), width=6),
                dbc.Col(dcc.Graph(id="order-trend"), width=6),
            ]),
            dbc.Row([
                dbc.Col(dcc.Graph(id="stock-pie"), width=6),
                dbc.Col(dcc.Graph(id="vendor-bar"), width=6),
            ]),
        ]),

        # ===== RISKS =====
        dbc.Tab(label="🤖 AI Risk Analysis", children=[
            html.Div(id="risk-cards", className="p-3")
        ]),

        # ===== FORECAST =====
        dbc.Tab(label="🔮 ML Forecasting", children=[
            dcc.Dropdown(id="product-dd", placeholder="Select product"),
            dcc.Graph(id="forecast-chart")
        ]),

        # ===== OPTIMIZATION =====
        dbc.Tab(label="⚙️ Optimization", children=[
            html.Div(id="reorder-cards", className="p-3")
        ]),
    ]),

    dcc.Interval(id="refresh", interval=30_000, n_intervals=0)
])

# ================== KPI CALLBACK ==================
@app.callback(
    Output("kpi-inventory", "children"),
    Output("kpi-risks", "children"),
    Output("kpi-savings", "children"),
    Output("kpi-orders", "children"),
    Input("refresh", "n_intervals")
)
def update_kpis(_):
    inv = latest(load_parquet_safe("inventory"), ["product_id"])
    total_value = (inv["quantity"] * inv["unit_cost"]).sum() if not inv.empty else 0

    risks = get_top_risks(DATA_PATH)
    critical = len([r for r in risks if r["severity"] == "critical"])

    recs = generate_reorder_recommendations(DATA_PATH)
    savings = sum(r["potential_savings"] for r in recs) if recs else 0

    orders = load_parquet_safe("orders")
    if not orders.empty:
        orders["timestamp"] = pd.to_datetime(orders["timestamp"])
        active = len(orders[orders["timestamp"] > pd.Timestamp.now() - pd.Timedelta(days=1)])
    else:
        active = 0

    return f"₹{total_value:,.0f}", str(critical), f"₹{savings:,.0f}", str(active)

# ================== INVENTORY BAR ==================
@app.callback(Output("inv-warehouse", "figure"), Input("refresh", "n_intervals"))
def inventory_bar(_):
    inv = latest(load_parquet_safe("inventory"), ["warehouse", "product_id"])
    if inv.empty:
        return go.Figure().add_annotation(text="No inventory data", showarrow=False)

    inv["value"] = inv["quantity"] * inv["unit_cost"]
    df = inv.groupby("warehouse")["value"].sum().reset_index()

    return px.bar(df, x="warehouse", y="value", title="Inventory Value by Warehouse")

# ================== ORDER TREND ==================
@app.callback(Output("order-trend", "figure"), Input("refresh", "n_intervals"))
def order_trend(_):
    orders = load_parquet_safe("orders")
    if orders.empty or "total_amount" not in orders.columns:
        return go.Figure().add_annotation(text="No order data", showarrow=False)

    orders["timestamp"] = pd.to_datetime(orders["timestamp"])
    orders["date"] = orders["timestamp"].dt.date

    df = orders.groupby("date")["total_amount"].sum().reset_index()
    return px.line(df, x="date", y="total_amount", title="Daily Revenue Trend")

# ================== STOCK PIE ==================
@app.callback(Output("stock-pie", "figure"), Input("refresh", "n_intervals"))
def stock_pie(_):
    inv = latest(load_parquet_safe("inventory"), ["product_id"])
    if inv.empty:
        return go.Figure().add_annotation(text="No inventory data", showarrow=False)

    inv["stock_status"] = inv.get("stock_status", pd.cut(
        inv["quantity"],
        bins=[-1, 10, 50, 200, 10_000],
        labels=["out", "low", "normal", "overstock"]
    ))

    counts = inv["stock_status"].fillna("normal").value_counts().reset_index()
    counts.columns = ["status", "count"]

    if len(counts) == 1:
        counts.loc[len(counts)] = ["normal", 0]

    fig = px.pie(counts, names="status", values="count", title="Stock Status Distribution")
    fig.update_traces(textinfo="percent+label")
    return fig

# ================== VENDOR BAR ==================
@app.callback(Output("vendor-bar", "figure"), Input("refresh", "n_intervals"))
def vendor_bar(_):
    vendors = latest(load_parquet_safe("vendors"), ["vendor_id"])
    if vendors.empty:
        return go.Figure().add_annotation(text="No vendor data", showarrow=False)

    top = vendors.nlargest(10, "vendor_rating")
    return px.bar(
        top,
        x="vendor_name",
        y="vendor_rating",
        title="Top Vendor Ratings",
        hover_data={"vendor_name": False}
    )

# ================== RISKS ==================
@app.callback(Output("risk-cards", "children"), Input("refresh", "n_intervals"))
def risk_cards(_):
    risks = get_top_risks(DATA_PATH)
    if not risks:
        return dbc.Alert("No critical risks detected", color="success")

    return [
        dbc.Alert(r["explanation"],
                  color="danger" if r["severity"] == "critical" else "warning")
        for r in risks[:10]
    ]

# ================== PRODUCT DROPDOWN ==================
@app.callback(Output("product-dd", "options"), Input("refresh", "n_intervals"))
def product_dd(_):
    inv = load_parquet_safe("inventory")[["product_id", "product_name"]]
    inv = inv.drop_duplicates("product_id")
    return [{"label": row.product_name, "value": row.product_id} for row in inv.itertuples()]

# ================== FORECAST ==================
@app.callback(
    Output("forecast-chart", "figure"),
    Input("product-dd", "value"),
    Input("refresh", "n_intervals")
)
def forecast(pid, _):
    if not pid:
        return go.Figure().add_annotation(text="Select a product", showarrow=False)

    forecasts = generate_forecasts_for_all_products(DATA_PATH)
    if pid not in forecasts:
        return go.Figure().add_annotation(text="Insufficient data", showarrow=False)

    data = forecasts[pid]["forecast"]
    return px.line(x=range(1, len(data) + 1), y=data,
                   title=f"30-Day Demand Forecast")

# ================== OPTIMIZATION ==================
@app.callback(Output("reorder-cards", "children"), Input("refresh", "n_intervals"))
def reorder_cards(_):
    recs = generate_reorder_recommendations(DATA_PATH)
    if not recs:
        return dbc.Alert("No reorder needed", color="success")

    return [
        dbc.Card(dbc.CardBody([
            html.B(r["product_name"]),
            html.P(f"Order Qty: {r['recommended_order_quantity']}"),
            html.P(f"Savings: ₹{r['potential_savings']:,.0f}")
        ]), className="mb-2")
        for r in recs[:5]
    ]

# ================== RUN ==================
if __name__ == "__main__":
    print("🚀 Dashboard running at http://127.0.0.1:8050")
    app.run_server(debug=True)
