from python_tut.lesson.lesson import Lesson


def lessons() -> list[Lesson]:
    """Control flow: conditionals, functions, decorators, comprehensions, match."""
    return [
        # ── 1. if-for-while ───────────────────────────────────────────────────
        Lesson(
            id="if-for-while",
            category="Control Flow",
            title="if, for, while",
            description="""<p>Python's control flow will feel familiar from TypeScript — with a few
important differences: no parentheses required around conditions, no
<code>++</code> operator, and <code>for</code> always iterates over an
<b>iterator</b> (not a C-style index loop unless you use <code>range()</code>).</p>

<h3>if / elif / else</h3>
<p>Conditions must be indented after a trailing colon. Python supports a
<b>ternary expression</b>: <code>a if cond else b</code> (note reversed order
vs TS <code>cond ? a : b</code>).</p>
<pre>label = "even" if n % 2 == 0 else "odd"</pre>
<p>Chained comparisons are idiomatic: <code>0 &lt; x &lt; 10</code> instead of
<code>x &gt; 0 and x &lt; 10</code>.</p>

<h3>for loops</h3>
<p><code>for item in iterable:</code> consumes any iterator — lists, dicts (keys),
files, generators. Use <code>range()</code> when you need index arithmetic:</p>
<ul>
  <li><code>range(10)</code> → 0..9 (exclusive end, like TS slice)</li>
  <li><code>range(2, 10)</code> → 2..9</li>
  <li><code>range(0, 10, 2)</code> → 0, 2, 4, 6, 8 (step)</li>
</ul>
<p><code>enumerate(seq)</code> yields <code>(index, value)</code> pairs.
<code>zip(a, b)</code> pairs elements from two iterables — stops at the shorter.</p>

<h3>while loops</h3>
<p>Standard conditional loop. No <code>do…while</code> — use a sentinel variable
or <code>while True: … break</code> when you need at-least-once semantics.</p>

<h3>break, continue, else on loops</h3>
<p>Python uniquely allows <code>else</code> on <code>for</code> and
<code>while</code> loops — the <code>else</code> block runs when the loop
completes <b>without</b> a <code>break</code>. Useful for search loops:</p>
<pre>for n in candidates:
    if matches(n):
        print(n)
        break
else:
    print("not found")  # only if break never ran</pre>""",
            code='''# --- if / elif / else ---
n = 7
label = "even" if n % 2 == 0 else "odd"
print(f"{n} is {label}")

grade = "A" if n >= 90 else "B" if n >= 75 else "C"
print(f"grade: {grade}")

# Chained comparison — reads naturally
x = 5
if 0 < x < 10:
    print(f"{x} is between 0 and 10")

# --- for over range ---
total = 0
for i in range(10):  # 0..9
    total += i
print(f"sum range(10) = {total}")

# --- for over a list ---
fruits = ["apple", "banana", "cherry"]
for fruit in fruits:
    print(f"  - {fruit}")

# enumerate — index + value
for i, fruit in enumerate(fruits):
    print(f"  [{i}] {fruit}")

# zip — parallel iteration
names = ["alice", "bob", "carol"]
scores = [95, 87, 91]
for name, score in zip(names, scores):
    print(f"  {name}: {score}")

# --- while ---
power = 1
while power < 1000:
    power *= 2
print(f"first power of 2 >= 1000: {power}")

# --- break / continue ---
for i in range(10):
    if i % 2 == 0:
        continue  # skip evens
    if i > 6:
        break
    print(f"  odd and <= 6: {i}")

# --- for/else: search without a found flag ---
target = 7
candidates = [2, 4, 6, 8]
for n in candidates:
    if n == target:
        print(f"found {target}")
        break
else:
    print(f"{target} not in {candidates}")
''',
            notes=[
                "Python has no `++` or `--` — use `count += 1` or `count -= 1`.",
                "Ternary syntax is `a if cond else b` — the condition is in the middle, not first like TS.",
                "`for x in dict` iterates keys; use `.values()` or `.items()` for values or pairs.",
                "`range()` is lazy and memory-efficient — it does not allocate a list unless you `list(range(n))`.",
                "Loop `else` runs only when no `break` occurred — a Python idiom that surprises TS devs but eliminates `found` flags.",
            ],
        ),

        # ── 2. functions ──────────────────────────────────────────────────────
        Lesson(
            id="functions",
            category="Control Flow",
            title="Functions & Arguments",
            description="""<p>Functions are declared with <code>def</code>. Unlike TypeScript, Python
does not require type annotations — but senior code always includes them.
Every function returns a value: if you omit <code>return</code>, Python returns
<code>None</code> (like implicit <code>undefined</code> in JS functions without return).</p>

<h3>Return values</h3>
<p><code>return</code> exits immediately. Multiple values are returned as a
<b>tuple</b> — callers destructure with unpacking:
<code>quotient, remainder = divmod(17, 5)</code>.</p>

<h3>Parameters</h3>
<ul>
  <li><b>Positional:</b> <code>def f(a, b)</code></li>
  <li><b>Defaults:</b> <code>def f(a, b=10)</code> — defaults evaluated once at
  def time (watch mutable defaults!)</li>
  <li><b>Keyword-only:</b> after <code>*</code> — <code>def f(a, *, timeout=30)</code></li>
  <li><b>Positional-only:</b> before <code>/</code> — <code>def f(a, b, /, c)</code></li>
  <li><b>*args:</b> variadic positional tuple (like rest params)</li>
  <li><b>**kwargs:</b> variadic keyword dict</li>
</ul>

<h3>Mutable default argument — classic gotcha</h3>
<pre>def append_item(x, bucket=[]):  # BUG: shared list!
    bucket.append(x)
    return bucket</pre>
<p>Fix: use <code>None</code> as sentinel and create the list inside the function.</p>

<h3>First-class functions</h3>
<p>Functions are objects — assign them to variables, pass them as arguments,
store them in lists. Closures capture enclosing variables by reference (late binding).</p>

<h3>TS comparison</h3>
<table style="border-collapse:collapse;width:100%;font-size:0.9em">
  <thead>
    <tr style="background:#1e1e2e;color:#cdd6f4">
      <th style="padding:6px 12px;text-align:left;border:1px solid #45475a">TypeScript</th>
      <th style="padding:6px 12px;text-align:left;border:1px solid #45475a">Python</th>
    </tr>
  </thead>
  <tbody>
    <tr><td style="padding:5px 12px;border:1px solid #45475a"><code>function f(x: number): number</code></td>
        <td style="padding:5px 12px;border:1px solid #45475a"><code>def f(x: int) -&gt; int:</code></td></tr>
    <tr><td style="padding:5px 12px;border:1px solid #45475a"><code>(a, b) =&gt; a + b</code></td>
        <td style="padding:5px 12px;border:1px solid #45475a"><code>lambda a, b: a + b</code> (single expression only)</td></tr>
    <tr><td style="padding:5px 12px;border:1px solid #45475a"><code>...rest: number[]</code></td>
        <td style="padding:5px 12px;border:1px solid #45475a"><code>*args: int</code></td></tr>
    <tr><td style="padding:5px 12px;border:1px solid #45475a"><code>void</code></td>
        <td style="padding:5px 12px;border:1px solid #45475a"><code>-&gt; None</code></td></tr>
  </tbody>
</table>""",
            code='''from collections.abc import Callable

def add(a: int, b: int) -> int:
    return a + b

def divmod_pair(a: int, b: int) -> tuple[int, int]:
    return a // b, a % b

def greet(name: str) -> None:
    print(f"Hello, {name}!")

def first_positive(nums: list[int]) -> int | None:
    for n in nums:
        if n > 0:
            return n
    return None

def clamp(value: float, low: float = 0.0, high: float = 100.0) -> float:
    return max(low, min(value, high))

# Correct mutable default pattern
def append_item(item: int, bucket: list[int] | None = None) -> list[int]:
    if bucket is None:
        bucket = []
    bucket.append(item)
    return bucket

# *args and **kwargs
def log_event(level: str, *messages: str, **fields: str) -> None:
    extras = ", ".join(f"{k}={v}" for k, v in fields.items())
    joined = " | ".join(messages)
    print(f"[{level}] {joined}" + (f" ({extras})" if extras else ""))

# Keyword-only parameter after *
def connect(host: str, port: int, *, timeout: float = 30.0, ssl: bool = True) -> str:
    scheme = "https" if ssl else "http"
    return f"{scheme}://{host}:{port}?timeout={timeout}"

print(f"add(3, 4) = {add(3, 4)}")

q, r = divmod_pair(17, 5)
print(f"17 // 5 = {q} remainder {r}")

greet("Pythonista")

nums = [-3, -1, 4, 1, 5]
found = first_positive(nums)
print(f"first positive in {nums}: {found}")

print(f"clamp(150) = {clamp(150)}")
print(f"clamp(-5) = {clamp(-5)}")

print(f"append_item(1) = {append_item(1)}")
print(f"append_item(2) = {append_item(2)}")  # fresh list each call

log_event("INFO", "server started", "listening", port="8080", pid="1234")
print(connect("api.example.com", 443, timeout=10.0))

# Functions as values
ops: list[Callable[[int, int], int]] = [add, lambda a, b: a - b]
for op in ops:
    print(f"  op(10, 3) = {op(10, 3)}")
''',
            notes=[
                "Functions without `return` implicitly return `None` — annotate with `-> None` to signal side-effect-only functions.",
                "Never use mutable defaults (`def f(x, items=[])`). Use `None` sentinel instead — this is a classic interview question.",
                "`*args` is a tuple; `**kwargs` is a dict. Type them in hints for clarity in public APIs.",
                "Keyword-only params (after `*`) force callers to name arguments — great for booleans and optional config.",
                "`lambda` is limited to a single expression — use `def` for anything with statements or multiple lines.",
            ],
        ),

        # ── 3. decorators ─────────────────────────────────────────────────────
        Lesson(
            id="decorators",
            category="Control Flow",
            title="Decorators",
            description="""<p>Decorators are Python's most distinctive higher-order function pattern.
A decorator is a callable that takes a function and returns a (usually wrapped)
function. Syntax sugar: <code>@decorator</code> above <code>def</code> is
equivalent to <code>func = decorator(func)</code>.</p>

<p>Think of decorators as middleware for functions — like Express middleware or
TypeScript method decorators, but simpler and more pervasive in Python frameworks
(FastAPI routes, pytest fixtures, Flask routes, dataclass generation).</p>

<h3>Writing a decorator</h3>
<ol>
  <li>Define a wrapper function that accepts <code>*args, **kwargs</code></li>
  <li>Do something before/after calling the original</li>
  <li>Return the wrapper from the outer function</li>
  <li>Use <code>@functools.wraps(func)</code> to preserve metadata</li>
</ol>

<h3>Common patterns</h3>
<ul>
  <li><b>Logging / timing</b> — wrap calls for observability</li>
  <li><b>Retry</b> — catch exceptions and retry with backoff</li>
  <li><b>Validation</b> — check arguments before calling</li>
  <li><b>Registration</b> — add function to a registry (routes, plugins)</li>
  <li><b><code>@staticmethod</code> / <code>@classmethod</code></b> — built-in decorators (OOP section covers these)</li>
  <li><b><code>@property</code></b> — computed attribute accessor</li>
</ul>

<h3>Decorators with arguments</h3>
<p><code>@retry(times=3)</code> requires an extra layer — a decorator factory
that returns the actual decorator. Three levels of nesting; memorize the pattern
once and copy it forever.</p>

<h3>Stacking decorators</h3>
<pre>@route("/users")
@require_auth
@timed
def list_users(): ...</pre>
<p>Applied bottom-up: <code>route(require_auth(timed(list_users)))</code>.</p>""",
            code='''import functools
import time
from collections.abc import Callable
from typing import TypeVar, ParamSpec

P = ParamSpec("P")
R = TypeVar("R")

# --- Basic decorator: preserve metadata with @wraps ---
def timed(func: Callable[P, R]) -> Callable[P, R]:
    @functools.wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed_ms = (time.perf_counter() - start) * 1000
        print(f"  {func.__name__}() took {elapsed_ms:.2f}ms")
        return result
    return wrapper

@timed
def slow_square(n: int) -> int:
    """Return n squared after a tiny delay."""
    time.sleep(0.01)
    return n * n

print(slow_square(12))
print(f"__name__ preserved: {slow_square.__name__}")
print(f"__doc__ preserved: {slow_square.__doc__}")

# --- Registration decorator (like a route table) ---
REGISTRY: dict[str, Callable[..., object]] = {}

def register(name: str) -> Callable[[Callable[P, R]], Callable[P, R]]:
    def decorator(func: Callable[P, R]) -> Callable[P, R]:
        REGISTRY[name] = func
        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            return func(*args, **kwargs)
        return wrapper
    return decorator

@register("greet")
def greet(name: str) -> str:
    return f"Hello, {name}!"

@register("ping")
def ping() -> str:
    return "pong"

print(f"registry keys: {sorted(REGISTRY)}")
print(f"  greet('world') = {REGISTRY['greet']('world')!r}")
print(f"  ping() = {REGISTRY['ping']()!r}")

# --- Validation decorator ---
def require_positive(func: Callable[[int], int]) -> Callable[[int], int]:
    @functools.wraps(func)
    def wrapper(n: int) -> int:
        if n <= 0:
            raise ValueError(f"{func.__name__} requires positive n, got {n}")
        return func(n)
    return wrapper

@require_positive
def factorial(n: int) -> int:
    result = 1
    for i in range(2, n + 1):
        result *= i
    return result

for value in (5, -1):
    try:
        print(f"factorial({value}) = {factorial(value)}")
    except ValueError as e:
        print(f"factorial({value}) error: {e}")

# --- Stacking decorators (bottom-up application) ---
def bold(func: Callable[[], str]) -> Callable[[], str]:
    @functools.wraps(func)
    def wrapper() -> str:
        return f"**{func()}**"
    return wrapper

def quoted(func: Callable[[], str]) -> Callable[[], str]:
    @functools.wraps(func)
    def wrapper() -> str:
        return f'"{func()}"'
    return wrapper

@quoted
@bold
def message() -> str:
    return "hello"

print(f"stacked: {message()}")
''',
            notes=[
                "Always use `@functools.wraps(func)` — without it, `help()`, debuggers, and introspection show the wrapper, not the original.",
                "`@decorator` applies at function definition time, not call time — side effects in decorators run once at import.",
                "Decorators with arguments need three nested functions: factory → decorator → wrapper.",
                "Use `ParamSpec` and `TypeVar` to preserve the wrapped function's type signature in modern Python.",
                "Built-in decorators `@property`, `@staticmethod`, `@classmethod` are the same mechanism — just implemented in C.",
            ],
        ),

        # ── 4. comprehensions ─────────────────────────────────────────────────
        Lesson(
            id="comprehensions",
            category="Control Flow",
            title="Comprehensions & Generators",
            description="""<p>Comprehensions are Python's concise syntax for building collections from
iterables — they replace most <code>map</code>/<code>filter</code> chains from
JavaScript with something more readable and often faster.</p>

<h3>List comprehension</h3>
<pre>[expr for item in iterable if condition]</pre>
<p>Read it as: "build a list of <code>expr</code> for each <code>item</code>
where <code>condition</code> holds."</p>

<h3>Other comprehensions</h3>
<ul>
  <li><b>Dict:</b> <code>{k: v for k, v in pairs}</code></li>
  <li><b>Set:</b> <code>{x for x in items}</code> — note single braces, not dict</li>
  <li><b>Generator:</b> <code>(x * 2 for x in items)</code> — lazy, no list allocated</li>
</ul>

<h3>When to use vs avoid</h3>
<ul>
  <li><b>Use</b> for simple transforms and filters — one line, clear intent</li>
  <li><b>Avoid</b> nested comprehensions beyond 2 levels — use a regular loop</li>
  <li><b>Avoid</b> side effects inside comprehensions — no <code>print</code> or <code>append</code></li>
  <li><b>Prefer generators</b> when you only iterate once and don't need random access</li>
</ul>

<h3>Generator expressions &amp; lazy evaluation</h3>
<p>Generator expressions are like list comprehensions but <b>lazy</b> — they yield
values one at a time. Memory-efficient for large datasets. Functions with
<code>yield</code> are generator functions (covered more in later lessons).</p>

<h3>TS equivalents</h3>
<table style="border-collapse:collapse;width:100%;font-size:0.9em">
  <thead>
    <tr style="background:#1e1e2e;color:#cdd6f4">
      <th style="padding:6px 12px;text-align:left;border:1px solid #45475a">TypeScript</th>
      <th style="padding:6px 12px;text-align:left;border:1px solid #45475a">Python</th>
    </tr>
  </thead>
  <tbody>
    <tr><td style="padding:5px 12px;border:1px solid #45475a"><code>xs.map(x =&gt; x*2).filter(x =&gt; x &gt; 5)</code></td>
        <td style="padding:5px 12px;border:1px solid #45475a"><code>[x*2 for x in xs if x*2 &gt; 5]</code></td></tr>
    <tr><td style="padding:5px 12px;border:1px solid #45475a"><code>Object.fromEntries(...)</code></td>
        <td style="padding:5px 12px;border:1px solid #45475a"><code>{k: v for k, v in pairs}</code></td></tr>
    <tr><td style="padding:5px 12px;border:1px solid #45475a"><code>new Set(xs.map(...))</code></td>
        <td style="padding:5px 12px;border:1px solid #45475a"><code>{f(x) for x in xs}</code></td></tr>
  </tbody>
</table>""",
            code='''# --- List comprehension: filter + map in one expression ---
numbers = list(range(1, 11))
sum_sq_evens = sum(x * x for x in numbers if x % 2 == 0)
print(f"sum of squares of evens 1..10 = {sum_sq_evens}")  # 220

doubled = [x * 2 for x in numbers]
print(f"doubled: {doubled}")

# --- Dict comprehension ---
words = ["hello", "world", "python", "hi"]
word_lengths = {w: len(w) for w in words}
print(f"lengths: {word_lengths}")

# Invert a dict (values must be unique)
original = {"a": 1, "b": 2, "c": 3}
inverted = {v: k for k, v in original.items()}
print(f"inverted: {inverted}")

# --- Set comprehension ---
lower_unique = {c.lower() for c in ["A", "b", "A", "C", "b"]}
print(f"unique lowered: {sorted(lower_unique)}")

# --- Generator expression — lazy, memory-efficient ---
gen = (x * x for x in range(1_000_000) if x % 3 == 0)
first_five = [next(gen) for _ in range(5)]
print(f"first 5 squares divisible by 3: {first_five}")

# sum() consumes a generator directly — no intermediate list
total = sum(x for x in range(100))
print(f"sum 0..99 = {total}")

# --- Nested comprehension (keep shallow!) ---
matrix = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
flat = [cell for row in matrix for cell in row]
print(f"flattened: {flat}")

# --- Walrus operator (:=) in comprehension — assign + filter ---
data = ["  hello  ", "", "  world", "  ", "python"]
cleaned = [stripped for text in data if (stripped := text.strip())]
print(f"cleaned: {cleaned}")

# --- Compare: comprehension vs loop (same result) ---
# Idiomatic
evens_comp = [n for n in numbers if n % 2 == 0]
# Equivalent loop — use when logic gets complex
evens_loop: list[int] = []
for n in numbers:
    if n % 2 == 0:
        evens_loop.append(n)
print(f"evens match: {evens_comp == evens_loop}")
''',
            notes=[
                "List comprehensions are faster than manual loops for simple transforms — the interpreter optimizes them.",
                "Generator expressions `(x for x in items)` are lazy; list comprehensions `[x for x in items]` allocate immediately.",
                "Dict comprehensions need `key: value`; set comprehensions use `{expr}` with no colon — easy to confuse.",
                "Do not put side effects in comprehensions — if you need `print` or mutation, use a `for` loop.",
                "The walrus operator `:=` lets you assign inside expressions — useful in comprehensions and while loops.",
            ],
        ),

        # ── 5. match ──────────────────────────────────────────────────────────
        Lesson(
            id="match",
            category="Control Flow",
            title="match / case (Pattern Matching)",
            description="""<p>Python 3.10 introduced <code>match/case</code> — structural pattern matching
inspired by Rust and ML languages. It's more powerful than a <code>switch</code>
statement: you can destructure tuples, match on types, bind variables, and apply
guards.</p>

<h3>Basic syntax</h3>
<pre>match value:
    case pattern1:
        ...
    case pattern2 if guard:
        ...
    case _:
        ...  # wildcard — matches anything</pre>

<h3>Pattern forms</h3>
<ul>
  <li><b>Literal:</b> <code>case 0:</code>, <code>case "ok":</code>, <code>case True:</code></li>
  <li><b>Capture:</b> <code>case x:</code> — binds the whole value to <code>x</code></li>
  <li><b>Wildcard:</b> <code>case _:</code> — matches but discards</li>
  <li><b>Or-pattern:</b> <code>case 1 | 2 | 3:</code></li>
  <li><b>Sequence:</b> <code>case [first, second, *rest]:</code></li>
  <li><b>Mapping:</b> <code>case {"type": "user", "id": uid}:</code></li>
  <li><b>Class:</b> <code>case Point(x=x, y=y):</code> — matches attributes</li>
  <li><b>Guard:</b> <code>case n if n &gt; 100:</code></li>
  <li><b>AS pattern:</b> <code>case [x, y] as pair:</code> — bind whole + parts</li>
</ul>

<h3>match vs if/elif chains</h3>
<p>Use <code>match</code> when dispatching on shape or type — HTTP status codes,
JSON message types, AST nodes, enum variants. Use <code>if/elif</code> for simple
boolean logic. Unlike Rust, Python <code>match</code> does not enforce
exhaustiveness at compile time — add <code>case _:</code> for defaults.</p>

<h3>TS comparison</h3>
<p>TypeScript discriminated unions map naturally to <code>match</code> on dict keys
or dataclass instances. Replace long <code>switch</code> + type narrowing with
pattern matching for cleaner dispatch tables.</p>""",
            code='''from dataclasses import dataclass
from enum import Enum

def http_category(status: int) -> str:
    match status:
        case 100 | 101 | 102 | 103:
            return "Informational"
        case 200 | 201 | 204:
            return "Success"
        case 300 | 301 | 302 | 307 | 308:
            return "Redirection"
        case 400 | 401 | 403 | 404:
            return "Client Error"
        case 500 | 502 | 503:
            return "Server Error"
        case code if 100 <= code <= 199:
            return f"Other Informational ({code})"
        case _:
            return "Unknown"

def describe_point(value: object) -> str:
    match value:
        case (0, 0):
            return "origin"
        case (x, 0):
            return f"on x-axis at {x}"
        case (0, y):
            return f"on y-axis at {y}"
        case (x, y) if x == y:
            return f"on diagonal at ({x}, {y})"
        case (x, y):
            return f"point at ({x}, {y})"
        case _:
            return f"not a 2-tuple: {value!r}"

@dataclass
class Point:
    x: float
    y: float

def describe_shape(shape: object) -> str:
    match shape:
        case Point(x=0, y=0):
            return "point at origin"
        case Point(x=x, y=y) if x == y:
            return f"point on diagonal: ({x}, {y})"
        case Point(x=x, y=y):
            return f"point at ({x}, {y})"
        case {"type": "circle", "radius": r}:
            return f"circle r={r}"
        case {"type": "rect", "width": w, "height": h}:
            return f"rectangle {w}x{h}"
        case _:
            return "unknown shape"

class Coin(Enum):
    PENNY = 1
    NICKEL = 5
    DIME = 10
    QUARTER = 25

def coin_label(coin: Coin) -> str:
    match coin:
        case Coin.PENNY:
            return "1¢"
        case Coin.NICKEL:
            return "5¢"
        case Coin.DIME:
            return "10¢"
        case Coin.QUARTER:
            return "25¢"

# --- Run examples ---
for code in (200, 301, 404, 500, 999):
    print(f"{code} → {http_category(code)}")

for pt in [(0, 0), (3, 0), (0, 4), (2, 2), (3, 4), "nope"]:
    print(f"  {pt!r} → {describe_point(pt)}")

shapes = [
    Point(0, 0),
    Point(2, 2),
    Point(3, 4),
    {"type": "circle", "radius": 5},
    {"type": "rect", "width": 10, "height": 20},
]
for s in shapes:
    print(f"  {s} → {describe_shape(s)}")

for coin in Coin:
    print(f"  {coin.name}: {coin_label(coin)}")
''',
            notes=[
                "`match/case` requires Python 3.10+ — this course targets 3.12, so use it freely.",
                "Patterns are checked top-to-bottom; first match wins — order your cases from specific to general.",
                "Use `case _:` as the default — Python does not warn about non-exhaustive match like Rust does.",
                "Sequence patterns `[a, b, *rest]` work on any sequence (list, tuple) — not just lists.",
                "Class patterns `case Point(x=x, y=0)` match by attribute name — great with `@dataclass`.",
            ],
        ),

        # ── 6. exceptions-intro ───────────────────────────────────────────────
        Lesson(
            id="exceptions-intro",
            category="Control Flow",
            title="Exceptions: try / except / raise",
            description="""<p>Python uses exceptions for error flow — like TypeScript's
<code>throw</code>/<code>try/catch</code>, but with an <code>else</code> and
<code>finally</code> clause that have no direct JS equivalent.</p>

<h3>Structure</h3>
<pre>try:
    risky()
except ValueError as e:
    handle(e)
except (TypeError, KeyError):
    handle_multiple()
else:
    runs_if_no_exception()
finally:
    always_runs()</pre>

<ul>
  <li><code>except ExceptionType as e:</code> — catch specific type; bind message to <code>e</code></li>
  <li><code>else:</code> — runs only if <code>try</code> completed without exception</li>
  <li><code>finally:</code> — always runs (cleanup, close files, release locks)</li>
  <li><code>raise ValueError("msg")</code> — throw an exception</li>
  <li><code>raise</code> (bare) — re-raise the current exception inside an <code>except</code> block</li>
</ul>

<h3>Exception hierarchy</h3>
<p>All exceptions inherit from <code>BaseException</code>; user-facing ones from
<code>Exception</code>. Catch specific types first, broad types last. Never catch
bare <code>except:</code> or <code>Exception</code> unless you're at a top-level
boundary and will re-raise or log.</p>

<h3>EAFP vs LBYL</h3>
<p>Python culture prefers <b>EAFP</b> (Easier to Ask Forgiveness than Permission) —
try the operation, catch the failure — over <b>LBYL</b> (Look Before You Leap)
with pre-checks. Example: use <code>dict[key]</code> in try/except vs
<code>if key in dict</code> first. EAFP avoids race conditions and reads cleaner
when failure is exceptional.</p>

<h3>TS comparison</h3>
<table style="border-collapse:collapse;width:100%;font-size:0.9em">
  <thead>
    <tr style="background:#1e1e2e;color:#cdd6f4">
      <th style="padding:6px 12px;text-align:left;border:1px solid #45475a">TypeScript</th>
      <th style="padding:6px 12px;text-align:left;border:1px solid #45475a">Python</th>
    </tr>
  </thead>
  <tbody>
    <tr><td style="padding:5px 12px;border:1px solid #45475a"><code>throw new Error("msg")</code></td>
        <td style="padding:5px 12px;border:1px solid #45475a"><code>raise ValueError("msg")</code></td></tr>
    <tr><td style="padding:5px 12px;border:1px solid #45475a"><code>try { } catch (e) { }</code></td>
        <td style="padding:5px 12px;border:1px solid #45475a"><code>try: … except Exception as e: …</code></td></tr>
    <tr><td style="padding:5px 12px;border:1px solid #45475a"><code>finally { }</code></td>
        <td style="padding:5px 12px;border:1px solid #45475a"><code>finally:</code> — same semantics</td></tr>
    <tr><td style="padding:5px 12px;border:1px solid #45475a"><code>Result&lt;T, E&gt;</code> pattern</td>
        <td style="padding:5px 12px;border:1px solid #45475a">Exceptions default; Result-style in later errors lesson</td></tr>
  </tbody>
</table>""",
            code='''import json

def parse_positive(text: str) -> int:
    n = int(text.strip())
    if n <= 0:
        raise ValueError(f"expected positive integer, got {n}")
    return n

def safe_divide(a: float, b: float) -> float:
    if b == 0:
        raise ZeroDivisionError("division by zero")
    return a / b

# --- try / except / else / finally ---
def demo_try_else_finally(key: str) -> None:
    data = {"x": 10, "y": 20}
    print(f"\\n--- lookup {key!r} ---")
    try:
        result = data[key]
    except KeyError as e:
        print(f"  KeyError: missing key {e}")
    else:
        print(f"  success: data[{key!r}] = {result}")
    finally:
        print("  finally: cleanup runs regardless")

demo_try_else_finally("x")
demo_try_else_finally("z")

# --- Multiple except clauses ---
def classify_error(raw: str) -> None:
    try:
        value = parse_positive(raw)
        print(f"  parsed: {value}")
    except ValueError as e:
        print(f"  ValueError: {e}")
    except TypeError as e:
        print(f"  TypeError: {e}")

print("\\n--- classify errors ---")
for raw in ("42", "-1", "abc"):
    classify_error(raw)

# --- EAFP: try first, ask forgiveness ---
def get_nested(data: dict, *keys: str) -> object:
    current: object = data
    try:
        for key in keys:
            if not isinstance(current, dict):
                raise TypeError(f"expected dict at {key!r}, got {type(current).__name__}")
            current = current[key]
    except KeyError:
        raise KeyError(f"path not found: {'.'.join(keys)}") from None
    return current

payload = {"user": {"profile": {"name": "Alice"}}}
print(f"\\nEAFP nested: {get_nested(payload, 'user', 'profile', 'name')!r}")

# --- raise from: preserve exception chain ---
def load_config(raw: str) -> dict:
    try:
        return json.loads(raw)
    except json.JSONDecodeError as e:
        raise ValueError(f"invalid config JSON: {e.msg}") from e

for raw in ('{"ok": true}', "{bad json"):
    try:
        print(f"\\nload_config: {load_config(raw)}")
    except ValueError as e:
        print(f"load_config error: {e}")
        print(f"  caused by: {e.__cause__!r}")

# --- Context manager preview (finally without boilerplate) ---
print("\\n--- with statement (context manager) ---")
with open(__file__, encoding="utf-8") as f:
    first_line = f.readline().strip()
print(f"  this file starts with: {first_line!r}")
''',
            notes=[
                "Catch specific exceptions first — `except Exception` swallows bugs if placed too early.",
                "`else` on try runs only when no exception occurred — use it for code that depends on try succeeding.",
                "`raise ... from e` chains exceptions — preserves the original cause in tracebacks (like `cause` in JS).",
                "Bare `raise` inside except re-raises the caught exception — useful for log-and-rethrow patterns.",
                "Prefer EAFP over LBYL in Python — `try/except KeyError` is idiomatic; don't pre-check `if key in dict` unless failure is common.",
            ],
        ),
    ]
