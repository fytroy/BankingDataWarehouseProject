-- Check virtual environment test results
SELECT 
    step_name AS 'Test Step',
    CASE run_status
        WHEN 1 THEN 'SUCCESS ✅'
        WHEN 0 THEN 'FAILED ❌' 
        ELSE 'UNKNOWN'
    END AS 'Result',
    message AS 'Details'
FROM msdb.dbo.sysjobhistory 
WHERE job_id = (SELECT job_id FROM msdb.dbo.sysjobs WHERE name = 'Test_Venv_Access')
ORDER BY step_id