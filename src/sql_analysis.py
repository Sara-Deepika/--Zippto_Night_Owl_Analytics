import sqlite3
import pandas as pd
import os

# ==========================================
# 1. CREATE OUTPUT FOLDERS
# ==========================================

os.makedirs("outputs", exist_ok=True)

sql_output_folder = "outputs/sql_results"
os.makedirs(sql_output_folder, exist_ok=True)

# ==========================================
# 2. DATABASE CONNECTION
# ==========================================

database_path = "outputs/zippto_analysis.sqlite"

conn = sqlite3.connect(database_path)

try:

    # ======================================
    # 3. LOAD CLEANED DATA
    # ======================================

    orders = pd.read_csv(
        "data/processed/clean_delivered_orders.csv"
    )

    orders["created_ist"] = pd.to_datetime(
        orders["created_ist"],
        errors="coerce"
    )

    # ======================================
    # 4. FILTER FROM LAUNCH DATE
    # ======================================

    launch_date = pd.Timestamp("2026-09-28")

    orders = orders[
        orders["created_ist"] >= launch_date
    ].copy()

    print("\nLoaded Orders:", len(orders))

    # ======================================
    # 5. CREATE DATABASE TABLE
    # ======================================

    orders.to_sql(
        "orders",
        conn,
        if_exists="replace",
        index=False
    )

    print("Database table created successfully!")

    # ======================================
    # 6. SQL BUSINESS QUESTIONS
    # ======================================

    queries = {

        "Q1_Total_Delivered_Orders": """
            SELECT COUNT(*) AS total_orders
            FROM orders
        """,

        "Q2_City_Wise_GMV": """
            SELECT
                city,
                ROUND(SUM(gmv), 2) AS total_gmv
            FROM orders
            GROUP BY city
            ORDER BY total_gmv DESC
        """,

        "Q3_Night_Orders": """
            SELECT COUNT(*) AS night_orders
            FROM orders
            WHERE order_period = 'Night'
        """,

        "Q4_Average_Order_Value": """
            SELECT
                order_period,
                ROUND(AVG(gmv), 2) AS average_gmv
            FROM orders
            GROUP BY order_period
        """,

        "Q5_On_Time_Delivery": """
            SELECT
                order_period,
                ROUND(AVG(on_time) * 100, 2)
                    AS on_time_percentage
            FROM orders
            WHERE on_time IS NOT NULL
            GROUP BY order_period
        """,

        "Q6_Total_Orders_By_City": """
            SELECT
                city,
                COUNT(*) AS total_orders
            FROM orders
            GROUP BY city
            ORDER BY total_orders DESC
        """,

        "Q7_Night_Orders_By_City": """
            SELECT
                city,
                COUNT(*) AS night_orders
            FROM orders
            WHERE order_period = 'Night'
            GROUP BY city
            ORDER BY night_orders DESC
        """,

        "Q8_Night_Repeat_Customers": """
            SELECT COUNT(*) AS repeat_customers
            FROM (
                SELECT customer_id
                FROM orders
                WHERE order_period = 'Night'
                GROUP BY customer_id
                HAVING COUNT(*) >= 2
            )
        """,

        "Q9_Delivered_Dataset_Status": """
            SELECT
                status,
                COUNT(*) AS total_orders
            FROM orders
            GROUP BY status
        """,

        "Q10_Duplicate_Order_IDs": """
            SELECT
                COALESCE(SUM(order_count - 1), 0)
                    AS duplicate_order_rows
            FROM (
                SELECT
                    order_id,
                    COUNT(*) AS order_count
                FROM orders
                GROUP BY order_id
                HAVING COUNT(*) > 1
            )
        """,

        "Q11_Orders_By_Hour": """
            SELECT
                hour,
                COUNT(*) AS total_orders
            FROM orders
            GROUP BY hour
            ORDER BY hour
        """,

        "Q12_Top_20_Night_Customers": """
            SELECT
                customer_id,
                COUNT(*) AS night_orders
            FROM orders
            WHERE order_period = 'Night'
            GROUP BY customer_id
            ORDER BY night_orders DESC, customer_id
            LIMIT 20
        """
    }

    # ======================================
    # 7. EXECUTE AND SAVE SQL RESULTS
    # ======================================

    print("\nSQL BUSINESS ANALYSIS STARTED")

    for question, query in queries.items():

        print("\n" + "=" * 55)
        print(question)
        print("=" * 55)

        # Execute SQL query
        result = pd.read_sql_query(
            query,
            conn
        )

        # Display result
        print(result.to_string(index=False))

        # Save result as CSV
        file_path = os.path.join(
            sql_output_folder,
            question.lower() + ".csv"
        )

        result.to_csv(
            file_path,
            index=False
        )

        print("\nCSV Saved:", file_path)

    # ======================================
    # 8. SAVE SQL SUMMARY
    # ======================================

    summary = {
        "metric": [
            "Total Delivered Orders",
            "Total Night Orders",
            "Total Day Orders",
            "Duplicate Order IDs"
        ],
        "value": [
            len(orders),
            int(
                (orders["order_period"] == "Night").sum()
            ),
            int(
                (orders["order_period"] == "Day").sum()
            ),
            int(
                pd.read_sql_query(
                    queries["Q10_Duplicate_Order_IDs"],
                    conn
                ).iloc[0, 0]
            )
        ]
    }

    summary_df = pd.DataFrame(summary)

    summary_df.to_csv(
        os.path.join(
            sql_output_folder,
            "sql_summary.csv"
        ),
        index=False
    )

    print("\nSQL Summary Saved Successfully!")

    # ======================================
    # 9. FINAL STATUS
    # ======================================

    print("\n" + "=" * 55)
    print("SQL ANALYSIS COMPLETED SUCCESSFULLY!")
    print("=" * 55)

    print("Total SQL Queries:", len(queries))
    print("CSV Files Saved:", len(queries) + 1)
    print("Database:", database_path)
    print("Results Folder:", sql_output_folder)

finally:

    conn.close()
