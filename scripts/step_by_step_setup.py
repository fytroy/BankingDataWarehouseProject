import pyodbc
import pandas as pd
from datetime import datetime, timedelta
import os

class StepByStepSetup:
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
                        print(f"   Executed: {batch[:100]}...")
                    except Exception as batch_error:
                        print(f"   Warning: {batch_error}")
            self.connection.commit()
            print(f"✅ Executed SQL file: {file_path}")
            return True
        except Exception as e:
            print(f"❌ Error executing SQL file: {e}")
            return False

    def create_tables(self):
        """Create all database tables from fixed schema file"""
        try:
            schema_file = 'sql/schema_setup_fixed.sql'
            if os.path.exists(schema_file):
                print("📋 Creating database tables...")
                return self.execute_sql_file(schema_file)
            else:
                print(f"❌ Schema file not found: {schema_file}")
                return False
        except Exception as e:
            print(f"❌ Error creating tables: {e}")
            return False

    def load_staging_data(self):
        """Load data into staging tables"""
        print("\n📊 Loading staging data...")

        data_files = [
            ('data/raw/transaction_types.csv', 'Dim_TransactionType'),
            ('data/raw/branches.csv', 'Dim_Branch'),
            ('data/raw/customers.csv', 'Staging_Customers'),
            ('data/raw/accounts.csv', 'Staging_Accounts'),
            ('data/raw/transactions.csv', 'Staging_Transactions')
        ]

        success_count = 0
        for csv_file, table_name in data_files:
            if self.load_csv_to_table(csv_file, table_name):
                success_count += 1

        print(f"✅ Loaded {success_count}/{len(data_files)} staging tables")
        return success_count

    def load_csv_to_table(self, csv_path, table_name):
        """Load CSV data into a database table with better error handling"""
        try:
            if not os.path.exists(csv_path):
                print(f"❌ CSV file not found: {csv_path}")
                return False

            df = pd.read_csv(csv_path)
            print(f"   Loading {len(df)} rows into {table_name}...")

            cursor = self.connection.cursor()

            # Clear existing data
            try:
                cursor.execute(f"DELETE FROM {table_name}")
            except:
                pass  # Table might not exist yet

            # Insert data with batch processing
            success_count = 0
            batch_size = 1000

            for i in range(0, len(df), batch_size):
                batch = df.iloc[i:i+batch_size]

                for index, row in batch.iterrows():
                    try:
                        # Convert row to tuple and handle NaN values
                        row_data = []
                        for val in row:
                            if pd.isna(val):
                                row_data.append(None)
                            else:
                                row_data.append(val)

                        placeholders = ', '.join(['?' for _ in row_data])
                        columns = ', '.join(df.columns)
                        cursor.execute(f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})", row_data)
                        success_count += 1
                    except Exception as row_error:
                        if success_count == 0 and index < 3:  # Show first few errors
                            print(f"      Warning at row {index}: {str(row_error)[:100]}")
                        continue

            self.connection.commit()
            print(f"      ✅ {table_name}: {success_count}/{len(df)} rows loaded")
            return True

        except Exception as e:
            print(f"      ❌ {table_name}: {e}")
            return False

    def check_tables_exist(self):
        """Check if all tables were created successfully"""
        print("\n🔍 Checking if tables exist...")

        tables = [
            'Dim_Date', 'Dim_Customer', 'Dim_Account', 'Dim_Branch',
            'Dim_TransactionType', 'Fact_Transactions', 'Fact_Account_Daily',
            'Staging_Transactions', 'Staging_Customers', 'Staging_Accounts'
        ]

        cursor = self.connection.cursor()
        existing_tables = []

        for table in tables:
            try:
                cursor.execute(f"SELECT 1 FROM {table} WHERE 1=0")
                existing_tables.append(table)
                print(f"   ✅ {table} exists")
            except:
                print(f"   ❌ {table} does not exist")

        return existing_tables

    def run_etl_pipeline(self):
        """Run the ETL pipeline step by step"""
        print("\n🔄 Running ETL Pipeline...")

        steps = [
            ("1. Populating Date Dimension", self.populate_dim_date),
            ("2. Populating Customer Dimension", self.populate_dim_customer),
            ("3. Populating Account Dimension", self.populate_dim_account),
            ("4. Populating Fact Transactions", self.populate_fact_transactions)
        ]

        success_count = 0
        for step_name, step_function in steps:
            print(f"\n{step_name}...")
            if step_function():
                success_count += 1
            else:
                print(f"   ❌ Failed")

        return success_count

    def populate_dim_date(self):
        """Populate Date dimension table"""
        try:
            cursor = self.connection.cursor()

            # Get date range from transactions
            cursor.execute("SELECT MIN(transaction_date), MAX(transaction_date) FROM Staging_Transactions")
            min_date_str, max_date_str = cursor.fetchone()

            if not min_date_str or not max_date_str:
                print("   ❌ No date range found in staging data")
                return False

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
            print(f"   ✅ Populated Dim_Date with {inserted_count} dates")
            return True

        except Exception as e:
            print(f"   ❌ Error: {e}")
            return False

    def populate_dim_customer(self):
        """Populate Customer dimension from staging data"""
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

            print(f"   ✅ Populated Dim_Customer with {count} customers")
            return True

        except Exception as e:
            print(f"   ❌ Error: {e}")
            return False

    def populate_dim_account(self):
        """Populate Account dimension from staging data"""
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

            print(f"   ✅ Populated Dim_Account with {count} accounts")
            return True

        except Exception as e:
            print(f"   ❌ Error: {e}")
            return False

    def populate_fact_transactions(self):
        """Populate Fact_Transactions from staging data"""
        try:
            cursor = self.connection.cursor()

            # Clear existing data
            cursor.execute("DELETE FROM Fact_Transactions")

            # Insert transactions in batches
            batch_size = 5000
            offset = 0
            total_inserted = 0

            while True:
                cursor.execute(f"""
                    SELECT st.transaction_id, st.account_id, st.customer_id, st.branch_id,
                           st.transaction_date, st.transaction_type, st.amount, st.balance,
                           st.channel, st.is_fraud, st.merchant_category, st.merchant_name, st.location
                    FROM Staging_Transactions st
                    ORDER BY st.transaction_date
                    OFFSET {offset} ROWS FETCH NEXT {batch_size} ROWS ONLY
                """)

                batch = cursor.fetchall()
                if not batch:
                    break

                inserted_in_batch = 0
                for row in batch:
                    try:
                        cursor.execute("""
                                       INSERT INTO Fact_Transactions (
                                           DateKey, CustomerKey, AccountKey, BranchKey, TransactionTypeKey,
                                           TransactionID, TransactionAmount, BalanceAfterTransaction,
                                           TransactionChannel, IsFraudulent, MerchantCategory,
                                           MerchantName, TransactionLocation
                                       )
                                       SELECT
                                           dd.DateKey, dc.CustomerKey, da.AccountKey, db.BranchKey, dt.TransactionTypeKey,
                                           ?, ?, ?, ?, ?, ?, ?, ?
                                       FROM Dim_Date dd
                                                CROSS JOIN Dim_Customer dc
                                                CROSS JOIN Dim_Account da
                                                CROSS JOIN Dim_Branch db
                                                CROSS JOIN Dim_TransactionType dt
                                       WHERE dd.FullDate = CAST(? AS DATE)
                                         AND dc.CustomerID = ?
                                         AND da.AccountID = ?
                                         AND db.BranchID = ?
                                         AND dt.TransactionTypeCode = ?
                                       """, (
                                           row[0], row[6], row[7], row[8], row[9], row[10], row[11], row[12],
                                           row[4], row[2], row[1], row[3], row[5]
                                       ))

                        inserted_in_batch += 1
                    except Exception as e:
                        continue

                total_inserted += inserted_in_batch
                offset += batch_size
                print(f"      Processed {offset} rows, inserted {total_inserted} transactions...")

            self.connection.commit()
            print(f"   ✅ Populated Fact_Transactions with {total_inserted} transactions")
            return True

        except Exception as e:
            print(f"   ❌ Error: {e}")
            return False

    def run_complete_setup(self):
        """Run the complete setup process"""
        print("=" * 60)
        print("🚀 Step-by-Step Banking Data Warehouse Setup")
        print("=" * 60)

        if not self.connect():
            return False

        try:
            # Step 1: Create tables
            print("\n1. Creating tables...")
            if not self.create_tables():
                return False

            # Step 2: Check tables
            existing_tables = self.check_tables_exist()
            if len(existing_tables) < 5:
                print("❌ Not enough tables were created")
                return False

            # Step 3: Load staging data
            staging_success = self.load_staging_data()

            # Step 4: Run ETL
            etl_success = self.run_etl_pipeline()

            # Final summary
            print("\n" + "=" * 60)
            print("📊 Setup Complete!")
            print(f"   • Tables created: {len(existing_tables)}/10")
            print(f"   • Staging data loaded: {staging_success}/5")
            print(f"   • ETL steps completed: {etl_success}/4")

            if etl_success >= 3:
                print("🎉 Data warehouse is ready for use!")
                self.show_final_stats()
                return True
            else:
                print("⚠️  Setup partially completed")
                return False

        except Exception as e:
            print(f"❌ Error during setup: {e}")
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

            tables = ['Dim_Date', 'Dim_Customer', 'Dim_Account', 'Dim_Branch',
                      'Dim_TransactionType', 'Fact_Transactions']

            for table in tables:
                cursor.execute(f"SELECT COUNT(*) FROM {table}")
                count = cursor.fetchone()[0]
                print(f"   {table}: {count} rows")

        except Exception as e:
            print(f"Error showing stats: {e}")
        finally:
            if self.connection:
                self.connection.close()

if __name__ == "__main__":
    print("🏦 Step-by-Step Banking Data Warehouse Setup")
    print("This will create a clean setup with better error handling")
    print()

    setup = StepByStepSetup()
    success = setup.run_complete_setup()

    if success:
        print("\n🎉 Success! Your data warehouse is ready.")
        print("\nNext: Run analytical queries with: python scripts/run_queries.py")
    else:
        print("\n💥 Setup failed. Check the errors above.")