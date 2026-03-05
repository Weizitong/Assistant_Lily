from database.common.connection import DatabaseConnectionPool

def create_tables():
    sql = """
        CREATE TABLE IF NOT EXISTS inventory (
        id SERIAL PRIMARY KEY,
        item_name VARCHAR(100) NOT NULL UNIQUE, -- 物品名称，如 '丑橘', '青椒'
        category VARCHAR(50),                   -- 类别：蔬菜, 水果, 肉蛋奶, 调料
        quantity DECIMAL(10, 2) DEFAULT 0,      -- 当前数量 (用 Decimal 处理 0.5 瓶酱油的情况)
        unit VARCHAR(20),                       -- 单位：根, 瓶, kg, 包
        min_threshold DECIMAL(10, 2) DEFAULT 1, -- 最小库存警戒线 (当数量低于这个值，Gemini 建议购买)
        expiry_date DATE,                       -- 过期日期/最佳食用日期
        storage_location VARCHAR(50),           -- 存放位置：冰箱, 冷藏室, 储藏柜
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """
    
    with DatabaseConnectionPool.get_connection() as conn:
        with conn.cursor() as cur:
            cur = conn.cursor()
            cur.execute(sql)
            print("✅ Table 'inventory' is ready!")

def test_connection():
    """Test database connection and table access."""
    sql = "SELECT * FROM inventory LIMIT 1;"

    with DatabaseConnectionPool.get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(sql)
            res = cur.fetchone()
            if res:
                print("✅ Database connection test successful! data:", res)
            else:
                print("⚠️ Connected, but table is empty.")


# TODO: Might be worthy to split query and ingest operations to 2 wrappers.
def sql_executor(sql, params=None):
    """
    Execute arbitrary SQL with optional parameters.
    Will return results for SELECT queries.
    and the number of affected rows for UPDATE/DELETE/INSERT
    """
    try:
        with DatabaseConnectionPool.get_connection() as conn:
            with conn.cursor() as cur:
                if params:
                    cur.execute(sql, params)    
                else:
                    cur.execute(sql)

                if sql.strip().upper().startswith("SELECT"):
                    results = cur.fetchall()
                    print(f"✅ SQL executed successfully, retrieved {len(results)} rows")
                    return results
                else:
                    print("✅ SQL executed successfully")
                    return cur.rowcount
    except Exception as e:
        print(f"❌ Error executing SQL: {e}")
        return False

if __name__ == "__main__":
    print("Beginning database setup test...")
    try:
        DatabaseConnectionPool.initialize()
        test_connection()
    except Exception as e:
        print(f"❌ Error setting up database: {e}")
    finally:
        DatabaseConnectionPool.close_all_connections()
        print("✅ Database setup test complete and connections closed.")