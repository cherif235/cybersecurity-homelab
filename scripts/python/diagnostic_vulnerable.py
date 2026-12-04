from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlsplit, parse_qs
import subprocess

class Diagnostic(BaseHTTPRequestHandler):
    def do_GET(self):
        host = parse_qs(urlsplit(self.path).query).get("host", ["localhost"])[0]

        result = subprocess.run(
            "getent hosts " + host,
            shell=True,
            capture_output=True,
            timeout=3
        )

        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.end_headers()
        self.wfile.write(result.stdout + result.stderr)

print("Service de TP sur 192.168.77.20:8080", flush=True)
HTTPServer(("192.168.77.20", 8080), Diagnostic).serve_forever()
