-- Test the main ETL job with batch file approach
EXEC msdb.dbo.sp_start_job @job_name = N'Banking_Data_Warehouse_ETL'
PRINT 'Main ETL job started with batch file approach'
GO