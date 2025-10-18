import pyodbc
import pandas as pd

def debug_transactions():
    """Debug why transactions aren't being inserted"""
    server = 'localhost'
    database = 'BankingWarehouse'
    driver = 'ODBC Driver 17 for SQL Server'
    connection_string = f"DRIVER={{{driver}}};SERVER={server};DATABASE={database};Trusted_Connection=yes;"

    try:
        conn = pyodbc.connect(connection_string)
        cursor = conn.cursor()

        print("🔍 Debugging Fact_Transactions population...")
        print("=" * 60)

        # Check staging transactions
        print("\n1. Checking Staging_Transactions:")
        cursor.execute("SELECT COUNT(*) FROM Staging_Transactions")
        staging_count = cursor.fetchone()[0]
        print(f"   Staging_Transactions: {staging_count} rows")

        # Check if we have matching records in dimension tables
        print("\n2. Checking dimension table matches:")

        # Check customer matches
        cursor.execute("""
                       SELECT COUNT(DISTINCT st.customer_id) as UniqueCustomersInStaging,
                              COUNT(DISTINCT dc.CustomerID) as UniqueCustomersInDim
                       FROM Staging_Transactions st
                                LEFT JOIN Dim_Customer dc ON st.customer_id = dc.CustomerID
                       """)
        customer_match = cursor.fetchone()
        print(f"   Customer matches: {customer_match[1]}/{customer_match[0]} matched")

        # Check account matches
        cursor.execute("""
                       SELECT COUNT(DISTINCT st.account_id) as UniqueAccountsInStaging,
                              COUNT(DISTINCT da.AccountID) as UniqueAccountsInDim
                       FROM Staging_Transactions st
                                LEFT JOIN Dim_Account da ON st.account_id = da.AccountID
                       """)
        account_match = cursor.fetchone()
        print(f"   Account matches: {account_match[1]}/{account_match[0]} matched")

        # Check branch matches
        cursor.execute("""
                       SELECT COUNT(DISTINCT st.branch_id) as UniqueBranchesInStaging,
                              COUNT(DISTINCT db.BranchID) as UniqueBranchesInDim
                       FROM Staging_Transactions st
                                LEFT JOIN Dim_Branch db ON st.branch_id = db.BranchID
                       """)
        branch_match = cursor.fetchone()
        print(f"   Branch matches: {branch_match[1]}/{branch_match[0]} matched")

        # Check transaction type matches
        cursor.execute("""
                       SELECT COUNT(DISTINCT st.transaction_type) as UniqueTypesInStaging,
                              COUNT(DISTINCT dt.TransactionTypeCode) as UniqueTypesInDim
                       FROM Staging_Transactions st
                                LEFT JOIN Dim_TransactionType dt ON st.transaction_type = dt.TransactionTypeCode
                       """)
        type_match = cursor.fetchone()
        print(f"   Transaction type matches: {type_match[1]}/{type_match[0]} matched")

        # Check date matches
        cursor.execute("""
                       SELECT COUNT(DISTINCT st.transaction_date) as UniqueDatesInStaging,
                              COUNT(DISTINCT dd.FullDate) as UniqueDatesInDim
                       FROM Staging_Transactions st
                                LEFT JOIN Dim_Date dd ON CAST(st.transaction_date AS DATE) = dd.FullDate
                       """)
        date_match = cursor.fetchone()
        print(f"   Date matches: {date_match[1]}/{date_match[0]} matched")

        # Show sample of staging data that should match
        print("\n3. Sample staging transactions with dimension lookups:")
        cursor.execute("""
                       SELECT TOP 5 
                st.transaction_id,
                           st.customer_id,
                              st.account_id,
                              st.branch_id,
                              st.transaction_type,
                              st.transaction_date,
                              dc.CustomerKey as CustomerMatch,
                              da.AccountKey as AccountMatch,
                              db.BranchKey as BranchMatch,
                              dt.TransactionTypeKey as TypeMatch,
                              dd.DateKey as DateMatch
                       FROM Staging_Transactions st
                                LEFT JOIN Dim_Customer dc ON st.customer_id = dc.CustomerID
                                LEFT JOIN Dim_Account da ON st.account_id = da.AccountID
                                LEFT JOIN Dim_Branch db ON st.branch_id = db.BranchID
                                LEFT JOIN Dim_TransactionType dt ON st.transaction_type = dt.TransactionTypeCode
                                LEFT JOIN Dim_Date dd ON CAST(st.transaction_date AS DATE) = dd.FullDate
                       """)

        sample_rows = cursor.fetchall()
        print("   Sample data:")
        for row in sample_rows:
            matches = [row[6] is not None, row[7] is not None, row[8] is not None, row[9] is not None, row[10] is not None]
            match_count = sum(matches)
            print(f"     TXN {row[0]}: {match_count}/5 dimensions matched")
            if match_count < 5:
                print(f"        Missing: ", end="")
                if row[6] is None: print("Customer ", end="")
                if row[7] is None: print("Account ", end="")
                if row[8] is None: print("Branch ", end="")
                if row[9] is None: print("Type ", end="")
                if row[10] is None: print("Date ", end="")
                print()

        # Test the insert with a small batch
        print("\n4. Testing insert with first 10 transactions:")
        cursor.execute("""
                       INSERT INTO Fact_Transactions (
                           DateKey, CustomerKey, AccountKey, BranchKey, TransactionTypeKey,
                           TransactionID, TransactionAmount, BalanceAfterTransaction,
                           TransactionChannel, IsFraudulent, MerchantCategory,
                           MerchantName, TransactionLocation
                       )
                       SELECT TOP 10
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
                                JOIN Dim_Date dd ON CAST(st.transaction_date AS DATE) = dd.FullDate
                                JOIN Dim_Customer dc ON st.customer_id = dc.CustomerID
                                JOIN Dim_Account da ON st.account_id = da.AccountID
                                JOIN Dim_Branch db ON st.branch_id = db.BranchID
                                JOIN Dim_TransactionType dt ON st.transaction_type = dt.TransactionTypeCode
                       """)
        conn.commit()

        cursor.execute("SELECT COUNT(*) FROM Fact_Transactions")
        test_count = cursor.fetchone()[0]
        print(f"   Test insert: {test_count} rows inserted into Fact_Transactions")

        # Show what was inserted
        if test_count > 0:
            cursor.execute("SELECT TOP 5 * FROM Fact_Transactions")
            inserted_rows = cursor.fetchall()
            print(f"   Sample inserted transactions:")
            for row in inserted_rows:
                print(f"     TXN {row[6]}: ${row[7]} via {row[9]}")

        conn.close()

    except Exception as e:
        print(f"❌ Error during debugging: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug_transactions()