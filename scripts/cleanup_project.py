import os
import shutil

def cleanup_project():
    """Remove unnecessary files and organize the project"""
    print("🧹 Cleaning up project structure...")
    print("=" * 50)

    # Files to KEEP (essential files)
    essential_files = {
        'scripts': [
            'config.py',
            'data_generator.py',
            'final_etl.py',  # This is our main ETL
            'run_analytical_queries.py',
            'final_analytics.py',
            'project_complete.py',
            'cleanup_project.py'  # This file itself
        ],
        'sql': [
            'schema_setup.sql'
        ],
        'data/raw': [
            'customers.csv',
            'accounts.csv',
            'transactions.csv',
            'branches.csv',
            'transaction_types.csv'
        ]
    }

    # Files to DELETE (debugging/temporary files)
    files_to_delete = [
        # Debug scripts
        'scripts/find_sql_server.py',
        'scripts/database_setup_sqlserver.py',
        'scripts/database_setup_standalone.py',
        'scripts/step_by_step_setup.py',
        'scripts/complete_setup.py',
        'scripts/clean_setup.py',
        'scripts/etl_pipeline.py',
        'scripts/etl_pipeline_sqlite.py',
        'scripts/final_etl_fixed.py',
        'scripts/debug_transactions.py',
        'scripts/debug_customer_mapping.py',
        'scripts/fix_customer_mapping.py',
        'scripts/quick_fix.py',
        'scripts/simple_solution.py',
        'scripts/minimal_setup.py',
        'scripts/check_csv_structure.py',
        'scripts/run_queries.py',

        # Old schema files
        'sql/schema_setup_fixed.sql',
    ]

    # Delete individual files
    print("🗑️  Removing temporary files...")
    deleted_count = 0
    for file_path in files_to_delete:
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                print(f"   ✅ Deleted: {file_path}")
                deleted_count += 1
            else:
                print(f"   ℹ️  Not found: {file_path}")
        except Exception as e:
            print(f"   ❌ Error deleting {file_path}: {e}")

    # Clean up __pycache__ folders
    print("\n🗑️  Cleaning cache folders...")
    cache_folders_deleted = 0
    for root, dirs, files in os.walk('.'):
        if '__pycache__' in dirs:
            pycache_path = os.path.join(root, '__pycache__')
            try:
                shutil.rmtree(pycache_path)
                print(f"   ✅ Deleted: {pycache_path}")
                cache_folders_deleted += 1
            except Exception as e:
                print(f"   ❌ Error deleting {pycache_path}: {e}")

    deleted_count += cache_folders_deleted

    # Create clean directory structure
    print("\n📁 Creating clean directory structure...")
    directories = [
        'scripts',
        'sql',
        'data/raw',
        'data/processed',
        'docs',
        'logs'
    ]

    for directory in directories:
        try:
            os.makedirs(directory, exist_ok=True)
            print(f"   ✅ Ensured: {directory}/")
        except Exception as e:
            print(f"   ❌ Error creating {directory}: {e}")

    # Create updated README.md
    create_readme()

    print(f"\n🎉 Cleanup completed! Removed {deleted_count} files/folders")
    print("\n📁 Final Project Structure:")
    print_final_structure()

def create_readme():
    """Create a clean README.md file"""
    readme_content = '''# Banking Data Warehouse Project

A complete ETL data warehouse solution for banking transaction analytics.

## Project Structure
