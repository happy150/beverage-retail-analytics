# Retail Operations Intelligence

A portfolio project exploring order value and delivery performance across a fictional beverage retail network. It combines SQL analytics, Python APIs, a local web dashboard and a Power BI report.

**Scope:** Independent project using synthetic data; not affiliated with AB InBev or BEES. The data generator deliberately adds delays to some East orders to create an analysis pattern. This is a learning prototype, not a production system. The starter application and data were created with AI assistance.

## Business question
Which regions and product groups have higher late-delivery rates, and where should an operations team investigate individual order journeys?

## Components
- **Web dashboard and Python API:** summary KPIs, regional and product breakdowns, stage durations, order-level events and seven basic data checks.
- **Product-delay API:** `product_api.py` groups orders by region and product, with an optional region filter. It is a separate local server from the web dashboard and is not wired into that dashboard.
- **SQL:** queries for revenue, delays, orders and event-stage times.
- **Power BI:** `Retail_Ops_Dashboard.pbix` visualises order counts, order value, late rates and the product-by-region matrix.
- **Business analysis:** `BUSINESS_INSIGHTS.md` documents findings and limitations.

## Illustrative results
- 1,200 fictional completed orders; 389 were late against an assumed 72-hour deadline (32.4%).
- East accounts for 162 of 389 late orders (41.6%) and 312 of 1,200 orders (26.0%). East's extra delays are intentionally generated.
- East's Lager 330ml has 44 late orders out of 79 (55.7%); this association does not establish a product-level cause.

## Project files

```text
app.py                          # Web dashboard and main API
generate_data.py                # Generates the fictional data
product_api.py                  # Additional product/region API
Retail_Ops_Dashboard.pbix       # Power BI report
BUSINESS_INSIGHTS.md            # Findings and limitations
data/                           # Fictional CSVs and SQLite database
sql/                            # SQL queries
web/                            # Dashboard HTML, CSS and JavaScript
docs/                           # Learning and Power BI guides
tests/                          # Functional API checks
```

## Run the web dashboard on Windows
1. Install Python 3.9 or later and open a terminal in this folder.
2. Run `py app.py` (or `python app.py`).
3. Open `http://127.0.0.1:8000` in your browser. Stop the server with Ctrl+C.

## Run the additional API
In a separate terminal run `py product_api.py`, then open `http://127.0.0.1:8001/api/product-delays?region=East`. Remove `?region=East` to view all region/product combinations. Both servers listen only on localhost. There is no login, production security, write endpoint, real-time connection, or deployment.

## Open the Power BI report
Open `Retail_Ops_Dashboard.pbix` in Power BI Desktop. If refresh fails on another computer, update the `orders.csv` source path through **Transform data → Data source settings** to point to the `data` folder in your local copy. The CSV is imported into the report; the web dashboard and Power BI report do not share live state.

## Definitions and limitations
- Late delivery rate = delivered after due time / delivered orders × 100. All sample orders are completed; there are no open or cancelled orders.
- The 72-hour deadline is a fictional assumption, not an AB InBev service target.
- Order value is units × unit price before taxes and discounts, not profit.
- Event times show elapsed duration; they do not reveal the cause of a delay. Synthetic results do not establish real operational performance.
- Quality checks test defined rules and cannot prove the data is accurate in every respect.

## Testing
Run `py -m unittest discover -s tests` for the included main API checks. The added product-delay API can be checked manually using the URL above.
