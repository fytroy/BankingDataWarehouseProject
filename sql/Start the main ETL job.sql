-- Start the main ETL job
EXEC msdb.dbo.sp_start_job @job_name = N'Banking_Data_Warehouse_ETL'
PRINT 'Main ETL job started successfully!'

-- Check job status (wait a moment then run this)
WAITFOR DELAY '00:00:05'  -- Wait 5 seconds

SELECT 
    j.name AS JobName,
    CASE j.enabled 
        WHEN 1 THEN 'Enabled' 
        ELSE 'Disabled' 
    END AS Status,
    ja.start_execution_date AS StartTime,
    CASE 
        WHEN ja.start_execution_date IS NULL THEN 'Not running'
        WHEN ja.stop_execution_date IS NULL THEN 'Running'
        ELSE 'Completed'
    END AS ExecutionStatus
FROM msdb.dbo.sysjobs j
LEFT JOIN msdb.dbo.sysjobactivity ja ON j.job_id = ja.job_id AND ja.session_id = (SELECT MAX(session_id) FROM msdb.dbo.sysjobactivity)
WHERE j.name = 'Banking_Data_Warehouse_ETL'
GO