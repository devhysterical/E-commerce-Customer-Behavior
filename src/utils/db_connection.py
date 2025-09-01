import psycopg2
import pandas as pd
from sqlalchemy import create_engine
import os


class DatabaseConnection:
    def __init__(self):
        self.host = "localhost"
        self.port = "5432"
        self.database = "ecommerce_db"
        self.username = "admin"
        self.password = "password123"

    def get_connection(self):
        """Tạo kết nối PostgreSQL"""
        try:
            conn = psycopg2.connect(
                host=self.host,
                port=self.port,
                database=self.database,
                user=self.username,
                password=self.password,
            )
            return conn
        except Exception as e:
            print(f"Error connecting to database: {e}")
            return None

    def get_engine(self):
        """Tạo SQLAlchemy engine"""
        connection_string = f"postgresql://{self.username}:{self.password}@{self.host}:{self.port}/{self.database}"
        return create_engine(connection_string)

    def execute_query(self, query):
        """Thực thi query và trả về DataFrame"""
        engine = self.get_engine()
        return pd.read_sql(query, engine)
