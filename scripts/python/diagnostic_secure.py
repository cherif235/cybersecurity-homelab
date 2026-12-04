from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlsplit, parse_qs
import subprocess
import ipaddress
import re
import json
from datetime import datetime, timezone

SECURITY_LOG = "/var/log/cyberlab/http-security.log"

HOST_PATTERN = re.compile(
    r"^[A-Za-z0-9](?:[A-Za-z0-9.-]{0,251}[A-Za-z0-9])?$"
)


def validate_host(host):
    if not host or len(host) > 253:
        raise ValueError("Invalid host")

    try:
        ipaddress.ip_address(host)
        return host
    except ValueError:
        pass

    if not HOST_PATTERN.fullmatch(host):
        raise ValueError("Invalid host")

    return host




def log_security_event(client_ip, host):
    event = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "event": "command_injection_attempt",
        "source": client_ip,
        "parameter": "host",
        "value": host[:200],
        "status": "blocked"
    }

    with open(SECURITY_LOG, "a", encoding="utf-8") as logfile:
        logfile.write(json.dumps(event) + "\n")


class Diagnostic(BaseHTTPRequestHandler):

    def do_GET(self):
        params = parse_qs(urlsplit(self.path).query)
        host = params.get("host", ["localhost"])[0]

        try:
            host = validate_host(host)

            result = subprocess.run(
                ["getent", "hosts", host],
                shell=False,
                capture_output=True,
                timeout=3,
                check=False
            )

            self.send_response(200)
            body = result.stdout + result.stderr

        except ValueError:
            log_security_event(self.client_address[0], host)
            self.send_response(400)
            body = b"Invalid host parameter\n"

        except subprocess.TimeoutExpired:
            self.send_response(504)
            body = b"DNS lookup timeout\n"

        self.send_header(
            "Content-Type",
            "text/plain; charset=utf-8"
        )
        self.end_headers()
        self.wfile.write(body)


print("Secure service listening on 192.168.77.20:8080", flush=True)

HTTPServer(
    ("192.168.77.20", 8080),
    Diagnostic
).serve_forever()
