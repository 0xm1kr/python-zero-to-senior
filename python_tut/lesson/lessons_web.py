from python_tut.lesson.lesson import Lesson


def lessons() -> list[Lesson]:
    """Web: http.server, urllib client, async HTTP, production patterns."""
    return [
        Lesson(
            id="http-server",
            category="Web Development",
            title="HTTP Server with http.server",
            description="""
<p>Python ships a production-capable HTTP server in the stdlib —
<code>http.server</code>. It's what this tutorial app uses under the hood
(see <code>main.py</code>).</p>

<p>Coming from Express? The mapping is:</p>
<ul>
  <li><code>BaseHTTPRequestHandler</code> — your route handler (<code>do_GET</code>, <code>do_POST</code>).</li>
  <li><code>HTTPServer</code> — the listening socket + dispatch loop.</li>
  <li><code>ThreadingHTTPServer</code> — one thread per request (like Node's event loop, cruder but fine for demos).</li>
</ul>

<p>For real services you'll reach for <b>FastAPI</b>, <b>Flask</b>, or
<b>Django</b> — but understanding the stdlib layer explains what every
framework wraps.</p>
""",
            code="""import json
import threading
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer


class PingHandler(BaseHTTPRequestHandler):
    # Route handlers are methods named do_{METHOD}.

    def do_GET(self) -> None:
        # Parse query string manually, or use urllib.parse.parse_qs.
        from urllib.parse import parse_qs, urlparse

        qs = parse_qs(urlparse(self.path).query)
        echo = qs.get("say", [""])[0]

        body = json.dumps({"message": "pong", "echo": echo}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt: str, *args) -> None:
        # Silence default stderr logging in demos.
        pass


def main() -> None:
    # Ephemeral port (0) — binds briefly, then shuts down. Safe for smoke tests.
    server = HTTPServer(("127.0.0.1", 0), PingHandler)
    host, port = server.server_address
    base = f"http://{host}:{port}"

    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    try:
        with urllib.request.urlopen(f"{base}/ping?say=hello", timeout=2) as res:
            data = json.loads(res.read())
            print(f"status={res.status} body={data}")
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)

    print("\\nHandler pattern (no socket needed):")
    print("  class MyHandler(BaseHTTPRequestHandler):")
    print("      def do_GET(self): ...")
    print("  # Frameworks wrap this; you rarely subclass it in production.")


if __name__ == "__main__":
    main()
""",
            notes=[
                "BaseHTTPRequestHandler runs synchronously — one request blocks until done.",
                "For concurrent requests, use ThreadingHTTPServer or switch to an async framework.",
                "Always set Content-Length (or use Transfer-Encoding: chunked) before writing the body.",
                "Override log_message to control access logging — or pipe it into the logging module.",
            ],
        ),
        Lesson(
            id="urllib-client",
            category="Web Development",
            title="HTTP Client with urllib",
            description="""
<p><code>urllib.request</code> is Python's built-in HTTP client — the
equivalent of <code>fetch</code> before you install axios. For production
services, teams use <code>httpx</code> or <code>requests</code>, but the
stdlib client teaches the fundamentals: URLs, headers, timeouts, and
response bodies.</p>

<p><b>Critical:</b> always set a timeout. The default is <code>None</code>
(block forever) — the same footgun as Go's default <code>http.Client</code>.</p>

<p>This demo uses a <b>mock handler</b> so it runs fully offline — no network
calls, no flaky CI.</p>
""",
            code="""import json
import urllib.error
import urllib.request
from io import BytesIO
from typing import Any


class MockHTTPHandler(urllib.request.BaseHandler):
    # Offline stand-in for a remote API — pattern for unit tests.

    def http_open(self, req: urllib.request.Request) -> Any:
        url = req.full_url
        if url.endswith("/users/1"):
            body = json.dumps({"id": 1, "name": "Alice"}).encode()
            return urllib.request.addinfourl(
                BytesIO(body),
                {"Content-Type": "application/json"},
                url,
                200,
            )
        raise urllib.error.HTTPError(url, 404, "Not Found", {}, None)


def main() -> None:
    # OpenerDirector with ONLY our mock — skips default HTTPHandler (real network).
    opener = urllib.request.OpenerDirector()
    opener.add_handler(MockHTTPHandler())

    req = urllib.request.Request(
        "http://api.example.com/users/1",
        method="GET",
        headers={"Authorization": "Bearer demo", "Accept": "application/json"},
    )

    # timeout= is seconds — ALWAYS set it in production code.
    with opener.open(req, timeout=5) as res:
        user = json.loads(res.read())
        print(f"status={res.status} user={user}")

    # POST with a JSON body.
    post_data = json.dumps({"name": "Bob"}).encode()
    post_req = urllib.request.Request(
        "http://api.example.com/users",
        data=post_data,
        method="POST",
        headers={"Content-Type": "application/json"},
    )

    # In real code: opener.open(post_req, timeout=5)
    print(f"\\nPOST payload ready: {post_data.decode()}")
    print("Reuse one opener/client across requests — connection pooling matters.")


if __name__ == "__main__":
    main()
""",
            notes=[
                "urllib.request.urlopen(url, timeout=5) — the single most important argument.",
                "Always read the response body (res.read()) and treat HTTP 4xx/5xx as errors.",
                "For real APIs: use httpx (sync+async) or requests; urllib is fine for scripts.",
                "MockHTTPHandler pattern works great in tests — no httpbin.org dependency.",
            ],
        ),
        Lesson(
            id="async-http-intro",
            category="Web Development",
            title="Async HTTP Patterns with asyncio",
            description="""
<p>Node taught the world that I/O-bound servers should not block threads.
Python's answer is <code>asyncio</code> + <code>async</code>/<code>await</code>
(3.5+), now the foundation of <b>FastAPI</b>, <b>aiohttp</b>, and
<b>httpx</b>.</p>

<p>The stdlib has no high-level async HTTP client — production code uses
<code>httpx.AsyncClient</code> or <code>aiohttp</code>. But the <b>patterns</b>
are identical, and you can practice them offline with mock coroutines and
<code>asyncio.gather</code>.</p>

<table style="width:100%;border-collapse:collapse;margin-top:8px">
<tr style="background:#1d2230;text-align:left">
  <th style="padding:6px">JavaScript</th><th>Python asyncio</th>
</tr>
<tr><td style="padding:6px;border-top:1px solid #2a3040"><code>async function</code></td>
<td style="border-top:1px solid #2a3040"><code>async def</code></td></tr>
<tr><td style="padding:6px;border-top:1px solid #2a3040"><code>await fetch(url)</code></td>
<td style="border-top:1px solid #2a3040"><code>await client.get(url)</code> (httpx/aiohttp)</td></tr>
<tr><td style="padding:6px;border-top:1px solid #2a3040"><code>Promise.all([...])</code></td>
<td style="border-top:1px solid #2a3040"><code>await asyncio.gather(...)</code></td></tr>
<tr><td style="padding:6px;border-top:1px solid #2a3040"><code>setTimeout(fn, ms)</code></td>
<td style="border-top:1px solid #2a3040"><code>await asyncio.sleep(seconds)</code></td></tr>
</table>
""",
            code="""import asyncio
import time
from dataclasses import dataclass


@dataclass
class Response:
    url: str
    status: int
    body: dict


# Mock async HTTP — same shape as httpx.AsyncClient.get().
async def fetch(url: str, *, delay: float = 0.05) -> Response:
    await asyncio.sleep(delay)  # simulates network latency
    return Response(url=url, status=200, body={"url": url, "ok": True})


async def fetch_all(urls: list[str]) -> list[Response]:
    # Concurrent I/O — like Promise.all. Failures cancel siblings unless
    # you use return_exceptions=True.
    return list(await asyncio.gather(*(fetch(u) for u in urls)))


async def fetch_with_timeout(url: str, timeout: float) -> Response:
    try:
        return await asyncio.wait_for(fetch(url, delay=0.2), timeout=timeout)
    except asyncio.TimeoutError:
        return Response(url=url, status=408, body={"error": "timeout"})


async def main_async() -> None:
    urls = [f"https://api.example.com/items/{i}" for i in range(5)]

    start = time.perf_counter()
    results = await fetch_all(urls)
    elapsed = time.perf_counter() - start

    print(f"fetched {len(results)} urls concurrently in {elapsed:.3f}s")
    for r in results:
        print(f"  {r.status} {r.url}")

    slow = await fetch_with_timeout("https://api.example.com/slow", timeout=0.1)
    print(f"\\ntimeout demo: {slow.status} {slow.body}")


def main() -> None:
    # asyncio.run() creates the event loop, runs the coroutine, closes cleanly.
    asyncio.run(main_async())

    print("\\nIn FastAPI:")
    print("  @app.get('/items/{id}')")
    print("  async def get_item(id: int):")
    print("      async with httpx.AsyncClient(timeout=5) as client:")
    print("          r = await client.get(f'.../{id}')")
    print("      return r.json()")


if __name__ == "__main__":
    main()
""",
            notes=[
                "asyncio.run() is the entry point — one loop per process, created and destroyed cleanly.",
                "asyncio.gather runs coroutines concurrently; use return_exceptions=True for partial failure.",
                "asyncio.wait_for(coro, timeout=) is your client-side deadline — always set one.",
                "Don't mix blocking I/O (requests.get) inside async def — it stalls the entire event loop.",
            ],
        ),
        Lesson(
            id="production-http",
            category="Web Development",
            title="Production HTTP Server Patterns",
            description="""
<p>A "Hello, World" <code>HTTPServer</code> is five lines. A <b>production</b>
server adds four things every senior engineer knows to configure:</p>

<ol>
  <li><b>Timeouts</b> — <code>server.socket.settimeout()</code> and client-side
  <code>timeout=</code>. Unlimited waits are how you DoS yourself.</li>
  <li><b>Graceful shutdown</b> — catch <code>SIGINT</code>/<code>SIGTERM</code>,
  stop accepting new connections, drain in-flight requests, then exit.</li>
  <li><b>Health endpoints</b> — <code>/healthz</code> and <code>/readyz</code>
  for load balancers; keep them cheap and outside auth middleware.</li>
  <li><b>Structured logging</b> — pipe request logs through the
  <code>logging</code> module, not <code>print()</code>.</li>
</ol>

<p>This is the canonical template interviewers expect — shown here as
annotated code. It does <b>not</b> bind a port when run; it prints the
production checklist instead.</p>

<p>In practice, deploy with <b>uvicorn</b> + <b>gunicorn</b> (FastAPI/Starlette)
or <b>gunicorn</b> + <b>gevent</b> (Flask/Django) — they handle workers,
graceful reload, and signal handling for you.</p>
""",
            code="""import signal
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        if self.path == "/healthz":
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"ok")
            return
        if self.path == "/readyz":
            # Readiness: check DB/Redis here. Keep it fast; LB calls this often.
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"ready")
            return
        self.send_response(404)
        self.end_headers()

    def log_message(self, fmt: str, *args) -> None:
        pass


def build_production_server(host: str = "0.0.0.0", port: int = 8080) -> ThreadingHTTPServer:
    server = ThreadingHTTPServer((host, port), HealthHandler)

    # --- TIMEOUTS ---
    # socket timeout applies to accepted connections. Without this, slow
    # clients can tie up worker threads indefinitely (Slowloris-style DoS).
    server.socket.settimeout(30.0)  # seconds; tune per workload

    # For the listening socket itself (Python 3.10+):
    if hasattr(server, "timeout"):
        server.timeout = 1.0  # lets serve_forever() wake periodically for shutdown checks

    server.allow_reuse_address = True  # SO_REUSEADDR — faster restarts in dev
    return server


def graceful_shutdown(server: ThreadingHTTPServer, *, drain_seconds: float = 30.0) -> None:
    # Stop accepting new connections; wait for in-flight requests to finish.
    # server.shutdown() is thread-safe — call it from the signal handler thread.
    # It unblocks serve_forever() so the main thread can join and exit.
    server.shutdown()
    server.server_close()
    # In production: log "shutting down", wait up to drain_seconds for threads.


def install_signal_handlers(server: ThreadingHTTPServer) -> None:
    def on_signal(signum: int, _frame: object) -> None:
        # SIGINT  = Ctrl-C (local dev)
        # SIGTERM = what Kubernetes/Docker sends before killing the pod
        name = signal.Signals(signum).name
        print(f"received {name} — initiating graceful shutdown...")
        threading.Thread(target=graceful_shutdown, args=(server,), daemon=True).start()

    signal.signal(signal.SIGINT, on_signal)
    signal.signal(signal.SIGTERM, on_signal)


def main() -> None:
    # --- PRODUCTION CHECKLIST (no port bound in this demo) ---
    checklist = [
        "timeouts: server.socket.settimeout(30) + client timeout= on every outbound call",
        "graceful shutdown: SIGINT/SIGTERM -> server.shutdown() -> server.server_close()",
        "health: GET /healthz (liveness), GET /readyz (readiness with dependency checks)",
        "logging: logging.getLogger('access') instead of BaseHTTPRequestHandler.log_message",
        "process model: gunicorn -w 4 -k uvicorn.workers.UvicornWorker app:app (FastAPI)",
    ]

    print("Production HTTP server checklist:\\n")
    for i, item in enumerate(checklist, 1):
        print(f"  {i}. {item}")

    # Show the wiring without starting serve_forever() — that would block.
    server = build_production_server(host="127.0.0.1", port=0)
    host, port = server.server_address
    install_signal_handlers(server)
    print(f"\\nServer configured on {host}:{port} (not started — demo only)")
    server.server_close()


if __name__ == "__main__":
    main()
""",
            notes=[
                "ThreadingHTTPServer spawns a thread per request — fine for moderate load; use async for high concurrency.",
                "server.shutdown() + server.server_close() is the stdlib graceful shutdown pair.",
                "Kubernetes sends SIGTERM, waits terminationGracePeriodSeconds, then SIGKILL — finish within that window.",
                "For real apps: let gunicorn/uvicorn manage workers and signals; write the checklist into your Dockerfile.",
            ],
        ),
    ]
