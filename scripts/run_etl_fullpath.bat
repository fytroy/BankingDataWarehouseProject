@echo off
echo Starting ETL with full paths...

REM Use full path to Python executable
"C:\Program Files\Python313\python.exe" "C:\Users\rodney\Desktop\😶‍🌫️\dev\Banking Data Warehouse PROJECT\scripts\production_etl.py"

if %ERRORLEVEL% EQU 0 (
    echo ETL completed successfully
    exit /b 0
) else (
    echo ETL failed with error code %ERRORLEVEL%
    exit /b 1
)