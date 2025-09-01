from src.utils.db_connection import DatabaseConnection


def test_connection():
    try:
        print("Testing database connection...")
        db = DatabaseConnection()
        result = db.execute_query("SELECT version()")
        print("✅ Database connected successfully!")
        print("PostgreSQL version:", result.iloc[0, 0])
        return True
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        return False


if __name__ == "__main__":
    test_connection()
