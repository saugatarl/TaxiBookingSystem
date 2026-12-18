import mysql.connector

from config import DB_CONFIG


def transaction(steps):
    connection = mysql.connector.connect(**DB_CONFIG)
    cursor = connection.cursor(dictionary=True, buffered=True)
    try:
        result = steps(cursor)
        connection.commit()
        return result
    except Exception:
        connection.rollback()
        raise
    finally:
        cursor.close()
        connection.close()


def query(sql, values=()):
    """Returns rows for SELECT, otherwise the number of rows changed."""
    def run(cursor):
        cursor.execute(sql, values)
        return cursor.fetchall() if cursor.with_rows else cursor.rowcount

    return transaction(run)
