"""Local static preview with the production error document."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import sys


class Handler(SimpleHTTPRequestHandler):
    def send_error(self, code, message=None, explain=None):
        if code == 404:
            self.error_message_format = Path("404.html").read_text().replace("%", "%%")
        super().send_error(code, message, explain)


if __name__ == "__main__":
    import os
    os.chdir("public")
    server = ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1])), Handler)
    print(f"http://127.0.0.1:{server.server_port}", flush=True)
    server.serve_forever()
