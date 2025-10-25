# Banking Data Warehouse

This project is a comprehensive data warehouse solution for a banking institution. It features a robust ETL (Extract, Transform, Load) pipeline, a dimensional data model, and a suite of Power BI dashboards for business intelligence and analytics. The primary goal is to provide insights into customer transactions, fraud detection, and operational performance.

## Features

- **ETL Pipeline:** A fully automated ETL process built with Python and SQL Server Agent. It handles data extraction from CSV files, transformation, and loading into a dimensional model.
- **Dimensional Data Model:** The data warehouse employs a star schema with dimension and fact tables to support efficient querying and reporting.
- **Power BI Dashboards:** The project includes requirements for a suite of Power BI dashboards for executives, fraud analysts, customer management, and operations.

## Getting Started

### Prerequisites

- SQL Server (2016 or later)
- Python 3.8+
- ODBC Driver 17 for SQL Server

### Installation

1.  **Clone the repository:**
    ```bash
    git clone <repository-url>
    cd <repository-directory>
    ```

2.  **Set up the environment:**
    ```bash
    # Copy the environment template
    cp .env.template .env
    ```
    - Edit the `.env` file with your SQL Server connection details.

3.  **Create a virtual environment and install dependencies:**
    ```bash
    python -m venv venv
    venv\Scripts\activate
    pip install -r requirements.txt
    ```

## Usage

1.  **Run the ETL process:**
    ```bash
    python scripts/production_etl.py
    ```
    - This will execute the main ETL pipeline, which extracts data from the `data/raw` directory, processes it, and loads it into the data warehouse.

2.  **Schedule the ETL Job:**
    - The `sql/create_etl_job.sql` script sets up a SQL Server Agent job to run the ETL process on a daily schedule.

## Project Structure

```
.
├── docs/               # Project documentation
├── scripts/            # Python scripts for ETL and other tasks
├── sql/                # SQL scripts for schema setup, ETL jobs, and queries
├── .env.template       # Environment variable template
├── README.md           # This file
├── requirements.txt    # Python dependencies
```
