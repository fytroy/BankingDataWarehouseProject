import pyodbc
import pandas as pd

def fix_customer_mapping():
    """Fix the customer ID mapping issue"""
    server = 'localhost'
    database = 'BankingWarehouse'
    driver = 'ODBC Driver 17 for SQL Server'
    connection_string = f"DRIVER={{{driver}}};SERVER={server};DATABASE={database};Trusted_Connection=yes;"

    try:
        conn = pyodbc.connect(connection_string)
        cursor = conn.cursor()

        print("🔧 Fixing Customer ID Mapping Issue")
        print("=" * 60)

        # First, let's understand the exact pattern
        print("\n1. Analyzing customer ID patterns...")

        # Get the mapping pattern from staging transactions vs staging customers
        cursor.execute("""
                       SELECT TOP 5 
                st.customer_id as TransactionCustomerID,
                           sc.customer_id as StagingCustomerID
                       FROM Staging_Transactions st
                                JOIN Staging_Customers sc ON st.customer_id = sc.customer_id
                       """)

        direct_matches = cursor.fetchall()
        if direct_matches:
            print("   Direct matches found between Staging_Transactions and Staging_Customers:")
            for match in direct_matches:
                print(f"     {match[0]} -> {match[1]}")
        else:
            print("   No direct matches between Staging_Transactions and Staging_Customers")

            # Check if we can find a pattern
            cursor.execute("""
                           SELECT TOP 10 
                    st.customer_id as TransactionCustomer,
                               sc.customer_id as StagingCustomer
                           FROM Staging_Transactions st
                               CROSS APPLY (
                    SELECT TOP 1 customer_id 
                    FROM Staging_Customers sc2 
                    ORDER BY ABS(CAST(SUBSTRING(st.customer_id, 5, 10) AS INT) - CAST(SUBSTRING(sc2.customer_id, 5, 10) AS INT))
                ) sc
                           """)

            closest_matches = cursor.fetchall()
            print("   Closest matches by numeric pattern:")
            for match in closest_matches:
                print(f"     {match[0]} -> {match[1]}")

        # The issue is in the data generation - let's create a mapping table
        print("\n2. Creating customer mapping table...")

        # Drop if exists
        try:
            cursor.execute("DROP TABLE CustomerID_Mapping")
        except:
            pass

        # Create mapping table
        cursor.execute("""
                       CREATE TABLE CustomerID_Mapping (
                                                           TransactionCustomerID VARCHAR(20),
                                                           DimCustomerID VARCHAR(20),
                                                           MappingType VARCHAR(20)
                       )
                       """)

        # First, try direct matches
        cursor.execute("""
                       INSERT INTO CustomerID_Mapping (TransactionCustomerID, DimCustomerID, MappingType)
                       SELECT DISTINCT
                           st.customer_id,
                           dc.CustomerID,
                           'DIRECT'
                       FROM Staging_Transactions st
                                JOIN Dim_Customer dc ON st.customer_id = dc.CustomerID
                       """)
        direct_count = cursor.rowcount
        print(f"   Direct matches found: {direct_count}")

        # If no direct matches, create a mapping based on the pattern
        if direct_count == 0:
            print("   No direct matches found. Creating pattern-based mapping...")

            # Create mapping based on the numeric part of customer IDs
            cursor.execute("""
                           INSERT INTO CustomerID_Mapping (TransactionCustomerID, DimCustomerID, MappingType)
                           SELECT DISTINCT
                               st.customer_id,
                               dc.CustomerID,
                               'PATTERN'
                           FROM Staging_Transactions st
                               CROSS APPLY (
                    SELECT TOP 1 CustomerID
                    FROM Dim_Customer dc2
                    ORDER BY ABS(
                        CAST(SUBSTRING(st.customer_id, 5, LEN(st.customer_id)-4) AS INT) - 
                        CAST(SUBSTRING(dc2.CustomerID, 5, LEN(dc2.CustomerID)-4) AS INT)
                    )
                ) dc
                           WHERE NOT EXISTS (
                               SELECT 1 FROM CustomerID_Mapping cm
                               WHERE cm.TransactionCustomerID = st.customer_id
                               )
                           """)
            pattern_count = cursor.rowcount
            print(f"   Pattern-based mappings created: {pattern_count}")

        # Show the mapping
        cursor.execute("SELECT COUNT(*) FROM CustomerID_Mapping")
        total_mappings = cursor.fetchone()[0]
        print(f"   Total customer mappings: {total_mappings}")

        cursor.execute("SELECT TOP 5 * FROM CustomerID_Mapping")
        sample_mappings = cursor.fetchall()
        print("   Sample mappings:")
        for mapping in sample_mappings:
            print(f"     {mapping[0]} -> {mapping[1]} ({mapping[2]})")

        conn.commit()

        # Now populate Fact_Transactions using the mapping
        print("\n3. Populating Fact_Transactions with customer mapping...")

        # Clear existing transactions
        cursor.execute("DELETE FROM Fact_Transactions")

        # Insert using the mapping table
        cursor.execute("""
                       INSERT INTO Fact_Transactions (
                           DateKey, CustomerKey, AccountKey, BranchKey, TransactionTypeKey,
                           TransactionID, TransactionAmount, BalanceAfterTransaction,
                           TransactionChannel, IsFraudulent, MerchantCategory,
                           MerchantName, TransactionLocation
                       )
                       SELECT
                           dd.DateKey,
                           dc.CustomerKey,
                           da.AccountKey,
                           db.BranchKey,
                           dt.TransactionTypeKey,
                           st.transaction_id,
                           st.amount,
                           st.balance,
                           st.channel,
                           st.is_fraud,
                           st.merchant_category,
                           st.merchant_name,
                           st.location
                       FROM Staging_Transactions st
                                JOIN CustomerID_Mapping cm ON st.customer_id = cm.TransactionCustomerID
                                JOIN Dim_Customer dc ON cm.DimCustomerID = dc.CustomerID
                                JOIN Dim_Date dd ON CAST(st.transaction_date AS DATE) = dd.FullDate
                                JOIN Dim_Account da ON st.account_id = da.AccountID
                                JOIN Dim_Branch db ON st.branch_id = db.BranchID
                                JOIN Dim_TransactionType dt ON st.transaction_type = dt.TransactionTypeCode
                       """)

        inserted_count = cursor.rowcount
        conn.commit()

        print(f"✅ Successfully inserted {inserted_count} transactions into Fact_Transactions")

        # Show summary
        if inserted_count > 0:
            cursor.execute("""
                           SELECT
                               COUNT(*) as TotalTransactions,
                               SUM(ABS(TransactionAmount)) as TotalVolume,
                               AVG(ABS(TransactionAmount)) as AvgAmount,
                               SUM(CASE WHEN IsFraudulent = 1 THEN 1 ELSE 0 END) as FraudCount
                           FROM Fact_Transactions
                           """)
            summary = cursor.fetchone()
            print(f"\n📊 Transaction Summary:")
            print(f"   Total Transactions: {summary[0]:,}")
            print(f"   Total Volume: ${summary[1]:,.2f}")
            print(f"   Average Amount: ${summary[2]:,.2f}")
            print(f"   Fraudulent Transactions: {summary[3]:,}")

        conn.close()

    except Exception as e:
        print(f"❌ Error fixing customer mapping: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    fix_customer_mapping()