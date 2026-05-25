from python_tut.lesson.lesson import Lesson


def lessons() -> list[Lesson]:
    """Ecosystem: framework landscape and Python strengths."""
    return [
        Lesson(
            id="frameworks-landscape",
            category="Ecosystem",
            title="Frameworks: FastAPI, Flask, Django",
            description="""
<p>Python's web ecosystem is mature and opinionated. Unlike Go — where
<code>net/http</code> is often enough — Python teams almost always pick a
framework. Here's the landscape for a senior TS engineer:</p>

<table style="width:100%;border-collapse:collapse;margin-top:8px">
<tr style="background:#1d2230;text-align:left">
  <th style="padding:6px">Framework</th><th>Best for</th><th>TS analog</th>
</tr>
<tr><td style="padding:6px;border-top:1px solid #2a3040"><b>FastAPI</b></td>
<td style="border-top:1px solid #2a3040">Modern JSON APIs, async, OpenAPI</td>
<td style="border-top:1px solid #2a3040">tRPC + Zod + auto Swagger — the 2020s default for new APIs</td></tr>
<tr><td style="padding:6px;border-top:1px solid #2a3040"><b>Flask</b></td>
<td style="border-top:1px solid #2a3040">Small services, microservices, learning</td>
<td style="border-top:1px solid #2a3040">Express — minimal, you bring the structure</td></tr>
<tr><td style="padding:6px;border-top:1px solid #2a3040"><b>Django</b></td>
<td style="border-top:1px solid #2a3040">Full-stack apps, admin panels, ORM included</td>
<td style="border-top:1px solid #2a3040">Rails / NestJS with batteries included</td></tr>
<tr><td style="padding:6px;border-top:1px solid #2a3040"><b>Starlette</b></td>
<td style="border-top:1px solid #2a3040">ASGI primitives (FastAPI builds on this)</td>
<td style="border-top:1px solid #2a3040">Connect middleware layer under Express</td></tr>
<tr><td style="padding:6px;border-top:1px solid #2a3040"><b>Litestar</b></td>
<td style="border-top:1px solid #2a3040">Typed async APIs (FastAPI alternative)</td>
<td style="border-top:1px solid #2a3040">Fastify-style performance focus</td></tr>
</table>

<h3>Other libraries you'll meet</h3>
<ul>
  <li><b>SQLAlchemy 2.0</b> / <b>SQLModel</b> — ORM and query builder (Prisma/Drizzle territory).</li>
  <li><b>Pydantic</b> — runtime validation + serialization (Zod/io-ts).</li>
  <li><b>httpx</b> / <b>aiohttp</b> — async HTTP clients (axios/fetch wrappers).</li>
  <li><b>Celery</b> / <b>arq</b> / <b>Dramatiq</b> — background job queues (BullMQ).</li>
  <li><b>pytest</b> — testing (Jest/Vitest).</li>
  <li><b>uvicorn</b> + <b>gunicorn</b> — ASGI/WSGI process managers (PM2 for Python).</li>
  <li><b>Poetry</b> / <b>uv</b> — dependency management (npm/pnpm).</li>
</ul>

<p>The code below uses only the stdlib to recreate a FastAPI-style JSON
handler — to show how thin most frameworks really are.</p>
""",
            code="""import json
from dataclasses import asdict, dataclass
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Callable
import threading
import urllib.request


@dataclass
class User:
    id: int
    name: str


# Route table: path -> handler returning (status, body_dict).
Routes = dict[str, Callable[[], tuple[int, dict]]]


class AppHandler(BaseHTTPRequestHandler):
    routes: Routes = {}

    def do_GET(self) -> None:
        handler = self.routes.get(self.path)
        if handler is None:
            self._json(404, {"error": "not found"})
            return
        status, body = handler()
        self._json(status, body)

    def _json(self, status: int, body: dict) -> None:
        payload = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, fmt: str, *args) -> None:
        pass


def create_app() -> Routes:
    db = {1: User(1, "Alice")}

    def get_me() -> tuple[int, dict]:
        return 200, asdict(db[1])

    return {"/me": get_me}


def main() -> None:
    AppHandler.routes = create_app()

    server = HTTPServer(("127.0.0.1", 0), AppHandler)
    host, port = server.server_address
    base = f"http://{host}:{port}"

    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    try:
        with urllib.request.urlopen(f"{base}/me", timeout=2) as res:
            body = json.loads(res.read())
            print(f"status={res.status} body={body}")
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)

    print("\\nFastAPI equivalent:")
    print("  @app.get('/me')")
    print("  def me() -> User: ...")


if __name__ == "__main__":
    main()
""",
            notes=[
                "For new APIs in 2026: FastAPI + Pydantic + SQLAlchemy/SQLModel + pytest is the default stack.",
                "Flask is still everywhere — great for small services, but add structure (blueprints, app factory).",
                "Django when you need admin, auth, migrations, and templates in one box.",
                "Most frameworks are routing + request parsing + middleware on top of WSGI/ASGI.",
            ],
        ),
        Lesson(
            id="python-strengths",
            category="Ecosystem",
            title="What Python Is Great At",
            description="""
<p>Python's sweet spot is <b>developer velocity</b> on problems where runtime
performance is good enough and ecosystem breadth matters more than
microsecond latency.</p>

<h3>Where Python shines</h3>
<ul>
  <li><b>APIs & web backends</b> — FastAPI/Django ship features fast; huge library ecosystem.</li>
  <li><b>Data engineering & ETL</b> — pandas, Polars, Apache Airflow, dbt Python models.</li>
  <li><b>ML / AI / LLM apps</b> — PyTorch, Hugging Face, LangChain; the default language for AI.</li>
  <li><b>Automation & scripting</b> — glue code, DevOps scripts, CI pipelines, one-off tools.</li>
  <li><b>Scientific computing</b> — NumPy, SciPy, Jupyter — still unmatched for exploratory work.</li>
  <li><b>CLI tools</b> — Click, Typer, Rich; slower than Go binaries but vastly faster to write.</li>
</ul>

<h3>Where Python is okay but not the best</h3>
<ul>
  <li><b>CPU-bound parallelism</b> — the GIL limits threads; use multiprocessing, Rust extensions, or another language.</li>
  <li><b>Ultra-low-latency services</b> — Go/Rust beat Python on tail latency and memory; Python wins on time-to-ship.</li>
  <li><b>Mobile / frontend</b> — not the target; use TypeScript.</li>
  <li><b>Hard real-time / embedded</b> — no GC guarantees; use C/Rust.</li>
</ul>

<h3>Recommended next steps</h3>
<ol>
  <li>Build a small JSON CRUD API with FastAPI + SQLite (stdlib <code>sqlite3</code> is fine to start).</li>
  <li>Add Pydantic models and pytest tests — this is the modern Python API baseline.</li>
  <li>Read the <a href="https://docs.python.org/3/tutorial/" target="_blank">official tutorial</a> sections you skipped.</li>
  <li>Skim <a href="https://docs.python.org/3/library/" target="_blank">library index</a> — know what's already in the box.</li>
  <li>Pick one production codebase (FastAPI, Django, or a data pipeline) and read it end-to-end.</li>
</ol>
""",
            code="""from dataclasses import dataclass


@dataclass
class Todo:
    id: int
    title: str
    done: bool = False


def main() -> None:
    # A self-contained "next step" challenge: build the smallest TODO API.
    store: dict[int, Todo] = {
        1: Todo(1, "Read FastAPI docs"),
        2: Todo(2, "Add Pydantic validation"),
        3: Todo(3, "Write pytest tests"),
    }

    print("TODO store (in-memory):")
    for todo in store.values():
        mark = "x" if todo.done else " "
        print(f"  [{mark}] #{todo.id} {todo.title}")

    print("\\nYour mission:")
    print("  1. Expose this as GET/POST /todos with FastAPI")
    print("  2. Validate input with Pydantic")
    print("  3. Swap dict for sqlite3 or SQLAlchemy")
    print("  4. Deploy behind uvicorn + gunicorn")


if __name__ == "__main__":
    main()
""",
            notes=[
                "Pick ONE small project and finish it — Python rewards shipped code over perfect architecture.",
                "The GIL is real but irrelevant for I/O-bound web services; profile before optimizing.",
                "Type hints + mypy/pyright catch bugs early — treat them like TypeScript strict mode.",
                "Join Python Discord, r/Python, and follow PyCon talks for idioms you won't get from docs alone.",
            ],
        ),
    ]
