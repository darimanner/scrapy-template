from collections.abc import Iterator
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import threading

import pytest

PAGES = {
    "/plain": ("text/html", b'<html><body><p id="out">plain</p></body></html>'),
    "/blocked": ("text/html", b'<html><body><p id="out">blocked</p></body></html>'),
    "/js": (
        "text/html",
        b'<html><body><div id="out">loading</div><p id="env"></p><script>'
        b"document.getElementById('out').textContent = 'rendered';"
        b"document.getElementById('env').textContent = "
        b"navigator.webdriver + '|' + navigator.userAgent"
        b"</script></body></html>",
    ),
    "/robots.txt": ("text/plain", b"User-agent: *\nDisallow: /blocked\n"),
}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        if self.path == "/headers":
            echoed = json.dumps(dict(self.headers)).encode()
            content_type, body = "application/json", echoed
        elif self.path in PAGES:
            content_type, body = PAGES[self.path]
        else:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args: object) -> None:
        pass


@pytest.fixture(scope="session")
def site() -> Iterator[str]:
    server = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}"
    server.shutdown()
    server.server_close()
