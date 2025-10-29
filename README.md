# Banking Data Warehouse

This project is a comprehensive data warehouse solution for a banking institution, designed to support transaction analysis, fraud detection, and operational reporting. It features a Python-based ETL pipeline that processes transactional data and loads it into a SQL Server data warehouse, with Power BI for data visualization and analytics.

## Getting Started

Follow these instructions to set up the project on your local machine.

### Prerequisites

* Python 3.8 or higher
* SQL Server 2016 or higher
* Power BI Desktop

### Environment Setup

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows, use `venv\Scripts\activate`
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables:**
   - Copy the `.env.template` file to a new file named `.env`.
   - Update the `.env` file with your SQL Server connection details.

### Database Setup

1. **Create the data warehouse:**
   - Ensure you have a SQL Server instance running.
   - Run the `sql/schema_setup.sql` script to create the database schema.

## ETL Process

The ETL (Extract, Transform, Load) process populates the data warehouse. To run the ETL pipeline, execute the following script from the project's root directory:

```bash
scripts\\run_etl.bat
```

This script activates the Python virtual environment and runs the main ETL script (`scripts/production_etl.py`).

## Technology Stack

* **Python**: The core language for the ETL pipeline.
  - `pyodbc`: For connecting to SQL Server.
  - `pandas`: For data manipulation.
* **SQL Server**: The relational database management system for the data warehouse.
* **Power BI**: For data visualization and business intelligence.

## Project Structure

* `docs/`: Contains project documentation.
* `scripts/`: Includes Python scripts for the ETL pipeline and other tasks.
  - `production_etl.py`: The main ETL script.
  - `run_etl.bat`: A batch script to execute the ETL process.
* `sql/`: Contains SQL scripts for database setup and queries.
  - `schema_setup.sql`: The script to create the data warehouse schema.
* `.env.template`: A template for environment variables.

## Reporting

Power BI is used for data visualization and reporting. Connect Power BI Desktop to the SQL Server data warehouse to create interactive dashboards and reports for transaction analysis, fraud detection, and operational insights.
