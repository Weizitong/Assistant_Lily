import os
import logging
import psycopg2
from psycopg2 import pool
from contextlib import contextmanager

from dotenv import load_dotenv

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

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
                    logger.info("Connection pool created successfully!")
            except Exception as e:
                logger.error(f"Error creating connection pool: {e}", exc_info=True)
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

            logger.warning(f"Transaction rolled back due to error: {e}", exc_info=True)
            raise
        finally:
            if conn:
                cls._pool.putconn(conn)

    @classmethod
    def close_all_connections(cls):
        """Close all connections in the pool."""
        if cls._pool:
            cls._pool.closeall()
            logger.info("All connections in the pool have been closed.")
