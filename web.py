import os
import threading
from http.server import SimpleHTTPRequestHandler, HTTPServer
import logging

logger = logging.getLogger("Web")

class PingHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot is running!")

def _web_server():
    port = int(os.environ.get("PORT", 10000))  # Render provides PORT
    server = HTTPServer(("0.0.0.0", port), PingHandler)
    logger.info(f"Web server running on port {port} (Web:1)")
    server.serve_forever()

def _web_thread_daemon():
    threading.Thread(target=_web_server, daemon=True, name="_web_server").start()
    logger.info("Web thread daemon started. (Web:2)")
