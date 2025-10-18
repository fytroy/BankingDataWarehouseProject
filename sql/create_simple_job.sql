-- Simple SQL Server Agent Job Creation
-- Run this in SQL Server Management Studio

USE [msdb]
GO

-- Check if job already exists and delete it
IF EXISTS (SELECT name FROM msdb.dbo.sysjobs WHERE name = N'Banking_Data_Warehouse_ETL')
BEGIN
EXEC msdb.dbo.sp_delete_job @job_name = N'Banking_Data_Warehouse_ETL'
    PRINT 'Existing job deleted'
END
GO

-- Create the job
DECLARE @jobId BINARY(16)
EXEC msdb.dbo.sp_add_job
    @job_name = N'Banking_Data_Warehouse_ETL',
    @enabled = 1,
    @description = N'Daily ETL process for Banking Data Warehouse',
    @category_name = N'[Uncategorized (Local)]',
    @owner_login_name = N'sa',
    @job_id = @jobId OUTPUT

-- Add job step
EXEC msdb.dbo.sp_add_jobstep
    @job_id = @jobId,
    @step_name = N'Run ETL Process',
    @step_id = 1,
    @subsystem = N'CMDEXEC',
    @command = N'cd "C:\Users\rodney\Desktop\😶‍🌫️\dev\Banking Data Warehouse PROJECT" && python scripts\production_etl.py',
    @on_success_action = 1,
    @on_fail_action = 2

-- Create schedule (runs daily at 2:00 AM)
EXEC msdb.dbo.sp_add_jobschedule
    @job_id = @jobId,
    @name = N'Daily_2AM',
    @enabled = 1,
    @freq_type = 4, -- Daily
    @freq_interval = 1, -- Every day
    @active_start_time = 20000 -- 2:00:00 AM

-- Add job to the server
EXEC msdb.dbo.sp_add_jobserver
    @job_id = @jobId,
    @server_name = N'(local)'

PRINT 'Job created successfully: Banking_Data_Warehouse_ETL'
GO

-- Verify job was created
SELECT
    name AS 'Job Name',
    description AS 'Description',
    CASE enabled
        WHEN 1 THEN 'Enabled'
        ELSE 'Disabled'
        END AS 'Status'
FROM msdb.dbo.sysjobs
WHERE name = 'Banking_Data_Warehouse_ETL'
    GO