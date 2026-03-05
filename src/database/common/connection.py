import os
import psycopg2
from psycopg2 import pool
from contextlib import contextmanager

from dotenv import load_dotenv

# Load .env file
load_dotenv()

class DatabaseConnectionPool:
    """
    To create connection to the PostgreSQL database. Follows:
    1. DatabaseConnectionPool.initialize() to set up the connection pool.
    2. with DatabaseConnectionPool.get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(${YOUR_SQL})
            res = cur.fetchone() or cur.fetchall() # If this is a SELECT query.
    """

    _pool = None 

    @classmethod
    def initialize(cls):
        """Initialize the connection pool."""
        if cls._pool is None:
            try:
                cls._pool = psycopg2.pool.SimpleConnectionPool(
                    minconn=1, 
                    maxconn=10,
                    host=os.getenv("DB_HOST", "localhost"),
                    database=os.getenv("DB_NAME", "gemini_chat"),
                    user=os.getenv("DB_USER", "postgres"),
                    password=os.getenv("DB_PASS"),
                    port=os.getenv("DB_PORT", "5432")
                )
                if cls._pool:
                    print("✅ Connection pool created successfully!")
            except Exception as e:
                print(f"❌ Error creating connection pool: {e}")
                cls._pool = None
                raise
    
    @classmethod
    @contextmanager
    def get_connection(cls):
        """
        Context manager to get a connection from the pool.
        Usage:
            with DatabaseConnectionPool.get_connection() as conn:
                # Use conn here.
        """
        if cls._pool is None:
            raise Exception("Connection pool is not initialized. Call DatabaseConnectionPool.initialize() first.")

        conn = None
        try:
            conn = cls._pool.getconn()
            yield conn
            conn.commit()
        except Exception as e:
            if conn:
                conn.rollback()

            print(f"⚠️ Transaction rolled back due to error: {e}")
            raise
        finally:
            if conn:
                cls._pool.putconn(conn)

    @classmethod
    def close_all_connections(cls):
        """Close all connections in the pool."""
        if cls._pool:
            cls._pool.closeall()
            print("✅ All connections in the pool have been closed.")
