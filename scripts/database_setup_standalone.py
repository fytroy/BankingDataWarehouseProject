import pyodbc
import pandas as pd
import os
from datetime import datetime

class SQLServerDatabaseSetup:
    def __init__(self):
        # Direct configuration - no imports
        self.server = 'localhost\\SQLEXPRESS'
        self.database = 'BankingWarehouse'
        self.driver = 'ODBC Driver 17 for SQL Server'
        self.connection_string = self.get_connection_string()
        self.connection = None

    def get_connection_string(self):
        """Build connection string for SQL Server"""
        return f"DRIVER={{{self.driver}}};SERVER={self.server};DATABASE={self.database};Trusted_Connection=yes;"

    def connect(self):
        """Connect to SQL Server database"""
        try:
            self.connection = pyodbc.connect(self.connection_string)
            print(f"✅ Connected to SQL Server: {self.server}/{self.database}")
            return True
        except Exception as e:
            print(f"❌ Error connecting to database: {e}")
            print("\nTroubleshooting tips:")
            print("1. Ensure SQL Server Express is running")
            print("2. Check if SQL Server Browser service is running")
            print("3. Verify the server name in SQL Server Configuration Manager")
            print("4. Make sure ODBC Driver 17 is installed")
            return False

    def execute_sql_script(self, sql_script):
        """Execute SQL script with GO statements"""
        try:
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
            return True
        except Exception as e:
            print(f"❌ Error executing SQL: {e}")
            return False

    def create_tables(self):
        """Create all database tables"""
        try:
            # Read the schema setup SQL
            schema_file = 'sql/schema_setup.sql'
            if os.path.exists(schema_file):
                with open(schema_file, 'r') as file:
                    sql_script = file.read()

                print("📋 Creating database tables...")
                return self.execute_sql_script(sql_script)
            else:
                print(f"❌ Schema file not found: {schema_file}")
                return False
        except Exception as e:
            print(f"❌ Error creating tables: {e}")
            return False

    def check_database_exists(self):
        """Check if the database exists, create if it doesn't"""
        try:
            # First connect to master database to check if our database exists
            master_conn_str = f"DRIVER={{{self.driver}}};SERVER={self.server};DATABASE=master;Trusted_Connection=yes;"
            master_conn = pyodbc.connect(master_conn_str)
            cursor = master_conn.cursor()

            # Check if database exists
            cursor.execute("SELECT name FROM sys.databases WHERE name = ?", self.database)
            result = cursor.fetchone()

            if not result:
                print(f"📁 Creating database '{self.database}'...")
                cursor.execute(f"CREATE DATABASE [{self.database}]")
                master_conn.commit()
                print("✅ Database created successfully")
            else:
                print(f"✅ Database '{self.database}' already exists")

            master_conn.close()
            return True

        except Exception as e:
            print(f"❌ Error checking/creating database: {e}")
            return False

    def load_csv_to_table(self, csv_path, table_name):
        """Load CSV data into a database table using bulk insert"""
        try:
            if not os.path.exists(csv_path):
                print(f"❌ CSV file not found: {csv_path}")
                return False

            df = pd.read_csv(csv_path)
            print(f"📊 Loading {len(df)} rows from {os.path.basename(csv_path)} to {table_name}...")

            cursor = self.connection.cursor()

            # Clear existing data
            cursor.execute(f"DELETE FROM {table_name}")

            # Insert data row by row (simpler approach)
            for index, row in df.iterrows():
                try:
                    placeholders = ', '.join(['?' for _ in row])
                    columns = ', '.join(df.columns)
                    cursor.execute(f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})", *row)
                except Exception as row_error:
                    print(f"Warning: Could not insert row {index}: {row_error}")
                    continue

            self.connection.commit()
            print(f"✅ Successfully loaded {len(df)} rows into {table_name}")
            return True

        except Exception as e:
            print(f"❌ Error loading {csv_path} to {table_name}: {e}")
            return False

    def setup_complete_database(self):
        """Complete database setup process"""
        print("=" * 60)
        print("Starting SQL Server Express Database Setup")
        print("=" * 60)

        # Check and create database if needed
        print("\n1. Checking database...")
        if not self.check_database_exists():
            return False

        # Connect to database
        print("\n2. Connecting to database...")
        if not self.connect():
            return False

        try:
            # Create tables
            print("\n3. Creating tables...")
            if not self.create_tables():
                return False

            # Load data from CSV files
            print("\n4. Loading sample data...")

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

            print("\n" + "=" * 60)
            if success_count == len(data_files):
                print("✅ Database setup completed successfully!")
            else:
                print(f"⚠️  Database setup partially completed ({success_count}/{len(data_files)} files loaded)")
            print("=" * 60)

            # Show table counts
            self.show_table_counts()

            return success_count > 0

        except Exception as e:
            print(f"❌ Error during database setup: {e}")
            return False
        finally:
            if self.connection:
                self.connection.close()

    def show_table_counts(self):
        """Show row counts for all tables"""
        try:
            if not self.connect():
                return

            cursor = self.connection.cursor()

            tables = [
                'Dim_TransactionType', 'Dim_Branch',
                'Staging_Customers', 'Staging_Accounts', 'Staging_Transactions'
            ]

            print("\n📈 Table Row Counts:")
            print("-" * 40)
            for table in tables:
                try:
                    cursor.execute(f"SELECT COUNT(*) FROM {table}")
                    count = cursor.fetchone()[0]
                    print(f"  {table}: {count} rows")
                except Exception as e:
                    print(f"  {table}: 0 rows (or error: {e})")

        except Exception as e:
            print(f"Error showing table counts: {e}")
        finally:
            if self.connection:
                self.connection.close()

if __name__ == "__main__":
    print("🚀 Banking Data Warehouse - SQL Server Setup")
    print("This script will:")
    print("1. Create the BankingWarehouse database (if needed)")
    print("2. Create all tables")
    print("3. Load sample data from CSV files")
    print()

    # Create database setup instance
    db_setup = SQLServerDatabaseSetup()

    # Run complete setup
    success = db_setup.setup_complete_database()

    if success:
        print("\n🎉 SQL Server Database is ready for ETL processing!")
        print("\n📋 Next steps:")
        print("   1. Run the ETL pipeline to populate dimension and fact tables")
        print("   2. Execute analytical queries")
        print("   3. Create reports and dashboards")
    else:
        print("\n💥 Database setup failed!")
        print("\n🔧 Troubleshooting:")
        print("   1. Ensure SQL Server Express is installed and running")
        print("   2. Check if 'SQL Server (SQLEXPRESS)' service is running")
        print("   3. Verify ODBC Driver 17 is installed")
        print("   4. Try connecting with SQL Server Management Studio first")