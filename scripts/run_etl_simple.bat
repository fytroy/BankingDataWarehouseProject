@echo off
echo Banking Data Warehouse ETL - Started: %DATE% %TIME%

cd /d "C:\Users\rodney\Desktop\😶‍🌫️\dev\Banking Data Warehouse PROJECT"

python scripts\production_etl.py

if %ERRORLEVEL% EQU 0 (
    echo ETL completed successfully at %DATE% %TIME%
    exit /b 0
) else (
    echo ETL failed with error code %ERRORLEVEL% at %DATE% %TIME%
    exit /b 1
)