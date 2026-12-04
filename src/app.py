import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

from src.calculator import add


def parse_number(raw):
    if raw is None or raw.strip() == "":
        raise ValueError("empty")
    try:
        return int(raw)
    except ValueError:
        return float(raw)


def handle_request(path):
    url = urlparse(path)
    if url.path == "/health":
        return 200, {"status": "ok"}
    if url.path == "/add":
        query = parse_qs(url.query)
        try:
            a = parse_number(query.get("a", [None])[0])
            b = parse_number(query.get("b", [None])[0])
        except ValueError:
            return 400, {"error": "a and b must be numbers"}
        return 200, {"result": add(a, b)}
    return 404, {"error": "not found"}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        status, payload = handle_request(self.path)
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    HTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
