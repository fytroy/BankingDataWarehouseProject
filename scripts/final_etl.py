import pyodbc
import pandas as pd
from datetime import datetime, timedelta
import os

class FinalETL:
    def __init__(self):
        self.server = 'localhost'
        self.database = 'BankingWarehouse'
        self.driver = 'ODBC Driver 17 for SQL Server'
        self.connection_string = f"DRIVER={{{self.driver}}};SERVER={self.server};DATABASE={self.database};Trusted_Connection=yes;"
        self.connection = None

    def connect(self):
        """Connect to SQL Server database"""
        try:
            self.connection = pyodbc.connect(self.connection_string)
            print(f"✅ Connected to SQL Server: {self.server}/{self.database}")
            return True
        except Exception as e:
            print(f"❌ Error connecting to database: {e}")
            return False

    def load_dimension_tables_directly(self):
        """Load dimension tables directly from CSV with correct column mapping"""
        print("\n📊 Loading dimension tables directly from CSV...")

        try:
            # Load Dim_TransactionType (skip the first column which is the key)
            print("   Loading Dim_TransactionType...")
            df_transaction_types = pd.read_csv('data/raw/transaction_types.csv')
            cursor = self.connection.cursor()
            cursor.execute("DELETE FROM Dim_TransactionType")

            for _, row in df_transaction_types.iterrows():
                cursor.execute("""
                               INSERT INTO Dim_TransactionType (TransactionTypeCode, TransactionCategory, TransactionDescription, IsDebit, RiskLevel)
                               VALUES (?, ?, ?, ?, ?)
                               """, row['transaction_type_code'], row['transaction_category'],
                               row['transaction_description'], bool(row['is_debit']), int(row['risk_level']))

            print(f"      ✅ Dim_TransactionType: {len(df_transaction_types)} rows")

            # Load Dim_Branch
            print("   Loading Dim_Branch...")
            df_branches = pd.read_csv('data/raw/branches.csv')
            cursor.execute("DELETE FROM Dim_Branch")

            for _, row in df_branches.iterrows():
                cursor.execute("""
                               INSERT INTO Dim_Branch (BranchID, BranchName, BranchType, Region, City, Country, ManagerName, OpenDate)
                               VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                               """, row['branch_id'], row['branch_name'], row['branch_type'], row['region'],
                               row['city'], row['country'], row['manager_name'], row['open_date'])

            print(f"      ✅ Dim_Branch: {len(df_branches)} rows")

            self.connection.commit()
            return True

        except Exception as e:
            print(f"❌ Error loading dimension tables: {e}")
            return False

    def populate_dim_date(self):
        """Populate Date dimension table"""
        print("📅 Populating Dim_Date...")

        try:
            cursor = self.connection.cursor()

            # Get date range from transactions
            cursor.execute("SELECT MIN(transaction_date), MAX(transaction_date) FROM Staging_Transactions")
            result = cursor.fetchone()

            if not result or not result[0] or not result[1]:
                print("   ❌ No date range found in staging data")
                return False

            min_date_str, max_date_str = result
            min_date = datetime.strptime(str(min_date_str), '%Y-%m-%d').date()
            max_date = datetime.strptime(str(max_date_str), '%Y-%m-%d').date()

            # Extend date range
            min_date = min_date - timedelta(days=30)
            max_date = max_date + timedelta(days=30)

            # Clear existing data
            cursor.execute("DELETE FROM Dim_Date")

            # Generate and insert dates
            current_date = min_date
            inserted_count = 0

            while current_date <= max_date:
                date_key = int(current_date.strftime('%Y%m%d'))

                cursor.execute("""
                               INSERT INTO Dim_Date (DateKey, FullDate, Day, Month, Year, Quarter,
                                                     WeekNumber, DayOfWeek, IsWeekend, IsHoliday, MonthName, DayName)
                               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                               """, (
                                   date_key, current_date, current_date.day, current_date.month, current_date.year,
                                   (current_date.month - 1) // 3 + 1, current_date.isocalendar()[1],
                                   current_date.weekday() + 1, 1 if current_date.weekday() >= 5 else 0, 0,
                                   current_date.strftime('%B'), current_date.strftime('%A')
                               ))

                inserted_count += 1
                current_date += timedelta(days=1)

            self.connection.commit()
            print(f"   ✅ Dim_Date: {inserted_count} dates")
            return True

        except Exception as e:
            print(f"   ❌ Dim_Date: {e}")
            return False

    def populate_dim_customer(self):
        """Populate Customer dimension from staging data"""
        print("👥 Populating Dim_Customer...")

        try:
            cursor = self.connection.cursor()

            # Clear existing data
            cursor.execute("DELETE FROM Dim_Customer")

            # Insert customers
            cursor.execute("""
                           INSERT INTO Dim_Customer (
                               CustomerID, FirstName, LastName, Email, Phone, DateOfBirth,
                               CustomerSegment, RiskCategory, Country, City, RegistrationDate,
                               StartDate, EndDate, IsCurrent
                           )
                           SELECT
                               customer_id, first_name, last_name, email, phone,
                               CAST(date_of_birth AS DATE), segment, risk_category,
                               country, city, CAST(registration_date AS DATE),
                               CAST(GETDATE() AS DATE), NULL, 1
                           FROM Staging_Customers
                           """)

            self.connection.commit()

            cursor.execute("SELECT COUNT(*) FROM Dim_Customer")
            count = cursor.fetchone()[0]

            print(f"   ✅ Dim_Customer: {count} customers")
            return True

        except Exception as e:
            print(f"   ❌ Dim_Customer: {e}")
            return False

    def populate_dim_account(self):
        """Populate Account dimension from staging data"""
        print("💳 Populating Dim_Account...")

        try:
            cursor = self.connection.cursor()

            # Clear existing data
            cursor.execute("DELETE FROM Dim_Account")

            # Insert accounts
            cursor.execute("""
                           INSERT INTO Dim_Account (
                               AccountID, CustomerKey, AccountType, CurrencyCode, OpenDate,
                               Status, CreditLimit, InterestRate, StartDate, EndDate, IsCurrent
                           )
                           SELECT
                               sa.account_id, dc.CustomerKey, sa.account_type, sa.currency,
                               CAST(sa.open_date AS DATE), sa.status, sa.credit_limit,
                               sa.interest_rate, CAST(GETDATE() AS DATE), NULL, 1
                           FROM Staging_Accounts sa
                                    JOIN Dim_Customer dc ON sa.customer_id = dc.CustomerID
                           """)

            self.connection.commit()

            cursor.execute("SELECT COUNT(*) FROM Dim_Account")
            count = cursor.fetchone()[0]

            print(f"   ✅ Dim_Account: {count} accounts")
            return True

        except Exception as e:
            print(f"   ❌ Dim_Account: {e}")
            return False

    def populate_fact_transactions(self):
        """Populate Fact_Transactions from staging data"""
        print("💰 Populating Fact_Transactions...")

        try:
            cursor = self.connection.cursor()

            # Clear existing data
            cursor.execute("DELETE FROM Fact_Transactions")

            # Get total count for progress tracking
            cursor.execute("SELECT COUNT(*) FROM Staging_Transactions")
            total_records = cursor.fetchone()[0]

            print(f"   Processing {total_records} transactions...")

            # Use a simpler approach - insert all at once with proper joins
            insert_query = """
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
                                    JOIN Dim_Date dd ON CAST(st.transaction_date AS DATE) = dd.FullDate
                                    JOIN Dim_Customer dc ON st.customer_id = dc.CustomerID
                                    JOIN Dim_Account da ON st.account_id = da.AccountID
                                    JOIN Dim_Branch db ON st.branch_id = db.BranchID
                                    JOIN Dim_TransactionType dt ON st.transaction_type = dt.TransactionTypeCode \
                           """

            cursor.execute(insert_query)
            self.connection.commit()

            # Get the actual count inserted
            cursor.execute("SELECT COUNT(*) FROM Fact_Transactions")
            count = cursor.fetchone()[0]

            print(f"   ✅ Fact_Transactions: {count} transactions inserted")
            return True

        except Exception as e:
            print(f"   ❌ Fact_Transactions: {e}")
            return False

    def add_foreign_keys(self):
        """Add foreign key constraints"""
        print("\n🔗 Adding foreign key constraints...")

        try:
            cursor = self.connection.cursor()

            # Add foreign keys
            foreign_keys = [
                ("Dim_Account", "CustomerKey", "Dim_Customer", "CustomerKey"),
                ("Fact_Transactions", "DateKey", "Dim_Date", "DateKey"),
                ("Fact_Transactions", "CustomerKey", "Dim_Customer", "CustomerKey"),
                ("Fact_Transactions", "AccountKey", "Dim_Account", "AccountKey"),
                ("Fact_Transactions", "BranchKey", "Dim_Branch", "BranchKey"),
                ("Fact_Transactions", "TransactionTypeKey", "Dim_TransactionType", "TransactionTypeKey"),
                ("Fact_Account_Daily", "DateKey", "Dim_Date", "DateKey"),
                ("Fact_Account_Daily", "AccountKey", "Dim_Account", "AccountKey")
            ]

            success_count = 0
            for table, fk_column, ref_table, ref_column in foreign_keys:
                fk_name = f"FK_{table}_{ref_table}"
                try:
                    cursor.execute(f"""
                        ALTER TABLE {table} 
                        ADD CONSTRAINT {fk_name} 
                        FOREIGN KEY ({fk_column}) REFERENCES {ref_table}({ref_column})
                    """)
                    print(f"   ✅ Added {fk_name}")
                    success_count += 1
                except Exception as e:
                    print(f"   ⚠️  Could not add {fk_name}: {e}")

            self.connection.commit()
            print(f"   ✅ Added {success_count}/{len(foreign_keys)} foreign keys")
            return True

        except Exception as e:
            print(f"❌ Error adding foreign keys: {e}")
            return False

    def run_complete_etl(self):
        """Run the complete ETL process"""
        print("=" * 60)
        print("🚀 Final ETL Process")
        print("=" * 60)

        if not self.connect():
            return False

        try:
            # Step 1: Load dimension tables directly
            if not self.load_dimension_tables_directly():
                print("❌ Failed to load dimension tables")
                return False

            # Step 2: Populate remaining dimensions
            steps = [
                ("Date Dimension", self.populate_dim_date),
                ("Customer Dimension", self.populate_dim_customer),
                ("Account Dimension", self.populate_dim_account),
                ("Fact Transactions", self.populate_fact_transactions)
            ]

            success_count = 0
            for step_name, step_function in steps:
                print(f"\n{step_name}...")
                if step_function():
                    success_count += 1
                    print(f"   ✅ Completed")
                else:
                    print(f"   ❌ Failed")

            # Step 3: Add foreign keys (optional - can skip if issues)
            print(f"\nAdding foreign keys...")
            self.add_foreign_keys()

            # Final summary
            print("\n" + "=" * 60)
            print(f"📊 ETL Summary: {success_count}/{len(steps)} steps completed")

            if success_count >= 3:
                print("🎉 ETL process completed successfully!")
                self.show_final_stats()
                return True
            else:
                print("⚠️  ETL process partially completed")
                return False

        except Exception as e:
            print(f"❌ Error during ETL: {e}")
            return False
        finally:
            if self.connection:
                self.connection.close()

    def show_final_stats(self):
        """Show final statistics"""
        try:
            if not self.connect():
                return

            cursor = self.connection.cursor()

            print("\n📈 Data Warehouse Contents:")
            print("-" * 40)

            tables = [
                'Dim_Date', 'Dim_Customer', 'Dim_Account', 'Dim_Branch',
                'Dim_TransactionType', 'Fact_Transactions'
            ]

            total_rows = 0
            for table in tables:
                cursor.execute(f"SELECT COUNT(*) FROM {table}")
                count = cursor.fetchone()[0]
                print(f"   {table}: {count} rows")
                total_rows += count

            print(f"   {'Total:':<20} {total_rows} rows")

            # Show some analytics
            print(f"\n📊 Business Insights:")
            print("-" * 40)

            # Customer segments
            cursor.execute("""
                           SELECT
                               CustomerSegment,
                               COUNT(*) as CustomerCount
                           FROM Dim_Customer
                           GROUP BY CustomerSegment
                           ORDER BY CustomerCount DESC
                           """)
            print("   Customer Segments:")
            for row in cursor.fetchall():
                print(f"     {row[0]}: {row[1]} customers")

            # Transaction types distribution
            cursor.execute("""
                           SELECT TOP 5
                    dt.TransactionCategory,
                               COUNT(*) as TransactionCount,
                                  SUM(ABS(ft.TransactionAmount)) as TotalAmount
                           FROM Fact_Transactions ft
                                    JOIN Dim_TransactionType dt ON ft.TransactionTypeKey = dt.TransactionTypeKey
                           GROUP BY dt.TransactionCategory
                           ORDER BY TransactionCount DESC
                           """)
            print("\n   Top Transaction Types:")
            for row in cursor.fetchall():
                print(f"     {row[0]}: {row[1]:,} transactions (${row[2]:,.2f})")

            # Fraud analysis
            cursor.execute("""
                           SELECT
                               COUNT(*) as TotalTransactions,
                               SUM(CASE WHEN IsFraudulent = 1 THEN 1 ELSE 0 END) as FraudTransactions,
                               CAST(SUM(CASE WHEN IsFraudulent = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*) AS DECIMAL(5,2)) as FraudPercentage
                           FROM Fact_Transactions
                           """)
            fraud_result = cursor.fetchone()
            print(f"\n   Fraud Detection:")
            print(f"     Total Transactions: {fraud_result[0]:,}")
            print(f"     Fraudulent Transactions: {fraud_result[1]:,}")
            print(f"     Fraud Rate: {fraud_result[2]}%")

            # Account types
            cursor.execute("""
                           SELECT
                               AccountType,
                               COUNT(*) as AccountCount,
                               AVG(CreditLimit) as AvgCreditLimit
                           FROM Dim_Account
                           GROUP BY AccountType
                           ORDER BY AccountCount DESC
                           """)
            print(f"\n   Account Types:")
            for row in cursor.fetchall():
                print(f"     {row[0]}: {row[1]} accounts (Avg limit: ${row[2]:,.2f})")

        except Exception as e:
            print(f"Error showing statistics: {e}")
        finally:
            if self.connection:
                self.connection.close()

if __name__ == "__main__":
    print("🏦 Final ETL Process for Banking Data Warehouse")
    print("This will populate all dimension and fact tables")
    print()

    etl = FinalETL()
    success = etl.run_complete_etl()

    if success:
        print("\n🎉 Your banking data warehouse is ready!")
        print("\n📋 Next Steps:")
        print("  • Run analytical queries: python scripts/run_queries.py")
        print("  • Explore data in SQL Server Management Studio")
        print("  • Build Power BI reports or other dashboards")
    else:
        print("\n💥 ETL process failed. Check the errors above.")