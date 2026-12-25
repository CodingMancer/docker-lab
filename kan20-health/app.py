"""Minimal standard-library health endpoint for the KAN-20 Docker lab."""

from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import signal


class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/health":
            self.send_error(404, "Not Found")
            return

        body = json.dumps({"status": "healthy"}).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def stop_server(signum, frame):
    # Docker stop sends SIGTERM. Exit cleanly and let finally close the socket.
    raise SystemExit(0)


def main():
    signal.signal(signal.SIGTERM, stop_server)
    server = HTTPServer(("0.0.0.0", 8000), HealthHandler)
    print("KAN-20 health server listening on 0.0.0.0:8000", flush=True)
    try:
        server.serve_forever()
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
