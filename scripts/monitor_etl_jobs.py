import pyodbc
import pandas as pd
from datetime import datetime

def monitor_etl_jobs():
    """Monitor SQL Server Agent ETL jobs"""
    server = 'localhost'
    database = 'msdb'
    driver = 'ODBC Driver 17 for SQL Server'
    connection_string = f"DRIVER={{{driver}}};SERVER={server};DATABASE={database};Trusted_Connection=yes;"

    try:
        conn = pyodbc.connect(connection_string)

        print("🔍 SQL Server Agent ETL Job Monitoring")
        print("=" * 60)

        # Query to get job status
        query = """
                SELECT
                    j.name AS JobName,
                    CASE j.enabled
                        WHEN 1 THEN 'Enabled'
                        ELSE 'Disabled'
                        END AS JobStatus,
                    CASE
                        WHEN ja.run_requested_date IS NOT NULL THEN 'Running'
                        WHEN h.run_status IS NOT NULL THEN
                            CASE h.run_status
                                WHEN 1 THEN 'Succeeded'
                                WHEN 0 THEN 'Failed'
                                WHEN 3 THEN 'Canceled'
                                ELSE 'Unknown'
                                END
                        ELSE 'Not Run'
                        END AS LastRunStatus,
                    ISNULL(CONVERT(VARCHAR, h.run_date), 'Never') AS LastRunDate,
                    ISNULL(CONVERT(VARCHAR, h.run_time), '') AS LastRunTime,
                    h.run_duration AS LastRunDuration,
                    js.next_run_date,
                    js.next_run_time
                FROM msdb.dbo.sysjobs j
                         LEFT JOIN msdb.dbo.sysjobactivity ja ON j.job_id = ja.job_id AND ja.session_id = (SELECT MAX(session_id) FROM msdb.dbo.sysjobactivity)
                         LEFT JOIN (
                    SELECT job_id, run_status, run_date, run_time, run_duration,
                           ROW_NUMBER() OVER (PARTITION BY job_id ORDER BY run_date DESC, run_time DESC) as rn
                    FROM msdb.dbo.sysjobhistory
                    WHERE step_id = 0  -- Job outcome
                ) h ON j.job_id = h.job_id AND h.rn = 1
                         LEFT JOIN msdb.dbo.sysjobschedules js ON j.job_id = js.job_id
                WHERE j.name LIKE '%ETL%' OR j.name LIKE '%Banking%'
                ORDER BY j.name \
                """

        df = pd.read_sql(query, conn)

        if len(df) > 0:
            print(f"\n📊 Found {len(df)} ETL-related jobs:")
            print("-" * 80)

            for _, row in df.iterrows():
                print(f"Job: {row['JobName']}")
                print(f"  Status: {row['JobStatus']}")
                print(f"  Last Run: {row['LastRunStatus']} on {row['LastRunDate']} {row['LastRunTime']}")
                if pd.notna(row['next_run_date']):
                    print(f"  Next Run: {row['next_run_date']} {row['next_run_time']}")
                print()
        else:
            print("No ETL jobs found. Create the job using the SQL scripts provided.")

        # Show recent job history
        print("\n📋 Recent Job History:")
        print("-" * 60)

        history_query = """
                        SELECT TOP 10
    j.name AS JobName,
                            h.step_name,
                               CASE h.run_status
                                   WHEN 0 THEN 'Failed'
                                   WHEN 1 THEN 'Succeeded'
                                   WHEN 2 THEN 'Retry'
                                   WHEN 3 THEN 'Canceled'
                                   ELSE 'Unknown'
                                   END AS Status,
                               STUFF(STUFF(RIGHT('000000' + CAST(h.run_date AS VARCHAR), 6), 5, 0, '-'), 3, 0, '-') AS RunDate,
                               STUFF(STUFF(RIGHT('000000' + CAST(h.run_time AS VARCHAR), 6), 5, 0, ':'), 3, 0, ':') AS RunTime,
                               h.run_duration AS Duration,
                               h.message
                        FROM msdb.dbo.sysjobs j
                                 INNER JOIN msdb.dbo.sysjobhistory h ON j.job_id = h.job_id
                        WHERE j.name = 'Banking_Data_Warehouse_ETL'
                        ORDER BY h.run_date DESC, h.run_time DESC \
                        """

        history_df = pd.read_sql(history_query, conn)

        if len(history_df) > 0:
            print(history_df.to_string(index=False))
        else:
            print("No job history found.")

        conn.close()

    except Exception as e:
        print(f"❌ Error monitoring jobs: {e}")

if __name__ == "__main__":
    monitor_etl_jobs()