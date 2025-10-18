-- Fraud pattern analysis
SELECT 
    TransactionCategory,
    TransactionChannel,
    COUNT(*) as TotalTransactions,
    SUM(CASE WHEN IsFraudulent = 1 THEN 1 ELSE 0 END) as FraudCount
FROM Fact_Transactions ft
JOIN Dim_TransactionType dt ON ft.TransactionTypeKey = dt.TransactionTypeKey
GROUP BY TransactionCategory, TransactionChannel;