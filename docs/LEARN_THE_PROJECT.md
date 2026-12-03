# Learn this project: from business problem to API and insights

This is an AI-assisted starter prototype. Run it, read the code, change a feature and explain it in your own words. Add only work you understand and have actually completed to your resume. All business data is fictional.

## 1. The business question
A fictional beverage distributor wants to understand sales and late deliveries to retailers. A business user wants to identify regions and orders that deserve a closer look. The project is inspired by a broad B2B ordering problem; it is not an AB InBev product or data source.

## 2. Four building blocks
- **Data:** `data/orders.csv`, `retailers.csv`, `order_events.csv`; the same information is stored in `data/retail_ops.db` (SQLite). `generate_data.py` generates reproducible fictional data; do not run it if you want to keep manual changes, because it overwrites the data.
- **Database:** SQLite stores related tables. `retailer_id` identifies a retailer; `order_id` joins an order to its events.
- **API:** `app.py` uses Python's standard library to accept HTTP GET requests, runs parameterized SQL and returns JSON. It listens only on your own computer.
- **User interface:** `web/index.html` requests data from the API using JavaScript `fetch()`, then renders the cards, charts, tables and insight text.

## 3. What happens when you select East?
1. Your browser asks `/api/summary?region=East` for summary metrics and also requests all-region data for a comparison.
2. Python checks the region against an allowed list and passes it to SQL as a parameter (`?`). SQL filters matching orders, calculates counts, order value, late percentage and stage times.
3. The database returns rows; Python turns them into JSON.
4. The page updates its metrics and compares East's late percentage with the all-region percentage.
5. A separate request, `/api/orders?region=East&late=true&limit=10`, returns a sample of recent delayed orders. Clicking an ID requests that order's event history.

## 4. Explore the API in your browser
Start the project with `py app.py`; keep the command window open. These links run on your laptop:
- `http://127.0.0.1:8000/api/summary?region=East` — aggregated summary.
- `http://127.0.0.1:8000/api/orders?region=East&late=true&limit=10` — up to 10 recent late orders.
- `http://127.0.0.1:8000/api/orders/1` — order 1 and its event history.
- `http://127.0.0.1:8000/api/quality` — results of seven explicitly defined quality checks.
Try an invalid region or an order ID that doesn't exist to see the API return an error. API status codes: 200 = success, 400 = invalid input, 404 = not found. Only GET endpoints exist: there is no login, create/update order operation, cloud deployment or production security.

## 5. Metric definitions
- Order value = units × unit price; not profit and excludes tax/discounts.
- Late-delivery percentage = delivered after due time ÷ total delivered orders × 100. This dataset contains only completed orders.
- 72 hours is an invented benchmark. No claim about AB InBev's targets.
- Stage duration = elapsed time between events. It indicates where time was spent, but cannot establish why delays occurred.
- East has 51.9% late vs 32.4% overall in this fictional dataset: **19.5 percentage points** higher, not 19.5% higher. The generator intentionally introduces extra delay for some East orders, so this is a designed pattern, not discovery from real data.

## 6. Data-quality rules
The API checks orphan orders/events, missing dates, nonpositive quantities/prices, delivery before placement, incomplete standard event sequences and wrong stage ordering. Zero issues means the data passed these **seven checks only**; it does not prove all data is accurate or realistic. This demo does not automatically correct data.

## 7. SQL concepts to learn
- `JOIN` connects orders to retailers using retailer_id.
- `WHERE` selects a subset before grouping; `GROUP BY` groups rows for metrics.
- `SUM` and `COUNT` calculate order value and counts.
- `LAG` obtains the previous event within each order's event sequence. Subtract timestamps for time between steps.
- Parameterized SQL keeps user input separate from SQL syntax; the API validates regions too.
Open `sql/analysis.sql` and try tracing query 1 and query 3.

## 8. Make it genuinely yours
1. Test the region filter and an order's event history. Note which KPI changes.
2. Build a Power BI report using `POWER_BI_GUIDE.md`; save the .pbix only after verifying it against the app.
3. Make one modification yourself: change the dashboard title, add a visual in Power BI, or add a SQL query counting late orders by product. Explain your work and check results.
4. Add your own screenshot and a short, honest explanation in the README. Clearly state what is synthetic and what you personally changed.
5. Only then upload to GitHub and choose truthful resume wording. Do not claim an official connection, real production work, Anaplan/Celonis/Azure usage or ML work that isn't present.

## 9. Common interview questions
**Why build an API?** It provides a defined interface that other clients can call for order data; the page uses JSON from the API.

**How is the data filtered safely?** A region is checked against allowed values and passed as a parameter in SQL rather than concatenated into the SQL command.

**Why can the late percentage mislead?** It's based only on completed fictional orders and an assumed 72-hour target; it excludes open/cancelled orders.

**What would you improve for production?** Access control, a real data pipeline, validation, monitoring, security review, database migrations and tests; none of these are claimed as complete.

**Is this process mining?** It is basic event-log stage analysis using timestamps, inspired by process analysis. It is not Celonis and does not include process discovery or conformance checking.
