"""
add_time_paid_column.py — One-time migration: adds time_paid column to repayments table.

Safe to run multiple times (idempotent — checks INFORMATION_SCHEMA first).
"""

from database_setup import get_connection


def add_time_paid_column():
    connection = get_connection()
    cursor = connection.cursor()

    try:
        # Check if column already exists
        cursor.execute(
            """
            SELECT COUNT(*)
            FROM INFORMATION_SCHEMA.COLUMNS
            WHERE TABLE_SCHEMA = DATABASE()
              AND TABLE_NAME   = 'repayments'
              AND COLUMN_NAME  = 'time_paid'
            """
        )
        (exists,) = cursor.fetchone()

        if exists:
            print("Column 'time_paid' already exists in 'repayments'. Nothing to do.")
        else:
            cursor.execute(
                "ALTER TABLE repayments ADD COLUMN time_paid TIME DEFAULT NULL AFTER date_paid"
            )
            connection.commit()
            print("Column 'time_paid' successfully added to 'repayments'.")

    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":
    add_time_paid_column()
