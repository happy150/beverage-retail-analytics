import json
import sqlite3

from pathlib import Path
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs


# Location of our existing SQLite database
DATABASE = (
    Path(__file__).resolve().parent
    / "data"
    / "retail_ops.db"
)

# Regions accepted by the API
REGIONS = {"North", "South", "East", "West"}


class ProductAPI(BaseHTTPRequestHandler):

    def send_json(self, status, data):
        """Send a JSON response back to the browser."""

        body = json.dumps(data).encode("utf-8")

        self.send_response(status)

        self.send_header(
            "Content-Type",
            "application/json; charset=utf-8"
        )

        self.end_headers()

        self.wfile.write(body)


    def do_GET(self):
        """Handle a GET request from the browser."""

        # Split the requested URL into path and query parameters
        url = urlparse(self.path)

        # Check which endpoint was requested
        if url.path != "/api/product-delays":
            self.send_json(404, {"error": "Endpoint not found"})
            return

        # Read the optional region from the URL
        params = parse_qs(url.query)

        region = params.get("region", [""])[0]

        # Reject region names that are not in our data
        if region and region not in REGIONS:
            self.send_json(
                400,
                {"error": "Choose North, South, East or West"}
            )
            return

        # SQL calculates late orders for each region and product
        sql = """
            SELECT
                region,
                product,

                COUNT(*) AS total_orders,

                SUM(
                    CASE
                        WHEN delivered_at > due_at THEN 1
                        ELSE 0
                    END
                ) AS late_orders,

                ROUND(
                    100.0 * SUM(
                        CASE
                            WHEN delivered_at > due_at THEN 1
                            ELSE 0
                        END
                    ) / COUNT(*),
                    1
                ) AS late_percentage

            FROM orders
        """

        values = ()

        # If a region was requested, filter for it
        if region:
            sql += " WHERE region = ?"
            values = (region,)

        # Create a group for every region + product combination
        sql += """
            GROUP BY region, product
            ORDER BY late_percentage DESC, region, product
        """

        # Check that the database file exists
        if not DATABASE.exists():
            self.send_json(
                500,
                {"error": "Database file missing"}
            )
            return

        # Connect to SQLite and run the query
        with sqlite3.connect(DATABASE) as connection:

            connection.row_factory = sqlite3.Row

            rows = connection.execute(
                sql,
                values
            ).fetchall()

        # Convert database rows into dictionaries
        results = [dict(row) for row in rows]

        # Return the results to the browser as JSON
        self.send_json(
            200,
            {
                "region": region or "All regions",
                "results": results
            }
        )


if __name__ == "__main__":

    # Run this API on port 8001
    server = HTTPServer(
        ("127.0.0.1", 8001),
        ProductAPI
    )

    print(
        "API running at "
        "http://127.0.0.1:8001/api/product-delays",
        flush=True
    )

    try:
        server.serve_forever()

    except KeyboardInterrupt:
        pass

    finally:
        server.server_close()