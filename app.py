"""Local, dependency-free demo API and dashboard. Independent educational prototype."""
import json, sqlite3, re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

BASE = Path(__file__).resolve().parent
DB = BASE / 'data' / 'retail_ops.db'
REGIONS = {'North', 'South', 'East', 'West'}

def get_data(region):
    if region and region not in REGIONS:
        raise ValueError('Unknown region. Choose North, South, East, or West.')
    with sqlite3.connect(DB) as con:
        con.row_factory = sqlite3.Row
        where = ' WHERE region = ?' if region else ''
        params = [region] if region else []
        summary = con.execute('''SELECT COUNT(*) AS orders, COALESCE(SUM(units * unit_price_inr), 0) AS revenue,
            COALESCE(ROUND(100.0 * SUM(CASE WHEN delivered_at > due_at THEN 1 ELSE 0 END) / NULLIF(COUNT(*),0), 1),0) AS late_pct,
            COALESCE(ROUND(AVG((julianday(delivered_at) - julianday(placed_at))*24), 1),0) AS avg_delivery_hours
            FROM orders''' + where, params).fetchone()
        by_region = con.execute('''SELECT region, COUNT(*) AS orders, SUM(units*unit_price_inr) AS revenue,
            ROUND(100.0*SUM(CASE WHEN delivered_at > due_at THEN 1 ELSE 0 END)/COUNT(*),1) AS late_pct
            FROM orders''' + where + ' GROUP BY region ORDER BY revenue DESC', params).fetchall()
        by_product = con.execute('''SELECT product, SUM(units) AS units, SUM(units*unit_price_inr) AS revenue
            FROM orders''' + where + ' GROUP BY product ORDER BY revenue DESC', params).fetchall()
        durations = con.execute('''SELECT activity, ROUND(AVG(hours),1) AS avg_hours FROM (
            SELECT activity, (julianday(event_at)-julianday(LAG(event_at) OVER (PARTITION BY order_id ORDER BY event_at)))*24 AS hours, order_id
            FROM order_events) e JOIN orders o ON o.order_id=e.order_id''' + (' WHERE o.region = ?' if region else '') + '''
            GROUP BY activity HAVING avg_hours IS NOT NULL ORDER BY avg_hours DESC''', params).fetchall()
    return {'scope': {'region': region or 'All regions', 'data': 'Synthetic; independent project'},
            'summary': dict(summary), 'regions': [dict(x) for x in by_region],
            'products': [dict(x) for x in by_product], 'stages': [dict(x) for x in durations]}

def get_orders(region='', late_only=False, limit=10):
    if region and region not in REGIONS:
        raise ValueError('Unknown region. Choose North, South, East, or West.')
    if not 1 <= limit <= 100:
        raise ValueError('Limit must be between 1 and 100.')
    conditions, params = [], []
    if region:
        conditions.append('o.region = ?'); params.append(region)
    if late_only:
        conditions.append('o.delivered_at > o.due_at')
    where = ' WHERE ' + ' AND '.join(conditions) if conditions else ''
    params.append(limit)
    with sqlite3.connect(DB) as con:
        con.row_factory = sqlite3.Row
        rows = con.execute('''SELECT o.order_id, r.retailer_name, o.region, o.product,
            o.units, ROUND(o.units * o.unit_price_inr, 2) AS order_value,
            o.placed_at, o.due_at, o.delivered_at,
            CASE WHEN o.delivered_at > o.due_at THEN 1 ELSE 0 END AS is_late,
            ROUND((julianday(o.delivered_at)-julianday(o.due_at))*24, 1) AS hours_after_due
            FROM orders o JOIN retailers r ON r.retailer_id=o.retailer_id''' + where +
            ' ORDER BY o.delivered_at DESC, o.order_id DESC LIMIT ?', params).fetchall()
    return {'scope': {'region': region or 'All regions', 'late_only': late_only}, 'orders': [dict(r) for r in rows]}

def get_order_detail(order_id):
    with sqlite3.connect(DB) as con:
        con.row_factory = sqlite3.Row
        row = con.execute('''SELECT o.order_id, r.retailer_name, o.region, o.product, o.units,
            o.unit_price_inr, ROUND(o.units*o.unit_price_inr,2) AS order_value,
            o.placed_at, o.due_at, o.delivered_at,
            CASE WHEN o.delivered_at > o.due_at THEN 1 ELSE 0 END AS is_late
            FROM orders o JOIN retailers r ON r.retailer_id=o.retailer_id WHERE o.order_id = ?''', (order_id,)).fetchone()
        if not row: return None
        events = con.execute('SELECT activity, event_at FROM order_events WHERE order_id = ? ORDER BY event_at, activity', (order_id,)).fetchall()
    return {'order': dict(row), 'events': [dict(e) for e in events]}

def get_quality():
    with sqlite3.connect(DB) as con:
        checks = {
            'orphan_orders': 'SELECT COUNT(*) FROM orders o LEFT JOIN retailers r ON r.retailer_id=o.retailer_id WHERE r.retailer_id IS NULL',
            'orphan_events': 'SELECT COUNT(*) FROM order_events e LEFT JOIN orders o ON o.order_id=e.order_id WHERE o.order_id IS NULL',
            'invalid_values': 'SELECT COUNT(*) FROM orders WHERE units <= 0 OR unit_price_inr <= 0 OR units IS NULL OR unit_price_inr IS NULL',
            'missing_order_dates': 'SELECT COUNT(*) FROM orders WHERE placed_at IS NULL OR due_at IS NULL OR delivered_at IS NULL',
            'delivered_before_placement': 'SELECT COUNT(*) FROM orders WHERE delivered_at < placed_at',
            'incomplete_event_sequences': "SELECT COUNT(*) FROM orders o WHERE (SELECT COUNT(*) FROM order_events e WHERE e.order_id=o.order_id AND e.activity IN ('Placed','Confirmed','Shipped','Delivered')) <> 4 OR (SELECT COUNT(DISTINCT e.activity) FROM order_events e WHERE e.order_id=o.order_id AND e.activity IN ('Placed','Confirmed','Shipped','Delivered')) <> 4",
            'unexpected_stage_order': "SELECT COUNT(*) FROM (SELECT order_id, SUM(CASE WHEN activity='Placed' THEN julianday(event_at) END) AS placed, SUM(CASE WHEN activity='Confirmed' THEN julianday(event_at) END) AS confirmed, SUM(CASE WHEN activity='Shipped' THEN julianday(event_at) END) AS shipped, SUM(CASE WHEN activity='Delivered' THEN julianday(event_at) END) AS delivered FROM order_events GROUP BY order_id) WHERE placed >= confirmed OR confirmed >= shipped OR shipped >= delivered"
        }
        counts = {name: con.execute(query).fetchone()[0] for name, query in checks.items()}
    return {'checks': counts, 'all_checks_passed': all(v == 0 for v in counts.values()),
            'note': 'Checks are limited to listed rules; passing does not guarantee data accuracy.'}

class Handler(BaseHTTPRequestHandler):
    def json_response(self, status, data):
        payload = json.dumps(data, allow_nan=False).encode()
        self.send_response(status)
        self.send_header('Content-Type','application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(payload)))
        self.end_headers(); self.wfile.write(payload)

    def do_GET(self):
        url = urlparse(self.path)
        query = parse_qs(url.query)
        try:
            if url.path == '/api/summary':
                self.json_response(200, get_data(query.get('region', [''])[0]))
            elif url.path == '/api/orders':
                region = query.get('region', [''])[0]
                late = query.get('late', ['false'])[0].lower()
                if late not in ('true', 'false'): raise ValueError('late must be true or false.')
                try: limit = int(query.get('limit', ['10'])[0])
                except ValueError: raise ValueError('limit must be an integer.')
                self.json_response(200, get_orders(region, late == 'true', limit))
            elif re.fullmatch(r'/api/orders/[0-9]+', url.path):
                order = get_order_detail(int(url.path.rsplit('/', 1)[1]))
                self.json_response(200 if order else 404, order or {'error': 'Order not found.'})
            elif url.path == '/api/quality':
                self.json_response(200, get_quality())
            elif url.path in ('/', '/index.html'):
                payload = (BASE / 'web' / 'index.html').read_bytes()
                self.send_response(200); self.send_header('Content-Type','text/html; charset=utf-8'); self.end_headers(); self.wfile.write(payload)
            else:
                self.json_response(404, {'error': 'Not found.'})
        except ValueError as exc:
            self.json_response(400, {'error': str(exc)})

if __name__ == '__main__':
    if not DB.exists():
        raise SystemExit('Dataset missing. Run: python generate_data.py')
    server = ThreadingHTTPServer(('127.0.0.1', 8000), Handler)
    print('Retail Ops demo: http://127.0.0.1:8000   (Ctrl+C to stop)', flush=True)
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally: server.server_close()
