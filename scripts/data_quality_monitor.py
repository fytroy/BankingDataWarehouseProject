import pyodbc
import pandas as pd
import logging
from datetime import datetime, timedelta

class DataQualityMonitor:
    def __init__(self):
        self.server = 'localhost'
        self.database = 'BankingWarehouse'
        self.driver = 'ODBC Driver 17 for SQL Server'
        self.connection_string = f"DRIVER={{{self.driver}}};SERVER={self.server};DATABASE={self.database};Trusted_Connection=yes;"

    def run_data_quality_checks(self):
        """Run comprehensive data quality checks"""
        print("🔍 Running Data Quality Checks...")

        checks = [
            self.check_completeness(),
            self.check_accuracy(),
            self.check_consistency(),
            self.check_timeliness(),
            self.check_validity()
        ]

        passed = sum(checks)
        total = len(checks)

        print(f"📊 Data Quality Score: {passed}/{total} ({passed/total*100:.1f}%)")
        return passed == total

    def check_completeness(self):
        """Check for missing data"""
        try:
            conn = pyodbc.connect(self.connection_string)
            queries = {
                "Missing Customer Keys": "SELECT COUNT(*) FROM Fact_Transactions WHERE CustomerKey IS NULL",
                "Missing Transaction Amounts": "SELECT COUNT(*) FROM Fact_Transactions WHERE TransactionAmount IS NULL",
                "Missing Dates": "SELECT COUNT(*) FROM Fact_Transactions WHERE DateKey IS NULL"
            }

            all_passed = True
            for check_name, query in queries.items():
                cursor = conn.cursor()
                cursor.execute(query)
                result = cursor.fetchone()[0]
                if result > 0:
                    print(f"❌ {check_name}: {result} missing values")
                    all_passed = False
                else:
                    print(f"✅ {check_name}: Complete")

            conn.close()
            return all_passed

        except Exception as e:
            print(f"❌ Completeness check failed: {e}")
            return False

    def check_accuracy(self):
        """Check data accuracy"""
        try:
            conn = pyodbc.connect(self.connection_string)

            # Check for negative balances that shouldn't exist
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM Fact_Transactions WHERE BalanceAfterTransaction < -10000")
            negative_balances = cursor.fetchone()[0]

            # Check for unrealistic transaction amounts
            cursor.execute("SELECT COUNT(*) FROM Fact_Transactions WHERE ABS(TransactionAmount) > 100000")
            large_transactions = cursor.fetchone()[0]

            accuracy_passed = negative_balances == 0 and large_transactions == 0

            if accuracy_passed:
                print("✅ Data Accuracy: All checks passed")
            else:
                print(f"❌ Data Accuracy: {negative_balances} negative balances, {large_transactions} large transactions")

            conn.close()
            return accuracy_passed

        except Exception as e:
            print(f"❌ Accuracy check failed: {e}")
            return False

    def check_consistency(self):
        """Check data consistency across tables"""
        try:
            conn = pyodbc.connect(self.connection_string)

            # Check referential integrity
            cursor = conn.cursor()
            cursor.execute("""
                           SELECT COUNT(*)
                           FROM Fact_Transactions ft
                                    LEFT JOIN Dim_Customer dc ON ft.CustomerKey = dc.CustomerKey
                           WHERE dc.CustomerKey IS NULL
                           """)
            orphaned_records = cursor.fetchone()[0]

            consistency_passed = orphaned_records == 0

            if consistency_passed:
                print("✅ Data Consistency: All foreign keys valid")
            else:
                print(f"❌ Data Consistency: {orphaned_records} orphaned records")

            conn.close()
            return consistency_passed

        except Exception as e:
            print(f"❌ Consistency check failed: {e}")
            return False

    def check_timeliness(self):
        """Check data freshness"""
        try:
            conn = pyodbc.connect(self.connection_string)
            cursor = conn.cursor()

            cursor.execute("SELECT MAX(FullDate) FROM Dim_Date")
            latest_date = cursor.fetchone()[0]

            days_since_update = (datetime.now().date() - latest_date).days
            timeliness_passed = days_since_update <= 7  # Data should be within 7 days

            if timeliness_passed:
                print(f"✅ Data Timeliness: Data is current (latest: {latest_date})")
            else:
                print(f"❌ Data Timeliness: Data is {days_since_update} days old")

            conn.close()
            return timeliness_passed

        except Exception as e:
            print(f"❌ Timeliness check failed: {e}")
            return False

    def check_validity(self):
        """Check data validity against business rules"""
        try:
            conn = pyodbc.connect(self.connection_string)
            cursor = conn.cursor()

            # Check for valid transaction types
            cursor.execute("""
                           SELECT COUNT(*)
                           FROM Fact_Transactions ft
                                    LEFT JOIN Dim_TransactionType dt ON ft.TransactionTypeKey = dt.TransactionTypeKey
                           WHERE dt.TransactionTypeKey IS NULL
                           """)
            invalid_types = cursor.fetchone()[0]

            validity_passed = invalid_types == 0

            if validity_passed:
                print("✅ Data Validity: All business rules satisfied")
            else:
                print(f"❌ Data Validity: {invalid_types} invalid transaction types")

            conn.close()
            return validity_passed

        except Exception as e:
            print(f"❌ Validity check failed: {e}")
            return False

if __name__ == "__main__":
    monitor = DataQualityMonitor()
    monitor.run_data_quality_checks()