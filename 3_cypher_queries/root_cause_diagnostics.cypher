// ============================================================================
// EFO-Agent Deterministic Cypher Query Suite (Neo4j Labeled Property Graph)
// Repository: EFO-Agent-FinTech-Benchmark
// ============================================================================

// [Query 1 - Listing 2]: Identify loss-making orders amidst revenue growth and trace approval accountability
MATCH (c:Customer)<-[:GENERATED_BY]-(o:SalesOrder)-[:GOVERNED_BY]->(ct:MasterContract)
OPTIONAL MATCH (o)-[:HAS_EXCEPTION]->(de:DiscountException)-[:APPROVED_BY]->(emp:Employee)
WHERE o.orderDate >= date('2026-10-01') AND o.orderDate <= date('2026-10-31')

WITH c, o, ct, emp,
     (o.grossRevenue * (1 - o.appliedDiscountRate)) AS netRevenue,
     (o.directMaterialCost + coalesce(o.logisticsSurcharge, 0.0)) AS totalCost
WITH c, o, ct, emp, netRevenue, totalCost,
     (netRevenue - totalCost) AS netProfit,
     ((netRevenue - totalCost) / o.grossRevenue) AS netMargin

WHERE netProfit < 0 OR netMargin < ct.minContractMargin

RETURN o.orderId AS Order_ID,
       c.unifiedName AS Customer_Name,
       c.taxIdentificationNumber AS Tax_ID,
       o.grossRevenue AS Gross_Revenue,
       round(netProfit, 2) AS Net_Loss,
       round(netMargin * 100, 2) AS Net_Margin_Pct,
       coalesce(o.logisticsSurcharge, 0.0) AS Unplanned_Logistics_Cost,
       COALESCE(emp.fullName + ' (' + emp.role + ')', 'System Auto-Approved') AS Responsible_Approver
ORDER BY Net_Loss ASC
LIMIT 10;

// [Query 2]: Audit Unauthorized Discount Overrides (> 5.0%) by Regional Managers
MATCH (o:SalesOrder)-[:HAS_EXCEPTION]->(de:DiscountException)-[:APPROVED_BY]->(emp:Employee)
MATCH (o)-[:GENERATED_BY]->(c:Customer)
WHERE de.requestedDiscountRate > 0.05
  AND NOT emp.role IN ['CFO', 'Sales_Director']
RETURN de.exceptionId AS Exception_ID,
       o.orderId AS Order_ID,
       c.unifiedName AS Customer_Name,
       round(de.requestedDiscountRate * 100, 2) AS Approved_Discount_Pct,
       emp.fullName AS Unauthorized_Approver,
       emp.role AS Approver_Role,
       de.approvalTimestamp AS Timestamp
ORDER BY de.requestedDiscountRate DESC;
