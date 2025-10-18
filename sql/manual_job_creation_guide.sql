-- Manual SQL Server Agent Job Creation Guide
-- Run these steps in SQL Server Management Studio

-- 1. First, verify SQL Server Agent is running
--    In SSMS: Object Explorer -> SQL Server Agent -> Right-click -> Start

-- 2. Create the job manually through SSMS GUI:

/*
Step-by-Step GUI Instructions:

1. Open SQL Server Management Studio
2. Connect to your SQL Server instance
3. Expand "SQL Server Agent"
4. Right-click "Jobs" -> "New Job"
5. General Tab:
   - Name: Banking_Data_Warehouse_ETL
   - Description: Daily ETL process for Banking Data Warehouse
   - Category: [Uncategorized (Local)]

6. Steps Tab -> New:
   - Step name: Run ETL Process
   - Type: Operating system (CmdExec)
   - Run as: SQL Agent Service Account
   - Command:
     C:\Users\rodney\Desktop\😶‍🌫️\dev\Banking Data Warehouse PROJECT\scripts\run_etl.bat

7. Schedules Tab -> New:
   - Name: Daily_2AM
   - Frequency: Daily
   - Daily frequency: Occurs once at 2:00:00 AM
   - Duration: Start date today, no end date

8. Notifications Tab (Optional):
   - Configure email alerts for job failure

9. Click OK to create the job
*/

-- 3. Test the job manually
-- EXEC msdb.dbo.sp_start_job @job_name = 'Banking_Data_Warehouse_ETL'

-- 4. Monitor job execution
SELECT
    j.name AS JobName,
    h.step_name,
    h.run_status,
    CASE h.run_status
        WHEN 0 THEN 'Failed'
        WHEN 1 THEN 'Succeeded'
        WHEN 2 THEN 'Retry'
        WHEN 3 THEN 'Canceled'
        ELSE 'Unknown'
        END AS StatusDescription,
    h.run_date,
    h.run_time,
    h.run_duration
FROM msdb.dbo.sysjobs j
         INNER JOIN msdb.dbo.sysjobhistory h ON j.job_id = h.job_id
WHERE j.name = 'Banking_Data_Warehouse_ETL'
ORDER BY h.run_date DESC, h.run_time DESC