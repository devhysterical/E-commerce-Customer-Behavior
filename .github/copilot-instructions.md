# E-commerce Customer Behavior Analysis Project

## Project Overview

This project analyzes e-commerce customer behavior using the Online Retail dataset from Kaggle. It includes:

- PostgreSQL database setup with Docker
- RFM Analysis (Recency, Frequency, Monetary)
- Cohort Analysis
- Python notebooks for data analysis and visualization

## Project Structure

- `data/`: Raw and processed datasets
- `sql/`: SQL scripts for database operations
- `notebooks/`: Jupyter notebooks for analysis
- `src/`: Python utilities and database connections
- `docker/`: Docker configuration files

## Technologies Used

- PostgreSQL (with Docker)
- Python (pandas, matplotlib, seaborn, plotly)
- Jupyter Notebooks
- SQL for data analysis

## Completed Steps

✅ Project structure created
✅ Docker configuration setup
✅ Database connection utilities
✅ SQL scripts for table creation and analysis
✅ Data preprocessing notebook
✅ RFM analysis notebook
✅ Cohort analysis notebook
✅ Documentation completed

## Next Steps

1. Download dataset from Kaggle: https://www.kaggle.com/datasets/vijayuv/onlineretail
2. Place in `data/raw/online_retail.csv`
3. Start PostgreSQL: `cd docker && docker-compose up -d`
4. Run notebooks in order: data_preprocessing → rfm_analysis → cohort_analysis
