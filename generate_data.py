"""Generate a reproducible fictional beverage retailer order dataset."""
import csv, random, sqlite3
from datetime import datetime, timedelta
from pathlib import Path

BASE = Path(__file__).resolve().parent
DATA = BASE / 'data'
DATA.mkdir(exist_ok=True)
rng = random.Random(37)
regions = ['North', 'South', 'East', 'West']
products = [('Lager 330ml', 42), ('Lager 650ml', 68), ('Wheat 330ml', 55), ('Zero 330ml', 46)]
retailers = [(i, 'Retailer %03d' % i, regions[(i-1) % len(regions)]) for i in range(1, 61)]
orders, events = [], []
start = datetime(2026, 1, 1, 8)
for order_id in range(1, 1201):
    retailer_id, _, region = rng.choice(retailers)
    product, price = rng.choice(products)
    placed = start + timedelta(days=rng.randrange(180), hours=rng.randrange(10))
    units = rng.randint(2, 40) * 12
    confirmed = placed + timedelta(hours=rng.randint(1, 12))
    shipped = confirmed + timedelta(hours=rng.randint(4, 42))
    extra = 36 if region == 'East' and rng.random() < .35 else 0
    delivered = shipped + timedelta(hours=rng.randint(8, 55) + extra)
    due = placed + timedelta(hours=72)
    orders.append((order_id, retailer_id, region, product, units, price, placed.isoformat(' '), due.isoformat(' '), delivered.isoformat(' ')))
    for activity, timestamp in [('Placed', placed), ('Confirmed', confirmed), ('Shipped', shipped), ('Delivered', delivered)]:
        events.append((order_id, activity, timestamp.isoformat(' ')))

def write(name, headers, rows):
    with (DATA / name).open('w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f); writer.writerow(headers); writer.writerows(rows)
write('retailers.csv', ['retailer_id','retailer_name','region'], retailers)
write('orders.csv', ['order_id','retailer_id','region','product','units','unit_price_inr','placed_at','due_at','delivered_at'], orders)
write('order_events.csv', ['order_id','activity','event_at'], events)
db = DATA / 'retail_ops.db'
if db.exists(): db.unlink()
con = sqlite3.connect(db)
con.executescript('''
CREATE TABLE retailers (retailer_id INTEGER PRIMARY KEY, retailer_name TEXT NOT NULL, region TEXT NOT NULL);
CREATE TABLE orders (order_id INTEGER PRIMARY KEY, retailer_id INTEGER NOT NULL, region TEXT NOT NULL, product TEXT NOT NULL, units INTEGER NOT NULL, unit_price_inr REAL NOT NULL, placed_at TEXT NOT NULL, due_at TEXT NOT NULL, delivered_at TEXT NOT NULL, FOREIGN KEY(retailer_id) REFERENCES retailers(retailer_id));
CREATE TABLE order_events (order_id INTEGER NOT NULL, activity TEXT NOT NULL, event_at TEXT NOT NULL, FOREIGN KEY(order_id) REFERENCES orders(order_id));
CREATE INDEX idx_orders_region ON orders(region);
CREATE INDEX idx_events_order ON order_events(order_id);
''')
con.executemany('INSERT INTO retailers VALUES (?,?,?)', retailers)
con.executemany('INSERT INTO orders VALUES (?,?,?,?,?,?,?,?,?)', orders)
con.executemany('INSERT INTO order_events VALUES (?,?,?)', events)
con.commit(); con.close()
print('Created 60 retailers, 1,200 orders and 4,800 events in', DATA)
