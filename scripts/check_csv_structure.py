import pandas as pd
import os

def check_csv_files():
    """Check the structure of all CSV files"""
    csv_files = [
        'data/raw/transaction_types.csv',
        'data/raw/branches.csv',
        'data/raw/customers.csv',
        'data/raw/accounts.csv',
        'data/raw/transactions.csv'
    ]

    print("📋 Checking CSV file structures...")
    print("=" * 60)

    for csv_file in csv_files:
        if os.path.exists(csv_file):
            try:
                df = pd.read_csv(csv_file)
                print(f"\n📁 {os.path.basename(csv_file)}:")
                print(f"   Rows: {len(df)}, Columns: {len(df.columns)}")
                print(f"   Columns: {list(df.columns)}")
                print(f"   First 2 rows:")
                for i in range(min(2, len(df))):
                    print(f"      Row {i}: {dict(df.iloc[i])}")
            except Exception as e:
                print(f"❌ Error reading {csv_file}: {e}")
        else:
            print(f"❌ File not found: {csv_file}")

if __name__ == "__main__":
    check_csv_files()