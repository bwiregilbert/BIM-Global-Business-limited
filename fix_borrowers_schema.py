"""
fix_borrowers_schema.py
Idempotent script that adds any missing columns to the borrowers table.
Safe to run multiple times.
"""
from database_setup import get_connection

# Columns to ensure exist: (column_name, definition, after_column)
REQUIRED_COLUMNS = [
    ("occupation",             "VARCHAR(60) NOT NULL DEFAULT ''", "address"),
    ("collateral_type",        "VARCHAR(50)",                     "occupation"),
    ("collateral_description", "VARCHAR(150)",                    "collateral_type"),
    ("collateral_size",        "VARCHAR(80)",                     "collateral_description"),
    ("collateral_location",    "VARCHAR(150)",                    "collateral_size"),
    ("guarantor_name",         "VARCHAR(50)",                     "id_number"),
    ("guarantor_phone",        "VARCHAR(20)",                     "guarantor_name"),
]

conn = get_connection()
cursor = conn.cursor()

# Fetch existing column names
cursor.execute("""
    SELECT COLUMN_NAME
    FROM INFORMATION_SCHEMA.COLUMNS
    WHERE TABLE_SCHEMA = 'Bim_Loan_System'
    AND TABLE_NAME = 'borrowers'
""")
existing = {row[0].lower() for row in cursor.fetchall()}

for col_name, col_def, after_col in REQUIRED_COLUMNS:
    if col_name.lower() in existing:
        print(f"  [SKIP]  '{col_name}' already exists.")
    else:
        sql = (
            f"ALTER TABLE borrowers "
            f"ADD COLUMN {col_name} {col_def} AFTER {after_col}"
        )
        print(f"  [ADD]   Executing: {sql}")
        cursor.execute(sql)
        conn.commit()
        print(f"          -> '{col_name}' added successfully.")

cursor.close()
conn.close()
print("\nDone. borrowers schema is now up to date.")
