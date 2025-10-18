-- Delete the existing job if it has issues
IF EXISTS (SELECT name FROM msdb.dbo.sysjobs WHERE name = N'Banking_Data_Warehouse_ETL')
    EXEC msdb.dbo.sp_delete_job @job_name = N'Banking_Data_Warehouse_ETL'
GO

-- Create job with proper credentials
USE [msdb]
GO

DECLARE @jobId BINARY(16)
EXEC msdb.dbo.sp_add_job 
    @job_name = N'Banking_Data_Warehouse_ETL',
    @enabled = 1,
    @description = N'Daily ETL process for Banking Data Warehouse',
    @category_name = N'[Uncategorized (Local)]',
    @job_id = @jobId OUTPUT

-- Add job step (simpler command)
EXEC msdb.dbo.sp_add_jobstep 
    @job_id = @jobId,
    @step_name = N'Run ETL Process',
    @step_id = 1,
    @subsystem = N'CMDEXEC',
    @command = N'python "C:\Users\rodney\Desktop\??????\dev\Banking Data Warehouse PROJECT\scripts\production_etl.py"',
    @on_success_action = 1,
    @on_fail_action = 2

-- Add schedule
EXEC msdb.dbo.sp_add_jobschedule 
    @job_id = @jobId,
    @name = N'Daily_2AM',
    @enabled = 1,
    @freq_type = 4,
    @freq_interval = 1,
    @active_start_time = 20000

EXEC msdb.dbo.sp_add_jobserver 
    @job_id = @jobId,
    @server_name = N'(local)'

PRINT 'Job recreated with simplified command'
GO