
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parents[1] / "outputs" / "zippto_analysis.sqlite"

if not DB_PATH.exists():
    print("Database not found:", DB_PATH)
    print("First run your data analysis pipeline.")
    raise SystemExit

connection = sqlite3.connect(DB_PATH)
cursor = connection.cursor()

# Display all available tables
cursor.execute("""
    SELECT name
    FROM sqlite_master
    WHERE type = 'table'
    ORDER BY name
""")

tables = [row[0] for row in cursor.fetchall()]

print("\nDATABASE TABLES")
print("----------------")

for table in tables:
    print(f"\nTable: {table}")

    cursor.execute(f'SELECT COUNT(*) FROM "{table}"')
    print("Rows:", cursor.fetchone()[0])

    cursor.execute(f'PRAGMA table_info("{table}")')
    columns = cursor.fetchall()

    print("Columns:")
    for column in columns:
        print(" -", column[1], "|", column[2])

connection.close()

print("\nDatabase inspection completed.")
