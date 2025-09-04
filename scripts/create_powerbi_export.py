"""
Power BI Data Export Script
Exports cleaned and prepared data for Power BI analysis
"""

import pandas as pd
import numpy as np
from datetime import datetime
import os


def create_powerbi_data_export():
    """
    Create optimized CSV files for Power BI import
    """
    print("🔄 Starting Power BI data export...")

    # Read the CSV data
    csv_path = "data/raw/online_retail.csv"
    output_dir = "data/powerbi/"

    # Create output directory
    os.makedirs(output_dir, exist_ok=True)

    print(f"📖 Reading data from {csv_path}...")
    df = pd.read_csv(csv_path, encoding="unicode_escape")

    # Data cleaning and preprocessing
    print("🧹 Cleaning and preparing data for Power BI...")

    # Remove rows with missing CustomerID
    df_clean = df.dropna(subset=["CustomerID"]).copy()

    # Convert InvoiceDate to datetime
    df_clean["InvoiceDate"] = pd.to_datetime(df_clean["InvoiceDate"])

    # Add calculated columns
    df_clean["TotalAmount"] = df_clean["Quantity"] * df_clean["UnitPrice"]
    df_clean["Year"] = df_clean["InvoiceDate"].dt.year
    df_clean["Month"] = df_clean["InvoiceDate"].dt.month
    df_clean["Quarter"] = df_clean["InvoiceDate"].dt.quarter
    df_clean["YearMonth"] = df_clean["InvoiceDate"].dt.to_period("M").astype(str)
    df_clean["DayOfWeek"] = df_clean["InvoiceDate"].dt.day_name()
    df_clean["Hour"] = df_clean["InvoiceDate"].dt.hour
    df_clean["IsWeekend"] = df_clean["InvoiceDate"].dt.weekday >= 5

    # Add date dimension columns
    df_clean["Date"] = df_clean["InvoiceDate"].dt.date
    df_clean["WeekOfYear"] = df_clean["InvoiceDate"].dt.isocalendar().week
    df_clean["MonthName"] = df_clean["InvoiceDate"].dt.month_name()

    # Clean country names
    df_clean["Country"] = df_clean["Country"].str.strip()

    # Filter positive quantities (remove returns for main analysis)
    df_sales = df_clean[df_clean["Quantity"] > 0].copy()

    print(f"✅ Data cleaned: {len(df_sales):,} sales records")

    # 1. Main Sales Data Table
    print("📊 Creating main sales data table...")
    sales_data = df_sales[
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
            "Year",
            "Month",
            "Quarter",
            "YearMonth",
            "DayOfWeek",
            "Hour",
            "IsWeekend",
            "Date",
            "WeekOfYear",
            "MonthName",
        ]
    ].copy()

    # Optimize data types for Power BI
    sales_data["CustomerID"] = sales_data["CustomerID"].astype("int64")
    sales_data["Year"] = sales_data["Year"].astype("int16")
    sales_data["Month"] = sales_data["Month"].astype("int8")
    sales_data["Quarter"] = sales_data["Quarter"].astype("int8")
    sales_data["Hour"] = sales_data["Hour"].astype("int8")
    sales_data["WeekOfYear"] = sales_data["WeekOfYear"].astype("int8")

    sales_data.to_csv(f"{output_dir}sales_data.csv", index=False)
    print(f"   ✅ Saved: {output_dir}sales_data.csv ({len(sales_data):,} records)")

    # 2. Customer Dimension Table
    print("👥 Creating customer dimension table...")
    customer_data = (
        df_sales.groupby("CustomerID")
        .agg(
            {
                "InvoiceDate": ["min", "max", "count"],
                "InvoiceNo": "nunique",
                "TotalAmount": ["sum", "mean"],
                "Quantity": "sum",
                "Country": "first",
            }
        )
        .reset_index()
    )

    # Flatten column names
    customer_data.columns = [
        "CustomerID",
        "FirstPurchaseDate",
        "LastPurchaseDate",
        "TotalTransactions",
        "UniqueOrders",
        "TotalSpent",
        "AvgOrderValue",
        "TotalQuantity",
        "Country",
    ]

    # Calculate customer metrics
    customer_data["CustomerLifetimeDays"] = (
        customer_data["LastPurchaseDate"] - customer_data["FirstPurchaseDate"]
    ).dt.days

    customer_data["PurchaseFrequency"] = (
        customer_data["TotalTransactions"]
        / (customer_data["CustomerLifetimeDays"] + 1)
        * 30
    ).round(2)

    # Add customer value segments
    customer_data["ValueSegment"] = pd.qcut(
        customer_data["TotalSpent"],
        q=4,
        labels=["Low Value", "Medium Value", "High Value", "VIP"],
    )

    customer_data.to_csv(f"{output_dir}customers.csv", index=False)
    print(f"   ✅ Saved: {output_dir}customers.csv ({len(customer_data):,} records)")

    # 3. Product Dimension Table
    print("🛍️ Creating product dimension table...")
    product_data = (
        df_sales.groupby(["StockCode", "Description"])
        .agg(
            {
                "TotalAmount": ["sum", "mean"],
                "Quantity": "sum",
                "CustomerID": "nunique",
                "InvoiceNo": "nunique",
                "UnitPrice": ["mean", "min", "max"],
            }
        )
        .reset_index()
    )

    # Flatten column names
    product_data.columns = [
        "StockCode",
        "Description",
        "TotalRevenue",
        "AvgSaleAmount",
        "TotalQuantitySold",
        "UniqueCustomers",
        "UniqueOrders",
        "AvgUnitPrice",
        "MinUnitPrice",
        "MaxUnitPrice",
    ]

    # Add product performance metrics
    product_data = product_data.sort_values("TotalRevenue", ascending=False)
    product_data["RevenueRank"] = product_data["TotalRevenue"].rank(ascending=False)
    product_data["RevenueCumPct"] = (
        product_data["TotalRevenue"].cumsum() / product_data["TotalRevenue"].sum() * 100
    ).round(2)

    # ABC Classification
    product_data["ABCCategory"] = "C"
    product_data.loc[product_data["RevenueCumPct"] <= 80, "ABCCategory"] = "A"
    product_data.loc[
        (product_data["RevenueCumPct"] > 80) & (product_data["RevenueCumPct"] <= 95),
        "ABCCategory",
    ] = "B"

    product_data.to_csv(f"{output_dir}products.csv", index=False)
    print(f"   ✅ Saved: {output_dir}products.csv ({len(product_data):,} records)")

    # 4. Date Dimension Table
    print("📅 Creating date dimension table...")
    date_range = pd.date_range(
        start=df_sales["InvoiceDate"].min().date(),
        end=df_sales["InvoiceDate"].max().date(),
        freq="D",
    )

    date_dim = pd.DataFrame(
        {
            "Date": date_range,
            "Year": date_range.year,
            "Month": date_range.month,
            "Quarter": date_range.quarter,
            "DayOfMonth": date_range.day,
            "DayOfWeek": date_range.day_name(),
            "DayOfWeekNum": date_range.weekday + 1,
            "WeekOfYear": date_range.isocalendar().week,
            "MonthName": date_range.month_name(),
            "IsWeekend": date_range.weekday >= 5,
            "YearMonth": date_range.to_period("M").astype(str),
            "YearQuarter": date_range.to_period("Q").astype(str),
        }
    )

    date_dim.to_csv(f"{output_dir}date_dimension.csv", index=False)
    print(f"   ✅ Saved: {output_dir}date_dimension.csv ({len(date_dim):,} records)")

    # 5. Country Dimension Table
    print("🌍 Creating country dimension table...")
    country_data = (
        df_sales.groupby("Country")
        .agg(
            {
                "TotalAmount": ["sum", "mean"],
                "CustomerID": "nunique",
                "InvoiceNo": "nunique",
                "Quantity": "sum",
            }
        )
        .reset_index()
    )

    # Flatten column names
    country_data.columns = [
        "Country",
        "TotalRevenue",
        "AvgOrderValue",
        "UniqueCustomers",
        "TotalOrders",
        "TotalQuantity",
    ]

    # Add performance metrics
    country_data["RevenuePerCustomer"] = (
        country_data["TotalRevenue"] / country_data["UniqueCustomers"]
    ).round(2)

    country_data["MarketShare"] = (
        country_data["TotalRevenue"] / country_data["TotalRevenue"].sum() * 100
    ).round(2)

    country_data = country_data.sort_values("TotalRevenue", ascending=False)

    country_data.to_csv(f"{output_dir}countries.csv", index=False)
    print(f"   ✅ Saved: {output_dir}countries.csv ({len(country_data):,} records)")

    # 6. RFM Analysis Table
    print("🎯 Creating RFM analysis table...")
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

    # Calculate RFM scores
    rfm_data["RecencyScore"] = pd.qcut(rfm_data["Recency"], 5, labels=[5, 4, 3, 2, 1])
    rfm_data["FrequencyScore"] = pd.qcut(
        rfm_data["Frequency"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]
    )
    rfm_data["MonetaryScore"] = pd.qcut(rfm_data["Monetary"], 5, labels=[1, 2, 3, 4, 5])

    rfm_data["RFMScore"] = (
        rfm_data["RecencyScore"].astype(str)
        + rfm_data["FrequencyScore"].astype(str)
        + rfm_data["MonetaryScore"].astype(str)
    )

    # Define customer segments
    def get_customer_segment(row):
        score = row["RFMScore"]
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
        elif score in ["124", "125", "134", "135", "143", "234", "235", "244", "245"]:
            return "At Risk"
        elif score in ["122", "123", "132", "133", "142"]:
            return "Hibernating"
        else:
            return "Lost"

    rfm_data["CustomerSegment"] = rfm_data.apply(get_customer_segment, axis=1)

    rfm_data.to_csv(f"{output_dir}rfm_analysis.csv", index=False)
    print(f"   ✅ Saved: {output_dir}rfm_analysis.csv ({len(rfm_data):,} records)")

    # 7. Monthly Summary Table
    print("📈 Creating monthly summary table...")
    monthly_summary = (
        df_sales.groupby("YearMonth")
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

    monthly_summary.columns = [
        "YearMonth",
        "TotalRevenue",
        "UniqueCustomers",
        "TotalOrders",
        "TotalQuantity",
    ]

    # Calculate growth rates
    monthly_summary["RevenueGrowthRate"] = (
        monthly_summary["TotalRevenue"].pct_change() * 100
    )
    monthly_summary["CustomerGrowthRate"] = (
        monthly_summary["UniqueCustomers"].pct_change() * 100
    )

    monthly_summary.to_csv(f"{output_dir}monthly_summary.csv", index=False)
    print(
        f"   ✅ Saved: {output_dir}monthly_summary.csv ({len(monthly_summary):,} records)"
    )

    # Create Power BI data model info
    print("📋 Creating Power BI data model documentation...")

    model_info = """
# Power BI Data Model Documentation

## Tables and Relationships

### Fact Table:
- **sales_data.csv** - Main transaction data

### Dimension Tables:
- **customers.csv** - Customer dimension with RFM segments
- **products.csv** - Product dimension with ABC classification
- **countries.csv** - Geographic dimension
- **date_dimension.csv** - Date dimension for time analysis
- **rfm_analysis.csv** - Customer segmentation analysis
- **monthly_summary.csv** - Pre-aggregated monthly metrics

## Suggested Relationships:
1. sales_data[CustomerID] -> customers[CustomerID]
2. sales_data[StockCode] -> products[StockCode]
3. sales_data[Country] -> countries[Country]
4. sales_data[Date] -> date_dimension[Date]
5. customers[CustomerID] -> rfm_analysis[CustomerID]

## Key Measures to Create:
- Total Revenue = SUM(sales_data[TotalAmount])
- Total Customers = DISTINCTCOUNT(sales_data[CustomerID])
- Average Order Value = DIVIDE([Total Revenue], DISTINCTCOUNT(sales_data[InvoiceNo]))
- Customer Lifetime Value = AVERAGE(customers[TotalSpent])
"""

    with open(f"{output_dir}PowerBI_Data_Model_Guide.md", "w", encoding="utf-8") as f:
        f.write(model_info)

    print(f"✅ Power BI data export completed!")
    print(f"📁 Output directory: {output_dir}")
    print(f"📊 Files created: 7 CSV files + documentation")

    return output_dir


if __name__ == "__main__":
    try:
        output_path = create_powerbi_data_export()
        print(f"\n🎉 Power BI data preparation complete!")
        print(f"\n📋 Files ready for Power BI:")
        print("1. sales_data.csv - Main fact table")
        print("2. customers.csv - Customer dimension")
        print("3. products.csv - Product dimension")
        print("4. countries.csv - Geographic dimension")
        print("5. date_dimension.csv - Date dimension")
        print("6. rfm_analysis.csv - Customer segmentation")
        print("7. monthly_summary.csv - Monthly aggregates")
        print("8. PowerBI_Data_Model_Guide.md - Implementation guide")

        print(f"\n💡 Next steps:")
        print("1. Open Power BI Desktop")
        print("2. Import CSV files from data/powerbi/ folder")
        print("3. Create relationships as documented")
        print("4. Build dashboards and reports")

    except Exception as e:
        print(f"❌ Error creating Power BI export: {e}")
        import traceback

        traceback.print_exc()
