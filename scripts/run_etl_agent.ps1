# PowerShell script for SQL Server Agent
# This runs under the agent service account but handles paths better

$ErrorActionPreference = "Stop"

try {
    Write-Output "=== Banking Data Warehouse ETL Started ==="
    Write-Output "Start Time: $(Get-Date)"
    Write-Output "User: $env:USERNAME"
    Write-Output "Computer: $env:COMPUTERNAME"

    # Set the working directory
    $ProjectPath = "C:\Users\rodney\Desktop\😶‍🌫️\dev\Banking Data Warehouse PROJECT"
    Set-Location $ProjectPath

    Write-Output "Project Directory: $ProjectPath"
    Write-Output "Current Directory: $(Get-Location)"

    # Check if Python is accessible
    $pythonPath = Get-Command python -ErrorAction SilentlyContinue
    if (-not $pythonPath) {
        throw "Python not found in PATH. Please check Python installation."
    }

    Write-Output "Python Path: $($pythonPath.Source)"

    # Check if script exists
    $scriptPath = "scripts\production_etl.py"
    if (-not (Test-Path $scriptPath)) {
        throw "ETL script not found: $scriptPath"
    }

    Write-Output "ETL Script: $scriptPath"

    # Run the ETL process
    Write-Output "Starting ETL process..."
    $process = Start-Process -FilePath "python" -ArgumentList $scriptPath -Wait -PassThru -NoNewWindow -RedirectStandardOutput "logs\etl_agent_output.txt" -RedirectStandardError "logs\etl_agent_error.txt"

    Write-Output "ETL process completed with exit code: $($process.ExitCode)"

    # Display output
    if (Test-Path "logs\etl_agent_output.txt") {
        Write-Output "=== ETL Output ==="
        Get-Content "logs\etl_agent_output.txt" | Write-Output
    }

    if (Test-Path "logs\etl_agent_error.txt") {
        Write-Output "=== ETL Errors ==="
        Get-Content "logs\etl_agent_error.txt" | Write-Output
    }

    if ($process.ExitCode -eq 0) {
        Write-Output "=== ETL Completed Successfully ==="
        exit 0
    } else {
        Write-Output "=== ETL Failed ==="
        exit 1
    }
}
catch {
    Write-Output "=== ETL Error ==="
    Write-Output "Error: $($_.Exception.Message)"
    exit 1
}