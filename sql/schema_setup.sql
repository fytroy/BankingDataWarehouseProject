-- Dimension Tables
CREATE TABLE Dim_Date (
                          DateKey INT PRIMARY KEY,
                          FullDate DATE NOT NULL,
                          Day INT,
                          Month INT,
                          Year INT,
                          Quarter INT,
                          WeekNumber INT,
                          DayOfWeek INT,
                          IsWeekend BIT,
                          IsHoliday BIT,
                          MonthName VARCHAR(20),
                          DayName VARCHAR(20)
);
GO

CREATE TABLE Dim_Customer (
                              CustomerKey INT IDENTITY(1,1) PRIMARY KEY,
                              CustomerID VARCHAR(20) NOT NULL,
                              FirstName VARCHAR(50),
                              LastName VARCHAR(50),
                              Email VARCHAR(100),
                              Phone VARCHAR(20),
                              DateOfBirth DATE,
                              AgeGroup VARCHAR(20),
                              CustomerSegment VARCHAR(50),
                              RiskCategory VARCHAR(20),
                              Country VARCHAR(50),
                              City VARCHAR(50),
                              RegistrationDate DATE,
                              StartDate DATE,
                              EndDate DATE,
                              IsCurrent BIT DEFAULT 1
);
GO

CREATE TABLE Dim_Account (
                             AccountKey INT IDENTITY(1,1) PRIMARY KEY,
                             AccountID VARCHAR(20) NOT NULL,
                             CustomerKey INT FOREIGN KEY REFERENCES Dim_Customer(CustomerKey),
                             AccountType VARCHAR(50),
                             AccountSubType VARCHAR(50),
                             CurrencyCode VARCHAR(3),
                             OpenDate DATE,
                             CloseDate DATE,
                             Status VARCHAR(20),
                             CreditLimit DECIMAL(15,2),
                             InterestRate DECIMAL(5,2),
                             StartDate DATE,
                             EndDate DATE,
                             IsCurrent BIT DEFAULT 1
);
GO

CREATE TABLE Dim_Branch (
                            BranchKey INT IDENTITY(1,1) PRIMARY KEY,
                            BranchID VARCHAR(20) NOT NULL,
                            BranchName VARCHAR(100),
                            BranchType VARCHAR(50),
                            Region VARCHAR(50),
                            City VARCHAR(50),
                            Country VARCHAR(50),
                            ManagerName VARCHAR(100),
                            OpenDate DATE
);
GO

CREATE TABLE Dim_TransactionType (
                                     TransactionTypeKey INT IDENTITY(1,1) PRIMARY KEY,
                                     TransactionTypeCode VARCHAR(10) NOT NULL,
                                     TransactionCategory VARCHAR(50),
                                     TransactionDescription VARCHAR(100),
                                     IsDebit BIT,
                                     RiskLevel INT
);
GO

-- Fact Tables
CREATE TABLE Fact_Transactions (
                                   TransactionKey BIGINT IDENTITY(1,1) PRIMARY KEY,
                                   DateKey INT FOREIGN KEY REFERENCES Dim_Date(DateKey),
                                   CustomerKey INT FOREIGN KEY REFERENCES Dim_Customer(CustomerKey),
                                   AccountKey INT FOREIGN KEY REFERENCES Dim_Account(AccountKey),
                                   BranchKey INT FOREIGN KEY REFERENCES Dim_Branch(BranchKey),
                                   TransactionTypeKey INT FOREIGN KEY REFERENCES Dim_TransactionType(TransactionTypeKey),
                                   TransactionID VARCHAR(50) NOT NULL,
                                   TransactionAmount DECIMAL(15,2),
                                   BalanceAfterTransaction DECIMAL(15,2),
                                   TransactionChannel VARCHAR(50),
                                   IsFraudulent BIT DEFAULT 0,
                                   IsSuspicious BIT DEFAULT 0,
                                   MerchantCategory VARCHAR(100),
                                   MerchantName VARCHAR(100),
                                   TransactionLocation VARCHAR(100),
                                   LoadTimestamp DATETIME DEFAULT GETDATE()
);
GO

CREATE TABLE Fact_Account_Daily (
                                    AccountDailyKey BIGINT IDENTITY(1,1) PRIMARY KEY,
                                    DateKey INT FOREIGN KEY REFERENCES Dim_Date(DateKey),
                                    AccountKey INT FOREIGN KEY REFERENCES Dim_Account(AccountKey),
                                    OpeningBalance DECIMAL(15,2),
                                    ClosingBalance DECIMAL(15,2),
                                    TotalDeposits DECIMAL(15,2),
                                    TotalWithdrawals DECIMAL(15,2),
                                    NumberOfTransactions INT,
                                    OverdraftCount INT,
                                    LoadTimestamp DATETIME DEFAULT GETDATE()
);
GO

-- Staging Tables
CREATE TABLE Staging_Transactions (
                                      transaction_id VARCHAR(50),
                                      account_id VARCHAR(20),
                                      customer_id VARCHAR(20),
                                      branch_id VARCHAR(20),
                                      transaction_date DATE,
                                      transaction_type VARCHAR(10),
                                      amount DECIMAL(15,2),
                                      balance DECIMAL(15,2),
                                      channel VARCHAR(50),
                                      merchant_category VARCHAR(100),
                                      merchant_name VARCHAR(100),
                                      location VARCHAR(100),
                                      is_fraud BIT
);
GO

CREATE TABLE Staging_Customers (
                                   customer_id VARCHAR(20),
                                   first_name VARCHAR(50),
                                   last_name VARCHAR(50),
                                   email VARCHAR(100),
                                   phone VARCHAR(20),
                                   date_of_birth DATE,
                                   segment VARCHAR(50),
                                   risk_category VARCHAR(20),
                                   country VARCHAR(50),
                                   city VARCHAR(50),
                                   registration_date DATE
);
GO

CREATE TABLE Staging_Accounts (
                                  account_id VARCHAR(20),
                                  customer_id VARCHAR(20),
                                  account_type VARCHAR(50),
                                  currency VARCHAR(3),
                                  open_date DATE,
                                  status VARCHAR(20),
                                  credit_limit DECIMAL(15,2),
                                  interest_rate DECIMAL(5,2)
);
GO