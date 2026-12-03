import json
import threading
import unittest
from urllib.error import HTTPError
from urllib.request import urlopen
from http.server import ThreadingHTTPServer
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import app

class DashboardTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(('127.0.0.1', 0), app.Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = 'http://127.0.0.1:' + str(cls.server.server_port)

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown(); cls.server.server_close(); cls.thread.join()

    def get_json(self, path):
        with urlopen(self.base + path) as response:
            return json.load(response)

    def test_summary_and_regions(self):
        all_data = self.get_json('/api/summary')
        east = self.get_json('/api/summary?region=East')
        self.assertEqual(all_data['summary']['orders'], 1200)
        self.assertEqual(east['summary']['orders'], 312)
        self.assertAlmostEqual(all_data['summary']['late_pct'], 32.4)
        self.assertAlmostEqual(east['summary']['late_pct'], 51.9)

    def test_late_orders_and_details(self):
        rows = self.get_json('/api/orders?region=East&late=true&limit=10')['orders']
        self.assertEqual(len(rows), 10)
        for row in rows:
            self.assertEqual(row['region'], 'East'); self.assertEqual(row['is_late'], 1)
            self.assertGreater(row['hours_after_due'], 0)
        detail = self.get_json('/api/orders/' + str(rows[0]['order_id']))
        self.assertEqual(detail['order']['order_id'], rows[0]['order_id'])
        self.assertEqual([e['activity'] for e in detail['events']], ['Placed','Confirmed','Shipped','Delivered'])

    def test_quality(self):
        quality=self.get_json('/api/quality')
        self.assertEqual(len(quality['checks']), 7)
        self.assertTrue(quality['all_checks_passed'])

    def test_invalid_input_and_missing_order(self):
        for path, code in [('/api/orders?region=Invalid',400),('/api/orders?late=perhaps',400),('/api/orders?limit=101',400),('/api/orders/999999',404)]:
            with self.subTest(path=path):
                with self.assertRaises(HTTPError) as err: urlopen(self.base + path)
                self.assertEqual(err.exception.code, code)

    def test_dashboard_served(self):
        with urlopen(self.base + '/') as response:
            body=response.read().decode()
        self.assertIn('Delayed orders to investigate', body)
        self.assertIn('/api/quality', body)

if __name__ == '__main__': unittest.main()
