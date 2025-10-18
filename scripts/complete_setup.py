import pyodbc
import pandas as pd
from datetime import datetime, timedelta
import os

class CompleteBankingSetup:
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

    def execute_sql_file(self, file_path):
        """Execute SQL commands from a file"""
        try:
            with open(file_path, 'r') as file:
                sql_script = file.read()

            # Split the script by GO statements
            batches = [batch.strip() for batch in sql_script.split('GO') if batch.strip()]

            cursor = self.connection.cursor()
            for batch in batches:
                if batch and not batch.startswith('--'):  # Skip empty batches and comments
                    try:
                        cursor.execute(batch)
                    except Exception as batch_error:
                        print(f"Warning in batch: {batch_error}")
            self.connection.commit()
            print(f"✅ Executed SQL file: {file_path}")
            return True
        except Exception as e:
            print(f"❌ Error executing SQL file: {e}")
            return False

    def create_tables(self):
        """Create all database tables from schema file"""
        try:
            schema_file = 'sql/schema_setup.sql'
            if os.path.exists(schema_file):
                print("📋 Creating database tables...")
                return self.execute_sql_file(schema_file)
            else:
                print(f"❌ Schema file not found: {schema_file}")
                return False
        except Exception as e:
            print(f"❌ Error creating tables: {e}")
            return False

    def load_csv_to_table(self, csv_path, table_name):
        """Load CSV data into a database table"""
        try:
            if not os.path.exists(csv_path):
                print(f"❌ CSV file not found: {csv_path}")
                return False

            df = pd.read_csv(csv_path)
            print(f"📊 Loading {len(df)} rows from {os.path.basename(csv_path)} to {table_name}...")

            cursor = self.connection.cursor()

            # Clear existing data
            cursor.execute(f"DELETE FROM {table_name}")

            # Insert data row by row
            success_count = 0
            for index, row in df.iterrows():
                try:
                    placeholders = ', '.join(['?' for _ in row])
                    columns = ', '.join(df.columns)
                    cursor.execute(f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})", *row)
                    success_count += 1
                except Exception as row_error:
                    if index < 5:  # Only show first few errors
                        print(f"Warning: Could not insert row {index}: {row_error}")
                    continue

            self.connection.commit()
            print(f"✅ Successfully loaded {success_count}/{len(df)} rows into {table_name}")
            return True

        except Exception as e:
            print(f"❌ Error loading {csv_path} to {table_name}: {e}")
            return False

    def populate_dim_date(self):
        """Populate Date dimension table"""
        print("📅 Populating Dim_Date...")

        try:
            # First, get date range from transactions
            cursor = self.connection.cursor()
            cursor.execute("SELECT MIN(transaction_date), MAX(transaction_date) FROM Staging_Transactions")
            min_date_str, max_date_str = cursor.fetchone()

            if not min_date_str or not max_date_str:
                print("❌ No date range found in staging data")
                return False

            min_date = datetime.strptime(str(min_date_str), '%Y-%m-%d').date()
            max_date = datetime.strptime(str(max_date_str), '%Y-%m-%d').date()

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

            # Clear existing data
            cursor.execute("DELETE FROM Dim_Date")

            # Insert dates
            insert_query = """
                           INSERT INTO Dim_Date (DateKey, FullDate, Day, Month, Year, Quarter,
                                                 WeekNumber, DayOfWeek, IsWeekend, IsHoliday, MonthName, DayName)
                           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?) \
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
                               CAST(date_of_birth AS DATE),
                               segment,
                               risk_category,
                               country,
                               city,
                               CAST(registration_date AS DATE),
                               CAST(GETDATE() AS DATE),
                               NULL,
                               1
                           FROM Staging_Customers \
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
                               CAST(sa.open_date AS DATE),
                               sa.status,
                               sa.credit_limit,
                               sa.interest_rate,
                               CAST(GETDATE() AS DATE),
                               NULL,
                               1
                           FROM Staging_Accounts sa
                                    JOIN Dim_Customer dc ON sa.customer_id = dc.CustomerID \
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
                                    JOIN Dim_Date dd ON CAST(st.transaction_date AS DATE) = dd.FullDate
                                    JOIN Dim_Account da ON st.account_id = da.AccountID
                                    JOIN Dim_Customer dc ON st.customer_id = dc.CustomerID
                                    JOIN Dim_Branch db ON st.branch_id = db.BranchID
                                    JOIN Dim_TransactionType dt ON st.transaction_type = dt.TransactionTypeCode \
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

    def run_complete_setup(self):
        """Run the complete setup process"""
        print("=" * 60)
        print("🚀 Complete Banking Data Warehouse Setup")
        print("=" * 60)

        if not self.connect():
            return False

        try:
            # Step 1: Create tables
            print("\n1. Creating database tables...")
            if not self.create_tables():
                print("❌ Failed to create tables")
                return False

            # Step 2: Load staging data
            print("\n2. Loading staging data...")
            data_files = [
                ('data/raw/transaction_types.csv', 'Dim_TransactionType'),
                ('data/raw/branches.csv', 'Dim_Branch'),
                ('data/raw/customers.csv', 'Staging_Customers'),
                ('data/raw/accounts.csv', 'Staging_Accounts'),
                ('data/raw/transactions.csv', 'Staging_Transactions')
            ]

            staging_success = 0
            for csv_file, table_name in data_files:
                if self.load_csv_to_table(csv_file, table_name):
                    staging_success += 1

            if staging_success < len(data_files):
                print(f"⚠️  Only {staging_success}/{len(data_files)} staging files loaded")

            # Step 3: Run ETL to populate dimensions and facts
            print("\n3. Running ETL pipeline...")
            etl_steps = [
                ("Populating Date Dimension", self.populate_dim_date),
                ("Populating Customer Dimension", self.populate_dim_customer),
                ("Populating Account Dimension", self.populate_dim_account),
                ("Populating Fact Transactions", self.populate_fact_transactions)
            ]

            etl_success = 0
            for step_name, step_function in etl_steps:
                print(f"   - {step_name}...")
                if step_function():
                    etl_success += 1

            print("\n" + "=" * 60)
            print("📊 Setup Summary:")
            print(f"   • Tables created: ✅")
            print(f"   • Staging data loaded: {staging_success}/{len(data_files)}")
            print(f"   • ETL steps completed: {etl_success}/{len(etl_steps)}")

            if etl_success == len(etl_steps):
                print("🎉 Complete setup successful!")
                self.show_final_stats()
            else:
                print("⚠️  Setup partially completed")

            print("=" * 60)
            return etl_success > 0

        except Exception as e:
            print(f"❌ Error during setup: {e}")
            return False
        finally:
            if self.connection:
                self.connection.close()

    def show_final_stats(self):
        """Show final database statistics"""
        try:
            if not self.connect():
                return

            cursor = self.connection.cursor()

            print("\n📈 Final Data Warehouse Statistics:")
            print("-" * 40)

            tables = [
                'Dim_Date', 'Dim_Customer', 'Dim_Account', 'Dim_Branch',
                'Dim_TransactionType', 'Fact_Transactions', 'Staging_Transactions'
            ]

            for table in tables:
                try:
                    cursor.execute(f"SELECT COUNT(*) FROM {table}")
                    count = cursor.fetchone()[0]
                    print(f"  {table}: {count} rows")
                except:
                    print(f"  {table}: 0 rows")

            # Show some analytics
            print(f"\n📊 Sample Analytics:")
            cursor.execute("""
                           SELECT TOP 5 
                    dc.CustomerSegment,
                               COUNT(ft.TransactionKey) as TransactionCount,
                                  AVG(ABS(ft.TransactionAmount)) as AvgAmount
                           FROM Fact_Transactions ft
                                    JOIN Dim_Customer dc ON ft.CustomerKey = dc.CustomerKey
                           GROUP BY dc.CustomerSegment
                           ORDER BY TransactionCount DESC
                           """)
            print("  Customer Segment Analysis:")
            for row in cursor.fetchall():
                print(f"    {row[0]}: {row[1]} transactions, ${row[2]:.2f} avg")

        except Exception as e:
            print(f"Error showing statistics: {e}")
        finally:
            if self.connection:
                self.connection.close()

if __name__ == "__main__":
    print("🏦 Complete Banking Data Warehouse Setup")
    print("This will:")
    print("  1. Create all database tables")
    print("  2. Load sample data from CSV files")
    print("  3. Run ETL to populate dimensions and facts")
    print("  4. Show final statistics")
    print()

    setup = CompleteBankingSetup()
    success = setup.run_complete_setup()

    if success:
        print("\n🎉 Your banking data warehouse is ready!")
        print("\n📋 Next steps:")
        print("  • Run analytical queries: python scripts/run_queries.py")
        print("  • Explore data in SQL Server Management Studio")
        print("  • Build reports and dashboards")
    else:
        print("\n💥 Setup failed - please check the errors above")