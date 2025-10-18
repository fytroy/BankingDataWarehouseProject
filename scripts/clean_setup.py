import pyodbc
import pandas as pd
from datetime import datetime, timedelta
import os

class CleanBankingSetup:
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

    def drop_all_tables(self):
        """Drop all existing tables to start fresh"""
        print("🗑️  Dropping all existing tables...")

        try:
            cursor = self.connection.cursor()

            # Disable foreign key constraints
            cursor.execute("EXEC sp_MSforeachtable 'ALTER TABLE ? NOCHECK CONSTRAINT ALL'")

            # Drop tables in correct order to avoid foreign key issues
            tables_to_drop = [
                'Fact_Account_Daily', 'Fact_Transactions',
                'Staging_Transactions', 'Staging_Accounts', 'Staging_Customers',
                'Dim_Account', 'Dim_Customer', 'Dim_Branch', 'Dim_TransactionType', 'Dim_Date'
            ]

            for table in tables_to_drop:
                try:
                    cursor.execute(f"DROP TABLE IF EXISTS {table}")
                    print(f"   ✅ Dropped {table}")
                except Exception as e:
                    print(f"   ⚠️  Could not drop {table}: {e}")

            self.connection.commit()
            print("✅ All tables dropped successfully")
            return True

        except Exception as e:
            print(f"❌ Error dropping tables: {e}")
            return False

    def create_tables_simple(self):
        """Create tables without foreign keys first"""
        print("📋 Creating tables (simple, no foreign keys)...")

        try:
            cursor = self.connection.cursor()

            # Dim_Date
            cursor.execute("""
                           CREATE TABLE Dim_Date (
                                                     DateKey INT PRIMARY KEY,
                                                     FullDate DATE NOT NULL,
                                                     Day INT,
                                                     Month INT,
                                                     Year INT,
                                                     Quarter INT,
                                                     WeekNumber INT,
                                                     DayOfWeek INT,
                                                     IsWeekend BIT,
                                                     IsHoliday BIT,
                                                     MonthName VARCHAR(20),
                                                     DayName VARCHAR(20)
                           )
                           """)
            print("   ✅ Created Dim_Date")

            # Dim_Customer
            cursor.execute("""
                           CREATE TABLE Dim_Customer (
                                                         CustomerKey INT IDENTITY(1,1) PRIMARY KEY,
                                                         CustomerID VARCHAR(20) NOT NULL,
                                                         FirstName VARCHAR(50),
                                                         LastName VARCHAR(50),
                                                         Email VARCHAR(100),
                                                         Phone VARCHAR(25),
                                                         DateOfBirth DATE,
                                                         AgeGroup VARCHAR(20),
                                                         CustomerSegment VARCHAR(50),
                                                         RiskCategory VARCHAR(20),
                                                         Country VARCHAR(50),
                                                         City VARCHAR(50),
                                                         RegistrationDate DATE,
                                                         StartDate DATE,
                                                         EndDate DATE,
                                                         IsCurrent BIT DEFAULT 1
                           )
                           """)
            print("   ✅ Created Dim_Customer")

            # Dim_Branch
            cursor.execute("""
                           CREATE TABLE Dim_Branch (
                                                       BranchKey INT IDENTITY(1,1) PRIMARY KEY,
                                                       BranchID VARCHAR(20) NOT NULL,
                                                       BranchName VARCHAR(100),
                                                       BranchType VARCHAR(50),
                                                       Region VARCHAR(50),
                                                       City VARCHAR(50),
                                                       Country VARCHAR(50),
                                                       ManagerName VARCHAR(100),
                                                       OpenDate DATE
                           )
                           """)
            print("   ✅ Created Dim_Branch")

            # Dim_TransactionType
            cursor.execute("""
                           CREATE TABLE Dim_TransactionType (
                                                                TransactionTypeKey INT IDENTITY(1,1) PRIMARY KEY,
                                                                TransactionTypeCode VARCHAR(10) NOT NULL,
                                                                TransactionCategory VARCHAR(50),
                                                                TransactionDescription VARCHAR(100),
                                                                IsDebit BIT,
                                                                RiskLevel INT
                           )
                           """)
            print("   ✅ Created Dim_TransactionType")

            # Dim_Account (without foreign key for now)
            cursor.execute("""
                           CREATE TABLE Dim_Account (
                                                        AccountKey INT IDENTITY(1,1) PRIMARY KEY,
                                                        AccountID VARCHAR(20) NOT NULL,
                                                        CustomerKey INT,
                                                        AccountType VARCHAR(50),
                                                        AccountSubType VARCHAR(50),
                                                        CurrencyCode VARCHAR(3),
                                                        OpenDate DATE,
                                                        CloseDate DATE,
                                                        Status VARCHAR(20),
                                                        CreditLimit DECIMAL(15,2),
                                                        InterestRate DECIMAL(5,2),
                                                        StartDate DATE,
                                                        EndDate DATE,
                                                        IsCurrent BIT DEFAULT 1
                           )
                           """)
            print("   ✅ Created Dim_Account")

            # Staging tables
            cursor.execute("""
                           CREATE TABLE Staging_Customers (
                                                              customer_id VARCHAR(20),
                                                              first_name VARCHAR(50),
                                                              last_name VARCHAR(50),
                                                              email VARCHAR(100),
                                                              phone VARCHAR(25),
                                                              date_of_birth DATE,
                                                              segment VARCHAR(50),
                                                              risk_category VARCHAR(20),
                                                              country VARCHAR(50),
                                                              city VARCHAR(50),
                                                              registration_date DATE
                           )
                           """)
            print("   ✅ Created Staging_Customers")

            cursor.execute("""
                           CREATE TABLE Staging_Accounts (
                                                             account_id VARCHAR(20),
                                                             customer_id VARCHAR(20),
                                                             account_type VARCHAR(50),
                                                             currency VARCHAR(3),
                                                             open_date DATE,
                                                             status VARCHAR(20),
                                                             credit_limit DECIMAL(15,2),
                                                             interest_rate DECIMAL(5,2)
                           )
                           """)
            print("   ✅ Created Staging_Accounts")

            cursor.execute("""
                           CREATE TABLE Staging_Transactions (
                                                                 transaction_id VARCHAR(50),
                                                                 account_id VARCHAR(20),
                                                                 customer_id VARCHAR(20),
                                                                 branch_id VARCHAR(20),
                                                                 transaction_date DATE,
                                                                 transaction_type VARCHAR(10),
                                                                 amount DECIMAL(15,2),
                                                                 balance DECIMAL(15,2),
                                                                 channel VARCHAR(50),
                                                                 merchant_category VARCHAR(100),
                                                                 merchant_name VARCHAR(100),
                                                                 location VARCHAR(100),
                                                                 is_fraud BIT
                           )
                           """)
            print("   ✅ Created Staging_Transactions")

            # Fact tables (without foreign keys for now)
            cursor.execute("""
                           CREATE TABLE Fact_Transactions (
                                                              TransactionKey BIGINT IDENTITY(1,1) PRIMARY KEY,
                                                              DateKey INT,
                                                              CustomerKey INT,
                                                              AccountKey INT,
                                                              BranchKey INT,
                                                              TransactionTypeKey INT,
                                                              TransactionID VARCHAR(50) NOT NULL,
                                                              TransactionAmount DECIMAL(15,2),
                                                              BalanceAfterTransaction DECIMAL(15,2),
                                                              TransactionChannel VARCHAR(50),
                                                              IsFraudulent BIT DEFAULT 0,
                                                              IsSuspicious BIT DEFAULT 0,
                                                              MerchantCategory VARCHAR(100),
                                                              MerchantName VARCHAR(100),
                                                              TransactionLocation VARCHAR(100),
                                                              LoadTimestamp DATETIME DEFAULT GETDATE()
                           )
                           """)
            print("   ✅ Created Fact_Transactions")

            cursor.execute("""
                           CREATE TABLE Fact_Account_Daily (
                                                               AccountDailyKey BIGINT IDENTITY(1,1) PRIMARY KEY,
                                                               DateKey INT,
                                                               AccountKey INT,
                                                               OpeningBalance DECIMAL(15,2),
                                                               ClosingBalance DECIMAL(15,2),
                                                               TotalDeposits DECIMAL(15,2),
                                                               TotalWithdrawals DECIMAL(15,2),
                                                               NumberOfTransactions INT,
                                                               OverdraftCount INT,
                                                               LoadTimestamp DATETIME DEFAULT GETDATE()
                           )
                           """)
            print("   ✅ Created Fact_Account_Daily")

            self.connection.commit()
            print("✅ All tables created successfully")
            return True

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
        """Load CSV data into a table"""
        try:
            if not os.path.exists(csv_path):
                print(f"❌ CSV file not found: {csv_path}")
                return False

            df = pd.read_csv(csv_path)
            print(f"   Loading {len(df)} rows into {table_name}...")

            cursor = self.connection.cursor()

            # Clear existing data
            cursor.execute(f"DELETE FROM {table_name}")

            # Insert data
            success_count = 0
            for index, row in df.iterrows():
                try:
                    # Handle NaN values
                    row_data = [None if pd.isna(val) else val for val in row]

                    placeholders = ', '.join(['?' for _ in row_data])
                    columns = ', '.join(df.columns)
                    cursor.execute(f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})", row_data)
                    success_count += 1
                except Exception as e:
                    if index < 3:  # Show first few errors only
                        print(f"      Warning at row {index}: {str(e)[:80]}")
                    continue

            self.connection.commit()
            print(f"      ✅ {table_name}: {success_count}/{len(df)} rows loaded")
            return True

        except Exception as e:
            print(f"      ❌ {table_name}: {e}")
            return False

    def populate_dimensions(self):
        """Populate dimension tables"""
        print("\n👥 Populating dimension tables...")

        steps = [
            ("Dim_TransactionType", "SELECT COUNT(*) FROM Dim_TransactionType",
             "INSERT INTO Dim_TransactionType (TransactionTypeCode, TransactionCategory, TransactionDescription, IsDebit, RiskLevel) SELECT transaction_type_code, transaction_category, transaction_description, is_debit, risk_level FROM Dim_TransactionType"),
            ("Dim_Branch", "SELECT COUNT(*) FROM Dim_Branch",
             "INSERT INTO Dim_Branch (BranchID, BranchName, BranchType, Region, City, Country, ManagerName, OpenDate) SELECT branch_id, branch_name, branch_type, region, city, country, manager_name, open_date FROM Dim_Branch"),
            ("Dim_Date", self.populate_dim_date),
            ("Dim_Customer", "SELECT COUNT(*) FROM Dim_Customer",
             """
             INSERT INTO Dim_Customer (CustomerID, FirstName, LastName, Email, Phone, DateOfBirth, CustomerSegment, RiskCategory, Country, City, RegistrationDate, StartDate, EndDate, IsCurrent)
             SELECT customer_id, first_name, last_name, email, phone, CAST(date_of_birth AS DATE), segment, risk_category, country, city, CAST(registration_date AS DATE), CAST(GETDATE() AS DATE), NULL, 1
             FROM Staging_Customers
             """),
            ("Dim_Account", "SELECT COUNT(*) FROM Dim_Account",
             """
             INSERT INTO Dim_Account (AccountID, CustomerKey, AccountType, CurrencyCode, OpenDate, Status, CreditLimit, InterestRate, StartDate, EndDate, IsCurrent)
             SELECT sa.account_id, dc.CustomerKey, sa.account_type, sa.currency, CAST(sa.open_date AS DATE), sa.status, sa.credit_limit, sa.interest_rate, CAST(GETDATE() AS DATE), NULL, 1
             FROM Staging_Accounts sa
                      JOIN Dim_Customer dc ON sa.customer_id = dc.CustomerID
             """)
        ]

        success_count = 0
        for table_name, count_query, insert_query in steps:
            if table_name == "Dim_Date":
                # Special handling for date dimension
                if self.populate_dim_date():
                    success_count += 1
            else:
                try:
                    cursor = self.connection.cursor()

                    # Clear existing data
                    cursor.execute(f"DELETE FROM {table_name}")

                    # Insert data
                    if callable(insert_query):
                        result = insert_query()
                    else:
                        cursor.execute(insert_query)

                    self.connection.commit()

                    # Get count
                    cursor.execute(count_query)
                    count = cursor.fetchone()[0]
                    print(f"   ✅ {table_name}: {count} rows")
                    success_count += 1

                except Exception as e:
                    print(f"   ❌ {table_name}: {e}")

        print(f"✅ Populated {success_count}/{len(steps)} dimension tables")
        return success_count

    def populate_dim_date(self):
        """Populate Date dimension table"""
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

    def populate_fact_tables(self):
        """Populate fact tables"""
        print("\n💰 Populating fact tables...")

        try:
            cursor = self.connection.cursor()

            # Clear existing data
            cursor.execute("DELETE FROM Fact_Transactions")

            # Insert transactions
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

            # Get count
            cursor.execute("SELECT COUNT(*) FROM Fact_Transactions")
            count = cursor.fetchone()[0]

            print(f"   ✅ Fact_Transactions: {count} transactions")
            return True

        except Exception as e:
            print(f"   ❌ Fact_Transactions: {e}")
            return False

    def add_foreign_keys(self):
        """Add foreign key constraints after data is loaded"""
        print("\n🔗 Adding foreign key constraints...")

        try:
            cursor = self.connection.cursor()

            # Add foreign keys to Dim_Account
            cursor.execute("""
                           ALTER TABLE Dim_Account
                               ADD CONSTRAINT FK_DimAccount_Customer
                                   FOREIGN KEY (CustomerKey) REFERENCES Dim_Customer(CustomerKey)
                           """)
            print("   ✅ Added FK to Dim_Account")

            # Add foreign keys to Fact_Transactions
            foreign_keys = [
                ("FK_FactTransactions_Date", "DateKey", "Dim_Date"),
                ("FK_FactTransactions_Customer", "CustomerKey", "Dim_Customer"),
                ("FK_FactTransactions_Account", "AccountKey", "Dim_Account"),
                ("FK_FactTransactions_Branch", "BranchKey", "Dim_Branch"),
                ("FK_FactTransactions_TransactionType", "TransactionTypeKey", "Dim_TransactionType")
            ]

            for fk_name, column, ref_table in foreign_keys:
                cursor.execute(f"""
                    ALTER TABLE Fact_Transactions 
                    ADD CONSTRAINT {fk_name} 
                    FOREIGN KEY ({column}) REFERENCES {ref_table}({column.replace('Key', 'Key')})
                """)
                print(f"   ✅ Added {fk_name}")

            # Add foreign keys to Fact_Account_Daily
            cursor.execute("""
                           ALTER TABLE Fact_Account_Daily
                               ADD CONSTRAINT FK_FactAccountDaily_Date
                                   FOREIGN KEY (DateKey) REFERENCES Dim_Date(DateKey)
                           """)
            cursor.execute("""
                           ALTER TABLE Fact_Account_Daily
                               ADD CONSTRAINT FK_FactAccountDaily_Account
                                   FOREIGN KEY (AccountKey) REFERENCES Dim_Account(AccountKey)
                           """)
            print("   ✅ Added FKs to Fact_Account_Daily")

            self.connection.commit()
            print("✅ All foreign keys added successfully")
            return True

        except Exception as e:
            print(f"❌ Error adding foreign keys: {e}")
            return False

    def show_final_stats(self):
        """Show final statistics"""
        try:
            cursor = self.connection.cursor()

            print("\n📈 Data Warehouse Statistics:")
            print("-" * 40)

            tables = [
                'Dim_Date', 'Dim_Customer', 'Dim_Account', 'Dim_Branch',
                'Dim_TransactionType', 'Fact_Transactions'
            ]

            for table in tables:
                cursor.execute(f"SELECT COUNT(*) FROM {table}")
                count = cursor.fetchone()[0]
                print(f"   {table}: {count} rows")

            # Show sample analytics
            print(f"\n📊 Sample Analytics:")
            cursor.execute("""
                           SELECT TOP 3 
                    dc.CustomerSegment,
                               COUNT(*) as TransactionCount,
                                  AVG(ABS(ft.TransactionAmount)) as AvgAmount
                           FROM Fact_Transactions ft
                                    JOIN Dim_Customer dc ON ft.CustomerKey = dc.CustomerKey
                           GROUP BY dc.CustomerSegment
                           ORDER BY TransactionCount DESC
                           """)
            results = cursor.fetchall()
            for row in results:
                print(f"   {row[0]}: {row[1]} transactions, ${row[2]:.2f} avg")

        except Exception as e:
            print(f"Error showing statistics: {e}")

    def run_complete_setup(self):
        """Run the complete setup process"""
        print("=" * 60)
        print("🚀 Clean Banking Data Warehouse Setup")
        print("=" * 60)

        if not self.connect():
            return False

        try:
            # Step 1: Drop all tables
            if not self.drop_all_tables():
                return False

            # Step 2: Create tables
            if not self.create_tables_simple():
                return False

            # Step 3: Load staging data
            staging_success = self.load_staging_data()
            if staging_success < 3:
                print("❌ Not enough staging data loaded")
                return False

            # Step 4: Populate dimensions
            dim_success = self.populate_dimensions()
            if dim_success < 4:
                print("❌ Not enough dimensions populated")
                return False

            # Step 5: Populate fact tables
            if not self.populate_fact_tables():
                print("❌ Failed to populate fact tables")
                return False

            # Step 6: Add foreign keys
            self.add_foreign_keys()

            # Final success
            print("\n" + "=" * 60)
            print("🎉 Banking Data Warehouse Setup Complete!")
            print("=" * 60)

            self.show_final_stats()
            return True

        except Exception as e:
            print(f"❌ Error during setup: {e}")
            return False
        finally:
            if self.connection:
                self.connection.close()

if __name__ == "__main__":
    print("🏦 Clean Banking Data Warehouse Setup")
    print("This will:")
    print("  1. Drop all existing tables")
    print("  2. Create new tables")
    print("  3. Load sample data")
    print("  4. Populate dimensions and facts")
    print("  5. Add foreign key constraints")
    print()

    setup = CleanBankingSetup()
    success = setup.run_complete_setup()

    if success:
        print("\n🎉 Success! Your data warehouse is ready for analytics.")
        print("\n📋 Next steps:")
        print("  • Run: python scripts/run_queries.py")
        print("  • Explore in SQL Server Management Studio")
    else:
        print("\n💥 Setup failed. Please check the errors above.")