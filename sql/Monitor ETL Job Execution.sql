-- Monitor ETL Job Execution
SELECT 
    j.name AS JobName,
    h.step_name AS StepName,
    CASE h.run_status
        WHEN 1 THEN 'Succeeded ✅'
        WHEN 0 THEN 'Failed ❌'
        WHEN 2 THEN 'Retry 🔄'
        WHEN 3 THEN 'Canceled ⏹️'
        WHEN 4 THEN 'In Progress ▶️'
        ELSE 'Unknown'
    END AS Status,
    STUFF(STUFF(RIGHT('000000' + CAST(h.run_date AS VARCHAR), 6), 5, 0, '-'), 3, 0, '-') AS RunDate,
    STUFF(STUFF(RIGHT('000000' + CAST(h.run_time AS VARCHAR), 6), 5, 0, ':'), 3, 0, ':') AS RunTime,
    h.run_duration AS Duration,
    h.message AS Message
FROM msdb.dbo.sysjobs j
INNER JOIN msdb.dbo.sysjobhistory h ON j.job_id = h.job_id
WHERE j.name = 'Banking_Data_Warehouse_ETL'
ORDER BY h.run_date DESC, h.run_time DESC
GO