@echo off
echo Starting Banking Data Warehouse ETL...
echo Date: %DATE% Time: %TIME%

REM Use full path to virtual environment Python
"C:\Users\rodney\Desktop\😶‍🌫️\dev\Banking Data Warehouse PROJECT\venv\Scripts\python.exe" "C:\Users\rodney\Desktop\😶‍🌫️\dev\Banking Data Warehouse PROJECT\scripts\production_etl.py"

if %ERRORLEVEL% EQU 0 (
    echo ETL completed successfully at %DATE% %TIME%
    exit /b 0
) else (
    echo ETL failed with error code %ERRORLEVEL% at %DATE% %TIME%
    exit /b 1
)