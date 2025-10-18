import os
import shutil

def cleanup_project():
    """Remove unnecessary files and organize the project for GitHub"""
    print("🧹 Cleaning up project structure for GitHub...")
    print("=" * 60)

    # Files to KEEP (essential files)
    essential_files = {
        'scripts': [
            'config.py',
            'data_generator.py',
            'final_etl.py',
            'run_analytical_queries.py',
            'final_analytics.py',
            'project_complete.py',
            'cleanup_project.py',
            'data_quality_monitor.py',
            'incremental_etl.py'
        ],
        'sql': [
            'schema_setup.sql',
            'analytical_queries.sql',
            'powerbi_dax_measures.sql',
            'data_quality_dashboard.sql',
            'security_setup.sql',
            'backup_strategy.sql'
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
        'scripts/data_generator_simple.py',
        'scripts/run_etl.bat',
        'scripts/run_etl_simple.bat',
        'scripts/run_etl_agent.bat',
        'scripts/run_etl_direct.bat',
        'scripts/run_etl_robust.bat',
        'scripts/run_etl_sqlagent.bat',
        'scripts/run_etl_agent.ps1',
        'scripts/monitor_etl_jobs.py',
        'scripts/production_etl.py',

        # Old schema files
        'sql/schema_setup_fixed.sql',
        'sql/create_etl_job.sql',
        'sql/manual_job_creation_guide.sql',
        'sql/create_simple_job.sql',
        'sql/create_test_job.sql',
        'sql/manage_etl_job.sql',

        # Test output files
        'test_output.txt',
        'python_test.txt',
        'python_agent_test.txt',
        'venv_test_output.txt',
        'sql_agent_write_test.txt',
        'manual_python_access_test.txt',
        'manual_python_test.txt',
        'test_sql_agent.txt',
        'agent_write_test.txt',

        # Any other temporary files
        'CustomerID_Mapping',
    ]

    # Delete individual files
    print("🗑️  Removing temporary files...")
    deleted_count = 0
    for file_path in files_to_delete:
        try:
            if os.path.exists(file_path):
                # Check if it's a file or directory
                if os.path.isfile(file_path):
                    os.remove(file_path)
                    print(f"   ✅ Deleted file: {file_path}")
                    deleted_count += 1
                elif os.path.isdir(file_path):
                    shutil.rmtree(file_path)
                    print(f"   ✅ Deleted directory: {file_path}")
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

    # Clean up any .pyc files
    print("\n🗑️  Cleaning compiled Python files...")
    pyc_files_deleted = 0
    for root, dirs, files in os.walk('.'):
        for file in files:
            if file.endswith('.pyc'):
                pyc_path = os.path.join(root, file)
                try:
                    os.remove(pyc_path)
                    print(f"   ✅ Deleted: {pyc_path}")
                    pyc_files_deleted += 1
                except Exception as e:
                    print(f"   ❌ Error deleting {pyc_path}: {e}")

    deleted_count += pyc_files_deleted

    # Create clean directory structure
    print("\n📁 Creating clean directory structure...")
    directories = [
        'scripts',
        'sql',
        'data/raw',
        'data/processed',
        'docs',
        'logs',
        'powerbi',
        'screenshots',
        '.github/workflows'
    ]

    for directory in directories:
        try:
            os.makedirs(directory, exist_ok=True)
            print(f"   ✅ Ensured: {directory}/")
        except Exception as e:
            print(f"   ❌ Error creating {directory}: {e}")

    # Create essential GitHub files
    print("\n📄 Creating GitHub files...")
    create_github_files()

    print(f"\n🎉 Cleanup completed! Removed {deleted_count} files/folders")
    print("\n📁 Final Project Structure:")
    print_final_structure()

    # Verify essential files
    print("\n" + "=" * 60)
    print("🔍 VERIFICATION")
    print("=" * 60)
    files_ok = verify_essential_files()

def create_github_files():
    """Create all necessary files for GitHub"""

    # Create .gitignore
    gitignore_content = """# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg
MANIFEST

# Virtual Environment
venv/
env/
ENV/

# Database
*.db
*.sqlite
*.mdf
*.ldf

# Logs
*.log
logs/

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db

# Data files (optional - include if you want to exclude large files)
# data/raw/*.csv
# data/processed/

# Power BI
*.pbix

# Environment files (be careful with this)
.env
"""
    try:
        with open('.gitignore', 'w', encoding='utf-8') as f:
            f.write(gitignore_content)
        print("   ✅ Created: .gitignore")
    except Exception as e:
        print(f"   ❌ Error creating .gitignore: {e}")

    # Create requirements.txt
    requirements_content = """pandas>=1.5.0
pyodbc>=4.0.0
python-dotenv>=0.19.0
faker>=8.0.0
sqlalchemy>=1.4.0
"""
    try:
        with open('requirements.txt', 'w', encoding='utf-8') as f:
            f.write(requirements_content)
        print("   ✅ Created: requirements.txt")
    except Exception as e:
        print(f"   ❌ Error creating requirements.txt: {e}")

    # Create LICENSE
    license_content = """MIT License

Copyright (c) 2024 Rodney

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""
    try:
        with open('LICENSE', 'w', encoding='utf-8') as f:
            f.write(license_content)
        print("   ✅ Created: LICENSE")
    except Exception as e:
        print(f"   ❌ Error creating LICENSE: {e}")

    # Create docs/PROJECT_SETUP.md
    docs_content = """# Project Setup Guide

## Environment Setup

### 1. Database Setup
```sql
-- Create database
CREATE DATABASE BankingWarehouse;

-- Run schema setup
-- Execute the sql/schema_setup.sql file in SSMS