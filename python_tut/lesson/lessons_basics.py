from python_tut.lesson.lesson import Lesson


def lessons() -> list[Lesson]:
    """Basics: setup, TS mental model, variables, types, constants."""
    return [
        # ── 1. intro ──────────────────────────────────────────────────────────
        Lesson(
            id="intro",
            category="Basics",
            title="Welcome & Setup",
            description="""<p>This tutorial targets <b>experienced TypeScript / Node engineers</b> who
want to be interview-ready for a senior Python role. Every lesson includes
runnable code, dense notes, and constant comparisons back to TypeScript so you
spend time learning Python idioms — not unlearning programming fundamentals.</p>

<h3>Installing Python 3.12+</h3>
<p>Python 3.12 is the baseline for this course (structural pattern matching,
improved error messages, <code>typing</code> refinements). Use a version manager
so projects can pin different interpreters without fighting your OS.</p>

<p><b>macOS (Homebrew + pyenv — recommended):</b></p>
<pre>brew install pyenv
pyenv install 3.12.8
pyenv global 3.12.8          # or pyenv local 3.12.8 inside a project
python3 --version            # Python 3.12.8</pre>

<p><b>Linux (apt + pyenv):</b></p>
<pre>sudo apt update
sudo apt install -y build-essential libssl-dev zlib1g-dev \\
  libbz2-dev libreadline-dev libsqlite3-dev curl git
curl https://pyenv.run | bash   # follow shell init instructions
pyenv install 3.12.8
pyenv global 3.12.8</pre>

<p><b>Quick check without pyenv:</b></p>
<pre>python3 --version   # must be 3.12 or newer
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\\Scripts\\activate
pip install -U pip</pre>

<h3>Project anatomy</h3>
<ul>
  <li><code>pyproject.toml</code> — project manifest: name, version, Python version,
  dependencies, tool config. Like <code>package.json</code> + bits of <code>tsconfig.json</code>.</li>
  <li><code>.venv/</code> — virtual environment (isolated site-packages). Like
  <code>node_modules</code> but for the interpreter itself. Add to <code>.gitignore</code>.</li>
  <li><code>main.py</code> — common entry point for scripts and small apps
  (analogous to <code>src/index.ts</code> or <code>src/main.rs</code>).</li>
  <li><code>python_tut/</code> — package directory (this tutorial's library code).
  Python packages are folders with <code>__init__.py</code> files.</li>
  <li><code>.env</code> — local secrets and config (never commit). Loaded at startup
  by this app, similar to <code>dotenv</code> in Node.</li>
</ul>

<h3>Why Python?</h3>
<ul>
  <li><b>Readable, expressive syntax</b> — significant whitespace replaces braces;
  list comprehensions, context managers, and decorators replace boilerplate.</li>
  <li><b>Batteries included</b> — the standard library covers HTTP clients, JSON,
  async I/O, subprocesses, dataclasses, and more. You ship less third-party code.</li>
  <li><b>Dominant in data &amp; ML</b> — pandas, NumPy, PyTorch, Jupyter. If your
  team touches analytics or ML pipelines, Python is the lingua franca.</li>
  <li><b>Strong web &amp; automation story</b> — FastAPI, Django, Celery, Airflow,
  pytest, and scripting glue for DevOps and internal tools.</li>
  <li><b>Gradual typing</b> — type hints + mypy/pyright give TS-like static analysis
  without sacrificing Python's REPL-friendly dynamism at runtime.</li>
  <li><b>Interview currency</b> — senior backend roles routinely expect fluency in
  Python's data model, concurrency trade-offs (GIL), and ecosystem conventions.</li>
</ul>""",
            code='''"""Your first runnable lesson — execute with python3 or the playground."""

print("Hello, Python!")

# f-strings — like TS template literals
language = "Python"
version = 3.12
print(f"{language} {version}+")

# List + sum — no .reduce() needed for simple cases
numbers = [1, 2, 3, 4, 5]
print(f"sum of {numbers} = {sum(numbers)}")

# List comprehension — Python's map/filter in one expression
doubled = [x * 2 for x in numbers]
print(f"doubled: {doubled}")

print("\\nProject layout:")
print("  pyproject.toml  – manifest (name, version, deps)")
print("  .venv/          – virtual environment (gitignore this)")
print("  main.py         – common script entry point")
print("  python_tut/     – package directory for library code")
''',
            notes=[
                "Use pyenv (or asdf) to install 3.12+ — avoid relying on macOS/Linux system Python for development.",
                "`python3 -m venv .venv` creates an isolated environment; activate it before installing packages.",
                "`pyproject.toml` is the modern standard for project metadata — prefer it over setup.py for new projects.",
                "Python uses significant indentation (4 spaces) instead of `{}` blocks — your editor should show whitespace.",
                "The REPL (`python3` with no args) is excellent for exploring APIs — use it like Node's readline or ts-node.",
            ],
        ),

        # ── 2. ts-vs-python ─────────────────────────────────────────────────────
        Lesson(
            id="ts-vs-python",
            category="Basics",
            title="Coming from TypeScript: Mental Model",
            description="""<p>If you already know TypeScript you understand most Python <em>concepts</em> —
they just have different names, runtime semantics, and idioms. Use this table as
a quick translation guide when reading or writing Python.</p>

<table style="border-collapse:collapse;width:100%;font-size:0.9em">
  <thead>
    <tr style="background:#1e1e2e;color:#cdd6f4">
      <th style="padding:6px 12px;text-align:left;border:1px solid #45475a">TypeScript</th>
      <th style="padding:6px 12px;text-align:left;border:1px solid #45475a">Python</th>
    </tr>
  </thead>
  <tbody>
    <tr><td style="padding:5px 12px;border:1px solid #45475a"><code>const x = 1</code></td>
        <td style="padding:5px 12px;border:1px solid #45475a"><code>x = 1</code> — rebinding allowed; use <code>Final</code> + convention for constants</td></tr>
    <tr><td style="padding:5px 12px;border:1px solid #45475a"><code>let x = 1</code></td>
        <td style="padding:5px 12px;border:1px solid #45475a"><code>x = 1</code> — same syntax; no separate <code>let</code> keyword</td></tr>
    <tr><td style="padding:5px 12px;border:1px solid #45475a"><code>null</code> / <code>undefined</code></td>
        <td style="padding:5px 12px;border:1px solid #45475a"><code>None</code> — single null-like sentinel for everything</td></tr>
    <tr><td style="padding:5px 12px;border:1px solid #45475a"><code>throw new Error("…")</code></td>
        <td style="padding:5px 12px;border:1px solid #45475a"><code>raise ValueError("…")</code> + <code>try/except</code></td></tr>
    <tr><td style="padding:5px 12px;border:1px solid #45475a"><code>class Foo { … }</code></td>
        <td style="padding:5px 12px;border:1px solid #45475a"><code>class Foo:</code> — methods take <code>self</code> explicitly</td></tr>
    <tr><td style="padding:5px 12px;border:1px solid #45475a"><code>interface</code> / structural typing</td>
        <td style="padding:5px 12px;border:1px solid #45475a"><code>Protocol</code> (typing) + duck typing at runtime</td></tr>
    <tr><td style="padding:5px 12px;border:1px solid #45475a"><code>async/await</code></td>
        <td style="padding:5px 12px;border:1px solid #45475a"><code>async def</code> / <code>await</code> — needs <code>asyncio.run()</code> or an ASGI server</td></tr>
    <tr><td style="padding:5px 12px;border:1px solid #45475a"><code>any</code></td>
        <td style="padding:5px 12px;border:1px solid #45475a"><code>Any</code> from typing — avoid in production code</td></tr>
    <tr><td style="padding:5px 12px;border:1px solid #45475a"><code>T[]</code> / <code>Array&lt;T&gt;</code></td>
        <td style="padding:5px 12px;border:1px solid #45475a"><code>list[T]</code> — mutable, heterogeneous allowed at runtime</td></tr>
    <tr><td style="padding:5px 12px;border:1px solid #45475a"><code>{ key: T }</code> / <code>Record&lt;K,V&gt;</code></td>
        <td style="padding:5px 12px;border:1px solid #45475a"><code>dict[K, V]</code> — hash map; insertion-ordered since 3.7</td></tr>
    <tr><td style="padding:5px 12px;border:1px solid #45475a"><code>npm</code> / <code>pnpm</code></td>
        <td style="padding:5px 12px;border:1px solid #45475a"><code>pip</code> / <code>uv</code> / <code>poetry</code></td></tr>
    <tr><td style="padding:5px 12px;border:1px solid #45475a"><code>tsc</code> / <code>eslint</code> / <code>prettier</code></td>
        <td style="padding:5px 12px;border:1px solid #45475a"><code>mypy</code> or <code>pyright</code> / <code>ruff</code> / <code>black</code> or <code>ruff format</code></td></tr>
    <tr><td style="padding:5px 12px;border:1px solid #45475a"><code>===</code> strict equality</td>
        <td style="padding:5px 12px;border:1px solid #45475a"><code>==</code> value equality; <code>is</code> for identity (like <code>Object.is</code> for refs)</td></tr>
    <tr><td style="padding:5px 12px;border:1px solid #45475a"><code>switch</code></td>
        <td style="padding:5px 12px;border:1px solid #45475a"><code>match/case</code> (3.10+) — structural pattern matching</td></tr>
  </tbody>
</table>

<h3>The three things TS devs take longest to internalize</h3>
<ol>
  <li><b>Everything is an object reference</b> — variables bind names to objects.
  Reassigning <code>x = y</code> makes both names point at the same object until one
  is rebound. Mutating a list through one name affects all names referencing it.
  There is no pass-by-value for objects.</li>
  <li><b>Indentation is syntax</b> — colons and 4-space blocks replace
  <code>{ }</code>. Mixing tabs and spaces causes <code>IndentationError</code>.
  Configure your editor to insert spaces.</li>
  <li><b>Duck typing + optional static hints</b> — types are checked by external
  tools (mypy, pyright), not enforced at runtime. "If it walks like a duck…"
  is the default philosophy; use type hints for API contracts and senior-level code.</li>
</ol>""",
            code='''from collections.abc import Callable

# --- assignment: no const/let ---
x = 42
x = x + 1          # rebinding is always allowed
print(f"x={x}")

# --- None instead of null/undefined ---
maybe: str | None = "hello"
nothing: str | None = None
print(f"maybe={maybe!r}, nothing={nothing!r}")

# --- dict instead of plain object / Record ---
scores: dict[str, int] = {"alice": 95, "bob": 87}
print(f"alice: {scores['alice']}")

# --- class instead of TS class (note explicit self) ---
class Point:
    def __init__(self, x: float, y: float) -> None:
        self.x = x
        self.y = y

    def distance_from_origin(self) -> float:
        return (self.x**2 + self.y**2) ** 0.5

p = Point(3.0, 4.0)
print(f"distance = {p.distance_from_origin():.1f}")  # 5.0

# --- exceptions instead of throw/try-catch ---
def parse_positive(s: str) -> int:
    n = int(s)
    if n <= 0:
        raise ValueError("must be positive")
    return n

for raw in ("42", "oops", "-1"):
    try:
        print(f"parse_positive({raw!r}) = {parse_positive(raw)}")
    except ValueError as e:
        print(f"parse_positive({raw!r}) error: {e}")

# --- functions as first-class values ---
def add(a: int, b: int) -> int:
    return a + b

op: Callable[[int, int], int] = add
print(f"op(10, 3) = {op(10, 3)}")
''',
            notes=[
                "Python has one null value: `None`. Check with `x is None`, not `x == None`.",
                "`==` compares values; `is` compares object identity. Use `is` only for singletons like `None`.",
                "Type hints (`str | None`, `list[int]`) are optional at runtime — they document intent and enable static checkers.",
                "Methods always take `self` as the first parameter — Python does not inject it implicitly like JS `this`.",
                "Prefer exceptions over error codes for exceptional paths — but use Result-like patterns when you want explicit flow (covered later).",
            ],
        ),

        # ── 3. variables ──────────────────────────────────────────────────────
        Lesson(
            id="variables",
            category="Basics",
            title="Variables & Mutability",
            description="""<p>In Python, a variable is a <b>name bound to an object</b> in the current
namespace. There is no <code>const</code>, <code>let</code>, or type declaration
at assignment time — you simply write <code>name = value</code>. Understanding
reference semantics is the key to avoiding the #1 bug pattern for newcomers from
value-semantics languages.</p>

<h3>Assignment &amp; rebinding</h3>
<ul>
  <li><code>x = 10</code> — binds the name <code>x</code> to the int object <code>10</code>.</li>
  <li><code>x = x + 1</code> — evaluates the RHS, creates a new int, rebinds <code>x</code>.
  Integers are immutable, so this never mutates the original object.</li>
  <li><code>del x</code> — removes the name from the namespace (does not necessarily
  destroy the object if other names reference it).</li>
</ul>

<h3>Mutability: everything is an object reference</h3>
<p>Immutable types (<code>int</code>, <code>float</code>, <code>bool</code>,
<code>str</code>, <code>tuple</code>) cannot change after creation — "mutation"
means creating a new object and rebinding. Mutable types (<code>list</code>,
<code>dict</code>, <code>set</code>, custom objects) can change in place, and
<b>all names pointing at that object see the change</b>.</p>

<pre># TS mental model: const arr = [1,2]; const alias = arr;
# alias.push(3) mutates arr — same in Python
a = [1, 2]
b = a
b.append(3)
print(a)  # [1, 2, 3] — both names, one list</pre>

<h3>Multiple assignment &amp; unpacking</h3>
<ul>
  <li><code>x, y = 1, 2</code> — tuple unpacking (like TS destructuring)</li>
  <li><code>a, *rest, z = [1, 2, 3, 4]</code> — starred expression captures "the rest"</li>
  <li><code>x = y = []</code> — <b>avoid</b>: both names share one list object</li>
</ul>

<h3>Naming conventions (PEP 8)</h3>
<table style="border-collapse:collapse;width:100%;font-size:0.9em">
  <thead>
    <tr style="background:#1e1e2e;color:#cdd6f4">
      <th style="padding:6px 12px;text-align:left;border:1px solid #45475a">Kind</th>
      <th style="padding:6px 12px;text-align:left;border:1px solid #45475a">Style</th>
      <th style="padding:6px 12px;text-align:left;border:1px solid #45475a">Example</th>
    </tr>
  </thead>
  <tbody>
    <tr><td style="padding:5px 12px;border:1px solid #45475a">Variables, functions</td>
        <td style="padding:5px 12px;border:1px solid #45475a"><code>snake_case</code></td>
        <td style="padding:5px 12px;border:1px solid #45475a"><code>user_count</code>, <code>fetch_data()</code></td></tr>
    <tr><td style="padding:5px 12px;border:1px solid #45475a">Classes</td>
        <td style="padding:5px 12px;border:1px solid #45475a"><code>PascalCase</code></td>
        <td style="padding:5px 12px;border:1px solid #45475a"><code>HttpClient</code></td></tr>
    <tr><td style="padding:5px 12px;border:1px solid #45475a">Constants (convention)</td>
        <td style="padding:5px 12px;border:1px solid #45475a"><code>UPPER_SNAKE</code></td>
        <td style="padding:5px 12px;border:1px solid #45475a"><code>MAX_RETRIES</code></td></tr>
    <tr><td style="padding:5px 12px;border:1px solid #45475a">Private (convention)</td>
        <td style="padding:5px 12px;border:1px solid #45475a"><code>_leading_underscore</code></td>
        <td style="padding:5px 12px;border:1px solid #45475a"><code>_internal_cache</code></td></tr>
    <tr><td style="padding:5px 12px;border:1px solid #45475a">Module-level "dunder"</td>
        <td style="padding:5px 12px;border:1px solid #45475a"><code>__name__</code></td>
        <td style="padding:5px 12px;border:1px solid #45475a">Reserved for Python magic methods</td></tr>
  </tbody>
</table>""",
            code='''# Rebinding vs mutation
x = 5
print(f"x = {x}")
x = 6           # rebinds name x to a new int — legal and common
print(f"x = {x} after rebind")

# Mutable object — shared reference
items = [1, 2, 3]
alias = items
alias.append(4)
print(f"items={items}, alias={alias}")  # both show [1, 2, 3, 4]
print(f"same object? {items is alias}")  # True

# Immutable object — "mutation" creates new objects
greeting = "hello"
other = greeting
greeting = greeting + " world"  # new str object; other unchanged
print(f"greeting={greeting!r}, other={other!r}")

# Tuple unpacking
first, second, third = (10, 20, 30)
print(f"unpacked: {first}, {second}, {third}")

# Star unpacking
head, *middle, tail = [1, 2, 3, 4, 5]
print(f"head={head}, middle={middle}, tail={tail}")

# Swapping without a temp variable
a, b = 1, 2
a, b = b, a
print(f"after swap: a={a}, b={b}")

# id() shows object identity — useful when debugging aliasing
nums_a = [1, 2]
nums_b = [1, 2]
print(f"equal values, different objects: {nums_a == nums_b}, {nums_a is nums_b}")
''',
            notes=[
                "Variables are labels, not boxes — `a = b` for objects never copies unless you explicitly copy (e.g. `list(b)` or `b.copy()`).",
                "Never write `x = y = []` or `x = y = {}` — both names share one mutable object.",
                "Integers and strings are immutable — `+=` on str/int creates a new object and rebinds the name.",
                "Use `is` for identity checks (`None`, singletons); use `==` for value equality.",
                "PEP 8 naming is convention, not enforced — but senior Python codebases treat it as mandatory.",
            ],
        ),

        # ── 4. types ──────────────────────────────────────────────────────────
        Lesson(
            id="types",
            category="Basics",
            title="Basic Types & Conversions",
            description="""<p>Python is <b>dynamically typed at runtime</b> — any name can be rebound to
any type. For senior-level code, you add <b>type hints</b> that static checkers
(mypy, pyright) verify without affecting runtime behaviour. Think of hints as
documentation that CI can enforce, similar to TypeScript but optional until you
turn the checker on.</p>

<h3>Core built-in types</h3>
<ul>
  <li><code>int</code> — arbitrary-precision integers. No separate <code>bigint</code>;
  <code>10**100</code> just works.</li>
  <li><code>float</code> — IEEE 754 double (like JS <code>number</code>). Use
  <code>decimal.Decimal</code> for money (stdlib).</li>
  <li><code>bool</code> — subclass of <code>int</code>; only <code>True</code> and
  <code>False</code>. Subclass of int historically — <code>True + True == 2</code>.</li>
  <li><code>str</code> — immutable Unicode text. Use single or double quotes;
  triple quotes for multiline.</li>
  <li><code>None</code> — singleton of type <code>NoneType</code>. The only "null".</li>
</ul>

<h3>Truthy and falsy</h3>
<p>Unlike TS, Python has broad truthiness in <code>if</code> conditions:</p>
<ul>
  <li>Falsy: <code>False</code>, <code>0</code>, <code>0.0</code>, <code>""</code>,
  <code>[]</code>, <code>{}</code>, <code>set()</code>, <code>None</code></li>
  <li>Everything else is truthy — including <code>[0]</code> and <code>"false"</code></li>
</ul>

<h3>Type hints preview</h3>
<pre>def greet(name: str, times: int = 1) -> str:
    return (name + "! ") * times

scores: dict[str, int] = {"alice": 95}
maybe: int | None = None        # Python 3.10+ union syntax
items: list[str] = []</pre>
<p>Hints are stored in <code>__annotations__</code> but ignored at runtime unless
you use a runtime checker library.</p>

<h3>Conversions</h3>
<table style="border-collapse:collapse;width:100%;font-size:0.9em">
  <thead>
    <tr style="background:#1e1e2e;color:#cdd6f4">
      <th style="padding:6px 12px;text-align:left;border:1px solid #45475a">Goal</th>
      <th style="padding:6px 12px;text-align:left;border:1px solid #45475a">Python</th>
      <th style="padding:6px 12px;text-align:left;border:1px solid #45475a">Notes</th>
    </tr>
  </thead>
  <tbody>
    <tr><td style="padding:5px 12px;border:1px solid #45475a">String → int</td>
        <td style="padding:5px 12px;border:1px solid #45475a"><code>int("42")</code></td>
        <td style="padding:5px 12px;border:1px solid #45475a">Raises <code>ValueError</code> on bad input</td></tr>
    <tr><td style="padding:5px 12px;border:1px solid #45475a">String → float</td>
        <td style="padding:5px 12px;border:1px solid #45475a"><code>float("3.14")</code></td>
        <td style="padding:5px 12px;border:1px solid #45475a">Same</td></tr>
    <tr><td style="padding:5px 12px;border:1px solid #45475a">Anything → str</td>
        <td style="padding:5px 12px;border:1px solid #45475a"><code>str(x)</code>, <code>f"{x}"</code></td>
        <td style="padding:5px 12px;border:1px solid #45475a">f-strings call <code>__format__</code></td></tr>
    <tr><td style="padding:5px 12px;border:1px solid #45475a">Safe parse</td>
        <td style="padding:5px 12px;border:1px solid #45475a"><code>try/except ValueError</code></td>
        <td style="padding:5px 12px;border:1px solid #45475a">No built-in <code>parseInt</code> with NaN</td></tr>
    <tr><td style="padding:5px 12px;border:1px solid #45475a">Check type at runtime</td>
        <td style="padding:5px 12px;border:1px solid #45475a"><code>isinstance(x, int)</code></td>
        <td style="padding:5px 12px;border:1px solid #45475a">Prefer over <code>type(x) == int</code></td></tr>
  </tbody>
</table>""",
            code='''# --- Core types ---
count: int = 42
pi: float = 3.141_592_653_589_793
label: str = "Python"
active: bool = True
missing: None = None

print(f"int={count}, float={pi:.4f}, str={label!r}, bool={active}, none={missing}")

# Arbitrary-precision int — no overflow
big = 10**50
print(f"10**50 has {len(str(big))} digits")

# --- Truthiness ---
for value in [0, 1, "", "hi", [], [0], None, False]:
    print(f"  bool({value!r:8}) = {bool(value)}")

# --- Type hints on a function ---
def clamp(value: float, low: float, high: float) -> float:
    if value < low:
        return low
    if value > high:
        return high
    return value

print(f"clamp(150, 0, 100) = {clamp(150, 0, 100)}")
print(f"clamp(-5, 0, 100) = {clamp(-5, 0, 100)}")

# --- Conversions ---
raw = "255"
n = int(raw)
f = float("3.14")
s = str(42)
print(f"int({raw!r})={n}, float('3.14')={f}, str(42)={s!r}")

# isinstance respects inheritance (bool is a subclass of int)
print(f"isinstance(True, int) = {isinstance(True, int)}")

# Safe conversion pattern
def safe_int(text: str) -> int | None:
    try:
        return int(text.strip())
    except ValueError:
        return None

for candidate in ("42", " 99 ", "nope"):
    print(f"safe_int({candidate!r}) = {safe_int(candidate)!r}")

# str details: len() counts code points in Unicode strings
emoji = "🐍🐍🐍"
print(f"{emoji!r} → len={len(emoji)} chars")
''',
            notes=[
                "Python 3 `int` has unlimited precision — no `Number.MAX_SAFE_INTEGER` concerns.",
                "`bool` is a subclass of `int` — `True == 1` and `False == 0`, but prefer explicit comparisons.",
                "Use `isinstance(x, int)` not `type(x) == int` — the former handles subclasses correctly.",
                "Type hints are not enforced at runtime — run mypy or pyright in CI for TS-like guarantees.",
                "For money, never use `float` — use `decimal.Decimal` from the standard library.",
            ],
        ),

        # ── 5. constants ──────────────────────────────────────────────────────
        Lesson(
            id="constants",
            category="Basics",
            title="Constants & Enums",
            description="""<p>Python has <b>no true compile-time constants</b> like Rust's <code>const</code>
or TypeScript's <code>const</code> bindings. Instead, Python culture uses
<b>naming conventions</b>, the <code>enum</code> module, and <code>typing.Final</code>
to communicate intent to humans and static checkers.</p>

<h3>UPPER_SNAKE_CASE convention</h3>
<p>Module-level values that should not change are written in all caps. Python
will not stop you from reassigning them — code review and lint rules
(e.g. ruff) enforce the contract.</p>
<pre>MAX_RETRIES = 3
DEFAULT_TIMEOUT_SECONDS = 30.0
API_BASE_URL = "https://api.example.com"</pre>

<h3>enum.Enum — named constants with exhaustiveness</h3>
<p>Instead of magic strings or integer codes, define an <code>Enum</code>. Members
are singletons; comparing with <code>is</code> is idiomatic. Enums work cleanly
with <code>match/case</code> and prevent typos that plague string constants.</p>
<pre>class Status(Enum):
    PENDING = "pending"
    ACTIVE = "active"
    DONE = "done"</pre>

<h3>typing.Final — tell the type checker "do not reassign"</h3>
<pre>from typing import Final

MAX_CONNECTIONS: Final = 100
MAX_CONNECTIONS = 200  # mypy/pyright error</pre>
<p><code>Final</code> is a static-only annotation — Python runtime allows the
reassignment, but CI fails. Use it for module-level config and class attributes
that must not be shadowed.</p>

<h3>When to use which</h3>
<ul>
  <li><b>Simple scalar config</b> → <code>UPPER_SNAKE</code> + <code>Final</code></li>
  <li><b>Fixed set of related values</b> → <code>enum.Enum</code> or <code>enum.StrEnum</code> (3.11+)</li>
  <li><b>Algorithm-local magic numbers</b> → lowercase inside a function (not exported)</li>
  <li><b>Immutable collections</b> → <code>tuple</code> or <code>frozenset</code>, optionally wrapped in <code>Final</code></li>
</ul>""",
            code='''from enum import Enum, StrEnum, auto
from typing import Final

# Module-level constants — convention: UPPER_SNAKE_CASE
SECONDS_PER_MINUTE: Final[int] = 60
SECONDS_PER_HOUR: Final[int] = SECONDS_PER_MINUTE * 60
SECONDS_PER_DAY: Final[int] = SECONDS_PER_HOUR * 24

APP_NAME: Final = "PythonTutor"

# Enum — exhaustiveness-friendly named constants
class CardinalDirection(Enum):
    NORTH = auto()
    SOUTH = auto()
    EAST = auto()
    WEST = auto()

def describe(direction: CardinalDirection) -> str:
    match direction:
        case CardinalDirection.NORTH:
            return "heading north ↑"
        case CardinalDirection.SOUTH:
            return "heading south ↓"
        case CardinalDirection.EAST:
            return "heading east →"
        case CardinalDirection.WEST:
            return "heading west ←"

# StrEnum (3.11+) — members ARE strings; great for JSON/API values
class HttpMethod(StrEnum):
    GET = "GET"
    POST = "POST"
    PUT = "PUT"
    DELETE = "DELETE"

print(APP_NAME)
print(f"1 day = {SECONDS_PER_DAY:,} seconds")

for direction in CardinalDirection:
    print(f"  {direction.name}: {describe(direction)}")

# Enum members are singletons — identity comparison works
a = HttpMethod.GET
b = HttpMethod("GET")
print(f"HttpMethod.GET is HttpMethod('GET'): {a is b}")
print(f"method value: {HttpMethod.POST.value!r}")

# Final on a collection — the name cannot be rebound; contents still mutable
ALLOWED_PORTS: Final[tuple[int, ...]] = (8080, 8443, 3000)
print(f"allowed ports: {ALLOWED_PORTS}")

# Function-local "constant" — lowercase, not part of public API
def retry_delay(attempt: int) -> float:
    base_delay = 0.5  # seconds — scoped to this function
    return base_delay * (2 ** (attempt - 1))

for i in range(1, 5):
    print(f"  attempt {i} delay: {retry_delay(i):.2f}s")
''',
            notes=[
                "Python constants are a social contract — UPPER_SNAKE tells readers 'do not reassign'; enforce with Final + linters.",
                "`Enum` members are singletons — compare with `is` or `==`; both work but `is` is faster.",
                "Use `StrEnum` when values must serialize to strings (APIs, config files) — avoids `.value` everywhere.",
                "`Final` is for static checkers only — runtime Python will happily let you reassign unless you add tests/lint rules.",
                "For truly immutable config collections, use `tuple` or `frozenset`, not `list` or `set`.",
            ],
        ),
    ]
