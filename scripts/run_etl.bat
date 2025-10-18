@echo off
echo Starting Banking Data Warehouse ETL Process...
echo %DATE% %TIME%

REM Change to project directory
cd /d "C:\Users\rodney\Desktop\😶‍🌫️\dev\Banking Data Warehouse PROJECT"

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Run the ETL process
python scripts\production_etl.py

REM Check if ETL was successful
if %ERRORLEVEL% EQU 0 (
    echo ETL process completed successfully
) else (
    echo ETL process failed with error code %ERRORLEVEL%
    exit /b 1
)

echo ETL completed at %DATE% %TIME%