"""HTTP transport: routing, middleware, static files."""

from __future__ import annotations

import logging
import mimetypes
import time
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import unquote, urlparse

from python_tut.api.util import AppState

log = logging.getLogger(__name__)

mimetypes.add_type("application/javascript", ".js")
mimetypes.add_type("text/css", ".css")


def parse_addr(addr: str) -> tuple[str, int]:
    """Turn ``:8080`` or ``host:port`` into a ``(host, port)`` bind tuple."""
    if addr.startswith(":"):
        return "0.0.0.0", int(addr[1:])
    if ":" in addr:
        host, _, port_s = addr.rpartition(":")
        return host or "0.0.0.0", int(port_s)
    return "0.0.0.0", int(addr)


def create_handler(state: AppState) -> type[BaseHTTPRequestHandler]:
    """Build a request handler closed over *state* (lessons, runner, tutor)."""
    from python_tut.api import chat, lessons, run as run_api

    web_root = state.web_root.resolve()

    class Handler(BaseHTTPRequestHandler):
        """Route API calls and serve the embedded ``web/`` directory."""

        server_version = "PythonTut/1.0"

        def log_message(self, fmt: str, *args) -> None:
            """Suppress the stdlib's noisy per-request stderr logging."""
            pass

        def do_GET(self) -> None:
            """Handle GET requests."""
            self._dispatch("GET")

        def do_POST(self) -> None:
            """Handle POST requests."""
            self._dispatch("POST")

        def _dispatch(self, method: str) -> None:
            """Match *method* + path to an API handler or static file."""
            parsed = urlparse(self.path)
            path = parsed.path
            start = time.perf_counter()

            try:
                if path == "/healthz" and method == "GET":
                    self._send_raw(HTTPStatus.OK, b"ok\n", "text/plain", cache=False)
                    return

                if path == "/api/lessons" and method == "GET":
                    status, body, ctype = lessons.handle_list(state)
                    self._send_raw(HTTPStatus(status), body, ctype)
                    return

                if path.startswith("/api/lessons/") and method == "GET":
                    lesson_id = unquote(path[len("/api/lessons/") :])
                    status, body, ctype = lessons.handle_by_id(state, lesson_id)
                    self._send_raw(HTTPStatus(status), body, ctype)
                    return

                if path == "/api/run" and method == "POST":
                    length = int(self.headers.get("Content-Length", 0))
                    body = self.rfile.read(length) if length else b""
                    status, resp, ctype = run_api.handle(state, body)
                    self._send_raw(HTTPStatus(status), resp, ctype)
                    return

                if path == "/api/chat/status" and method == "GET":
                    status, body, ctype = chat.handle_status(state)
                    self._send_raw(HTTPStatus(status), body, ctype)
                    return

                if path == "/api/chat" and method == "POST":
                    length = int(self.headers.get("Content-Length", 0))
                    body = self.rfile.read(length) if length else b""
                    status, resp, ctype = chat.handle(state, body)
                    self._send_raw(HTTPStatus(status), resp, ctype)
                    return

                if method == "GET":
                    self._serve_static(path)
                    return

                self._send_raw(
                    HTTPStatus.METHOD_NOT_ALLOWED,
                    b"method not allowed",
                    "text/plain",
                )
            finally:
                if path != "/healthz":
                    elapsed = time.perf_counter() - start
                    log.info("%s %s %.3fs", method, path, elapsed)

        def _serve_static(self, url_path: str) -> None:
            """Serve a file from ``web/``; fall back to ``index.html`` for SPA routes."""
            rel = url_path.lstrip("/") or "index.html"
            target = (web_root / rel).resolve()
            if not str(target).startswith(str(web_root)):
                self._send_raw(HTTPStatus.FORBIDDEN, b"forbidden", "text/plain")
                return
            if target.is_file():
                mime, _ = mimetypes.guess_type(str(target))
                self._send_raw(
                    HTTPStatus.OK,
                    target.read_bytes(),
                    mime or "application/octet-stream",
                )
                return
            index = web_root / "index.html"
            if index.is_file():
                self._send_raw(
                    HTTPStatus.OK,
                    index.read_bytes(),
                    "text/html; charset=utf-8",
                )
                return
            self._send_raw(HTTPStatus.NOT_FOUND, b"not found", "text/plain")

        def _send_raw(
            self,
            status: HTTPStatus,
            body: bytes,
            content_type: str,
            *,
            cache: bool = True,
        ) -> None:
            """Write a complete HTTP response with Content-Length and optional no-cache."""
            self.send_response(status.value)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            if not cache:
                self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

    return Handler


def make_server(addr: str, state: AppState) -> ThreadingHTTPServer:
    """Create a threaded HTTP server bound to *addr* with routes wired to *state*."""
    host, port = parse_addr(addr)
    handler = create_handler(state)
    return ThreadingHTTPServer((host, port), handler)
