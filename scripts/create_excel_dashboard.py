"""
Excel Dashboard Creator with Charts and Pivot Tables
Creates Excel file with pre-built visualizations and interactive dashboards
"""

import pandas as pd
import numpy as np
from datetime import datetime
import os
from openpyxl import Workbook, load_workbook
from openpyxl.chart import LineChart, BarChart, PieChart, Reference
from openpyxl.chart.series import DataPoint
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils.dataframe import dataframe_to_rows


def create_excel_with_charts():
    """
    Create Excel file with charts and formatted dashboards
    """
    print("🎨 Creating Excel file with charts and dashboards...")

    # Read the CSV data
    csv_path = "data/raw/online_retail.csv"
    excel_path = "data/processed/online_retail_dashboard.xlsx"

    print(f"📖 Reading data from {csv_path}...")
    df = pd.read_csv(csv_path, encoding="unicode_escape")

    # Data cleaning and preprocessing
    print("🧹 Cleaning data...")
    df_clean = df.dropna(subset=["CustomerID"]).copy()
    df_clean["InvoiceDate"] = pd.to_datetime(df_clean["InvoiceDate"])
    df_clean["TotalAmount"] = df_clean["Quantity"] * df_clean["UnitPrice"]
    df_clean["YearMonth"] = df_clean["InvoiceDate"].dt.to_period("M")
    df_clean["Country"] = df_clean["Country"].str.strip()

    # Filter positive quantities
    df_sales = df_clean[df_clean["Quantity"] > 0]

    print(f"✅ Data cleaned: {len(df_sales):,} sales records")

    # Create workbook
    wb = Workbook()

    # Define styles
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(
        start_color="4CAF50", end_color="4CAF50", fill_type="solid"
    )
    title_font = Font(bold=True, size=14)

    # Sheet 1: Executive Dashboard
    print("📊 Creating Executive Dashboard with charts...")
    ws_dashboard = wb.active
    ws_dashboard.title = "Executive Dashboard"

    # Key metrics
    total_revenue = df_sales["TotalAmount"].sum()
    total_customers = df_sales["CustomerID"].nunique()
    total_orders = df_sales["InvoiceNo"].nunique()
    avg_order_value = df_sales.groupby("InvoiceNo")["TotalAmount"].sum().mean()

    # Dashboard headers and values
    dashboard_data = [
        ["Key Performance Indicators", ""],
        ["Metric", "Value"],
        ["Total Revenue", f"${total_revenue:,.2f}"],
        ["Total Customers", f"{total_customers:,}"],
        ["Total Orders", f"{total_orders:,}"],
        ["Average Order Value", f"${avg_order_value:.2f}"],
        ["", ""],
        ["Monthly Revenue Trend", ""],
    ]

    # Write dashboard data
    for row_idx, row_data in enumerate(dashboard_data, 1):
        for col_idx, value in enumerate(row_data, 1):
            cell = ws_dashboard.cell(row=row_idx, column=col_idx, value=value)
            if row_idx == 1 or row_idx == 8:  # Headers
                cell.font = title_font
            elif row_idx == 2:  # Column headers
                cell.font = header_font
                cell.fill = header_fill

    # Monthly trend data for chart
    monthly_data = df_sales.groupby("YearMonth")["TotalAmount"].sum().reset_index()
    monthly_data["YearMonth_Str"] = monthly_data["YearMonth"].astype(str)

    # Write monthly data starting from row 10
    start_row = 10
    ws_dashboard.cell(row=start_row, column=1, value="Month")
    ws_dashboard.cell(row=start_row, column=2, value="Revenue")

    for idx, (_, row) in enumerate(monthly_data.iterrows(), start_row + 1):
        ws_dashboard.cell(row=idx, column=1, value=row["YearMonth_Str"])
        ws_dashboard.cell(row=idx, column=2, value=row["TotalAmount"])

    # Create line chart for monthly trend
    chart = LineChart()
    chart.title = "Monthly Revenue Trend"
    chart.style = 10
    chart.x_axis.title = "Month"
    chart.y_axis.title = "Revenue ($)"

    data = Reference(
        ws_dashboard,
        min_col=2,
        min_row=start_row,
        max_row=start_row + len(monthly_data),
        max_col=2,
    )
    cats = Reference(
        ws_dashboard,
        min_col=1,
        min_row=start_row + 1,
        max_row=start_row + len(monthly_data),
    )

    chart.add_data(data, titles_from_data=True)
    chart.set_categories(cats)
    ws_dashboard.add_chart(chart, "D2")

    # Sheet 2: Country Performance with Bar Chart
    print("🌍 Creating Country Analysis with charts...")
    ws_country = wb.create_sheet(title="Country Analysis")

    # Country analysis data
    country_data = (
        df_sales.groupby("Country")
        .agg({"TotalAmount": "sum", "CustomerID": "nunique", "InvoiceNo": "nunique"})
        .round(2)
        .reset_index()
    )
    country_data = country_data.sort_values("TotalAmount", ascending=False).head(10)

    # Write country data
    headers = ["Country", "Total Revenue", "Customers", "Orders"]
    for col_idx, header in enumerate(headers, 1):
        cell = ws_country.cell(row=1, column=col_idx, value=header)
        cell.font = header_font
        cell.fill = header_fill

    for row_idx, (_, row) in enumerate(country_data.iterrows(), 2):
        ws_country.cell(row=row_idx, column=1, value=row["Country"])
        ws_country.cell(row=row_idx, column=2, value=row["TotalAmount"])
        ws_country.cell(row=row_idx, column=3, value=row["CustomerID"])
        ws_country.cell(row=row_idx, column=4, value=row["InvoiceNo"])

    # Create bar chart for countries
    bar_chart = BarChart()
    bar_chart.title = "Top 10 Countries by Revenue"
    bar_chart.style = 10
    bar_chart.x_axis.title = "Country"
    bar_chart.y_axis.title = "Revenue ($)"

    data = Reference(
        ws_country, min_col=2, min_row=1, max_row=len(country_data) + 1, max_col=2
    )
    cats = Reference(ws_country, min_col=1, min_row=2, max_row=len(country_data) + 1)

    bar_chart.add_data(data, titles_from_data=True)
    bar_chart.set_categories(cats)
    ws_country.add_chart(bar_chart, "F2")

    # Sheet 3: Customer Segmentation with Pie Chart
    print("🎯 Creating Customer Segmentation with charts...")
    ws_customer = wb.create_sheet(title="Customer Segmentation")

    # RFM analysis
    analysis_date = df_sales["InvoiceDate"].max()
    rfm_data = (
        df_sales.groupby("CustomerID")
        .agg(
            {
                "InvoiceDate": lambda x: (analysis_date - x.max()).days,
                "InvoiceNo": "nunique",
                "TotalAmount": "sum",
            }
        )
        .reset_index()
    )
    rfm_data.columns = ["CustomerID", "Recency", "Frequency", "Monetary"]

    # Simple segmentation
    rfm_data["Value_Segment"] = pd.qcut(
        rfm_data["Monetary"],
        q=4,
        labels=["Low Value", "Medium Value", "High Value", "VIP"],
    )

    segment_counts = rfm_data["Value_Segment"].value_counts().reset_index()
    segment_counts.columns = ["Segment", "Count"]

    # Write segment data
    headers = ["Customer Segment", "Count", "Percentage"]
    for col_idx, header in enumerate(headers, 1):
        cell = ws_customer.cell(row=1, column=col_idx, value=header)
        cell.font = header_font
        cell.fill = header_fill

    total_customers = segment_counts["Count"].sum()
    for row_idx, (_, row) in enumerate(segment_counts.iterrows(), 2):
        ws_customer.cell(row=row_idx, column=1, value=row["Segment"])
        ws_customer.cell(row=row_idx, column=2, value=row["Count"])
        ws_customer.cell(
            row=row_idx, column=3, value=f"{row['Count']/total_customers*100:.1f}%"
        )

    # Create pie chart for customer segments
    pie_chart = PieChart()
    pie_chart.title = "Customer Segmentation by Value"

    data = Reference(
        ws_customer, min_col=2, min_row=1, max_row=len(segment_counts) + 1, max_col=2
    )
    cats = Reference(ws_customer, min_col=1, min_row=2, max_row=len(segment_counts) + 1)

    pie_chart.add_data(data, titles_from_data=True)
    pie_chart.set_categories(cats)
    ws_customer.add_chart(pie_chart, "E2")

    # Sheet 4: Product Performance
    print("🛍️ Creating Product Performance analysis...")
    ws_product = wb.create_sheet(title="Product Performance")

    # Top products
    product_data = (
        df_sales.groupby(["StockCode", "Description"])
        .agg({"TotalAmount": "sum", "Quantity": "sum", "CustomerID": "nunique"})
        .round(2)
        .reset_index()
    )
    product_data = product_data.sort_values("TotalAmount", ascending=False).head(15)

    # Write product data
    headers = ["Stock Code", "Description", "Revenue", "Quantity", "Customers"]
    for col_idx, header in enumerate(headers, 1):
        cell = ws_product.cell(row=1, column=col_idx, value=header)
        cell.font = header_font
        cell.fill = header_fill

    for row_idx, (_, row) in enumerate(product_data.iterrows(), 2):
        ws_product.cell(row=row_idx, column=1, value=row["StockCode"])
        ws_product.cell(
            row=row_idx, column=2, value=str(row["Description"])[:30]
        )  # Truncate long descriptions
        ws_product.cell(row=row_idx, column=3, value=row["TotalAmount"])
        ws_product.cell(row=row_idx, column=4, value=row["Quantity"])
        ws_product.cell(row=row_idx, column=5, value=row["CustomerID"])

    # Sheet 5: Raw Data Sample
    print("📋 Creating Raw Data sample...")
    ws_raw = wb.create_sheet(title="Raw Data Sample")

    # Sample data
    sample_data = df_sales.head(1000)[
        [
            "InvoiceNo",
            "StockCode",
            "Description",
            "Quantity",
            "InvoiceDate",
            "UnitPrice",
            "CustomerID",
            "Country",
            "TotalAmount",
        ]
    ]

    # Write sample data
    for r in dataframe_to_rows(sample_data, index=False, header=True):
        ws_raw.append(r)

    # Format headers
    for cell in ws_raw[1]:
        cell.font = header_font
        cell.fill = header_fill

    # Auto-adjust column widths for all sheets
    for ws in wb.worksheets:
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 30)
            ws.column_dimensions[column_letter].width = adjusted_width

    # Save workbook
    wb.save(excel_path)
    print(f"✅ Excel dashboard created successfully: {excel_path}")

    return excel_path


if __name__ == "__main__":
    try:
        excel_file = create_excel_with_charts()
        print(f"\n🎉 Dashboard complete! Open {excel_file} in Excel.")
        print("\n📊 Available dashboards with charts:")
        print("1. Executive Dashboard - KPIs with Monthly Trend Line Chart")
        print("2. Country Analysis - Top Countries with Bar Chart")
        print("3. Customer Segmentation - Value Segments with Pie Chart")
        print("4. Product Performance - Top Products Analysis")
        print("5. Raw Data Sample - Sample data for further analysis")

        print("\n✨ Features:")
        print("✅ Interactive charts and visualizations")
        print("✅ Formatted headers and styling")
        print("✅ Auto-adjusted column widths")
        print("✅ Ready for presentation and analysis")

    except Exception as e:
        print(f"❌ Error creating dashboard: {e}")
        import traceback

        traceback.print_exc()
