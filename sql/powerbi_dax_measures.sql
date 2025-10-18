-- DAX Measures for Power BI (to be created in Power BI)
/*
-- Total Transactions
Total Transactions = COUNT(Fact_Transactions[TransactionKey])

-- Total Volume
Total Volume = SUM(Fact_Transactions[TransactionAmount])

-- Fraud Rate
Fraud Rate = DIVIDE(
    CALCULATE(COUNT(Fact_Transactions[TransactionKey]),
    Fact_Transactions[IsFraudulent] = 1),
    COUNT(Fact_Transactions[TransactionKey])
)

-- Average Transaction Amount
Avg Transaction = AVERAGE(Fact_Transactions[TransactionAmount])

-- Customer Count
Total Customers = DISTINCTCOUNT(Dim_Customer[CustomerKey])
*/