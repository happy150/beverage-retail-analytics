# Build the Power BI page yourself

The package includes data and a web dashboard; **it does not contain a completed Power BI (.pbix) file**. This guide helps you create one in Power BI Desktop on Windows.

1. Open Power BI Desktop → Get data → Text/CSV. Load `data/orders.csv` and `data/order_events.csv`. Optionally load `data/retailers.csv`.
2. In Power Query, set `placed_at`, `due_at`, `delivered_at`, and `event_at` to Date/Time. Check locale if parsing fails. Set `units` to whole number and `unit_price_inr` to decimal number. Close & Apply.
3. Create a one-to-many relationship: `orders[order_id]` → `order_events[order_id]`. If loading retailers, connect `retailers[retailer_id]` → `orders[retailer_id]`. Use single-direction filters.
4. In the orders table create these measures (Modeling → New measure):

```DAX
Orders = COUNTROWS(orders)
Order Value = SUMX(orders, orders[units] * orders[unit_price_inr])
Late Orders = CALCULATE(COUNTROWS(orders), FILTER(orders, orders[delivered_at] > orders[due_at]))
Late Delivery % = DIVIDE([Late Orders], [Orders], 0)
Avg Delivery Hours = AVERAGEX(orders, (orders[delivered_at] - orders[placed_at]) * 24)
```

5. Format `Late Delivery %` as a percentage and `Order Value` as INR. Add four cards: Orders, Order Value, Late Delivery %, Avg Delivery Hours. Add a bar chart of Order Value by product, a table by region with orders and late percentage, and a slicer by region. Add an order date trend if time permits.
6. Save a `.pbix` file, export a screenshot and include it in your GitHub README only after checking that filters and results work.

**Scope:** all 1,200 fictional orders are delivered. The 72-hour due date is a fixed assumption, not an AB InBev service target. There are no returns, open orders, tax or discount fields.
