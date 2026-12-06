"""Synthetic shipping quotes for a delivery pipeline demo."""

import json
import os
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit


RATES = {"local": (500, 125), "regional": (900, 200)}


def quote(zone: str, weight_grams: int) -> dict:
    if zone not in RATES or not 1 <= weight_grams <= 30000:
        raise ValueError("use zone local or regional and grams from 1 to 30000")
    base, per_kilo = RATES[zone]
    billing_kilos = (weight_grams + 999) // 1000
    return dict(zone=zone, weight_grams=weight_grams, price_cents=base + billing_kilos * per_kilo)


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        route = urlsplit(self.path)
        if route.path == "/health":
            self.respond(200, {"status": "ok"})
            return
        if route.path != "/quote":
            self.respond(404, {"error": "unknown route"})
            return
        try:
            values = parse_qs(route.query, strict_parsing=True, max_num_fields=2)
            if set(values) != {"zone", "grams"} or any(len(value) != 1 for value in values.values()):
                raise ValueError
            weight = values["grams"][0]
            if not re.fullmatch(r"[0-9]{1,5}", weight):
                raise ValueError
            result = quote(values["zone"][0], int(weight))
        except ValueError:
            self.respond(400, {"error": "provide zone local or regional and grams from 1 to 30000"})
        else:
            self.respond(200, result)

    def respond(self, status: int, data: dict):
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "8080"))
    with ThreadingHTTPServer((host, port), Handler) as server:
        server.serve_forever()
