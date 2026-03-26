
import pandas as pd
import json
import os
import numpy as np

def main():
    print("=" * 60)
    print("STEP 5: BUILDING ANALYTICS DASHBOARD")
    print("=" * 60)

    monthly = pd.read_csv("output/monthly_revenue.csv")
    monthly = monthly.dropna(subset=["Year", "Month"])
    monthly["Period"] = monthly["Year"].astype(int).astype(str) + "-" + monthly["Month"].astype(int).astype(str).str.zfill(2)

    country = pd.read_csv("output/country_revenue.csv")
    top10_countries = country.head(10)

    products = pd.read_csv("output/top_products.csv")
    top10_products = products.head(10)

    rfm = pd.read_csv("output/rfm_analysis.csv")
    segments = rfm.groupby("Segment").agg(
        CustomerCount=("Segment", "count"),
        AvgSpend=("Monetary", "mean")
    ).reset_index()

    total_revenue = f"{monthly['MonthlyRevenue'].sum():,.0f}"
    unique_customers = f"{rfm['Customer ID'].nunique():,}"
    total_orders = f"{monthly['TotalOrders'].sum():,}"
    avg_value = f"{rfm['Monetary'].mean():,.2f}"

    revenue_labels = json.dumps([str(x) for x in monthly["Period"].values])
    revenue_data = json.dumps([float(x) for x in monthly["MonthlyRevenue"].values])

    country_labels = json.dumps([str(x) for x in top10_countries["Country"].values])
    country_data = json.dumps([float(x) for x in top10_countries["TotalRevenue"].values])

    segment_labels = json.dumps([str(x) for x in segments["Segment"].values])
    segment_data = json.dumps([int(x) for x in segments["CustomerCount"].values])

    product_labels = json.dumps([str(x) for x in top10_products["Description"].values])
    product_data = json.dumps([float(x) for x in top10_products["ProductRevenue"].values])

    country_rows = ""
    for _, r in top10_countries.iterrows():
        country_rows += f'<tr><td>{r["Country"]}</td><td>{r["TotalRevenue"]:,.2f}</td><td>{r["UniqueCustomers"]}</td><td>{r["TotalOrders"]}</td></tr>'

    segment_rows = ""
    for _, r in segments.iterrows():
        segment_rows += f'<tr><td>{r["Segment"]}</td><td>{r["CustomerCount"]}</td><td>{r["AvgSpend"]:,.2f}</td></tr>'

    html = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>E-Commerce Analytics Dashboard</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: 'Segoe UI', Arial, sans-serif; background: #0f172a; color: #e2e8f0; padding: 20px; }
        h1 { text-align: center; font-size: 28px; margin-bottom: 10px; color: #38bdf8; }
        .subtitle { text-align: center; color: #94a3b8; margin-bottom: 30px; font-size: 14px; }
        .kpi-row { display: grid; grid-template-columns: repeat(4, 1fr); gap: 15px; margin-bottom: 30px; }
        .kpi { background: #1e293b; border-radius: 12px; padding: 20px; text-align: center; border: 1px solid #334155; }
        .kpi .value { font-size: 32px; font-weight: bold; color: #38bdf8; }
        .kpi .label { font-size: 13px; color: #94a3b8; margin-top: 5px; }
        .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-bottom: 20px; }
        .card { background: #1e293b; border-radius: 12px; padding: 20px; border: 1px solid #334155; }
        .card h2 { font-size: 16px; color: #38bdf8; margin-bottom: 15px; }
        canvas { max-height: 300px; }
        table { width: 100%; border-collapse: collapse; font-size: 13px; }
        th { text-align: left; padding: 8px; border-bottom: 2px solid #334155; color: #38bdf8; }
        td { padding: 8px; border-bottom: 1px solid #1e293b; }
        tr:hover { background: #334155; }
        .footer { text-align: center; color: #475569; margin-top: 30px; font-size: 12px; }
    </style>
</head>
<body>
    <h1>E-Commerce Analytics Dashboard</h1>
    <p class="subtitle">Apache Spark Pipeline | Online Retail Dataset (2009-2010) | Built with PySpark</p>

    <div class="kpi-row">
        <div class="kpi"><div class="value">TOTAL_REVENUE</div><div class="label">Total Revenue (GBP)</div></div>
        <div class="kpi"><div class="value">UNIQUE_CUSTOMERS</div><div class="label">Unique Customers</div></div>
        <div class="kpi"><div class="value">TOTAL_ORDERS</div><div class="label">Total Orders</div></div>
        <div class="kpi"><div class="value">AVG_VALUE</div><div class="label">Avg Customer Value (GBP)</div></div>
    </div>

    <div class="grid">
        <div class="card"><h2>Monthly Revenue Trend</h2><canvas id="revenueChart"></canvas></div>
        <div class="card"><h2>Top 10 Countries by Revenue</h2><canvas id="countryChart"></canvas></div>
        <div class="card"><h2>Customer Segments</h2><canvas id="segmentChart"></canvas></div>
        <div class="card"><h2>Top 10 Products by Revenue</h2><canvas id="productChart"></canvas></div>
    </div>

    <div class="grid">
        <div class="card">
            <h2>Revenue by Country (Table)</h2>
            <table><tr><th>Country</th><th>Revenue</th><th>Customers</th><th>Orders</th></tr>COUNTRY_ROWS</table>
        </div>
        <div class="card">
            <h2>Segment Summary</h2>
            <table><tr><th>Segment</th><th>Customers</th><th>Avg Spend</th></tr>SEGMENT_ROWS</table>
        </div>
    </div>

    <p class="footer">Built by Harshith Madham | Apache Spark E-Commerce Analytics Pipeline</p>

    <script>
        const chartColors = ['#38bdf8','#818cf8','#34d399','#fbbf24','#f87171','#a78bfa','#fb923c','#2dd4bf','#e879f9','#facc15'];

        new Chart(document.getElementById('revenueChart'), {
            type: 'line',
            data: {
                labels: REVENUE_LABELS,
                datasets: [{
                    label: 'Revenue (GBP)',
                    data: REVENUE_DATA,
                    borderColor: '#38bdf8',
                    backgroundColor: 'rgba(56,189,248,0.1)',
                    fill: true,
                    tension: 0.3
                }]
            },
            options: { responsive: true, plugins: { legend: { labels: { color: '#94a3b8' } } }, scales: { x: { ticks: { color: '#94a3b8' } }, y: { ticks: { color: '#94a3b8' } } } }
        });

        new Chart(document.getElementById('countryChart'), {
            type: 'bar',
            data: {
                labels: COUNTRY_LABELS,
                datasets: [{
                    label: 'Revenue (GBP)',
                    data: COUNTRY_DATA,
                    backgroundColor: chartColors
                }]
            },
            options: { indexAxis: 'y', responsive: true, plugins: { legend: { display: false } }, scales: { x: { ticks: { color: '#94a3b8' } }, y: { ticks: { color: '#94a3b8' } } } }
        });

        new Chart(document.getElementById('segmentChart'), {
            type: 'doughnut',
            data: {
                labels: SEGMENT_LABELS,
                datasets: [{
                    data: SEGMENT_DATA,
                    backgroundColor: chartColors
                }]
            },
            options: { responsive: true, plugins: { legend: { position: 'right', labels: { color: '#94a3b8' } } } }
        });

        new Chart(document.getElementById('productChart'), {
            type: 'bar',
            data: {
                labels: PRODUCT_LABELS,
                datasets: [{
                    label: 'Revenue (GBP)',
                    data: PRODUCT_DATA,
                    backgroundColor: chartColors
                }]
            },
            options: { indexAxis: 'y', responsive: true, plugins: { legend: { display: false } }, scales: { x: { ticks: { color: '#94a3b8' } }, y: { ticks: { color: '#94a3b8', font: { size: 10 } } } } }
        });
    </script>
</body>
</html>"""

    html = html.replace("TOTAL_REVENUE", total_revenue)
    html = html.replace("UNIQUE_CUSTOMERS", unique_customers)
    html = html.replace("TOTAL_ORDERS", total_orders)
    html = html.replace("AVG_VALUE", avg_value)
    html = html.replace("REVENUE_LABELS", revenue_labels)
    html = html.replace("REVENUE_DATA", revenue_data)
    html = html.replace("COUNTRY_LABELS", country_labels)
    html = html.replace("COUNTRY_DATA", country_data)
    html = html.replace("SEGMENT_LABELS", segment_labels)
    html = html.replace("SEGMENT_DATA", segment_data)
    html = html.replace("PRODUCT_LABELS", product_labels)
    html = html.replace("PRODUCT_DATA", product_data)
    html = html.replace("COUNTRY_ROWS", country_rows)
    html = html.replace("SEGMENT_ROWS", segment_rows)

    output_path = "output/dashboard.html"
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)

    full_path = os.path.abspath(output_path)
    print(f"\nDashboard saved to: {full_path}")
    print(f"Open in browser: start {full_path}")

    print("\n" + "=" * 60)
    print("DASHBOARD BUILD COMPLETE")
    print("=" * 60)


if __name__ == "__main__":
    main()
