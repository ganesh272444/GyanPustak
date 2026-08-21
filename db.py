import mysql.connector
from mysql.connector import pooling

db_config = {
    "host": "localhost",
    "user": "root",
    "password": "2005",
    "database": "project"
}

pool = pooling.MySQLConnectionPool(pool_name="gp_pool", pool_size=10, **db_config)

def get_conn():
    return pool.get_connection()

def execute_query(query, params=None, fetch=True, commit=False):
    conn = get_conn()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(query, params or ())
        if commit:
            conn.commit()
            return cursor.lastrowid
        if fetch:
            return cursor.fetchall()
        return None
    except mysql.connector.Error as e:
        if commit:
            conn.rollback()
        raise e
    finally:
        cursor.close()
        conn.close()

def execute_transaction(queries_params):
    conn = get_conn()
    cursor = conn.cursor(dictionary=True)
    try:
        for q, p in queries_params:
            cursor.execute(q, p or ())
        conn.commit()
        return True
    except mysql.connector.Error as e:
        conn.rollback()
        raise e
    finally:
        cursor.close()
        conn.close()