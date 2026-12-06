from http.server import ThreadingHTTPServer
import json
from threading import Thread
import unittest
from urllib.error import HTTPError
from urllib.request import urlopen

from app import Handler, quote


class AppTest(unittest.TestCase):
    def setUp(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(server.server_close)
        self.addCleanup(thread.join, 3)
        self.addCleanup(server.shutdown)
        self.base = f"http://127.0.0.1:{server.server_port}"

    def test_shipping_rate_rounds_up_to_kilo(self):
        self.assertEqual(625, quote("local", 1000)["price_cents"])
        self.assertEqual(750, quote("local", 1001)["price_cents"])

    def test_live_health_and_quote(self):
        with urlopen(self.base + "/health", timeout=2) as response:
            self.assertEqual({"status": "ok"}, json.load(response))
        with urlopen(self.base + "/quote?zone=regional&grams=1800", timeout=2) as response:
            self.assertEqual(1300, json.load(response)["price_cents"])

    def test_errors_have_expected_status(self):
        errors = [("/missing", 404), ("/quote?zone=local&grams=0", 400)]
        for path, code in errors:
            with self.subTest(path=path):
                with self.assertRaises(HTTPError) as error:
                    urlopen(self.base + path, timeout=2)
                self.assertEqual(code, error.exception.code)
                error.exception.close()
