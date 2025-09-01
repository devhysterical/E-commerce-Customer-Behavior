# E-commerce Customer Behavior Analysis

Dự án phân tích hành vi khách hàng E-commerce sử dụng dataset Online Retail từ Kaggle/UCI với RFM Analysis và Cohort Analysis.

## 🎯 Mục tiêu dự án

- Tạo cơ sở dữ liệu PostgreSQL với các bảng customers, transactions, products
- Thực hiện phân tích RFM (Recency, Frequency, Monetary) để phân khúc khách hàng
- Thực hiện Cohort Analysis để phân tích retention rate
- Tạo các visualizations và heatmaps để hiển thị insights

## 🏗️ Cấu trúc dự án

```
E-commerce Customer Behavior/
├── data/
│   ├── raw/                    # Dữ liệu gốc từ Kaggle
│   └── processed/              # Dữ liệu đã xử lý
├── sql/
│   ├── create_tables.sql       # Script tạo bảng
│   ├── rfm_analysis.sql        # Query RFM Analysis
│   └── cohort_analysis.sql     # Query Cohort Analysis
├── notebooks/
│   ├── data_preprocessing.ipynb # Tiền xử lý dữ liệu
│   ├── rfm_analysis.ipynb      # Phân tích RFM
│   └── cohort_analysis.ipynb   # Phân tích Cohort
├── src/
│   └── utils/
│       └── db_connection.py    # Class kết nối database
├── docker/
│   └── docker-compose.yml     # Docker setup cho PostgreSQL
└── requirements.txt           # Python dependencies
```

## 🚀 Hướng dẫn sử dụng

### Bước 1: Chuẩn bị môi trường

1. **Clone repository và cài đặt dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

2. **Khởi động PostgreSQL với Docker:**

   ```bash
   cd docker
   docker-compose up -d
   ```

3. **Tải dataset:**
   - Tải file `online_retail.csv` từ [Kaggle](https://www.kaggle.com/datasets/vijayuv/onlineretail)
   - Đặt vào thư mục `data/raw/`

### Bước 2: Thực hiện phân tích

1. **Data Preprocessing:**

   - Mở `notebooks/data_preprocessing.ipynb`
   - Chạy từng cell để load, clean và import dữ liệu vào PostgreSQL

2. **RFM Analysis:**

   - Mở `notebooks/rfm_analysis.ipynb`
   - Thực hiện phân khúc khách hàng dựa trên RFM scores

3. **Cohort Analysis:**
   - Mở `notebooks/cohort_analysis.ipynb`
   - Phân tích retention rate theo cohorts

## 🛠️ Công nghệ sử dụng

- **Database:** PostgreSQL (Docker)
- **Python Libraries:**
  - pandas, numpy (Data manipulation)
  - matplotlib, seaborn, plotly (Visualization)
  - psycopg2, sqlalchemy (Database connection)
  - jupyter (Notebooks)

## 📊 Kết quả mong đợi

### RFM Analysis

- Phân khúc khách hàng thành 11 nhóm (Champions, Loyal Customers, At Risk, etc.)
- Visualizations: 3D scatter plots, heatmaps, segment distribution
- Insights và recommendations cho từng segment

### Cohort Analysis

- Retention heatmap theo tháng
- Retention curves và performance comparison
- Insights về customer lifetime và churn patterns

## 🎯 Kỹ năng đạt được

- **SQL:** JOIN, Aggregation, Window functions, CTEs
- **Customer Analytics:** RFM modeling, Cohort analysis
- **Data Visualization:** Heatmaps, interactive plots
- **Database Management:** PostgreSQL, Docker

## 📈 Sample Outputs

### RFM Segmentation

```
Customer Segment Summary:
- Champions: 500 customers (15.2%)
- Loyal Customers: 800 customers (24.3%)
- At Risk: 300 customers (9.1%)
...
```

### Cohort Retention

```
Average Retention Rates:
- Month 1: 85.2%
- Month 3: 45.8%
- Month 6: 28.3%
- Month 12: 18.7%
```

## 🔗 Kết nối Database

- **PostgreSQL:** localhost:5432
- **Database:** ecommerce_db
- **Username:** admin
- **Password:** password123
- **pgAdmin:** http://localhost:8080

## 📝 Ghi chú

- Đảm bảo Docker đã được cài đặt và chạy
- Dataset gốc có khoảng 500K+ records
- Thời gian xử lý có thể mất vài phút cho large datasets
- Tất cả visualizations được lưu trong notebooks

## 🤝 Đóng góp

Mọi đóng góp và cải thiện đều được chào đón! Vui lòng tạo issue hoặc pull request.

---

**Nguồn dữ liệu:** [Online Retail Dataset - Kaggle](https://www.kaggle.com/datasets/vijayuv/onlineretail)
