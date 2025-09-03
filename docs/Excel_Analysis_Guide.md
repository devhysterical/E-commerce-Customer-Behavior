# Hướng Dẫn Phân Tích Dữ Liệu E-commerce Trong Excel

## 📊 Tổng Quan File Excel

File `online_retail_analysis.xlsx` đã được tạo với 8 sheets phân tích:

### 🗂️ **Danh Sách Sheets:**

1. **Raw Data** - Dữ liệu gốc đã làm sạch (10,000 records đầu)
2. **Sales Summary** - Tóm tắt số liệu kinh doanh chính
3. **Monthly Trend** - xu hướng bán hàng theo tháng
4. **Customer Analysis** - Phân tích khách hàng
5. **Product Analysis** - Phân tích sản phẩm
6. **Country Analysis** - Phân tích theo quốc gia
7. **RFM Analysis** - Phân khúc khách hàng RFM
8. **Analysis Guide** - Hướng dẫn phân tích

---

## 🔍 **Các Phân Tích Quan Trọng Có Thể Thực Hiện**

### 1. **📈 Phân Tích Xu Hướng Bán Hàng (Monthly Trend Sheet)**

**Pivot Table Đề Xuất:**

- **Rows:** YearMonth
- **Values:** Total_Sales (Sum), Orders (Sum), Customers (Sum)

**Charts Tạo:**

- Line Chart: Doanh thu theo tháng
- Column Chart: Số đơn hàng theo tháng
- Combo Chart: Doanh thu vs Số khách hàng

**Công Thức Tính Tăng Trưởng:**

```excel
=(Current_Month_Sales - Previous_Month_Sales) / Previous_Month_Sales * 100
```

### 2. **👥 Phân Tích Khách Hàng (Customer Analysis Sheet)**

**Top 20% Khách Hàng (Pareto Analysis):**

1. Sort customers by `Total_Spent` (DESC)
2. Create running percentage column
3. Highlight top 20% customers
4. Calculate their revenue contribution

**Segmentation theo Value:**

- **VIP:** Top 5% (Total_Spent)
- **High Value:** 5-20%
- **Medium Value:** 20-50%
- **Low Value:** 50-100%

**Công Thức Phân Loại:**

```excel
=IF(Total_Spent>=PERCENTILE($E:$E,0.95),"VIP",
   IF(Total_Spent>=PERCENTILE($E:$E,0.8),"High",
      IF(Total_Spent>=PERCENTILE($E:$E,0.5),"Medium","Low")))
```

### 3. **🛍️ Phân Tích Sản Phẩm (Product Analysis Sheet)**

**ABC Analysis:**

- **A Products:** Top 20% revenue
- **B Products:** Next 30% revenue
- **C Products:** Remaining 50% revenue

**Pivot Table:**

- **Rows:** Description
- **Values:** Total_Revenue, Total_Quantity, Unique_Customers
- **Sort:** By Total_Revenue (DESC)

### 4. **🌍 Phân Tích Địa Lý (Country Analysis Sheet)**

**Market Performance:**

- Revenue per country
- Customer penetration by country
- Average order value by country

**Heatmap Creation:**

1. Select data range
2. Home → Conditional Formatting → Color Scales
3. Choose color scheme for revenue visualization

### 5. **🎯 RFM Analysis (RFM Analysis Sheet)**

**Customer Segments Dashboard:**

**Pivot Table Setup:**

- **Rows:** Customer_Segment
- **Values:** CustomerID (Count), Recency_Days (Average), Frequency (Average), Monetary (Average)

**Segment Performance Analysis:**

- Champions: Focus on retention
- Loyal Customers: Upsell opportunities
- At Risk: Win-back campaigns
- Lost: Reactivation campaigns

---

## 📊 **Tạo Dashboard Trong Excel**

### **Step 1: Tạo Summary Dashboard**

1. **Tạo Sheet mới:** "Executive Dashboard"
2. **Key Metrics Cards:**

   ```
   Total Revenue: =SUM('Sales Summary'!B1)
   Total Customers: ='Sales Summary'!B3
   Avg Order Value: ='Sales Summary'!B5
   ```

3. **Charts Chính:**
   - Monthly Revenue Trend
   - Top 10 Countries by Revenue
   - Customer Segment Distribution
   - Product Category Performance

### **Step 2: Interactive Filters**

1. **Data → Filter** trên raw data
2. **Insert → Slicer** cho Pivot Tables
3. **Timeline Filter** cho date ranges

### **Step 3: Advanced Formulas**

**Customer Lifetime Value (CLV):**

```excel
=AVERAGE(Frequency) * AVERAGE(Monetary) * Customer_Lifetime_Months
```

**Churn Rate:**

```excel
=COUNTIFS(Last_Purchase,"<"&TODAY()-90)/COUNT(CustomerID)
```

**Retention Rate:**

```excel
=COUNTIFS(Last_Purchase,">="&TODAY()-30)/COUNT(CustomerID)
```

---

## 🎨 **Formatting và Visualization Tips**

### **Conditional Formatting:**

1. **Revenue Performance:**

   - Green: Top 25%
   - Yellow: 25-75%
   - Red: Bottom 25%

2. **Customer Status:**
   - Green: Active (purchased within 30 days)
   - Orange: At Risk (31-90 days)
   - Red: Churned (>90 days)

### **Chart Best Practices:**

- **Line Charts:** Trends over time
- **Column Charts:** Comparisons
- **Pie Charts:** Distributions (max 5-7 categories)
- **Scatter Plots:** Correlations (Frequency vs Monetary)

---

## 📋 **Checklist Phân Tích**

### **Weekly Reports:**

- [ ] Revenue vs target
- [ ] Top 10 customers this week
- [ ] New customer acquisition
- [ ] Product performance
- [ ] Geographic performance

### **Monthly Deep Dive:**

- [ ] Customer segment migration
- [ ] Product ABC analysis update
- [ ] Churn analysis
- [ ] CLV calculations
- [ ] Seasonal pattern analysis

### **Quarterly Strategic:**

- [ ] Market expansion opportunities
- [ ] Customer retention strategies
- [ ] Product portfolio optimization
- [ ] Pricing analysis
- [ ] Competitive positioning

---

## 🚀 **Advanced Analytics (Optional)**

### **Cohort Analysis Setup:**

1. Create customer cohorts by first purchase month
2. Track retention rates over time
3. Analyze revenue per cohort

### **Market Basket Analysis:**

1. Identify frequently bought together products
2. Cross-selling opportunities
3. Bundle recommendations

### **Seasonal Analysis:**

1. Week-over-week growth rates
2. Holiday period performance
3. Inventory planning insights

---

## 💡 **Pro Tips**

1. **Data Refresh:** Update source data regularly
2. **Backup:** Save analysis templates
3. **Documentation:** Comment complex formulas
4. **Performance:** Limit data range for large datasets
5. **Sharing:** Use Excel Online for collaboration

---

**Lưu ý:** File Excel đã được format sẵn với headers màu xanh và column widths phù hợp. Bạn có thể bắt đầu phân tích ngay lập tức!
