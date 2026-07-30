"""
migrate_collateral.py — Collateral columns migration
=====================================================
Replaces the single `collateral VARCHAR(100)` column on the `borrowers` table
with four structured columns:

    collateral_type        VARCHAR(50)
    collateral_description VARCHAR(150)
    collateral_size        VARCHAR(80)
    collateral_location    VARCHAR(150)

The script is idempotent: it checks INFORMATION_SCHEMA.COLUMNS before each
ALTER TABLE so it can be run more than once without error.

Requirements addressed: 3.1, 3.2
"""

import sys
from database_setup import get_connection


def column_exists(cursor, table: str, column: str) -> bool:
    """Return True if *column* already exists on *table* in Bim_Loan_System."""
    cursor.execute(
        """
        SELECT COUNT(*)
        FROM INFORMATION_SCHEMA.COLUMNS
        WHERE TABLE_SCHEMA = 'Bim_Loan_System'
          AND TABLE_NAME   = %s
          AND COLUMN_NAME  = %s
        """,
        (table, column),
    )
    (count,) = cursor.fetchone()
    return count > 0


def main():
    try:
        conn = get_connection()
        cursor = conn.cursor()

        # ── Step 1: Add collateral_type ──────────────────────────────────────
        if not column_exists(cursor, "borrowers", "collateral_type"):
            print("Adding column: collateral_type ...")
            cursor.execute(
                "ALTER TABLE borrowers ADD COLUMN collateral_type VARCHAR(50)"
            )
            conn.commit()
            print("  Done.")
        else:
            print("Column collateral_type already exists — skipping.")

        # ── Step 2: Add collateral_description ──────────────────────────────
        if not column_exists(cursor, "borrowers", "collateral_description"):
            print("Adding column: collateral_description ...")
            cursor.execute(
                "ALTER TABLE borrowers ADD COLUMN collateral_description VARCHAR(150)"
            )
            conn.commit()
            print("  Done.")
        else:
            print("Column collateral_description already exists — skipping.")

        # ── Step 3: Add collateral_size ──────────────────────────────────────
        if not column_exists(cursor, "borrowers", "collateral_size"):
            print("Adding column: collateral_size ...")
            cursor.execute(
                "ALTER TABLE borrowers ADD COLUMN collateral_size VARCHAR(80)"
            )
            conn.commit()
            print("  Done.")
        else:
            print("Column collateral_size already exists — skipping.")

        # ── Step 4: Add collateral_location ─────────────────────────────────
        if not column_exists(cursor, "borrowers", "collateral_location"):
            print("Adding column: collateral_location ...")
            cursor.execute(
                "ALTER TABLE borrowers ADD COLUMN collateral_location VARCHAR(150)"
            )
            conn.commit()
            print("  Done.")
        else:
            print("Column collateral_location already exists — skipping.")

        # ── Step 5: Copy existing data into collateral_description ───────────
        if column_exists(cursor, "borrowers", "collateral"):
            print("Copying data: collateral -> collateral_description ...")
            cursor.execute(
                "UPDATE borrowers SET collateral_description = collateral"
            )
            conn.commit()
            print(f"  {cursor.rowcount} row(s) updated.")
        else:
            print("Column collateral not found — data copy skipped.")

        # ── Step 6: Drop the old collateral column ───────────────────────────
        if column_exists(cursor, "borrowers", "collateral"):
            print("Dropping column: collateral ...")
            cursor.execute("ALTER TABLE borrowers DROP COLUMN collateral")
            conn.commit()
            print("  Done.")
        else:
            print("Column collateral already removed — skipping.")

        cursor.close()
        conn.close()

        print("\nMigration complete.")

    except Exception as exc:
        print(f"Migration failed: {exc}")
        sys.exit(1)


if __name__ == "__main__":
    main()
