from python_tut.lesson.lesson import Lesson


def lessons() -> list[Lesson]:
    """Errors: try/except, custom exceptions, context managers, design."""
    return [
        Lesson(
            id="try-except",
            category="Errors",
            title="try / except / else / finally",
            description="""<p>
  Python uses <b>exceptions</b> for recoverable runtime failures — the closest
  analogue to TypeScript's <code>try/catch</code>. Unlike TS, Python has no
  checked exceptions: any function may raise, and the type checker does not
  force you to handle them.
</p>
<ul>
  <li><code>try</code> — run code that might fail</li>
  <li><code>except ExceptionType as e</code> — handle a specific failure (or base class)</li>
  <li><code>else</code> — runs only if <b>no</b> exception was raised in <code>try</code></li>
  <li><code>finally</code> — always runs (cleanup), whether or not an exception occurred</li>
</ul>

<h3>Exception hierarchy</h3>
<p>
  Nearly all user-facing errors inherit from <code>Exception</code>.
  <code>BaseException</code> covers system exits and keyboard interrupts — avoid
  catching it in application code. Common built-ins you'll see daily:
</p>
<ul>
  <li><code>ValueError</code>, <code>TypeError</code> — bad input / wrong type</li>
  <li><code>KeyError</code>, <code>IndexError</code> — missing dict key / list index</li>
  <li><code>FileNotFoundError</code>, <code>PermissionError</code> — I/O failures</li>
</ul>

<h3>Best practices (senior habits)</h3>
<ul>
  <li>Catch the <b>narrowest</b> exception you can handle — not bare <code>except:</code></li>
  <li>Use <code>raise</code> to re-raise after logging; use <code>raise ... from e</code>
      to preserve the chain (like <code>cause</code> in JS)</li>
  <li><code>else</code> keeps success-path logic out of the <code>try</code> block,
      so exceptions in <code>else</code> are not accidentally swallowed</li>
</ul>""",
            code="""from __future__ import annotations


def parse_port(raw: str) -> int:
    try:
        port = int(raw.strip())
    except ValueError as exc:
        raise ValueError(f"invalid port {raw!r}") from exc
    else:
        # Runs only when int() succeeded — keeps validation separate from parsing
        if not 1 <= port <= 65535:
            raise ValueError(f"port out of range: {port}")
        return port


def safe_divide(a: float, b: float) -> float | None:
    try:
        return a / b
    except ZeroDivisionError:
        return None  # recoverable — caller decides what None means


def read_config(path: str) -> dict[str, str]:
    lines: list[str] = []
    try:
        with open(path, encoding="utf-8") as f:
            lines = f.readlines()
    except FileNotFoundError:
        print(f"config missing, using defaults: {path}")
        return {"timeout": "30"}
    else:
        print(f"loaded {len(lines)} lines from {path}")
    finally:
        print("read_config finished (finally always runs)")

    return {"timeout": "30", "lines": str(len(lines))}


def main() -> None:
    print("parse_port('8080') =", parse_port("8080"))
    print("safe_divide(10, 0) =", safe_divide(10, 0))
    print("safe_divide(10, 2) =", safe_divide(10, 2))

    try:
        parse_port("99999")
    except ValueError as e:
        print("validation error:", e)

    cfg = read_config("/tmp/does-not-exist-python-tut.conf")
    print("config:", cfg)


if __name__ == "__main__":
    main()
""",
            notes=[
                "Catch specific exceptions (ValueError, KeyError) — bare except: hides bugs and catches KeyboardInterrupt.",
                "else runs only when try succeeded; finally always runs — use finally for cleanup (close handles, release locks).",
                "raise ... from exc preserves __cause__ for debugging — essential when wrapping low-level errors.",
                "Unlike TS, Python has no Result<T,E> in the stdlib — exceptions are the idiomatic error channel for most libraries.",
                "EAFP (Easier to Ask Forgiveness than Permission) — try the operation, catch the failure — is idiomatic Python.",
            ],
        ),
        Lesson(
            id="custom-exceptions",
            category="Errors",
            title="Custom Exception Classes",
            description="""<p>
  Library and service code should define a <b>typed exception hierarchy</b> so
  callers can catch precisely what they can recover from — similar to defining
  custom <code>Error</code> subclasses in TypeScript, but without a compiler
  enforcing that callers handle them.
</p>

<h3>Minimal pattern</h3>
<pre><code>class AppError(Exception):
    \"\"\"Base for all errors raised by this package.\"\"\"

class ValidationError(AppError):
    def __init__(self, field: str, message: str) -&gt; None:
        self.field = field
        super().__init__(message)
</code></pre>

<h3>What to implement</h3>
<ul>
  <li>A single <code>AppError</code> (or <code>DomainError</code>) base class —
      callers can <code>except AppError</code> as a catch-all for your package</li>
  <li>Specific subclasses per failure mode (<code>NotFoundError</code>,
      <code>AuthError</code>, <code>ConflictError</code>)</li>
  <li>Extra attributes on the exception (<code>.field</code>, <code>.status_code</code>)
      so handlers can branch without parsing strings</li>
  <li><code>__str__</code> or <code>__repr__</code> for readable logs</li>
</ul>

<h3>Exception chaining</h3>
<p>
  When translating a low-level error into your domain error, use
  <code>raise DomainError("...") from original</code>. Python sets
  <code>__cause__</code>, which tracebacks print as "The above exception was
  the direct cause…" — invaluable in production debugging.
</p>

<h3>Popular third-party helpers (describe only)</h3>
<ul>
  <li><b>exceptiongroup</b> (stdlib 3.11+) — groups multiple exceptions (async task groups)</li>
  <li><b>werkzeug.exceptions</b> / <b>fastapi.HTTPException</b> — HTTP-aware errors in web frameworks</li>
</ul>""",
            code="""from __future__ import annotations


class AppError(Exception):
    pass  # Base error for this demo service.


class ValidationError(AppError):
    def __init__(self, field: str, message: str) -> None:
        self.field = field
        super().__init__(f"{field}: {message}")


class NotFoundError(AppError):
    def __init__(self, resource: str, identifier: str) -> None:
        self.resource = resource
        self.identifier = identifier
        super().__init__(f"{resource} {identifier!r} not found")


def parse_age(raw: str) -> int:
    try:
        age = int(raw)
    except ValueError as exc:
        raise ValidationError("age", "must be an integer") from exc
    if age < 0 or age > 150:
        raise ValidationError("age", "must be between 0 and 150")
    return age


def get_user(user_id: str) -> dict[str, str]:
    db = {"u1": {"name": "Alice", "age": "30"}}
    if user_id not in db:
        raise NotFoundError("user", user_id)
    return db[user_id]


def handle_request(user_id: str, age_raw: str) -> dict[str, object]:
    try:
        user = get_user(user_id)
        age = parse_age(age_raw)
    except ValidationError as e:
        return {"status": 400, "field": e.field, "detail": str(e)}
    except NotFoundError as e:
        return {"status": 404, "detail": str(e)}
    except AppError as e:
        return {"status": 500, "detail": str(e)}
    else:
        return {"status": 200, "user": user["name"], "age": age}


def main() -> None:
    print(handle_request("u1", "30"))
    print(handle_request("u1", "not-a-number"))
    print(handle_request("missing", "30"))

    # Demonstrate chaining in a traceback-friendly way
    try:
        parse_age("abc")
    except ValidationError as e:
        print("chained cause type:", type(e.__cause__).__name__)


if __name__ == "__main__":
    main()
""",
            notes=[
                "One base exception per package lets callers catch AppError without importing every subclass.",
                "Attach structured fields (field, status_code, resource) — never force callers to regex-parse str(exc).",
                "raise DomainError(...) from exc preserves the original failure in __cause__ for observability.",
                "Subclass Exception, not BaseException — BaseException is for SystemExit and KeyboardInterrupt.",
                "In HTTP APIs, map exception types to status codes in one middleware/handler, not scattered try/except blocks.",
            ],
        ),
        Lesson(
            id="context-managers",
            category="Errors",
            title="Context Managers (with)",
            description="""<p>
  The <code>with</code> statement guarantees setup and teardown around a block —
  Python's answer to TypeScript's <code>using</code> (explicit resource management)
  or the try/finally boilerplate you'd write around file handles and DB connections.
</p>

<h3>Protocol</h3>
<p>
  Any object with <code>__enter__</code> and <code>__exit__</code> works as a
  context manager. <code>__exit__</code> receives the exception info (if any) and
  returns <code>False</code> to propagate it, or <code>True</code> to suppress it.
</p>

<h3>stdlib examples you use daily</h3>
<ul>
  <li><code>open(...)</code> — closes the file even if read/write raises</li>
  <li><code>threading.Lock()</code> — acquire on enter, release on exit</li>
  <li><code>contextlib.suppress(...)</code> — ignore specific exceptions cleanly</li>
  <li><code>contextlib.ExitStack</code> — manage many context managers dynamically</li>
</ul>

<h3>@contextmanager decorator</h3>
<p>
  <code>contextlib.contextmanager</code> turns a generator with a single
  <code>yield</code> into a context manager — perfect for transactions, timers,
  and temporary state changes without writing a full class.
</p>

<h3>When to use</h3>
<ul>
  <li>Any resource with a paired acquire/release: files, locks, connections, temp dirs</li>
  <li>Scoped side effects: "set log level to DEBUG for this block, then restore"</li>
  <li>Guaranteed cleanup even when exceptions propagate — the whole point of <code>with</code></li>
</ul>""",
            code="""from __future__ import annotations

import os
import tempfile
import time
from contextlib import contextmanager, suppress
from dataclasses import dataclass, field


@dataclass
class Timer:
    label: str
    start: float = field(default=0.0, init=False)
    elapsed_ms: float = field(default=0.0, init=False)

    def __enter__(self) -> Timer:
        self.start = time.perf_counter()
        return self

    def __exit__(self, exc_type, exc, tb) -> bool:
        self.elapsed_ms = (time.perf_counter() - self.start) * 1000
        print(f"{self.label}: {self.elapsed_ms:.2f} ms")
        return False  # do not suppress exceptions


@contextmanager
def temp_workspace(prefix: str = "demo-"):
    # Create a temp dir, yield its path, always delete it.
    path = tempfile.mkdtemp(prefix=prefix)
    try:
        yield path
    finally:
        for name in os.listdir(path):
            os.remove(os.path.join(path, name))
        os.rmdir(path)


@contextmanager
def override_env(key: str, value: str):
    old = os.environ.get(key)
    os.environ[key] = value
    try:
        yield
    finally:
        if old is None:
            os.environ.pop(key, None)
        else:
            os.environ[key] = old


def main() -> None:
    # Built-in: file is closed even if we raise mid-block
    with tempfile.NamedTemporaryFile("w+", delete=False, encoding="utf-8") as f:
        path = f.name
        f.write("hello from context manager\\n")
    with open(path, encoding="utf-8") as f:
        print("file contents:", f.read().strip())
    os.remove(path)

    with Timer("sum loop"):
        total = sum(range(100_000))
    print("total:", total)

    with temp_workspace() as workspace:
        sample = os.path.join(workspace, "note.txt")
        with open(sample, "w", encoding="utf-8") as f:
            f.write("temporary work")
        print("wrote to", sample)
    print("workspace cleaned up:", not os.path.exists(workspace))

    with override_env("APP_MODE", "debug"):
        print("APP_MODE inside block:", os.environ.get("APP_MODE"))
    print("APP_MODE restored:", os.environ.get("APP_MODE", "(unset)"))

    # suppress: cleaner than try/except/pass for expected failures
    with suppress(FileNotFoundError):
        os.remove("/tmp/definitely-not-here-python-tut.txt")
    print("suppress demo: no crash on missing file")


if __name__ == "__main__":
    main()
""",
            notes=[
                "with guarantees __exit__ runs — use it whenever acquire/release must be paired (files, locks, connections).",
                "@contextmanager: code before yield is __enter__, finally block after yield is __exit__ cleanup.",
                "__exit__ returning True suppresses the exception — rare; only use when swallowing is intentional.",
                "contextlib.ExitStack manages a dynamic list of context managers (e.g. open N files in a loop).",
                "Compare to TS using/disposable — Python's with is mature, stdlib-wide, and works with any object implementing the protocol.",
            ],
        ),
        Lesson(
            id="error-design",
            category="Errors",
            title="Error Design: EAFP, LBYL &amp; Boundaries",
            description="""<p>
  Senior Python code is as much about <b>where</b> errors happen as <b>how</b>
  they're raised. Three frameworks help you decide:
</p>

<h3>EAFP vs LBYL</h3>
<ul>
  <li><b>EAFP</b> (Easier to Ask Forgiveness than Permission) — try the operation,
      catch the specific failure. Idiomatic Python; works well with duck typing.</li>
  <li><b>LBYL</b> (Look Before You Leap) — check preconditions first with
      <code>if</code>. Prefer when the check is cheap and the failure path is common.</li>
</ul>
<p>
  TypeScript tends toward LBYL (<code>if (!user) return</code>) because null checks
  are free. In Python, EAFP avoids TOCTOU races and reads cleanly for dict/list access.
</p>

<h3>Exceptions vs return values</h3>
<ul>
  <li><b>Exceptions</b> — unexpected or cross-cutting failures; propagate through
      layers that don't care about the detail</li>
  <li><b>Return values</b> (<code>None</code>, <code>Ok | Err</code> unions with
      typing) — expected alternate outcomes the caller must handle (<code>.get()</code>
      vs <code>dict[key]</code>)</li>
</ul>

<h3>Layer boundaries (the senior move)</h3>
<ol>
  <li><b>Domain layer</b> — raise typed domain exceptions (<code>InsufficientFunds</code>)</li>
  <li><b>Service layer</b> — catch, log with context, re-raise or wrap with <code>from</code></li>
  <li><b>HTTP/API boundary</b> — translate once to status codes + JSON; never leak stack traces</li>
</ol>

<h3>Anti-patterns to avoid</h3>
<ul>
  <li>Using exceptions for control flow in hot loops</li>
  <li>Returning <code>(value, error_string)</code> tuples without a typed wrapper — Go-style in Python gets messy fast</li>
  <li>Logging and swallowing in library code — let the application decide policy</li>
</ul>""",
            code="""from __future__ import annotations

from dataclasses import dataclass
from typing import Generic, TypeVar

T = TypeVar("T")


@dataclass(frozen=True)
class Result(Generic[T]):
    # Lightweight Result type — useful when failure is expected, not exceptional.

    value: T | None = None
    error: str | None = None

    @staticmethod
    def ok(value: T) -> Result[T]:
        return Result(value=value)

    @staticmethod
    def err(message: str) -> Result[T]:
        return Result(error=message)


# --- EAFP: idiomatic for dict access when missing key is exceptional ---
def get_required(headers: dict[str, str], name: str) -> str:
    try:
        return headers[name]
    except KeyError as exc:
        raise KeyError(f"required header missing: {name}") from exc


# --- LBYL: better when failure is common and check is cheap ---
def get_optional(headers: dict[str, str], name: str, default: str = "") -> str:
    if name in headers:
        return headers[name]
    return default


# --- Return value for expected business outcomes ---
def withdraw(balance: float, amount: float) -> Result[float]:
    if amount <= 0:
        return Result.err("amount must be positive")
    if amount > balance:
        return Result.err("insufficient funds")
    return Result.ok(balance - amount)


# --- Boundary translation (like an HTTP exception handler) ---
class DomainError(Exception):
    pass


class InsufficientFunds(DomainError):
    pass


def domain_withdraw(balance: float, amount: float) -> float:
    if amount > balance:
        raise InsufficientFunds(f"cannot withdraw {amount} from {balance}")
    return balance - amount


def to_http_response(exc: Exception) -> dict[str, object]:
    if isinstance(exc, InsufficientFunds):
        return {"status": 402, "body": {"error": str(exc)}}
    if isinstance(exc, DomainError):
        return {"status": 400, "body": {"error": str(exc)}}
    return {"status": 500, "body": {"error": "internal server error"}}


def main() -> None:
    headers = {"Authorization": "Bearer tok", "Accept": "application/json"}

    print("EAFP:", get_required(headers, "Authorization"))
    print("LBYL optional:", get_optional(headers, "X-Trace-Id", "none"))

    r1 = withdraw(100.0, 30.0)
    r2 = withdraw(100.0, 200.0)
    print("Result ok:", r1.value)
    print("Result err:", r2.error)

    try:
        domain_withdraw(50.0, 80.0)
    except DomainError as e:
        print("HTTP mapping:", to_http_response(e))


if __name__ == "__main__":
    main()
""",
            notes=[
                "EAFP (try/except KeyError) is idiomatic for rare failures; LBYL (if key in d) when failure is common.",
                "Use exceptions for exceptional paths; use Result/Optional return types when failure is a normal outcome.",
                "Translate exceptions to HTTP responses at one boundary — never scatter status-code logic through business code.",
                "raise ... from preserves context when wrapping — critical for logs and Sentry-style error grouping.",
                "Never use bare except: in library code; never log-and-swallow without re-raising unless policy is explicit.",
            ],
        ),
    ]
