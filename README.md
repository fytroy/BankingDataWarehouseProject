# Banking Data Warehouse

This project is a comprehensive data warehouse solution for a banking institution, designed to provide insights into transactional data, support fraud detection, and facilitate operational reporting.

## Features

*   **ETL Pipeline:** A robust ETL (Extract, Transform, Load) pipeline built with Python to process and load data into the data warehouse.
*   **Dimensional Data Model:** Utilizes a star schema to organize data for efficient querying and analysis.
*   **Data Quality:** Includes data quality checks to ensure the accuracy and consistency of the data.
*   **Automation:** The ETL process is automated using a batch script, which can be scheduled with a SQL Server Agent job.
*   **Power BI Integration:** The data warehouse is designed to be used with Power BI for data visualization and reporting.

## Technology Stack

*   **Database:** SQL Server (2016 or newer)
*   **ETL:** Python 3.8+
    *   `pyodbc` for database connectivity
    *   `pandas` for data manipulation
*   **Visualization:** Power BI
*   **Orchestration:** SQL Server Agent

## Setup Instructions

1.  **Clone the repository:**
    ```bash
    git clone <repository-url>
    ```
2.  **Create a Python virtual environment:**
    ```bash
    python -m venv venv
    ```
3.  **Activate the virtual environment:**
    ```bash
    venv\Scripts\activate
    ```
4.  **Install the required dependencies:**
    ```bash
    pip install -r requirements.txt
    ```
5.  **Create a `.env` file from the `.env.template`:**
    ```bash
    copy .env.template .env
    ```
6.  **Update the `.env` file with your database connection details.**
7.  **Run the `sql/schema_setup.sql` script to create the database schema.**
8.  **Run the ETL process:**
    ```bash
    scripts\run_etl.bat
    ```

## Project Structure

*   `docs/`: Contains project documentation.
*   `scripts/`: Contains the Python scripts for the ETL pipeline.
*   `sql/`: Contains the SQL scripts for creating the database schema and other database-related tasks.
*   `.env.template`: A template for the `.env` file, which contains the environment variables for the project.
*   `.gitignore`: A file that specifies which files and directories to ignore in the Git repository.
*   `README.md`: This file.
*   `PROJECT_DESCRIPTION.md`: A more detailed description of the project.
