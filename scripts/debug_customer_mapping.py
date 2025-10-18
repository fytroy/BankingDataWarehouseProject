import pyodbc
import pandas as pd

def debug_customer_mapping():
    """Debug why customer IDs don't match"""
    server = 'localhost'
    database = 'BankingWarehouse'
    driver = 'ODBC Driver 17 for SQL Server'
    connection_string = f"DRIVER={{{driver}}};SERVER={server};DATABASE={database};Trusted_Connection=yes;"

    try:
        conn = pyodbc.connect(connection_string)
        cursor = conn.cursor()

        print("🔍 Debugging Customer ID Mapping Issue")
        print("=" * 60)

        # Check customer IDs in both tables
        print("\n1. Customer ID Analysis:")

        # Get sample customer IDs from staging transactions
        cursor.execute("SELECT DISTINCT TOP 10 customer_id FROM Staging_Transactions ORDER BY customer_id")
        staging_customers = [row[0] for row in cursor.fetchall()]
        print(f"   Sample Customer IDs from Staging_Transactions:")
        for cust_id in staging_customers:
            print(f"     {cust_id}")

        # Get sample customer IDs from Dim_Customer
        cursor.execute("SELECT DISTINCT TOP 10 CustomerID FROM Dim_Customer ORDER BY CustomerID")
        dim_customers = [row[0] for row in cursor.fetchall()]
        print(f"   Sample Customer IDs from Dim_Customer:")
        for cust_id in dim_customers:
            print(f"     {cust_id}")

        # Check if there's a pattern mismatch
        print(f"\n2. Pattern Analysis:")
        if staging_customers and dim_customers:
            staging_pattern = staging_customers[0]
            dim_pattern = dim_customers[0]
            print(f"   Staging pattern: {staging_pattern}")
            print(f"   Dim pattern: {dim_pattern}")

        # Check the actual mapping issue
        print(f"\n3. Checking specific mapping:")
        cursor.execute("""
                       SELECT TOP 5 
                st.customer_id as StagingCustomerID,
                           dc.CustomerID as DimCustomerID,
                              CASE WHEN st.customer_id = dc.CustomerID THEN 'MATCH' ELSE 'NO MATCH' END as Status
                       FROM Staging_Transactions st
                                CROSS JOIN Dim_Customer dc
                       WHERE st.customer_id LIKE '%' + SUBSTRING(dc.CustomerID, 5, 10) + '%'
                          OR dc.CustomerID LIKE '%' + SUBSTRING(st.customer_id, 5, 10) + '%'
                       """)

        potential_matches = cursor.fetchall()
        if potential_matches:
            print("   Potential matches found:")
            for match in potential_matches:
                print(f"     {match[0]} -> {match[1]} : {match[2]}")
        else:
            print("   No potential matches found with substring search")

        # Check the data generation issue
        print(f"\n4. Data Generation Issue Analysis:")

        # Count unique customers in staging transactions
        cursor.execute("SELECT COUNT(DISTINCT customer_id) FROM Staging_Transactions")
        unique_staging_customers = cursor.fetchone()[0]
        print(f"   Unique customers in Staging_Transactions: {unique_staging_customers}")

        # Count unique customers in Dim_Customer
        cursor.execute("SELECT COUNT(DISTINCT CustomerID) FROM Dim_Customer")
        unique_dim_customers = cursor.fetchone()[0]
        print(f"   Unique customers in Dim_Customer: {unique_dim_customers}")

        # Check if customer IDs follow the same pattern
        cursor.execute("""
                       SELECT TOP 1 
                st.customer_id as StagingSample,
                           dc.CustomerID as DimSample
                       FROM Staging_Transactions st, Dim_Customer dc
                       """)
        sample = cursor.fetchone()
        print(f"   Sample comparison:")
        print(f"     Staging: {sample[0]}")
        print(f"     Dim: {sample[1]}")

        # The issue is likely in the data generator - let's check the pattern
        print(f"\n5. Customer ID Pattern Analysis:")
        cursor.execute("""
                       SELECT
                           LEFT(customer_id, 4) as StagingPrefix,
                           COUNT(*) as Count
                       FROM Staging_Transactions
                       GROUP BY LEFT(customer_id, 4)
                       ORDER BY Count DESC
                       """)
        staging_prefixes = cursor.fetchall()
        print(f"   Staging customer ID prefixes:")
        for prefix in staging_prefixes:
            print(f"     {prefix[0]}: {prefix[1]} transactions")

        cursor.execute("""
                       SELECT
                           LEFT(CustomerID, 4) as DimPrefix,
                           COUNT(*) as Count
                       FROM Dim_Customer
                       GROUP BY LEFT(CustomerID, 4)
                       ORDER BY Count DESC
                       """)
        dim_prefixes = cursor.fetchall()
        print(f"   Dim customer ID prefixes:")
        for prefix in dim_prefixes:
            print(f"     {prefix[0]}: {prefix[1]} customers")

        conn.close()

    except Exception as e:
        print(f"❌ Error during customer mapping debug: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug_customer_mapping()