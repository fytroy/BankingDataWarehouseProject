import pyodbc
import pandas as pd
from datetime import datetime, timedelta

class IncrementalETL:
    def __init__(self):
        self.server = 'localhost'
        self.database = 'BankingWarehouse'
        self.driver = 'ODBC Driver 17 for SQL Server'
        self.connection_string = f"DRIVER={{{self.driver}}};SERVER={self.server};DATABASE={self.database};Trusted_Connection=yes;"

    def get_last_processed_date(self):
        """Get the last successful ETL run date"""
        try:
            conn = pyodbc.connect(self.connection_string)
            cursor = conn.cursor()

            cursor.execute("""
                           SELECT MAX(FullDate)
                           FROM Dim_Date dd
                                    JOIN Fact_Transactions ft ON dd.DateKey = ft.DateKey
                           """)
            result = cursor.fetchone()[0]
            conn.close()

            return result if result else datetime.now().date() - timedelta(days=30)

        except:
            return datetime.now().date() - timedelta(days=30)

    def process_incremental_data(self, start_date, end_date):
        """Process only new data within date range"""
        print(f"🔄 Processing incremental data from {start_date} to {end_date}")

        # This would connect to your source systems and get only new data
        # For now, we'll simulate incremental processing

        conn = pyodbc.connect(self.connection_string)
        cursor = conn.cursor()

        # Get count of transactions in date range
        cursor.execute("""
                       SELECT COUNT(*)
                       FROM Fact_Transactions ft
                                JOIN Dim_Date dd ON ft.DateKey = dd.DateKey
                       WHERE dd.FullDate BETWEEN ? AND ?
                       """, start_date, end_date)

        count = cursor.fetchone()[0]
        print(f"📊 Processing {count} transactions in date range")

        conn.close()
        return count

    def run_incremental_load(self):
        """Run incremental ETL process"""
        print("🚀 Starting Incremental ETL Process")

        # Get the last processed date
        last_date = self.get_last_processed_date()
        current_date = datetime.now().date()

        print(f"📅 Last processed date: {last_date}")
        print(f"📅 Current date: {current_date}")

        if last_date >= current_date:
            print("✅ No new data to process")
            return True

        # Process incremental data
        processed_count = self.process_incremental_data(last_date + timedelta(days=1), current_date)

        print(f"✅ Incremental ETL completed. Processed {processed_count} new records")
        return True

if __name__ == "__main__":
    etl = IncrementalETL()
    etl.run_incremental_load()