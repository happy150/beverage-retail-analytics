# Retail Order & Delivery Analysis

An independent analysis of synthetic beverage retail orders, inspired by a B2B order-to-delivery workflow. This is not AB InBev data and the project has no company affiliation. The simulated data intentionally adds delays to some East-region orders to create a pattern for testing.

## Business question
Where are late deliveries concentrated, and which region–product combinations should an operations team investigate first?

## Dataset and definitions
- 1,200 fictional, completed orders from January–June 2026; all orders have delivery timestamps.
- An order is late when delivery occurs after an assumed deadline of 72 hours from placement. The deadline is a modelling assumption, not a company service-level target.
- Late-delivery rate = late delivered orders / delivered orders × 100.
- Order value = units × unit price, excluding tax and discounts; this is not profit.
- The data generator intentionally inserts extra time for a portion of East orders. Results describe the demonstration data and should not be treated as real market evidence.

## Findings

### 1. Prioritise a closer look at East delivery performance
East has 162 late orders out of 312: **51.9%**, compared with **32.4%** across all 1,200 orders—a difference of 19.5 percentage points, using rounded rates. East accounts for 26.0% of orders (312/1,200) but approximately 41.6% of all late orders (162/389).

**Suggested investigation:** compare shipping-to-delivery times and order routes within East with the other regions. The current dataset does not contain route, distance or carrier data, so it cannot identify why deliveries were late. The East pattern was deliberately introduced in the generator.

### 2. Use product and region together to investigate
In East, **Lager 330ml** has 44 late orders out of 79 (55.7%), the highest late rate among East's four products. East Wheat 330ml has 49 late orders out of 96 (51.0%), a larger number of late orders despite a lower rate. Rate and volume answer different operational questions: choose the rate to compare risk, and the late-order count to consider where more affected orders are concentrated.

**Suggested investigation:** inspect individual order event timelines for both groups and compare their delivery-stage durations. The data is fictional and does not establish product-level causation.

### 3. Review the delivery stage
Across all orders, the average elapsed time from shipped to delivered is **35.2 hours**, longer than the average placed-to-confirmed stage (6.4 hours) and confirmed-to-shipped stage (22.6 hours). These are stage averages across all completed orders; they do not by themselves identify the cause of delays or prove that this stage should always be shorter.

**Suggested investigation:** compare stage durations for late vs on-time orders, then use carrier, distance, route and hand-off data—if available—to investigate reasons.

## Example: Order 79
Order #79 is fictional. It was placed 29 June 2026 at 14:00 and delivered 3 July at 03:00: 85 hours in total. Its assumed due time was 2 July at 14:00, making it 13 hours late. Its shipped-to-delivered stage took 51 hours, but the event log alone cannot explain why.

## Technical approach
The local prototype stores records and events in SQLite. SQL uses GROUP BY and CASE to calculate counts and late percentages. Python GET endpoints return JSON for dashboard summaries and order histories. A separate product-delay API can return region–product results. Seven defined quality checks cover a limited set of data integrity rules; passing them does not prove completeness or business accuracy.

The product-delay analysis can be reproduced with:

```sql
SELECT region, product,
       COUNT(*) AS total_orders,
       SUM(CASE WHEN delivered_at > due_at THEN 1 ELSE 0 END) AS late_orders,
       ROUND(100.0 * SUM(CASE WHEN delivered_at > due_at THEN 1 ELSE 0 END)
             / COUNT(*), 1) AS late_percentage
FROM orders
GROUP BY region, product
ORDER BY late_percentage DESC, region, product;
```

## Limitations and next steps
Open and cancelled orders, actual carrier/route information, refunds, costs and real-time data are absent. Build a Power BI report using the included CSVs, compare its KPIs with the web app, and add screenshots after verifying the report. Test with representative real or public data, with appropriate permissions, before drawing real operational conclusions.
