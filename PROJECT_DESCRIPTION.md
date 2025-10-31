# Project Description

This document provides a more detailed description of the Banking Data Warehouse project, including its architecture, data model, and ETL process.

## Architecture

The Banking Data Warehouse is built on a three-tier architecture:

1.  **Data Source:** The raw data is provided in the form of CSV files, which are located in the `data/raw` directory.
2.  **ETL Pipeline:** A Python-based ETL pipeline is responsible for extracting the data from the CSV files, transforming it into a format suitable for analysis, and loading it into the data warehouse.
3.  **Data Warehouse:** The data warehouse is hosted on a SQL Server database and is designed to be used with Power BI for data visualization and reporting.

## Data Model

The data warehouse utilizes a dimensional data model (star schema) to organize the data for efficient querying and analysis. The schema consists of the following tables:

*   **Dimension Tables:**
    *   `Dim_Date`: Contains date-related information.
    *   `Dim_Customer`: Contains information about the bank's customers.
    *   `Dim_Account`: Contains information about the bank's accounts.
    *   `Dim_Branch`: Contains information about the bank's branches.
    *   `Dim_TransactionType`: Contains information about the different types of transactions.
*   **Fact Tables:**
    *   `Fact_Transactions`: Contains the transactional data.
    *   `Fact_Account_Daily`: Contains a daily summary of the account activity.
*   **Staging Tables:**
    *   `Staging_Transactions`: A staging table for the transactional data.
    *   `Staging_Customers`: A staging table for the customer data.
    *   `Staging_Accounts`: A staging table for the account data.

## ETL Process

The ETL process is defined in the `scripts/production_etl.py` script and is orchestrated by the `scripts/run_etl.bat` batch script. The process consists of the following steps:

1.  **Data Extraction:** The data is extracted from the CSV files in the `data/raw` directory.
2.  **Dimension Loading:** The dimension tables are loaded with the data from the staging tables.
3.  **Fact Loading:** The fact tables are loaded with the data from the staging tables.
4.  **Data Quality Checks:** A series of data quality checks are performed to ensure the accuracy and consistency of the data.
