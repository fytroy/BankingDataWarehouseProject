-- Customer transaction analysis
SELECT 
    CustomerSegment,
    COUNT(*) as TransactionCount,
    AVG(TransactionAmount) as AvgAmount,
    SUM(CASE WHEN IsFraudulent = 1 THEN 1 ELSE 0 END) as FraudCount
FROM Fact_Transactions ft
JOIN Dim_Customer dc ON ft.CustomerKey = dc.CustomerKey
GROUP BY CustomerSegment;