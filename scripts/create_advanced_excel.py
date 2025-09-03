"""
Advanced Excel Analysis Creator
Script to create Excel file with pre-built pivot tables, charts and advanced analysis
"""

import pandas as pd
import numpy as np
from datetime import datetime
import os


def create_advanced_excel_analysis():
    """
    Convert CSV data to Excel with pre-built analysis components
    """
    print("🚀 Starting advanced Excel analysis creation...")

    # Read the CSV data
    csv_path = "data/raw/online_retail.csv"
    excel_path = "data/processed/online_retail_advanced_analysis.xlsx"

    print(f"📖 Reading data from {csv_path}...")
    df = pd.read_csv(csv_path, encoding="unicode_escape")

    # Data cleaning and preprocessing
    print("🧹 Cleaning data...")

    # Remove rows with missing CustomerID
    df_clean = df.dropna(subset=["CustomerID"])

    # Convert InvoiceDate to datetime
    df_clean = df_clean.copy()
    df_clean["InvoiceDate"] = pd.to_datetime(df_clean["InvoiceDate"])

    # Add calculated columns
    df_clean["TotalAmount"] = df_clean["Quantity"] * df_clean["UnitPrice"]
    df_clean["Year"] = df_clean["InvoiceDate"].dt.year
    df_clean["Month"] = df_clean["InvoiceDate"].dt.month
    df_clean["YearMonth"] = df_clean["InvoiceDate"].dt.to_period("M")
    df_clean["DayOfWeek"] = df_clean["InvoiceDate"].dt.day_name()
    df_clean["Quarter"] = df_clean["InvoiceDate"].dt.quarter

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
        highlight_format = workbook.add_format({"bg_color": "#FFEB3B"})

        # Sheet 1: Executive Dashboard
        print("📊 Creating Executive Dashboard...")

        # Calculate key metrics
        total_revenue = df_sales["TotalAmount"].sum()
        total_customers = df_sales["CustomerID"].nunique()
        total_orders = df_sales["InvoiceNo"].nunique()
        avg_order_value = df_sales.groupby("InvoiceNo")["TotalAmount"].sum().mean()
        total_products = df_sales["StockCode"].nunique()

        # Monthly trend data
        monthly_trend = (
            df_sales.groupby("YearMonth")
            .agg(
                {"TotalAmount": "sum", "CustomerID": "nunique", "InvoiceNo": "nunique"}
            )
            .reset_index()
        )
        monthly_trend["YearMonth_Str"] = monthly_trend["YearMonth"].astype(str)

        # Create dashboard data
        dashboard_metrics = pd.DataFrame(
            {
                "KPI": [
                    "Total Revenue",
                    "Total Customers",
                    "Total Orders",
                    "Avg Order Value",
                    "Total Products",
                    "Active Months",
                ],
                "Value": [
                    total_revenue,
                    total_customers,
                    total_orders,
                    avg_order_value,
                    total_products,
                    len(monthly_trend),
                ],
                "Format": [
                    "Currency",
                    "Number",
                    "Number",
                    "Currency",
                    "Number",
                    "Number",
                ],
            }
        )

        dashboard_metrics.to_excel(
            writer, sheet_name="Executive Dashboard", startrow=1, index=False
        )

        # Add monthly trend data below
        monthly_trend[
            ["YearMonth_Str", "TotalAmount", "CustomerID", "InvoiceNo"]
        ].to_excel(writer, sheet_name="Executive Dashboard", startrow=10, index=False)

        # Sheet 2: Sales Trend Analysis (Pre-calculated)
        print("📈 Creating Sales Trend Analysis...")

        # Monthly analysis with growth rates
        monthly_analysis = monthly_trend.copy()
        monthly_analysis["Revenue_Growth_Rate"] = (
            monthly_analysis["TotalAmount"].pct_change() * 100
        )
        monthly_analysis["Customer_Growth_Rate"] = (
            monthly_analysis["CustomerID"].pct_change() * 100
        )
        monthly_analysis["Order_Growth_Rate"] = (
            monthly_analysis["InvoiceNo"].pct_change() * 100
        )

        # Quarterly analysis
        quarterly_analysis = (
            df_sales.groupby(["Year", "Quarter"])
            .agg(
                {"TotalAmount": "sum", "CustomerID": "nunique", "InvoiceNo": "nunique"}
            )
            .reset_index()
        )
        quarterly_analysis["Period"] = (
            quarterly_analysis["Year"].astype(str)
            + "-Q"
            + quarterly_analysis["Quarter"].astype(str)
        )

        # Week analysis
        df_sales["Week"] = df_sales["InvoiceDate"].dt.isocalendar().week
        weekly_analysis = (
            df_sales.groupby(["Year", "Week"])
            .agg({"TotalAmount": "sum", "CustomerID": "nunique"})
            .reset_index()
        )

        # Write trend analysis
        monthly_analysis.to_excel(
            writer, sheet_name="Sales Trend Analysis", startrow=1, index=False
        )
        quarterly_analysis.to_excel(
            writer,
            sheet_name="Sales Trend Analysis",
            startrow=len(monthly_analysis) + 5,
            index=False,
        )

        # Sheet 3: Customer Segmentation & Analysis
        print("� Creating Customer Segmentation...")

        # Calculate RFM metrics
        analysis_date = df_sales["InvoiceDate"].max()

        customer_rfm = (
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

        customer_rfm.columns = ["CustomerID", "Recency_Days", "Frequency", "Monetary"]

        # Add customer value segments
        customer_rfm["Value_Segment"] = pd.qcut(
            customer_rfm["Monetary"], q=4, labels=["Low", "Medium", "High", "VIP"]
        )

        # Add recency segments
        customer_rfm["Recency_Segment"] = pd.qcut(
            customer_rfm["Recency_Days"],
            q=4,
            labels=["Very Recent", "Recent", "Old", "Very Old"],
        )

        # Add frequency segments
        customer_rfm["Frequency_Segment"] = pd.qcut(
            customer_rfm["Frequency"].rank(method="first"),
            q=4,
            labels=["Low Freq", "Medium Freq", "High Freq", "Very High Freq"],
        )

        # Calculate RFM scores
        customer_rfm["R_Score"] = pd.qcut(
            customer_rfm["Recency_Days"], 5, labels=[5, 4, 3, 2, 1]
        )
        customer_rfm["F_Score"] = pd.qcut(
            customer_rfm["Frequency"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]
        )
        customer_rfm["M_Score"] = pd.qcut(
            customer_rfm["Monetary"], 5, labels=[1, 2, 3, 4, 5]
        )

        customer_rfm["RFM_Score"] = (
            customer_rfm["R_Score"].astype(str)
            + customer_rfm["F_Score"].astype(str)
            + customer_rfm["M_Score"].astype(str)
        )

        # Define customer segments
        def get_customer_segment(row):
            score = row["RFM_Score"]
            if score in ["555", "554", "544", "545", "454", "455", "445"]:
                return "Champions"
            elif score in ["543", "444", "435", "355", "354", "345", "344", "335"]:
                return "Loyal Customers"
            elif score in ["512", "511", "422", "421", "412", "411", "311"]:
                return "Potential Loyalists"
            elif score in ["111", "211", "221"]:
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

        customer_rfm["Customer_Segment"] = customer_rfm.apply(
            get_customer_segment, axis=1
        )

        # Create segment summary
        segment_summary = (
            customer_rfm.groupby("Customer_Segment")
            .agg(
                {
                    "CustomerID": "count",
                    "Recency_Days": "mean",
                    "Frequency": "mean",
                    "Monetary": ["mean", "sum"],
                }
            )
            .round(2)
        )

        segment_summary.columns = [
            "Customer_Count",
            "Avg_Recency",
            "Avg_Frequency",
            "Avg_Monetary",
            "Total_Revenue",
        ]
        segment_summary["Revenue_Percentage"] = (
            segment_summary["Total_Revenue"]
            / segment_summary["Total_Revenue"].sum()
            * 100
        ).round(2)
        segment_summary = segment_summary.reset_index()

        # Write customer analysis
        customer_rfm.to_excel(
            writer, sheet_name="Customer Segmentation", startrow=1, index=False
        )
        segment_summary.to_excel(
            writer,
            sheet_name="Customer Segmentation",
            startrow=len(customer_rfm) + 5,
            index=False,
        )

        # Sheet 4: Product Performance Analysis
        print("🛍️ Creating Product Performance Analysis...")

        # Product analysis
        product_performance = (
            df_sales.groupby(["StockCode", "Description"])
            .agg(
                {
                    "TotalAmount": "sum",
                    "Quantity": "sum",
                    "CustomerID": "nunique",
                    "InvoiceNo": "nunique",
                    "UnitPrice": "mean",
                }
            )
            .reset_index()
        )

        product_performance.columns = [
            "StockCode",
            "Description",
            "Total_Revenue",
            "Total_Quantity",
            "Unique_Customers",
            "Total_Orders",
            "Avg_Price",
        ]

        # Add ABC classification
        product_performance = product_performance.sort_values(
            "Total_Revenue", ascending=False
        )
        product_performance["Revenue_Cumsum"] = product_performance[
            "Total_Revenue"
        ].cumsum()
        product_performance["Revenue_Percentage"] = (
            product_performance["Revenue_Cumsum"]
            / product_performance["Total_Revenue"].sum()
            * 100
        )

        # ABC Classification
        product_performance["ABC_Category"] = "C"
        product_performance.loc[
            product_performance["Revenue_Percentage"] <= 80, "ABC_Category"
        ] = "A"
        product_performance.loc[
            (product_performance["Revenue_Percentage"] > 80)
            & (product_performance["Revenue_Percentage"] <= 95),
            "ABC_Category",
        ] = "B"

        # Top performers
        top_products = product_performance.head(20)

        # ABC summary
        abc_summary = (
            product_performance.groupby("ABC_Category")
            .agg(
                {"StockCode": "count", "Total_Revenue": "sum", "Total_Quantity": "sum"}
            )
            .reset_index()
        )
        abc_summary.columns = [
            "ABC_Category",
            "Product_Count",
            "Total_Revenue",
            "Total_Quantity",
        ]
        abc_summary["Revenue_Percentage"] = (
            abc_summary["Total_Revenue"] / abc_summary["Total_Revenue"].sum() * 100
        ).round(2)

        # Write product analysis
        top_products.to_excel(
            writer, sheet_name="Product Performance", startrow=1, index=False
        )
        abc_summary.to_excel(
            writer, sheet_name="Product Performance", startrow=25, index=False
        )
        product_performance.to_excel(
            writer, sheet_name="Product Performance", startrow=35, index=False
        )

        # Sheet 5: Geographic Analysis
        print("🌍 Creating Geographic Analysis...")

        # Country performance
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
            "Total_Revenue",
            "Unique_Customers",
            "Total_Orders",
            "Total_Items",
        ]
        country_analysis["Avg_Revenue_Per_Customer"] = (
            country_analysis["Total_Revenue"] / country_analysis["Unique_Customers"]
        ).round(2)
        country_analysis["Avg_Order_Value"] = (
            country_analysis["Total_Revenue"] / country_analysis["Total_Orders"]
        ).round(2)

        country_analysis = country_analysis.sort_values(
            "Total_Revenue", ascending=False
        )

        # Market penetration analysis
        country_analysis["Revenue_Share"] = (
            country_analysis["Total_Revenue"]
            / country_analysis["Total_Revenue"].sum()
            * 100
        ).round(2)
        country_analysis["Customer_Share"] = (
            country_analysis["Unique_Customers"]
            / country_analysis["Unique_Customers"].sum()
            * 100
        ).round(2)

        country_analysis.to_excel(writer, sheet_name="Geographic Analysis", index=False)

        # Sheet 6: Time-based Analysis
        print("📅 Creating Time-based Analysis...")

        # Day of week analysis
        dow_analysis = (
            df_sales.groupby("DayOfWeek")
            .agg(
                {"TotalAmount": "sum", "InvoiceNo": "nunique", "CustomerID": "nunique"}
            )
            .reset_index()
        )

        # Hour analysis
        df_sales["Hour"] = df_sales["InvoiceDate"].dt.hour
        hour_analysis = (
            df_sales.groupby("Hour")
            .agg({"TotalAmount": "sum", "InvoiceNo": "nunique"})
            .reset_index()
        )

        # Month analysis
        month_analysis = (
            df_sales.groupby("Month")
            .agg(
                {"TotalAmount": "sum", "CustomerID": "nunique", "InvoiceNo": "nunique"}
            )
            .reset_index()
        )
        month_analysis["Month_Name"] = month_analysis["Month"].map(
            {
                1: "January",
                2: "February",
                3: "March",
                4: "April",
                5: "May",
                6: "June",
                7: "July",
                8: "August",
                9: "September",
                10: "October",
                11: "November",
                12: "December",
            }
        )

        # Write time analysis
        dow_analysis.to_excel(
            writer, sheet_name="Time Analysis", startrow=1, index=False
        )
        hour_analysis.to_excel(
            writer, sheet_name="Time Analysis", startrow=10, index=False
        )
        month_analysis.to_excel(
            writer, sheet_name="Time Analysis", startrow=40, index=False
        )

        # Sheet 7: Raw Data Sample
        print("📋 Creating Raw Data sample...")
        df_sample = df_sales.head(5000).copy()
        df_sample.to_excel(writer, sheet_name="Raw Data Sample", index=False)

        # Format all sheets
        print("🎨 Applying formatting...")
        for sheet_name in writer.sheets:
            worksheet = writer.sheets[sheet_name]

            # Format headers for the first row
            for col in range(20):
                try:
                    worksheet.set_column(col, col, 15)
                except:
                    pass

    print(f"✅ Advanced Excel file created successfully: {excel_path}")
    return excel_path


if __name__ == "__main__":
    try:
        excel_file = create_advanced_excel_analysis()
        print(f"\n🎉 Advanced analysis complete! Open {excel_file} in Excel.")
        print("\n📋 Pre-built Analysis Sheets:")
        print("1. Executive Dashboard - Key metrics and trends")
        print("2. Sales Trend Analysis - Growth rates and patterns")
        print("3. Customer Segmentation - RFM analysis with segments")
        print("4. Product Performance - ABC analysis and top products")
        print("5. Geographic Analysis - Country performance metrics")
        print("6. Time Analysis - Seasonal and hourly patterns")
        print("7. Raw Data Sample - Sample of cleaned data")

        print("\n💡 Ready-to-use components:")
        print("✅ Pre-calculated growth rates")
        print("✅ Customer segments with RFM scores")
        print("✅ ABC product classification")
        print("✅ Geographic performance metrics")
        print("✅ Time-based trend analysis")

    except Exception as e:
        print(f"❌ Error creating advanced Excel file: {e}")
        import traceback

        traceback.print_exc()
