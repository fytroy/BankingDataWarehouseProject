import pyodbc
import pandas as pd
from datetime import datetime, timedelta
import os

class BankingETLPipeline:
    def __init__(self):
        self.server = 'localhost\\SQLEXPRESS'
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

    def execute_query(self, query, params=None):
        """Execute a SQL query"""
        try:
            cursor = self.connection.cursor()
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            self.connection.commit()
            return True
        except Exception as e:
            print(f"❌ Error executing query: {e}")
            return False

    def populate_dim_date(self):
        """Populate Date dimension table"""
        print("📅 Populating Dim_Date...")

        try:
            # First, get date range from transactions
            cursor = self.connection.cursor()
            cursor.execute("""
                SELECT MIN(transaction_date), MAX(transaction_date)
                FROM Staging_Transactions
            """)
            min_date, max_date = cursor.fetchone()

            if not min_date or not max_date:
                print("❌ No date range found in staging data")
                return False

            # Extend date range slightly
            min_date = min_date - timedelta(days=30)
            max_date = max_date + timedelta(days=30)

            # Generate dates
            current_date = min_date
            date_records = []

            while current_date <= max_date:
                date_key = int(current_date.strftime('%Y%m%d'))
                date_records.append((
                    date_key,
                    current_date,
                    current_date.day,
                    current_date.month,
                    current_date.year,
                    (current_date.month - 1) // 3 + 1,
                    current_date.isocalendar()[1],
                    current_date.weekday() + 1,  # SQL Server: 1=Sunday, 7=Saturday
                    1 if current_date.weekday() >= 5 else 0,  # IsWeekend
                    0,  # IsHoliday
                    current_date.strftime('%B'),
                    current_date.strftime('%A')
                ))
                current_date += timedelta(days=1)

            # Insert dates
            insert_query = """
            INSERT INTO Dim_Date (DateKey, FullDate, Day, Month, Year, Quarter,
                                WeekNumber, DayOfWeek, IsWeekend, IsHoliday, MonthName, DayName)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """

            cursor.executemany(insert_query, date_records)
            self.connection.commit()

            print(f"✅ Populated Dim_Date with {len(date_records)} dates")
            return True

        except Exception as e:
            print(f"❌ Error populating Dim_Date: {e}")
            return False

    def populate_dim_customer(self):
        """Populate Customer dimension from staging data"""
        print("👥 Populating Dim_Customer...")

        try:
            cursor = self.connection.cursor()

            # Clear existing data first
            cursor.execute("DELETE FROM Dim_Customer")

            # Insert customers with SCD Type 2 logic
            insert_query = """
            INSERT INTO Dim_Customer (
                CustomerID, FirstName, LastName, Email, Phone, DateOfBirth,
                CustomerSegment, RiskCategory, Country, City, RegistrationDate,
                StartDate, EndDate, IsCurrent
            )
            SELECT
                customer_id,
                first_name,
                last_name,
                email,
                phone,
                date_of_birth,
                segment,
                risk_category,
                country,
                city,
                registration_date,
                CAST(GETDATE() AS DATE) as StartDate,
                NULL as EndDate,
                1 as IsCurrent
            FROM Staging_Customers
            """

            cursor.execute(insert_query)
            self.connection.commit()

            # Get count
            cursor.execute("SELECT COUNT(*) FROM Dim_Customer")
            count = cursor.fetchone()[0]

            print(f"✅ Populated Dim_Customer with {count} customers")
            return True

        except Exception as e:
            print(f"❌ Error populating Dim_Customer: {e}")
            return False

    def populate_dim_account(self):
        """Populate Account dimension from staging data"""
        print("💳 Populating Dim_Account...")

        try:
            cursor = self.connection.cursor()

            # Clear existing data first
            cursor.execute("DELETE FROM Dim_Account")

            # Insert accounts with customer mapping
            insert_query = """
            INSERT INTO Dim_Account (
                AccountID, CustomerKey, AccountType, CurrencyCode, OpenDate,
                Status, CreditLimit, InterestRate, StartDate, EndDate, IsCurrent
            )
            SELECT
                sa.account_id,
                dc.CustomerKey,
                sa.account_type,
                sa.currency,
                sa.open_date,
                sa.status,
                sa.credit_limit,
                sa.interest_rate,
                CAST(GETDATE() AS DATE) as StartDate,
                NULL as EndDate,
                1 as IsCurrent
            FROM Staging_Accounts sa
            JOIN Dim_Customer dc ON sa.customer_id = dc.CustomerID
            """

            cursor.execute(insert_query)
            self.connection.commit()

            # Get count
            cursor.execute("SELECT COUNT(*) FROM Dim_Account")
            count = cursor.fetchone()[0]

            print(f"✅ Populated Dim_Account with {count} accounts")
            return True

        except Exception as e:
            print(f"❌ Error populating Dim_Account: {e}")
            return False

    def populate_fact_transactions(self):
        """Populate Fact_Transactions from staging data"""
        print("💰 Populating Fact_Transactions...")

        try:
            cursor = self.connection.cursor()

            # Clear existing data first
            cursor.execute("DELETE FROM Fact_Transactions")

            # Insert transactions with all dimension keys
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
            JOIN Dim_Date dd ON st.transaction_date = dd.FullDate
            JOIN Dim_Account da ON st.account_id = da.AccountID
            JOIN Dim_Customer dc ON st.customer_id = dc.CustomerID
            JOIN Dim_Branch db ON st.branch_id = db.BranchID
            JOIN Dim_TransactionType dt ON st.transaction_type = dt.TransactionTypeCode
            """

            cursor.execute(insert_query)
            self.connection.commit()

            # Get count
            cursor.execute("SELECT COUNT(*) FROM Fact_Transactions")
            count = cursor.fetchone()[0]

            print(f"✅ Populated Fact_Transactions with {count} transactions")
            return True

        except Exception as e:
            print(f"❌ Error populating Fact_Transactions: {e}")
            return False

    def populate_fact_account_daily(self):
        """Populate Fact_Account_Daily with daily account summaries"""
        print("📊 Populating Fact_Account_Daily...")

        try:
            cursor = self.connection.cursor()

            # Clear existing data first
            cursor.execute("DELETE FROM Fact_Account_Daily")

            # Create daily account summaries
            insert_query = """
            INSERT INTO Fact_Account_Daily (
                DateKey, AccountKey, OpeningBalance, ClosingBalance,
                TotalDeposits, TotalWithdrawals, NumberOfTransactions
            )
            WITH DailyTransactions AS (
                SELECT
                    ft.DateKey,
                    ft.AccountKey,
                    SUM(CASE WHEN ft.TransactionAmount > 0 THEN ft.TransactionAmount ELSE 0 END) as TotalDeposits,
                    SUM(CASE WHEN ft.TransactionAmount < 0 THEN ABS(ft.TransactionAmount) ELSE 0 END) as TotalWithdrawals,
                    COUNT(*) as NumberOfTransactions,
                    MIN(ft.BalanceAfterTransaction - ft.TransactionAmount) as OpeningBalance,
                    MAX(ft.BalanceAfterTransaction) as ClosingBalance
                FROM Fact_Transactions ft
                GROUP BY ft.DateKey, ft.AccountKey
            )
            SELECT
                DateKey,
                AccountKey,
                OpeningBalance,
                ClosingBalance,
                TotalDeposits,
                TotalWithdrawals,
                NumberOfTransactions
            FROM DailyTransactions
            """

            cursor.execute(insert_query)
            self.connection.commit()

            # Get count
            cursor.execute("SELECT COUNT(*) FROM Fact_Account_Daily")
            count = cursor.fetchone()[0]

            print(f"✅ Populated Fact_Account_Daily with {count} daily summaries")
            return True

        except Exception as e:
            print(f"❌ Error populating Fact_Account_Daily: {e}")
            return False

    def run_complete_etl(self):
        """Run the complete ETL pipeline"""
        print("=" * 60)
        print("🚀 Starting Banking Data Warehouse ETL Pipeline")
        print("=" * 60)

        if not self.connect():
            return False

        try:
            steps = [
                ("Populating Date Dimension", self.populate_dim_date),
                ("Populating Customer Dimension", self.populate_dim_customer),
                ("Populating Account Dimension", self.populate_dim_account),
                ("Populating Fact Transactions", self.populate_fact_transactions),
                ("Populating Daily Account Summaries", self.populate_fact_account_daily)
            ]

            success_count = 0
            for step_name, step_function in steps:
                print(f"\n{success_count + 1}. {step_name}...")
                if step_function():
                    success_count += 1
                    print(f"   ✅ Completed")
                else:
                    print(f"   ❌ Failed")

            print("\n" + "=" * 60)
            if success_count == len(steps):
                print("🎉 ETL Pipeline completed successfully!")
            else:
                print(f"⚠️  ETL Pipeline partially completed ({success_count}/{len(steps)} steps)")
            print("=" * 60)

            # Show final statistics
            self.show_data_warehouse_stats()

            return success_count == len(steps)

        except Exception as e:
            print(f"❌ Error in ETL pipeline: {e}")
            return False
        finally:
            if self.connection:
                self.connection.close()

    def show_data_warehouse_stats(self):
        """Show statistics about the populated data warehouse"""
        try:
            if not self.connect():
                return

            cursor = self.connection.cursor()

            print("\n📊 Data Warehouse Statistics:")
            print("-" * 40)

            queries = {
                "Total Customers": "SELECT COUNT(*) FROM Dim_Customer",
                "Total Accounts": "SELECT COUNT(*) FROM Dim_Account",
                "Total Transactions": "SELECT COUNT(*) FROM Fact_Transactions",
                "Date Range": "SELECT MIN(FullDate), MAX(FullDate) FROM Dim_Date",
                "Total Fraudulent Transactions": "SELECT COUNT(*) FROM Fact_Transactions WHERE IsFraudulent = 1",
                "Average Transaction Amount": "SELECT AVG(ABS(TransactionAmount)) FROM Fact_Transactions",
                "Most Active Day": """
                    SELECT TOP 1 dd.FullDate, COUNT(*) as TransactionCount
                    FROM Fact_Transactions ft
                    JOIN Dim_Date dd ON ft.DateKey = dd.DateKey
                    GROUP BY dd.FullDate
                    ORDER BY TransactionCount DESC
                """
            }

            for stat_name, query in queries.items():
                try:
                    cursor.execute(query)
                    result = cursor.fetchone()
                    if result:
                        if stat_name == "Date Range":
                            print(f"  {stat_name}: {result[0]} to {result[1]}")
                        elif stat_name == "Most Active Day":
                            print(f"  {stat_name}: {result[0]} ({result[1]} transactions)")
                        else:
                            print(f"  {stat_name}: {result[0]}")
                except Exception as e:
                    print(f"  {stat_name}: Error - {e}")

            # Show transaction types distribution
            print(f"\n  Transaction Types Distribution:")
            cursor.execute("""
                SELECT dt.TransactionCategory, COUNT(*) as Count
                FROM Fact_Transactions ft
                JOIN Dim_TransactionType dt ON ft.TransactionTypeKey = dt.TransactionTypeKey
                GROUP BY dt.TransactionCategory
                ORDER BY Count DESC
            """)
            for row in cursor.fetchall():
                print(f"    {row[0]}: {row[1]} transactions")

        except Exception as e:
            print(f"Error showing statistics: {e}")
        finally:
            if self.connection:
                self.connection.close()

if __name__ == "__main__":
    print("🏦 Banking Data Warehouse ETL Pipeline")
    print("This will populate your data warehouse with:")
    print("  • Date dimension table")
    print("  • Customer dimension table")
    print("  • Account dimension table")
    print("  • Fact transactions table")
    print("  • Daily account summaries")
    print()

    etl = BankingETLPipeline()
    success = etl.run_complete_etl()

    if success:
        print("\n🎉 Your banking data warehouse is now fully populated!")
        print("\n📋 Next: Run analytical queries to gain insights from your data")
    else:
        print("\n💥 ETL pipeline encountered errors")