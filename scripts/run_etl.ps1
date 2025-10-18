# PowerShell script for SQL Server Agent
Write-Host "Banking Data Warehouse ETL - Started: $(Get-Date)"

try {
    # Change to project directory
    Set-Location "C:\Users\rodney\Desktop\😶‍🌫️\dev\Banking Data Warehouse PROJECT"

    # Run the ETL
    python scripts\production_etl.py

    if ($LASTEXITCODE -eq 0) {
        Write-Host "ETL completed successfully at $(Get-Date)"
        exit 0
    } else {
        Write-Host "ETL failed with exit code $LASTEXITCODE at $(Get-Date)"
        exit 1
    }
}
catch {
    Write-Host "ETL failed with error: $_"
    exit 1
}