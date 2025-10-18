-- Data Quality Dashboard Queries
SELECT
    'Completeness' AS CheckType,
    'Missing Customer Keys' AS CheckName,
    COUNT(*) AS IssueCount
FROM Fact_Transactions
WHERE CustomerKey IS NULL

UNION ALL

SELECT
    'Accuracy' AS CheckType,
    'Negative Balances' AS CheckName,
    COUNT(*) AS IssueCount
FROM Fact_Transactions
WHERE BalanceAfterTransaction < -10000

UNION ALL

SELECT
    'Consistency' AS CheckType,
    'Orphaned Records' AS CheckName,
    COUNT(*) AS IssueCount
FROM Fact_Transactions ft
         LEFT JOIN Dim_Customer dc ON ft.CustomerKey = dc.CustomerKey
WHERE dc.CustomerKey IS NULL

UNION ALL

SELECT
    'Validity' AS CheckType,
    'Invalid Transaction Types' AS CheckName,
    COUNT(*) AS IssueCount
FROM Fact_Transactions ft
         LEFT JOIN Dim_TransactionType dt ON ft.TransactionTypeKey = dt.TransactionTypeKey
WHERE dt.TransactionTypeKey IS NULL;