# Hướng Dẫn Triển Khai E-commerce Analysis Trên Power BI

## 📊 Tổng Quan

Hướng dẫn này sẽ giúp bạn triển khai phân tích dữ liệu E-commerce trên Power BI với dashboard chuyên nghiệp và insights sâu sắc.

---

## 🚀 Bước 1: Chuẩn Bị Dữ Liệu

### 1.1 Chạy Script Xuất Dữ Liệu

```bash
python scripts/create_powerbi_export.py
```

Script sẽ tạo 7 file CSV tối ưu cho Power BI trong thư mục `data/powerbi/`:

| File                  | Mô Tả                 | Số Records |
| --------------------- | --------------------- | ---------- |
| `sales_data.csv`      | Fact table chính      | ~397K      |
| `customers.csv`       | Customer dimension    | ~4.3K      |
| `products.csv`        | Product dimension     | ~3.6K      |
| `countries.csv`       | Geographic dimension  | ~37        |
| `date_dimension.csv`  | Date dimension        | ~374       |
| `rfm_analysis.csv`    | Customer segmentation | ~4.3K      |
| `monthly_summary.csv` | Monthly aggregates    | ~13        |

---

## 🏗️ Bước 2: Thiết Lập Data Model Trong Power BI

### 2.1 Import Data

1. **Mở Power BI Desktop**
2. **Get Data** → **Text/CSV**
3. **Import tất cả 7 files** từ `data/powerbi/`
4. **Load** data vào Power BI

### 2.2 Tạo Relationships

Trong **Model View**, tạo các mối quan hệ sau:

```
Central Fact Table: sales_data
├── sales_data[CustomerID] → customers[CustomerID] (Many-to-One)
├── sales_data[StockCode] → products[StockCode] (Many-to-One)
├── sales_data[Country] → countries[Country] (Many-to-One)
├── sales_data[Date] → date_dimension[Date] (Many-to-One)
└── customers[CustomerID] → rfm_analysis[CustomerID] (One-to-One)
```

### 2.3 Cấu Hình Date Table

1. **Chọn** `date_dimension` table
2. **Mark as date table** trong Table tools
3. **Chọn** `Date` column làm date column

---

## 📏 Bước 3: Tạo Key Measures

Trong **Data View**, tạo **New Table** tên `_Measures` và thêm các measures:

### 3.1 Revenue Measures

```dax
Total Revenue = SUM(sales_data[TotalAmount])

Revenue LY =
CALCULATE(
    [Total Revenue],
    SAMEPERIODLASTYEAR(date_dimension[Date])
)

Revenue Growth =
DIVIDE(
    [Total Revenue] - [Revenue LY],
    [Revenue LY],
    0
)

YTD Revenue =
TOTALYTD([Total Revenue], date_dimension[Date])
```

### 3.2 Customer Measures

```dax
Total Customers = DISTINCTCOUNT(sales_data[CustomerID])

New Customers =
CALCULATE(
    DISTINCTCOUNT(sales_data[CustomerID]),
    FILTER(
        customers,
        customers[FirstPurchaseDate] >= MIN(date_dimension[Date]) &&
        customers[FirstPurchaseDate] <= MAX(date_dimension[Date])
    )
)

Customer Retention Rate =
DIVIDE(
    [Total Customers] - [New Customers],
    [Total Customers],
    0
)

Average Customer Value = AVERAGE(customers[TotalSpent])
```

### 3.3 Order Measures

```dax
Total Orders = DISTINCTCOUNT(sales_data[InvoiceNo])

Average Order Value =
DIVIDE([Total Revenue], [Total Orders], 0)

Orders per Customer =
DIVIDE([Total Orders], [Total Customers], 0)

Conversion Rate =
DIVIDE(
    DISTINCTCOUNT(sales_data[CustomerID]),
    DISTINCTCOUNT(sales_data[InvoiceNo]),
    0
)
```

### 3.4 Product Measures

```dax
Total Products Sold = SUM(sales_data[Quantity])

Products per Order =
DIVIDE([Total Products Sold], [Total Orders], 0)

Top Product Revenue =
CALCULATE(
    [Total Revenue],
    TOPN(1, products, [Total Revenue])
)
```

---

## 🎨 Bước 4: Xây Dựng Dashboards

### 4.1 Executive Dashboard

**📊 KPI Cards (Top Row):**

- Total Revenue
- Total Customers
- Average Order Value
- Revenue Growth %

**📈 Main Charts:**

- **Line Chart:** Monthly Revenue Trend
- **Bar Chart:** Top 10 Countries by Revenue
- **Donut Chart:** Customer Segments Distribution
- **Column Chart:** Quarterly Performance

### 4.2 Customer Analysis Dashboard

**🎯 Customer Segmentation:**

- **Matrix:** RFM Segments with counts and revenue
- **Scatter Chart:** Frequency vs Monetary (với Recency như size)
- **Bar Chart:** Customer Value Distribution
- **Table:** Top 20 Customers by Revenue

**📊 Customer Behavior:**

- **Line Chart:** Customer Acquisition Trend
- **Funnel Chart:** Customer Journey
- **Histogram:** Purchase Frequency Distribution

### 4.3 Product Performance Dashboard

**🛍️ Product Analysis:**

- **Treemap:** Product Revenue by Category
- **Bar Chart:** Top 20 Products by Revenue
- **Table:** ABC Classification Summary
- **Scatter Chart:** Price vs Quantity Sold

**📈 Product Trends:**

- **Line Chart:** Monthly Product Performance
- **Heatmap:** Product Performance by Month
- **KPI Cards:** A/B/C Product Metrics

### 4.4 Geographic Analysis Dashboard

**🌍 Geographic Performance:**

- **Map Visual:** Revenue by Country
- **Bar Chart:** Top Countries Revenue
- **Table:** Country Performance Metrics
- **Donut Chart:** Revenue Distribution by Region

**📊 Market Analysis:**

- **Column Chart:** Market Share by Country
- **Line Chart:** Country Growth Trends
- **KPI Cards:** Geographic KPIs

---

## 🎯 Bước 5: Advanced Features

### 5.1 Dynamic Filtering

**Date Slicers:**

- **Relative Date Slicer** cho flexible time analysis
- **Month/Quarter Filters** cho seasonal analysis

**Category Filters:**

- **Customer Segment Slicer**
- **Country Multi-select**
- **Product Category Filter**

### 5.2 Drill-Through Pages

**Customer Detail Page:**

```
Source: Customer segment visual
Target: Customer detail analysis
Filters: CustomerID, Customer Segment
```

**Product Detail Page:**

```
Source: Product performance visual
Target: Product deep-dive analysis
Filters: StockCode, ABC Category
```

### 5.3 Bookmarks & Navigation

**Create Bookmarks for:**

- Dashboard views (Executive, Customer, Product, Geographic)
- Filter states (YTD, Last 6 months, etc.)
- Chart focus modes

### 5.4 Mobile Layout

**Optimize for mobile:**

- **Simplified KPI view**
- **Touch-friendly filters**
- **Portrait layout optimization**

---

## 📊 Bước 6: Advanced Analytics

### 6.1 Time Intelligence

```dax
// Previous Period Comparison
Revenue PP =
CALCULATE(
    [Total Revenue],
    PREVIOUSMONTH(date_dimension[Date])
)

// Moving Average
Revenue 3M MA =
CALCULATE(
    AVERAGE([Total Revenue]),
    DATESINPERIOD(
        date_dimension[Date],
        LASTDATE(date_dimension[Date]),
        -3,
        MONTH
    )
)

// Year over Year Growth
Revenue YoY Growth =
DIVIDE(
    [Total Revenue] - [Revenue LY],
    [Revenue LY],
    0
)
```

### 6.2 Customer Cohort Analysis

```dax
// Customer Cohort Month
Customer Cohort =
FORMAT(
    RELATED(customers[FirstPurchaseDate]),
    "YYYY-MM"
)

// Retention Rate
Cohort Retention =
DIVIDE(
    DISTINCTCOUNT(sales_data[CustomerID]),
    CALCULATE(
        DISTINCTCOUNT(customers[CustomerID]),
        ALL(date_dimension),
        date_dimension[YearMonth] = [Customer Cohort]
    ),
    0
)
```

### 6.3 Forecasting

**Enable Analytics Features:**

- **Forecast** trên Revenue trend
- **Trend lines** cho performance charts
- **Statistical analysis** cho customer behavior

---

## 🎨 Bước 7: Styling & Branding

### 7.1 Theme Configuration

**Custom Color Palette:**

```json
{
  "name": "E-commerce Theme",
  "colors": [
    "#1f77b4",
    "#ff7f0e",
    "#2ca02c",
    "#d62728",
    "#9467bd",
    "#8c564b",
    "#e377c2",
    "#7f7f7f"
  ]
}
```

### 7.2 Visual Formatting

**Consistent Styling:**

- **Font:** Segoe UI, 10pt for data, 12pt for titles
- **Colors:** Brand colors for consistency
- **Borders:** Subtle borders for clarity
- **Spacing:** Consistent margins and padding

---

## 📈 Bước 8: Performance Optimization

### 8.1 Data Model Optimization

**Best Practices:**

- **Remove unused columns** from imported tables
- **Use appropriate data types** (Date, Integer, etc.)
- **Create calculated columns** only when necessary
- **Use measures** instead of calculated columns when possible

### 8.2 DAX Optimization

**Performance Tips:**

- **Use CALCULATE** efficiently
- **Avoid unnecessary context transitions**
- **Use variables** for complex calculations
- **Filter early** in calculations

### 8.3 Visual Optimization

**Chart Performance:**

- **Limit data points** in scatter charts
- **Use aggregation** for large datasets
- **Optimize drill-down levels**

---

## 🚀 Bước 9: Publishing & Sharing

### 9.1 Power BI Service

1. **Save** Power BI file (.pbix)
2. **Publish** to Power BI Service
3. **Create workspace** cho team collaboration
4. **Schedule refresh** cho automated updates

### 9.2 Dashboard Sharing

**Create Dashboard:**

- **Pin key visuals** từ reports
- **Add real-time tiles**
- **Configure mobile view**

**Share Options:**

- **Workspace access** cho team members
- **App publishing** cho wider audience
- **Email subscriptions** cho regular updates

---

## 📋 Bước 10: Maintenance & Updates

### 10.1 Data Refresh

**Automated Refresh:**

- **Daily refresh** cho updated insights
- **Error monitoring** và alerting
- **Data gateway** configuration nếu needed

### 10.2 Performance Monitoring

**Regular Checks:**

- **Report performance** metrics
- **User engagement** analytics
- **Data accuracy** validation

---

## 💡 Tips & Best Practices

### ✅ Do's:

- **Start simple** và build complexity gradually
- **Use consistent naming** conventions
- **Document measures** và logic
- **Test performance** with full dataset
- **Get user feedback** early và often

### ❌ Don'ts:

- **Overload dashboards** với too many visuals
- **Use complex DAX** without documentation
- **Ignore mobile experience**
- **Skip data validation**
- **Publish without testing**

---

## 🎯 Expected Outcomes

Sau khi hoàn thành, bạn sẽ có:

✅ **Professional E-commerce Dashboard** với 4 main views  
✅ **Interactive visualizations** với drill-down capabilities  
✅ **Real-time insights** về customer behavior và product performance  
✅ **Mobile-optimized** dashboard cho on-the-go access  
✅ **Automated reporting** với scheduled refresh  
✅ **Scalable solution** có thể extend với more data sources

**Power BI dashboard của bạn sẽ cung cấp actionable insights để drive business growth!** 🚀
