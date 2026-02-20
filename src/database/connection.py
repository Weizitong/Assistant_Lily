import os
import psycopg2
from dotenv import load_dotenv

# Load .env file
load_dotenv()

def get_connection():
    """
    Establish a connection to the PostgreSQL database using credentials from environment variables.
    """
    try:
        conn = psycopg2.connect(
            host=os.getenv("DB_HOST", "localhost"),
            database=os.getenv("DB_NAME", "gemini_chat"),
            user=os.getenv("DB_USER", "postgres"),
            password=os.getenv("DB_PASS"),
            port=os.getenv("DB_PORT", "5432")
        )
        return conn
    except Exception as e:
        print(f"❌ Failed to connect to the database: {e}")
        print("💡 Please check: 1. Is the Docker container running? 2. Is the .env password correct?")
        return None

if __name__ == "__main__":
    # Simple connection test
    conn = get_connection()
    if conn:
        print("✅ Database connection successful! Pipeline is clear.")
        conn.close()