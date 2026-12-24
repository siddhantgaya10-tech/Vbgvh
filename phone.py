"""Read-only task view for a phone on the same Wi-Fi. Off until you turn it on."""
import html
import secrets
import socket
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import core


def page(tasks):
    body = html.escape(core.briefing(tasks))
    return ('<meta charset="utf-8"><meta name="viewport" content="width=device-width">'
            f'<h2>ITACHI</h2><pre style="white-space:pre-wrap">{body}</pre>')


def start(db_path=None, port=8765):
    token = secrets.token_urlsafe(12)

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if not secrets.compare_digest(self.path.encode(), f"/{token}".encode()):
                self.send_error(404)
                return
            store = core.Store(db_path)
            data = page(store.open_tasks()).encode()
            store.db.close()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, *args):
            pass

    server = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    probe = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        probe.connect(("192.0.2.1", 80))
        ip = probe.getsockname()[0]
    except OSError:
        ip = "127.0.0.1"
    finally:
        probe.close()
    return server, f"http://{ip}:{server.server_port}/{token}"
