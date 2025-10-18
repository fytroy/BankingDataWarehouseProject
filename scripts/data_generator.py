import pandas as pd
import numpy as np
from faker import Faker
from datetime import datetime, timedelta
import random
import os

class BankingDataGenerator:
    def __init__(self):
        self.fake = Faker()
        self.transaction_types = [
            ('ATM', 'Withdrawal', 'ATM Cash Withdrawal', True, 2),
            ('POS', 'Purchase', 'Point of Sale Purchase', True, 3),
            ('TFR', 'Transfer', 'Account Transfer', True, 4),
            ('DEP', 'Deposit', 'Cash Deposit', False, 1),
            ('SAL', 'Salary', 'Salary Credit', False, 1),
            ('DBT', 'Debit', 'Direct Debit', True, 2),
            ('CCP', 'Payment', 'Credit Card Payment', False, 1),
            ('ONL', 'Online', 'Online Payment', True, 5)
        ]

        # Create directories if they don't exist
        self.create_directories()

    def create_directories(self):
        """Create necessary directories for the project"""
        directories = [
            'data/raw',
            'data/processed',
            'scripts',
            'sql',
            'notebooks'
        ]

        for directory in directories:
            os.makedirs(directory, exist_ok=True)
            print(f"Created directory: {directory}")

    def generate_customers(self, num_customers=1000):
        customers = []
        segments = ['Retail', 'Premium', 'Private', 'Business']
        risk_categories = ['Low', 'Medium', 'High']

        print(f"Generating {num_customers} customers...")

        for i in range(num_customers):
            dob = self.fake.date_of_birth(minimum_age=18, maximum_age=90)
            reg_date = self.fake.date_between(start_date='-5y', end_date='today')
            age = (datetime.now().date() - dob).days // 365

            customers.append({
                'customer_id': f'CUST{10000 + i}',
                'first_name': self.fake.first_name(),
                'last_name': self.fake.last_name(),
                'email': self.fake.email(),
                'phone': self.fake.phone_number(),
                'date_of_birth': dob,
                'segment': random.choice(segments),
                'risk_category': random.choices(risk_categories, weights=[0.7, 0.25, 0.05])[0],
                'country': self.fake.country(),
                'city': self.fake.city(),
                'registration_date': reg_date
            })

        return pd.DataFrame(customers)

    def generate_accounts(self, customers_df, num_accounts=1500):
        accounts = []
        account_types = ['Savings', 'Checking', 'Credit Card', 'Loan', 'Investment']
        statuses = ['Active', 'Inactive', 'Closed', 'Dormant']

        customer_ids = customers_df['customer_id'].tolist()

        print(f"Generating {num_accounts} accounts...")

        for i in range(num_accounts):
            customer_id = random.choice(customer_ids)
            open_date = self.fake.date_between(start_date='-3y', end_date='today')

            accounts.append({
                'account_id': f'ACC{20000 + i}',
                'customer_id': customer_id,
                'account_type': random.choice(account_types),
                'currency': random.choice(['USD', 'EUR', 'GBP']),
                'open_date': open_date,
                'status': random.choices(statuses, weights=[0.8, 0.1, 0.05, 0.05])[0],
                'credit_limit': round(random.uniform(1000, 50000), 2) if random.random() > 0.5 else 0,
                'interest_rate': round(random.uniform(0.5, 15.0), 2)
            })

        return pd.DataFrame(accounts)

    def generate_transactions(self, accounts_df, num_transactions=50000, start_date='2023-01-01', end_date='2024-01-01'):
        transactions = []
        channels = ['Branch', 'ATM', 'Online', 'Mobile', 'POS']
        merchant_categories = ['Retail', 'Groceries', 'Dining', 'Travel', 'Entertainment', 'Utilities', 'Healthcare']

        start_dt = datetime.strptime(start_date, '%Y-%m-%d')
        end_dt = datetime.strptime(end_date, '%Y-%m-%d')

        account_ids = accounts_df['account_id'].tolist()

        print(f"Generating {num_transactions} transactions...")

        for i in range(num_transactions):
            if i % 10000 == 0:  # Progress indicator
                print(f"  Generated {i} transactions...")

            account_id = random.choice(account_ids)
            transaction_date = self.fake.date_between(start_date=start_dt, end_date=end_dt)
            transaction_type = random.choice(self.transaction_types)

            # Generate realistic amounts based on transaction type
            if transaction_type[0] in ['SAL']:
                amount = round(random.uniform(1000, 10000), 2)
            elif transaction_type[0] in ['POS', 'ONL']:
                amount = round(random.uniform(10, 500), 2)
            elif transaction_type[0] in ['ATM']:
                amount = round(random.uniform(20, 400), 2)
            else:
                amount = round(random.uniform(50, 2000), 2)

            # 1% of transactions are fraudulent
            is_fraud = random.random() < 0.01

            transactions.append({
                'transaction_id': f'TXN{30000 + i}',
                'account_id': account_id,
                'customer_id': account_id.replace('ACC', 'CUST'),  # Simplified mapping
                'branch_id': f'BR{random.randint(1, 50)}',
                'transaction_date': transaction_date,
                'transaction_type': transaction_type[0],
                'amount': -amount if transaction_type[3] else amount,  # Negative for debits
                'balance': round(random.uniform(-1000, 100000), 2),  # Simplified balance
                'channel': random.choice(channels),
                'merchant_category': random.choice(merchant_categories),
                'merchant_name': self.fake.company(),
                'location': self.fake.city(),
                'is_fraud': is_fraud
            })

        return pd.DataFrame(transactions)

    def generate_branches(self, num_branches=50):
        branches = []
        branch_types = ['Main', 'Regional', 'Local', 'Digital']

        print(f"Generating {num_branches} branches...")

        for i in range(num_branches):
            branches.append({
                'branch_id': f'BR{i+1}',
                'branch_name': f'{self.fake.city()} Branch',
                'branch_type': random.choice(branch_types),
                'region': self.fake.state(),
                'city': self.fake.city(),
                'country': self.fake.country(),
                'manager_name': self.fake.name(),
                'open_date': self.fake.date_between(start_date='-20y', end_date='today')
            })

        return pd.DataFrame(branches)

    def generate_transaction_types(self):
        """Generate transaction types dimension data"""
        transaction_types = []
        for i, (code, category, description, is_debit, risk_level) in enumerate(self.transaction_types):
            transaction_types.append({
                'transaction_type_key': i + 1,
                'transaction_type_code': code,
                'transaction_category': category,
                'transaction_description': description,
                'is_debit': is_debit,
                'risk_level': risk_level
            })
        return pd.DataFrame(transaction_types)

# Generate sample data
if __name__ == "__main__":
    generator = BankingDataGenerator()

    print("=" * 50)
    print("Generating sample banking data...")
    print("=" * 50)

    try:
        # Generate data
        customers = generator.generate_customers(1000)
        accounts = generator.generate_accounts(customers, 1500)
        transactions = generator.generate_transactions(accounts, 50000)
        branches = generator.generate_branches(50)
        transaction_types = generator.generate_transaction_types()

        # Save to CSV
        print("\nSaving data to files...")
        customers.to_csv('data/raw/customers.csv', index=False)
        accounts.to_csv('data/raw/accounts.csv', index=False)
        transactions.to_csv('data/raw/transactions.csv', index=False)
        branches.to_csv('data/raw/branches.csv', index=False)
        transaction_types.to_csv('data/raw/transaction_types.csv', index=False)

        print("\n" + "=" * 50)
        print("Sample data generated successfully!")
        print("=" * 50)
        print(f"📊 Customers: {len(customers)}")
        print(f"💳 Accounts: {len(accounts)}")
        print(f"💰 Transactions: {len(transactions)}")
        print(f"🏦 Branches: {len(branches)}")
        print(f"🔧 Transaction Types: {len(transaction_types)}")
        print(f"📁 Data saved to: data/raw/")
        print("=" * 50)

        # Show some sample data
        print("\nSample Customer:")
        print(customers.head(1).T)
        print("\nSample Transaction:")
        print(transactions.head(1).T)

    except Exception as e:
        print(f"❌ Error generating data: {e}")
        import traceback
        traceback.print_exc()