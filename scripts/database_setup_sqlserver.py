import pyodbc
import pandas as pd
import os
from datetime import datetime
from scripts.config import get_connection_string, SELECTED_DB

class SQLServerDatabaseSetup:
    def __init__(self):
        self.connection_string = get_connection_string()
        self.connection = None

    def connect(self):
        """Connect to SQL Server database"""
        try:
            self.connection = pyodbc.connect(self.connection_string)
            print(f"✅ Connected to SQL Server database")
            return True
        except Exception as e:
            print(f"❌ Error connecting to database: {e}")
            print("Please ensure:")
            print("1. SQL Server Express is running")
            print("2. Database 'BankingWarehouse' exists")
            print("3. Windows Authentication is enabled or provide credentials in .env file")
            return False

    def execute_sql_file(self, file_path):
        """Execute SQL commands from a file"""
        try:
            with open(file_path, 'r') as file:
                sql_script = file.read()

            # Split the script by GO statements (SQL Server specific)
            batches = [batch.strip() for batch in sql_script.split('GO') if batch.strip()]

            cursor = self.connection.cursor()
            for batch in batches:
                if batch:  # Skip empty batches
                    cursor.execute(batch)
            self.connection.commit()
            print(f"✅ Executed SQL file: {file_path}")
            return True
        except Exception as e:
            print(f"❌ Error executing SQL file: {e}")
            return False

    def create_tables(self):
        """Create all database tables"""
        try:
            # Read and execute the schema setup SQL
            schema_file = 'sql/schema_setup.sql'
            if os.path.exists(schema_file):
                return self.execute_sql_file(schema_file)
            else:
                print(f"❌ Schema file not found: {schema_file}")
                return False
        except Exception as e:
            print(f"❌ Error creating tables: {e}")
            return False

    def load_csv_to_table(self, csv_path, table_name):
        """Load CSV data into a database table using pandas and SQLAlchemy"""
        try:
            if not os.path.exists(csv_path):
                print(f"❌ CSV file not found: {csv_path}")
                return False

            # Use pandas with SQLAlchemy engine for better compatibility
            from sqlalchemy import create_engine
            engine = create_engine(self.connection_string)

            df = pd.read_csv(csv_path)

            # Handle date columns properly
            date_columns = []
            for col in df.columns:
                if 'date' in col.lower() or 'birth' in col.lower():
                    date_columns.append(col)

            for col in date_columns:
                if col in df.columns:
                    df[col] = pd.to_datetime(df[col], errors='coerce').dt.date

            # Load data
            df.to_sql(table_name, engine, if_exists='replace', index=False, method='multi')
            print(f"✅ Loaded {len(df)} rows into {table_name}")
            return True
        except Exception as e:
            print(f"❌ Error loading {csv_path} to {table_name}: {e}")
            return False

    def check_database_exists(self):
        """Check if the database exists, create if it doesn't"""
        try:
            # First connect to master database to check if our database exists
            master_conn_str = self.connection_string.replace('BankingWarehouse', 'master')
            master_conn = pyodbc.connect(master_conn_str)
            cursor = master_conn.cursor()

            # Check if database exists
            cursor.execute("SELECT name FROM sys.databases WHERE name = 'BankingWarehouse'")
            result = cursor.fetchone()

            if not result:
                print("📁 Creating database 'BankingWarehouse'...")
                cursor.execute("CREATE DATABASE BankingWarehouse")
                master_conn.commit()
                print("✅ Database created successfully")

            master_conn.close()
            return True

        except Exception as e:
            print(f"❌ Error checking/creating database: {e}")
            return False

    def setup_complete_database(self):
        """Complete database setup process"""
        print("=" * 50)
        print("Starting SQL Server Database Setup")
        print("=" * 50)

        # Check and create database if needed
        if not self.check_database_exists():
            return False

        # Connect to database
        if not self.connect():
            return False

        try:
            # Create tables
            print("\n📋 Creating database tables...")
            if not self.create_tables():
                return False

            # Load data from CSV files
            print("\n📊 Loading data from CSV files...")

            data_files = [
                ('data/raw/transaction_types.csv', 'Dim_TransactionType'),
                ('data/raw/branches.csv', 'Dim_Branch'),
                ('data/raw/customers.csv', 'Staging_Customers'),
                ('data/raw/accounts.csv', 'Staging_Accounts'),
                ('data/raw/transactions.csv', 'Staging_Transactions')
            ]

            for csv_file, table_name in data_files:
                self.load_csv_to_table(csv_file, table_name)

            print("\n" + "=" * 50)
            print("✅ Database setup completed successfully!")
            print("=" * 50)

            # Show table counts
            self.show_table_counts()

            return True

        except Exception as e:
            print(f"❌ Error during database setup: {e}")
            return False
        finally:
            if self.connection:
                self.connection.close()

    def show_table_counts(self):
        """Show row counts for all tables"""
        try:
            cursor = self.connection.cursor()

            tables = [
                'Dim_Date', 'Dim_Customer', 'Dim_Account', 'Dim_Branch',
                'Dim_TransactionType', 'Fact_Transactions', 'Fact_Account_Daily',
                'Staging_Transactions', 'Staging_Customers', 'Staging_Accounts'
            ]

            print("\n📈 Table Row Counts:")
            print("-" * 30)
            for table in tables:
                try:
                    cursor.execute(f"SELECT COUNT(*) FROM {table}")
                    count = cursor.fetchone()[0]
                    print(f"{table}: {count} rows")
                except:
                    print(f"{table}: 0 rows (table might not exist yet)")

        except Exception as e:
            print(f"Error showing table counts: {e}")

if __name__ == "__main__":
    # Create database setup instance
    db_setup = SQLServerDatabaseSetup()

    # Run complete setup
    success = db_setup.setup_complete_database()

    if success:
        print("\n🎉 SQL Server Database is ready for ETL processing!")
        print("\nNext steps:")
        print("1. Run the ETL pipeline to populate dimension and fact tables")
        print("2. Execute analytical queries")
        print("3. Create reports and dashboards")
    else:
        print("\n💥 Database setup failed!")
        print("\nTroubleshooting tips:")
        print("1. Ensure SQL Server Express is running")
        print("2. Check if the 'BankingWarehouse' database exists")
        print("3. Verify your connection string in config.py")
        print("4. Make sure you have proper permissions")