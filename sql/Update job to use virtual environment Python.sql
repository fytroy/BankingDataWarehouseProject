-- Update job to use virtual environment Python
USE [msdb]
GO

EXEC msdb.dbo.sp_update_jobstep 
    @job_name = N'Banking_Data_Warehouse_ETL',
    @step_id = 1,
    @command = N'"C:\Users\rodney\Desktop\😶‍🌫️\dev\Banking Data Warehouse PROJECT\venv\Scripts\python.exe" "C:\Users\rodney\Desktop\😶‍🌫️\dev\Banking Data Warehouse PROJECT\scripts\production_etl.py"'

PRINT 'Job updated to use virtual environment Python'
GO