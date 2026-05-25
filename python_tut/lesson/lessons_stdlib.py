from python_tut.lesson.lesson import Lesson


def lessons() -> list[Lesson]:
    """Standard library: pathlib, json, datetime, logging, itertools."""
    return [
        Lesson(
            id="pathlib",
            category="Standard Library",
            title="pathlib: Object-Oriented Paths",
            description="""
<p>Coming from Node's <code>path</code> module? <code>pathlib</code> is the
modern replacement for <code>os.path</code> — paths are <b>objects</b>, not
strings you keep joining with <code>/</code>.</p>

<p>Key mental model: a <code>Path</code> is immutable. Methods like
<code>/</code>, <code>.parent</code>, and <code>.with_suffix()</code> return
<b>new</b> paths. No accidental mutation.</p>

<ul>
  <li><code>Path("src") / "main.py"</code> — cross-platform join (like <code>path.join</code>).</li>
  <li><code>.read_text()</code> / <code>.write_text()</code> — one-liner file I/O.</li>
  <li><code>.glob("**/*.py")</code> — recursive pattern matching.</li>
  <li><code>.resolve()</code> — absolute, symlink-resolved path.</li>
</ul>
""",
            code="""from pathlib import Path
import tempfile

def main() -> None:
    # Create a temp directory tree — no hard-coded paths.
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        src = root / "src" / "app"
        src.mkdir(parents=True)

        main_py = src / "main.py"
        main_py.write_text('print("hello from pathlib")\\n', encoding="utf-8")

        # Read it back.
        print(f"exists: {main_py.exists()}")
        print(f"suffix: {main_py.suffix!r}")
        print(f"stem:   {main_py.stem!r}")
        print(f"content:\\n{main_py.read_text(encoding='utf-8')}", end="")

        # Walk the tree.
        print("\\nfiles under root:")
        for p in sorted(root.rglob("*.py")):
            print(f"  {p.relative_to(root)}")

        # Pure path ops — no disk access.
        cfg = Path("/etc/app/config.yaml")
        print(f"\\nparent: {cfg.parent}")
        print(f"with .json suffix: {cfg.with_suffix('.json')}")


if __name__ == "__main__":
    main()
""",
            notes=[
                "Prefer Path over os.path for new code — it's clearer and cross-platform by default.",
                "Path.read_text(encoding='utf-8') — always specify encoding; the default is locale-dependent.",
                "Use .resolve() before comparing paths; two relative paths can look different but point to the same file.",
                "Path.home(), Path.cwd(), Path(__file__).parent are the three you'll reach for constantly.",
            ],
        ),
        Lesson(
            id="json",
            category="Standard Library",
            title="json: Serialize & Deserialize",
            description="""
<p>Python's <code>json</code> module maps directly to what you know from
<code>JSON.parse</code> / <code>JSON.stringify</code> — with one twist:
everything becomes Python's native types (<code>dict</code>, <code>list</code>,
<code>str</code>, <code>int</code>, <code>float</code>, <code>bool</code>,
<code>None</code>).</p>

<p>For typed APIs, decode into a <code>dict</code> and validate (or reach for
<code>dataclasses</code> / Pydantic in production). The stdlib gives you
<code>json.loads</code>/<code>dumps</code> for strings and
<code>load</code>/<code>dump</code> for file-like objects.</p>

<table style="width:100%;border-collapse:collapse;margin-top:8px">
<tr style="background:#1d2230;text-align:left">
  <th style="padding:6px">JS</th><th>Python</th>
</tr>
<tr><td style="padding:6px;border-top:1px solid #2a3040"><code>JSON.stringify(obj, null, 2)</code></td>
<td style="border-top:1px solid #2a3040"><code>json.dumps(obj, indent=2)</code></td></tr>
<tr><td style="padding:6px;border-top:1px solid #2a3040"><code>JSON.parse(str)</code></td>
<td style="border-top:1px solid #2a3040"><code>json.loads(str)</code></td></tr>
<tr><td style="padding:6px;border-top:1px solid #2a3040"><code>undefined</code> omitted</td>
<td style="border-top:1px solid #2a3040"><code>None</code> → <code>null</code>; use a custom <code>default</code> hook for datetimes</td></tr>
</table>
""",
            code="""import json
from dataclasses import asdict, dataclass
from datetime import datetime, timezone


@dataclass
class User:
    id: int
    name: str
    email: str | None = None  # omitted from JSON when None if you filter


def main() -> None:
    alice = User(id=1, name="Alice")
    payload = json.dumps(asdict(alice), indent=2)
    print("encoded:")
    print(payload)

    # Decode into a dict — the universal JSON container.
    raw = '{"id": 2, "name": "Bob", "email": "bob@example.com"}'
    data: dict = json.loads(raw)
    bob = User(**data)
    print(f"\\ndecoded: {bob}")

    # Custom types need an explicit serializer.
    def default(obj: object) -> str:
        if isinstance(obj, datetime):
            return obj.isoformat()
        raise TypeError(f"not serializable: {type(obj)!r}")

    event = {"at": datetime.now(timezone.utc), "action": "login"}
    print("\\nwith datetime:")
    print(json.dumps(event, default=default))

    # Streaming: json.load/dump work on any file-like object.
    from io import StringIO

    buf = StringIO()
    json.dump({"items": [1, 2, 3]}, buf)
    print(f"\\nstreamed: {buf.getvalue()}")


if __name__ == "__main__":
    main()
""",
            notes=[
                "json.loads returns dict/list/scalars — never a custom class unless you build that layer.",
                "Use json.load(f) for HTTP bodies and large files; avoid reading everything into a string first.",
                "Decimal, datetime, UUID, and bytes are NOT JSON-serializable by default — provide a default= hook.",
                "For API boundaries in production, pair json with schema validation (Pydantic is the modern default).",
            ],
        ),
        Lesson(
            id="datetime",
            category="Standard Library",
            title="datetime: Timezones & Timestamps",
            description="""
<p>JavaScript's <code>Date</code> is a notorious footgun. Python splits concerns
across <code>datetime</code>, <code>time</code>, and <code>zoneinfo</code> (3.9+)
— more verbose, but <b>explicit about timezones</b>.</p>

<p>Golden rules for backend code:</p>
<ol>
  <li>Store and transmit <b>UTC</b> (<code>datetime.now(timezone.utc)</code>).</li>
  <li>Convert to local time <b>only at the UI boundary</b>.</li>
  <li>Never use naive datetimes (no <code>tzinfo</code>) for anything that crosses systems.</li>
  <li>Use <code>timedelta</code> for durations; don't roll your own second math.</li>
</ol>

<p><code>zoneinfo.ZoneInfo</code> replaced the old <code>pytz</code> dependency —
it's in the stdlib now.</p>
""",
            code="""from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo


def main() -> None:
    # Always timezone-aware in server code.
    now_utc = datetime.now(timezone.utc)
    print(f"UTC now:     {now_utc.isoformat()}")

    # Parse ISO-8601 — the wire format (like Date.toISOString()).
    parsed = datetime.fromisoformat("2025-05-24T14:30:00+00:00")
    print(f"parsed:      {parsed}")

    # Convert for display.
    pacific = parsed.astimezone(ZoneInfo("America/Los_Angeles"))
    print(f"Pacific:     {pacific.strftime('%Y-%m-%d %H:%M %Z')}")

    # Durations — timedelta is the right abstraction.
    ttl = timedelta(hours=24, minutes=30)
    expires = now_utc + ttl
    print(f"\\nexpires in:  {ttl}")
    print(f"expires at:  {expires.isoformat()}")

    # Monotonic clock for measuring elapsed time (immune to NTP jumps).
    import time

    start = time.perf_counter()
    time.sleep(0.05)
    elapsed = time.perf_counter() - start
    print(f"\\nslept ~{elapsed * 1000:.1f}ms (perf_counter)")

    # Unix timestamp — seconds since epoch (float in Python 3).
    ts = now_utc.timestamp()
    back = datetime.fromtimestamp(ts, tz=timezone.utc)
    print(f"timestamp:   {ts:.3f}")
    print(f"round-trip:  {back.isoformat()}")


if __name__ == "__main__":
    main()
""",
            notes=[
                "datetime.now() without tz= is naive — fine for local scripts, wrong for APIs.",
                "Use time.perf_counter() for benchmarks; time.time() / datetime.now() for wall-clock timestamps.",
                "strftime format codes differ from strftime in C/JS — check the docs when formatting.",
                "For 'human readable' deltas, timedelta.total_seconds() is your friend.",
            ],
        ),
        Lesson(
            id="logging",
            category="Standard Library",
            title="logging: Structured, Leveled Output",
            description="""
<p>Python's <code>logging</code> module is the stdlib answer to
<code>pino</code>/<code>winston</code>. Unlike bare <code>print()</code>, it gives
you levels, handlers, formatters, and logger hierarchies — the infrastructure
every production service needs.</p>

<p>Coming from TypeScript? Think of it as:</p>
<ul>
  <li><code>logging.getLogger(__name__)</code> — module-scoped logger (like a child logger).</li>
  <li><code>logger.info("msg", extra={...})</code> — structured context via <code>extra</code>.</li>
  <li><code>logging.basicConfig</code> — one-time setup (dev convenience; apps configure handlers explicitly).</li>
</ul>

<p>For JSON logs in production, teams often use <code>python-json-logger</code>
or structlog — but the stdlib module is what everything builds on.</p>
""",
            code="""import logging
import sys


def setup_logging() -> None:
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(
        logging.Formatter(
            fmt="%(asctime)s %(levelname)-8s [%(name)s] %(message)s",
            datefmt="%Y-%m-%dT%H:%M:%S",
        )
    )
    root = logging.getLogger()
    root.handlers.clear()
    root.addHandler(handler)
    root.setLevel(logging.DEBUG)


def do_work() -> None:
    raise RuntimeError("kaboom")


def main() -> None:
    setup_logging()
    log = logging.getLogger(__name__)

    log.debug("verbose detail — hidden if level=INFO")
    log.info("server started", extra={"addr": ":8080", "pid": 12345})

    # Child logger with persistent context (like pino.child()).
    req_log = logging.LoggerAdapter(log, {"req_id": "abc-123", "user": "alice"})
    req_log.info("incoming request", extra={"path": "/api/users"})
    req_log.warning("slow query", extra={"ms": 542})

    try:
        do_work()
    except RuntimeError as err:
        log.exception("work failed")  # logs stack trace at ERROR level
        log.error("work failed (no traceback)", exc_info=False)

    # Named loggers form a hierarchy: app.api.auth → app.api → app → root.
    auth_log = logging.getLogger("app.api.auth")
    auth_log.info("token validated")


if __name__ == "__main__":
    main()
""",
            notes=[
                "Never call basicConfig() in library code — only the application entrypoint configures logging.",
                "Use logger.exception() inside except blocks; it captures the traceback automatically.",
                "Logger names mirror module paths (__name__) so you can tune verbosity per package.",
                "In production: set level via env var, ship JSON to stdout, let your platform aggregate.",
            ],
        ),
        Lesson(
            id="itertools-functools",
            category="Standard Library",
            title="itertools & functools: Functional Primitives",
            description="""
<p>Two modules that reward senior engineers who've internalized
<code>Array.map/filter/reduce</code> and lodash — but lazily, without
allocating intermediate lists.</p>

<h3>itertools — lazy iterators</h3>
<ul>
  <li><code>chain</code>, <code>islice</code>, <code>groupby</code> — compose pipelines.</li>
  <li><code>combinations</code>, <code>permutations</code>, <code>product</code> — combinatorics.</li>
  <li><code>cycle</code>, <code>repeat</code>, <code>count</code> — infinite streams (use with <code>islice</code>!).</li>
</ul>

<h3>functools — function utilities</h3>
<ul>
  <li><code>@lru_cache</code> — memoization (like a Map keyed by args).</li>
  <li><code>partial</code> — bind arguments (like <code>fn.bind(null, x)</code>).</li>
  <li><code>reduce</code> — fold/reduce over an iterable.</li>
  <li><code>cached_property</code> — compute-once attribute (3.8+).</li>
</ul>

<p>These are the building blocks behind pandas, SQLAlchemy, and most Python
framework internals.</p>
""",
            code="""from functools import cached_property, lru_cache, partial, reduce
from itertools import chain, groupby, islice
from operator import itemgetter


@lru_cache(maxsize=None)
def fib(n: int) -> int:
    if n < 2:
        return n
    return fib(n - 1) + fib(n - 2)


def main() -> None:
    # Lazy pipeline — no intermediate lists until you consume.
    nums = range(1, 20)
    pipeline = islice(
        (x * x for x in nums if x % 2 == 0),
        5,
    )
    print("first 5 even squares:", list(pipeline))

    # chain flattens iterables (like flatMap without the map).
    merged = list(chain([1, 2], [3, 4], [5]))
    print(f"chained: {merged}")

    # groupby requires sorted input for stable groups.
    users = [
        {"dept": "eng", "name": "Alice"},
        {"dept": "eng", "name": "Bob"},
        {"dept": "sales", "name": "Carol"},
    ]
    users.sort(key=itemgetter("dept"))
    print("\\ngrouped by dept:")
    for dept, group in groupby(users, key=itemgetter("dept")):
        names = [u["name"] for u in group]
        print(f"  {dept}: {names}")

    # Memoization — fib(35) without cache is painfully slow.
    print(f"\\nfib(35) = {fib(35)}  (cache info: {fib.cache_info()})")

    # partial — pre-fill arguments.
    def greet(greeting: str, name: str) -> str:
        return f"{greeting}, {name}!"

    say_hi = partial(greet, "Hello")
    print(say_hi("World"))

    # reduce — explicit fold.
    total = reduce(lambda acc, x: acc + x, [1, 2, 3, 4], 0)
    print(f"sum via reduce: {total}")

    # cached_property — compute once per instance.
    class Stats:
        def __init__(self, data: list[int]) -> None:
            self.data = data

        @cached_property
        def mean(self) -> float:
            print("  (computing mean...)")
            return sum(self.data) / len(self.data)

    s = Stats([10, 20, 30])
    print(f"\\nmean={s.mean}, mean again={s.mean}")  # second access is free


if __name__ == "__main__":
    main()
""",
            notes=[
                "itertools is lazy — great for large datasets; materialize with list() only when needed.",
                "groupby only groups *consecutive* equal keys; sort first or use collections.defaultdict.",
                "lru_cache keys must be hashable — don't cache functions that take mutable dicts/lists.",
                "cached_property replaces the manual 'if not hasattr' pattern for expensive computed attrs.",
            ],
        ),
    ]
