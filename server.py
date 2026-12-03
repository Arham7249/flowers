"""Lightweight HTTP server for the Flowers for Sea Bouquet frontend."""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path


DEFAULT_STATIC_DIR = Path(__file__).resolve().parent


ROUTES = {
    "/": "index.html",
    "/index.html": "index.html",
    "/flowers": "lily.html",
    "/lily.html": "lily.html",
}


def make_handler(static_dir: Path):
    """Create a request handler bound to the given static directory."""

    class BouquetRequestHandler(BaseHTTPRequestHandler):
        def do_GET(self):
            filename = ROUTES.get(self.path)
            if filename is not None:
                html_path = static_dir / filename
                content = html_path.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(content)))
                self.end_headers()
                self.wfile.write(content)
                return

            self.send_error(404, "Not Found")

        def log_message(self, format, *args):
            # Keep test output clean; override if request logging is desired.
            return

    return BouquetRequestHandler


def create_server(server_address=("127.0.0.1", 8000), static_dir: Path | None = None):
    """Create a ThreadingHTTPServer serving the Bouquet page."""
    resolved_dir = Path(static_dir) if static_dir is not None else DEFAULT_STATIC_DIR
    handler_cls = make_handler(resolved_dir)
    return ThreadingHTTPServer(server_address, handler_cls)


def main():
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "8000"))
    server = create_server((host, port))
    print(f"Serving Bouquet at http://{host}:{port}/")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
