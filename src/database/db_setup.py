from src.database.connection import get_connection

def create_tables():
    sql = """
    CREATE TABLE IF NOT EXISTS chat_logs (
        id SERIAL PRIMARY KEY,
        role VARCHAR(20) NOT NULL,        -- 'user' or 'model'
        content TEXT NOT NULL,            -- Chat content
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """
    conn = get_connection()
    if conn:
        try:
            cur = conn.cursor()
            cur.execute(sql)
            conn.commit()
            print("✅ Table 'chat_logs' is ready!")
            cur.close()
        except Exception as e:
            print(f"❌ Failed to create table: {e}")
        finally:
            conn.close()

if __name__ == "__main__":
    create_tables()