-- Test virtual environment access
IF EXISTS (SELECT name FROM msdb.dbo.sysjobs WHERE name = N'Test_Venv_Access')
    EXEC msdb.dbo.sp_delete_job @job_name = N'Test_Venv_Access'
GO

DECLARE @jobId BINARY(16)
EXEC msdb.dbo.sp_add_job 
    @job_name = N'Test_Venv_Access',
    @enabled = 1,
    @description = N'Test virtual environment Python access',
    @job_id = @jobId OUTPUT

-- Test 1: Check if venv Python exists and works
EXEC msdb.dbo.sp_add_jobstep 
    @job_id = @jobId,
    @step_name = N'Test Venv Python',
    @step_id = 1,
    @subsystem = N'CMDEXEC',
    @command = N'"C:\Users\rodney\Desktop\😶‍🌫️\dev\Banking Data Warehouse PROJECT\venv\Scripts\python.exe" --version'

-- Test 2: Test if venv Python can run simple script
EXEC msdb.dbo.sp_add_jobstep 
    @job_id = @jobId,
    @step_name = N'Test Venv Script',
    @step_id = 2,
    @subsystem = N'CMDEXEC',
    @command = N'"C:\Users\rodney\Desktop\😶‍🌫️\dev\Banking Data Warehouse PROJECT\venv\Scripts\python.exe" -c "print(''Virtual Environment Python is working with SQL Agent!'')" > "C:\Users\rodney\Desktop\😶‍🌫️\dev\Banking Data Warehouse PROJECT\venv_test_output.txt"'

-- Test 3: Test file creation permissions
EXEC msdb.dbo.sp_add_jobstep 
    @job_id = @jobId,
    @step_name = N'Test File Write',
    @step_id = 3,
    @subsystem = N'CMDEXEC',
    @command = N'echo "SQL Agent can write files at %DATE% %TIME%" > "C:\Users\rodney\Desktop\😶‍🌫️\dev\Banking Data Warehouse PROJECT\sql_agent_write_test.txt"'

EXEC msdb.dbo.sp_add_jobserver 
    @job_id = @jobId,
    @server_name = N'(local)'

PRINT 'Virtual environment test job created'
GO

-- Run the test
EXEC msdb.dbo.sp_start_job @job_name = N'Test_Venv_Access'
PRINT 'Virtual environment access test started'
GO