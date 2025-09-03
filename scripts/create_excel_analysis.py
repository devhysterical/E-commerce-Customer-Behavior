"""
Excel Export and Analysis Setup
Script to convert CSV data to Excel format with multiple sheets for analysis
"""

import pandas as pd
import numpy as np
from datetime import datetime
import os


def create_excel_analysis():
    """
    Convert CSV data to Excel with multiple analysis sheets
    """
    print("🔄 Starting Excel conversion and analysis setup...")

    # Read the CSV data
    csv_path = "data/raw/online_retail.csv"
    excel_path = "data/processed/online_retail_analysis.xlsx"

    print(f"📖 Reading data from {csv_path}...")
    df = pd.read_csv(csv_path, encoding="unicode_escape")

    # Data cleaning and preprocessing
    print("🧹 Cleaning data...")

    # Remove rows with missing CustomerID
    df_clean = df.dropna(subset=["CustomerID"])

    # Convert InvoiceDate to datetime
    df_clean["InvoiceDate"] = pd.to_datetime(df_clean["InvoiceDate"])

    # Add calculated columns
    df_clean["TotalAmount"] = df_clean["Quantity"] * df_clean["UnitPrice"]
    df_clean["Year"] = df_clean["InvoiceDate"].dt.year
    df_clean["Month"] = df_clean["InvoiceDate"].dt.month
    df_clean["YearMonth"] = df_clean["InvoiceDate"].dt.to_period("M")
    df_clean["DayOfWeek"] = df_clean["InvoiceDate"].dt.day_name()

    # Filter positive quantities (remove returns for main analysis)
    df_sales = df_clean[df_clean["Quantity"] > 0]

    print(
        f"✅ Data cleaned: {len(df_sales):,} sales records from {len(df_clean):,} total records"
    )

    # Create Excel writer
    with pd.ExcelWriter(excel_path, engine="xlsxwriter") as writer:
        workbook = writer.book

        # Define formats
        header_format = workbook.add_format(
            {
                "bold": True,
                "text_wrap": True,
                "valign": "top",
                "fg_color": "#4CAF50",
                "font_color": "white",
                "border": 1,
            }
        )

        number_format = workbook.add_format({"num_format": "#,##0"})
        currency_format = workbook.add_format({"num_format": "$#,##0.00"})
        percent_format = workbook.add_format({"num_format": "0.00%"})
        date_format = workbook.add_format({"num_format": "yyyy-mm-dd"})

        # Sheet 1: Raw Data (first 10,000 rows for Excel performance)
        print("📊 Creating Raw Data sheet...")
        df_sample = df_sales.head(10000).copy()
        df_sample.to_excel(writer, sheet_name="Raw Data", index=False)

        worksheet = writer.sheets["Raw Data"]
        for col_num, value in enumerate(df_sample.columns.values):
            worksheet.write(0, col_num, value, header_format)

        # Adjust column widths
        worksheet.set_column("A:A", 12)  # InvoiceNo
        worksheet.set_column("B:B", 15)  # StockCode
        worksheet.set_column("C:C", 30)  # Description
        worksheet.set_column("D:D", 10)  # Quantity
        worksheet.set_column("E:E", 18)  # InvoiceDate
        worksheet.set_column("F:F", 12)  # UnitPrice
        worksheet.set_column("G:G", 12)  # CustomerID
        worksheet.set_column("H:H", 12)  # Country
        worksheet.set_column("I:I", 15)  # TotalAmount

        # Sheet 2: Sales Summary
        print("📈 Creating Sales Summary sheet...")
        sales_summary = pd.DataFrame(
            {
                "Metric": [
                    "Total Sales Amount",
                    "Total Transactions",
                    "Unique Customers",
                    "Unique Products",
                    "Average Order Value",
                    "Average Items per Order",
                    "Date Range Start",
                    "Date Range End",
                    "Total Days",
                ],
                "Value": [
                    df_sales["TotalAmount"].sum(),
                    len(df_sales),
                    df_sales["CustomerID"].nunique(),
                    df_sales["StockCode"].nunique(),
                    df_sales.groupby("InvoiceNo")["TotalAmount"].sum().mean(),
                    df_sales.groupby("InvoiceNo")["Quantity"].sum().mean(),
                    df_sales["InvoiceDate"].min(),
                    df_sales["InvoiceDate"].max(),
                    (
                        df_sales["InvoiceDate"].max() - df_sales["InvoiceDate"].min()
                    ).days,
                ],
            }
        )

        sales_summary.to_excel(writer, sheet_name="Sales Summary", index=False)

        # Sheet 3: Monthly Sales Trend
        print("📅 Creating Monthly Trend sheet...")
        monthly_sales = (
            df_sales.groupby("YearMonth")
            .agg(
                {
                    "TotalAmount": "sum",
                    "InvoiceNo": "nunique",
                    "CustomerID": "nunique",
                    "Quantity": "sum",
                }
            )
            .reset_index()
        )

        monthly_sales.columns = [
            "YearMonth",
            "Total_Sales",
            "Orders",
            "Customers",
            "Items_Sold",
        ]
        monthly_sales["YearMonth"] = monthly_sales["YearMonth"].astype(str)
        monthly_sales.to_excel(writer, sheet_name="Monthly Trend", index=False)

        # Sheet 4: Customer Analysis
        print("👥 Creating Customer Analysis sheet...")
        customer_analysis = (
            df_sales.groupby("CustomerID")
            .agg(
                {
                    "TotalAmount": ["sum", "mean", "count"],
                    "InvoiceNo": "nunique",
                    "Quantity": "sum",
                    "InvoiceDate": ["min", "max"],
                }
            )
            .reset_index()
        )

        # Flatten column names
        customer_analysis.columns = [
            "CustomerID",
            "Total_Spent",
            "Avg_Order_Value",
            "Total_Orders",
            "Unique_Invoices",
            "Total_Items",
            "First_Purchase",
            "Last_Purchase",
        ]

        # Calculate customer lifetime (days)
        customer_analysis["Customer_Lifetime_Days"] = (
            customer_analysis["Last_Purchase"] - customer_analysis["First_Purchase"]
        ).dt.days

        # Sort by total spent
        customer_analysis = customer_analysis.sort_values(
            "Total_Spent", ascending=False
        )
        customer_analysis.to_excel(writer, sheet_name="Customer Analysis", index=False)

        # Sheet 5: Product Analysis
        print("🛍️ Creating Product Analysis sheet...")
        product_analysis = (
            df_sales.groupby(["StockCode", "Description"])
            .agg(
                {
                    "TotalAmount": "sum",
                    "Quantity": "sum",
                    "CustomerID": "nunique",
                    "UnitPrice": "mean",
                }
            )
            .reset_index()
        )

        product_analysis.columns = [
            "StockCode",
            "Description",
            "Total_Revenue",
            "Total_Quantity",
            "Unique_Customers",
            "Avg_Unit_Price",
        ]

        product_analysis = product_analysis.sort_values(
            "Total_Revenue", ascending=False
        )
        product_analysis.to_excel(writer, sheet_name="Product Analysis", index=False)

        # Sheet 6: Country Analysis
        print("🌍 Creating Country Analysis sheet...")
        country_analysis = (
            df_sales.groupby("Country")
            .agg(
                {
                    "TotalAmount": "sum",
                    "CustomerID": "nunique",
                    "InvoiceNo": "nunique",
                    "Quantity": "sum",
                }
            )
            .reset_index()
        )

        country_analysis.columns = [
            "Country",
            "Total_Sales",
            "Customers",
            "Orders",
            "Items_Sold",
        ]
        country_analysis = country_analysis.sort_values("Total_Sales", ascending=False)
        country_analysis.to_excel(writer, sheet_name="Country Analysis", index=False)

        # Sheet 7: RFM Analysis Data
        print("🎯 Creating RFM Analysis sheet...")

        # Calculate RFM metrics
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

        rfm_data.columns = ["CustomerID", "Recency_Days", "Frequency", "Monetary"]

        # Calculate RFM scores (1-5 scale)
        rfm_data["R_Score"] = pd.qcut(
            rfm_data["Recency_Days"], 5, labels=[5, 4, 3, 2, 1]
        )
        rfm_data["F_Score"] = pd.qcut(
            rfm_data["Frequency"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]
        )
        rfm_data["M_Score"] = pd.qcut(rfm_data["Monetary"], 5, labels=[1, 2, 3, 4, 5])

        rfm_data["RFM_Score"] = (
            rfm_data["R_Score"].astype(str)
            + rfm_data["F_Score"].astype(str)
            + rfm_data["M_Score"].astype(str)
        )

        # Add customer segments
        def get_customer_segment(row):
            score = row["RFM_Score"]
            if score in ["555", "554", "544", "545", "454", "455", "445"]:
                return "Champions"
            elif score in ["543", "444", "435", "355", "354", "345", "344", "335"]:
                return "Loyal Customers"
            elif score in ["512", "511", "422", "421", "412", "411", "311"]:
                return "Potential Loyalists"
            elif score in ["111", "211", "221", "311"]:
                return "New Customers"
            elif score in ["155", "254", "144", "214", "215", "115", "114"]:
                return "About to Sleep"
            elif score in [
                "124",
                "125",
                "134",
                "135",
                "143",
                "234",
                "235",
                "244",
                "245",
            ]:
                return "At Risk"
            else:
                return "Others"

        rfm_data["Customer_Segment"] = rfm_data.apply(get_customer_segment, axis=1)
        rfm_data.to_excel(writer, sheet_name="RFM Analysis", index=False)

        # Sheet 8: Instructions for Excel Analysis
        print("📝 Creating Analysis Instructions sheet...")
        instructions = pd.DataFrame(
            {
                "Analysis Type": [
                    "Pivot Tables",
                    "Charts & Graphs",
                    "Conditional Formatting",
                    "Data Validation",
                    "Formulas",
                    "Filters & Sorting",
                ],
                "Description": [
                    "Create pivot tables for sales by month, country, product",
                    "Line charts for trends, bar charts for comparisons, pie charts for distributions",
                    "Highlight top customers, low performing products, seasonal patterns",
                    "Create dropdowns for filtering data by country, product category",
                    "Calculate growth rates, percentages, running totals",
                    "Filter data by date ranges, customer segments, countries",
                ],
                "Suggested Analysis": [
                    "Monthly sales trends, Top 10 customers by revenue, Product performance",
                    "Sales trend over time, Revenue by country, Customer distribution",
                    "Top 20% customers (Pareto analysis), Seasonal sales patterns",
                    "Interactive dashboards with country/date filters",
                    "Month-over-month growth, Customer retention rate calculations",
                    "Analyze specific time periods, customer segments, or regions",
                ],
            }
        )

        instructions.to_excel(writer, sheet_name="Analysis Guide", index=False)

        # Apply formatting to specific sheets
        for sheet_name in [
            "Sales Summary",
            "Monthly Trend",
            "Customer Analysis",
            "Product Analysis",
            "Country Analysis",
            "RFM Analysis",
        ]:
            if sheet_name in writer.sheets:
                worksheet = writer.sheets[sheet_name]

                # Auto-adjust column widths
                for col in range(20):  # Adjust first 20 columns
                    try:
                        worksheet.set_column(col, col, 15)
                    except:
                        pass

    print(f"✅ Excel file created successfully: {excel_path}")
    print(f"📊 File contains {len(writer.sheets)} analysis sheets")

    return excel_path


if __name__ == "__main__":
    try:
        excel_file = create_excel_analysis()
        print(
            f"\n🎉 Analysis complete! Open {excel_file} in Excel to start your analysis."
        )
        print("\n📋 Available sheets:")
        print("1. Raw Data - Sample of cleaned data")
        print("2. Sales Summary - Key metrics overview")
        print("3. Monthly Trend - Sales trends by month")
        print("4. Customer Analysis - Customer metrics and behavior")
        print("5. Product Analysis - Product performance data")
        print("6. Country Analysis - Sales by country")
        print("7. RFM Analysis - Customer segmentation data")
        print("8. Analysis Guide - Instructions for Excel analysis")

    except Exception as e:
        print(f"❌ Error creating Excel file: {e}")
