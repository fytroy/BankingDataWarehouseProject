import pyodbc
import subprocess

def find_sql_servers():
    """Find available SQL Server instances"""
    print("🔍 Searching for SQL Server instances...")

    try:
        # Method 1: Use SQL Server Browser Service
        servers = []

        # Common instance names to try
        common_instances = [
            'localhost\\SQLEXPRESS',
            'localhost\\MSSQLSERVER',
            '.\\SQLEXPRESS',
            '(local)\\SQLEXPRESS',
            'localhost',
            '.',
            '(local)'
        ]

        # Test each instance
        for instance in common_instances:
            try:
                conn_str = f"DRIVER={{ODBC Driver 17 for SQL Server}};SERVER={instance};DATABASE=master;Trusted_Connection=yes;Connection Timeout=5;"
                conn = pyodbc.connect(conn_str, timeout=5)
                print(f"✅ SUCCESS: {instance}")
                servers.append(instance)
                conn.close()
            except Exception as e:
                print(f"❌ FAILED: {instance} - {str(e)[:100]}")

        return servers

    except Exception as e:
        print(f"Error searching for servers: {e}")
        return []

def test_banking_database(server_instance):
    """Test connection to BankingWarehouse database"""
    print(f"\n🔧 Testing connection to BankingWarehouse on {server_instance}...")

    try:
        # First test master database
        conn_str = f"DRIVER={{ODBC Driver 17 for SQL Server}};SERVER={server_instance};DATABASE=master;Trusted_Connection=yes;"
        conn = pyodbc.connect(conn_str)
        cursor = conn.cursor()

        # Check if BankingWarehouse exists
        cursor.execute("SELECT name FROM sys.databases WHERE name = 'BankingWarehouse'")
        result = cursor.fetchone()

        if result:
            print("✅ BankingWarehouse database exists!")

            # Test connection to BankingWarehouse
            conn_str_banking = f"DRIVER={{ODBC Driver 17 for SQL Server}};SERVER={server_instance};DATABASE=BankingWarehouse;Trusted_Connection=yes;"
            conn_banking = pyodbc.connect(conn_str_banking)
            print("✅ Successfully connected to BankingWarehouse database!")

            # Check tables
            cursor_banking = conn_banking.cursor()
            cursor_banking.execute("""
                                   SELECT TABLE_NAME
                                   FROM INFORMATION_SCHEMA.TABLES
                                   WHERE TABLE_TYPE = 'BASE TABLE'
                                   ORDER BY TABLE_NAME
                                   """)
            tables = cursor_banking.fetchall()

            print(f"📊 Found {len(tables)} tables in BankingWarehouse:")
            for table in tables:
                cursor_banking.execute(f"SELECT COUNT(*) FROM {table[0]}")
                count = cursor_banking.fetchone()[0]
                print(f"   - {table[0]}: {count} rows")

            conn_banking.close()
            return True
        else:
            print("❌ BankingWarehouse database not found!")
            return False

    except Exception as e:
        print(f"❌ Connection failed: {e}")
        return False

if __name__ == "__main__":
    print("🛠️ SQL Server Connection Troubleshooter")
    print("=" * 50)

    # Find available servers
    servers = find_sql_servers()

    if servers:
        print(f"\n🎯 Found {len(servers)} working SQL Server instances:")
        for server in servers:
            print(f"   • {server}")

        # Test the first working server with BankingWarehouse
        test_banking_database(servers[0])

        print(f"\n💡 Update your connection string to use: {servers[0]}")
    else:
        print("\n❌ No SQL Server instances found!")
        print("\n🔧 Troubleshooting steps:")
        print("1. Make sure SQL Server is installed and running")
        print("2. Check if SQL Server Browser service is running")
        print("3. Try connecting with SQL Server Management Studio first")
        print("4. You may need to install SQL Server Express")