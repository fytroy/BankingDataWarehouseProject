-- Check job status after a few seconds
WAITFOR DELAY '00:00:15'

SELECT 
    step_name,
    run_status,
    message,
    run_date,
    run_time
FROM msdb.dbo.sysjobhistory 
WHERE job_id = (SELECT job_id FROM msdb.dbo.sysjobs WHERE name = 'Banking_Data_Warehouse_ETL')
ORDER BY run_date DESC, run_time DESC