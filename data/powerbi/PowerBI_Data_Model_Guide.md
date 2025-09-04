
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
