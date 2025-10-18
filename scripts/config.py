import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Production configuration settings"""

    # Database Configuration
    DB_SERVER = os.getenv('DB_SERVER', 'localhost')
    DB_NAME = os.getenv('DB_NAME', 'BankingWarehouse')
    DB_DRIVER = os.getenv('DB_DRIVER', 'ODBC Driver 17 for SQL Server')

    # ETL Configuration
    BATCH_SIZE = int(os.getenv('BATCH_SIZE', '10000'))
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')

    # File Paths
    DATA_DIR = 'data'
    RAW_DATA_DIR = os.path.join(DATA_DIR, 'raw')
    PROCESSED_DATA_DIR = os.path.join(DATA_DIR, 'processed')
    LOG_DIR = 'logs'

    @classmethod
    def get_connection_string(cls, use_windows_auth=True):
        """Get database connection string"""
        if use_windows_auth:
            return f"DRIVER={{{cls.DB_DRIVER}}};SERVER={cls.DB_SERVER};DATABASE={cls.DB_NAME};Trusted_Connection=yes;"
        else:
            username = os.getenv('DB_USERNAME')
            password = os.getenv('DB_PASSWORD')
            return f"DRIVER={{{cls.DB_DRIVER}}};SERVER={cls.DB_SERVER};DATABASE={cls.DB_NAME};UID={username};PWD={password};"

# Create necessary directories
for directory in [Config.RAW_DATA_DIR, Config.PROCESSED_DATA_DIR, Config.LOG_DIR]:
    os.makedirs(directory, exist_ok=True)