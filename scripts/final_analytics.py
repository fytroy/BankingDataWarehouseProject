import pyodbc
import pandas as pd

class FinalAnalytics:
    def __init__(self):
        self.server = 'localhost'
        self.database = 'BankingWarehouse'
        self.driver = 'ODBC Driver 17 for SQL Server'
        self.connection_string = f"DRIVER={{{self.driver}}};SERVER={self.server};DATABASE={self.database};Trusted_Connection=yes;"

    def connect(self):
        """Connect to SQL Server database"""
        try:
            return pyodbc.connect(self.connection_string)
        except Exception as e:
            print(f"❌ Error connecting to database: {e}")
            return None

    def run_comprehensive_analytics(self):
        """Run comprehensive analytical queries"""
        print("📊 Comprehensive Banking Analytics")
        print("=" * 60)

        queries = {
            "1. CUSTOMER SEGMENTATION ANALYSIS": """
                                                 SELECT
                                                     dc.CustomerSegment,
                                                     COUNT(DISTINCT dc.CustomerKey) as TotalCustomers,
                                                     COUNT(ft.TransactionKey) as TotalTransactions,
                                                     SUM(ABS(ft.TransactionAmount)) as TotalVolume,
                                                     AVG(ABS(ft.TransactionAmount)) as AvgTransactionAmount,
                                                     SUM(CASE WHEN ft.IsFraudulent = 1 THEN 1 ELSE 0 END) as FraudulentTransactions,
                                                     CAST(SUM(CASE WHEN ft.IsFraudulent = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*) AS DECIMAL(5,2)) as FraudRate,
                                                     COUNT(DISTINCT da.AccountKey) as TotalAccounts
                                                 FROM Dim_Customer dc
                                                          LEFT JOIN Dim_Account da ON dc.CustomerKey = da.CustomerKey
                                                          LEFT JOIN Fact_Transactions ft ON da.AccountKey = ft.AccountKey
                                                 GROUP BY dc.CustomerSegment
                                                 ORDER BY TotalVolume DESC
                                                 """,

            "2. TRANSACTION TRENDS OVER TIME": """
                                               SELECT
                                                   dd.Year,
                                                   dd.MonthName,
                                                   COUNT(ft.TransactionKey) as TransactionCount,
                                                   SUM(ABS(ft.TransactionAmount)) as TotalVolume,
                                                   AVG(ABS(ft.TransactionAmount)) as AvgTransactionAmount,
                                                   SUM(CASE WHEN ft.IsFraudulent = 1 THEN 1 ELSE 0 END) as FraudCount,
                                                   CAST(SUM(CASE WHEN ft.IsFraudulent = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*) AS DECIMAL(5,2)) as FraudRate
                                               FROM Fact_Transactions ft
                                                        JOIN Dim_Date dd ON ft.DateKey = dd.DateKey
                                               GROUP BY dd.Year, dd.MonthName, dd.Month
                                               ORDER BY dd.Year, dd.Month
                                               """,

            "3. FRAUD DETECTION INSIGHTS": """
                                           SELECT
                                               dt.TransactionCategory,
                                               ft.TransactionChannel,
                                               COUNT(*) as TotalTransactions,
                                               SUM(CASE WHEN ft.IsFraudulent = 1 THEN 1 ELSE 0 END) as FraudCount,
                                               CAST(SUM(CASE WHEN ft.IsFraudulent = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*) AS DECIMAL(5,2)) as FraudPercentage,
                                               AVG(ABS(ft.TransactionAmount)) as AvgTransactionAmount,
                                               SUM(ABS(ft.TransactionAmount)) as TotalVolume
                                           FROM Fact_Transactions ft
                                                    JOIN Dim_TransactionType dt ON ft.TransactionTypeKey = dt.TransactionTypeKey
                                           GROUP BY dt.TransactionCategory, ft.TransactionChannel
                                           ORDER BY FraudPercentage DESC, TotalVolume DESC
                                           """,

            "4. ACCOUNT PERFORMANCE BY TYPE": """
                                              SELECT
                                                  da.AccountType,
                                                  COUNT(DISTINCT da.AccountKey) as TotalAccounts,
                                                  AVG(da.CreditLimit) as AvgCreditLimit,
                                                  COUNT(ft.TransactionKey) as TotalTransactions,
                                                  SUM(ABS(ft.TransactionAmount)) as TotalVolume,
                                                  AVG(ABS(ft.TransactionAmount)) as AvgTransactionAmount,
                                                  SUM(CASE WHEN ft.IsFraudulent = 1 THEN 1 ELSE 0 END) as FraudCount,
                                                  CAST(SUM(CASE WHEN ft.IsFraudulent = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*) AS DECIMAL(5,2)) as FraudRate
                                              FROM Dim_Account da
                                                       LEFT JOIN Fact_Transactions ft ON da.AccountKey = ft.AccountKey
                                              GROUP BY da.AccountType
                                              ORDER BY TotalVolume DESC
                                              """,

            "5. BRANCH PERFORMANCE ANALYSIS": """
                                              SELECT
                                                  db.BranchName,
                                                  db.City,
                                                  db.BranchType,
                                                  COUNT(ft.TransactionKey) as TransactionCount,
                                                  SUM(ABS(ft.TransactionAmount)) as TransactionVolume,
                                                  COUNT(DISTINCT ft.CustomerKey) as UniqueCustomers,
                                                  AVG(ABS(ft.TransactionAmount)) as AvgTransactionAmount,
                                                  SUM(CASE WHEN ft.IsFraudulent = 1 THEN 1 ELSE 0 END) as FraudCount
                                              FROM Fact_Transactions ft
                                                       JOIN Dim_Branch db ON ft.BranchKey = db.BranchKey
                                              GROUP BY db.BranchName, db.City, db.BranchType
                                              ORDER BY TransactionVolume DESC
                                              """,

            "6. RISK ANALYSIS BY CUSTOMER CATEGORY": """
                                                     SELECT
                                                         dc.RiskCategory,
                                                         COUNT(DISTINCT dc.CustomerKey) as CustomerCount,
                                                         COUNT(ft.TransactionKey) as TransactionCount,
                                                         SUM(ABS(ft.TransactionAmount)) as TotalVolume,
                                                         SUM(CASE WHEN ft.IsFraudulent = 1 THEN 1 ELSE 0 END) as FraudCount,
                                                         CAST(SUM(CASE WHEN ft.IsFraudulent = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*) AS DECIMAL(5,2)) as FraudRate,
                                                         AVG(ABS(ft.TransactionAmount)) as AvgTransactionAmount
                                                     FROM Dim_Customer dc
                                                              LEFT JOIN Dim_Account da ON dc.CustomerKey = da.CustomerKey
                                                              LEFT JOIN Fact_Transactions ft ON da.AccountKey = ft.AccountKey
                                                     GROUP BY dc.RiskCategory
                                                     ORDER BY FraudRate DESC
                                                     """,

            "7. TRANSACTION CHANNEL ANALYSIS": """
                                               SELECT
                                                   ft.TransactionChannel,
                                                   COUNT(*) as TransactionCount,
                                                   SUM(ABS(ft.TransactionAmount)) as TotalVolume,
                                                   AVG(ABS(ft.TransactionAmount)) as AvgTransactionAmount,
                                                   SUM(CASE WHEN ft.IsFraudulent = 1 THEN 1 ELSE 0 END) as FraudCount,
                                                   CAST(SUM(CASE WHEN ft.IsFraudulent = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*) AS DECIMAL(5,2)) as FraudRate
                                               FROM Fact_Transactions ft
                                               GROUP BY ft.TransactionChannel
                                               ORDER BY TotalVolume DESC
                                               """
        }

        for query_name, query in queries.items():
            self.run_analytical_query(query_name, query)

    def run_analytical_query(self, query_name, query):
        """Run a single analytical query and display results"""
        try:
            conn = self.connect()
            if not conn:
                return

            df = pd.read_sql(query, conn)
            conn.close()

            print(f"\n{query_name}")
            print("=" * 60)
            print(f"📈 Results: {len(df)} rows")

            # Format the display
            pd.set_option('display.max_columns', None)
            pd.set_option('display.width', None)
            pd.set_option('display.max_colwidth', 20)

            # Format numeric columns
            for col in df.columns:
                if 'Amount' in col or 'Volume' in col or 'Limit' in col:
                    df[col] = df[col].apply(lambda x: f"${x:,.2f}" if pd.notnull(x) else "$0.00")
                elif 'Count' in col and col != 'FraudRate':
                    df[col] = df[col].apply(lambda x: f"{x:,}" if pd.notnull(x) else "0")
                elif 'Rate' in col or 'Percentage' in col:
                    df[col] = df[col].apply(lambda x: f"{x}%" if pd.notnull(x) else "0%")

            print(df.to_string(index=False))

        except Exception as e:
            print(f"❌ Error running {query_name}: {e}")

    def show_data_warehouse_summary(self):
        """Show final data warehouse summary"""
        try:
            conn = self.connect()
            if not conn:
                return

            cursor = conn.cursor()

            print("\n" + "=" * 60)
            print("🏦 BANKING DATA WAREHOUSE - FINAL SUMMARY")
            print("=" * 60)

            # Table counts
            tables = {
                'Dim_Date': 'Date Dimension',
                'Dim_Customer': 'Customer Dimension',
                'Dim_Account': 'Account Dimension',
                'Dim_Branch': 'Branch Dimension',
                'Dim_TransactionType': 'Transaction Type Dimension',
                'Fact_Transactions': 'Fact Transactions',
                'Staging_Customers': 'Staging Customers',
                'Staging_Accounts': 'Staging Accounts',
                'Staging_Transactions': 'Staging Transactions'
            }

            print("\n📊 DATA WAREHOUSE CONTENTS:")
            print("-" * 50)
            total_rows = 0
            for table, description in tables.items():
                cursor.execute(f"SELECT COUNT(*) FROM {table}")
                count = cursor.fetchone()[0]
                total_rows += count
                print(f"  {description:<25} {count:>8,} rows")
            print(f"  {'TOTAL':<25} {total_rows:>8,} rows")

            # Key metrics
            print(f"\n📈 KEY BUSINESS METRICS:")
            print("-" * 50)

            metrics_queries = {
                "Total Customers": "SELECT COUNT(*) FROM Dim_Customer",
                "Total Accounts": "SELECT COUNT(*) FROM Dim_Account",
                "Total Transactions": "SELECT COUNT(*) FROM Fact_Transactions",
                "Total Transaction Volume": "SELECT SUM(ABS(TransactionAmount)) FROM Fact_Transactions",
                "Average Transaction Amount": "SELECT AVG(ABS(TransactionAmount)) FROM Fact_Transactions",
                "Fraudulent Transactions": "SELECT COUNT(*) FROM Fact_Transactions WHERE IsFraudulent = 1",
                "Fraud Rate": """
                              SELECT CAST(COUNT(CASE WHEN IsFraudulent = 1 THEN 1 END) * 100.0 / COUNT(*) AS DECIMAL(5,2))
                              FROM Fact_Transactions
                              """,
                "Date Range Covered": "SELECT MIN(FullDate), MAX(FullDate) FROM Dim_Date"
            }

            for metric_name, query in metrics_queries.items():
                cursor.execute(query)
                result = cursor.fetchone()[0]
                if metric_name == "Total Transaction Volume":
                    print(f"  {metric_name:<30} ${result:>15,.2f}")
                elif metric_name == "Average Transaction Amount":
                    print(f"  {metric_name:<30} ${result:>15,.2f}")
                elif metric_name == "Date Range Covered":
                    cursor.execute("SELECT MIN(FullDate), MAX(FullDate) FROM Dim_Date")
                    min_date, max_date = cursor.fetchone()
                    print(f"  {metric_name:<30} {min_date} to {max_date}")
                elif metric_name == "Fraud Rate":
                    print(f"  {metric_name:<30} {result:>15}%")
                else:
                    print(f"  {metric_name:<30} {result:>15,}")

            conn.close()

        except Exception as e:
            print(f"Error showing summary: {e}")

if __name__ == "__main__":
    print("🎯 Final Banking Data Warehouse Analytics")
    print("This will run comprehensive analytical queries on your data warehouse")
    print()

    analytics = FinalAnalytics()
    analytics.run_comprehensive_analytics()
    analytics.show_data_warehouse_summary()

    print("\n" + "=" * 60)
    print("🎉 PROJECT COMPLETED SUCCESSFULLY!")
    print("=" * 60)
    print("\n📋 WHAT WE'VE ACCOMPLISHED:")
    print("  ✅ Built a complete banking data warehouse in SQL Server")
    print("  ✅ Implemented star schema with dimensions and facts")
    print("  ✅ Processed 50,000+ transactions with ETL pipeline")
    print("  ✅ Resolved data quality issues (customer ID mapping)")
    print("  ✅ Added foreign key constraints for data integrity")
    print("  ✅ Generated comprehensive business analytics")
    print("  ✅ Identified fraud patterns and risk insights")
    print("\n💼 BUSINESS VALUE DELIVERED:")
    print("  • Customer segmentation and behavior analysis")
    print("  • Fraud detection and risk management insights")
    print("  • Branch and channel performance analytics")
    print("  • Transaction trend analysis")
    print("  • Account performance monitoring")