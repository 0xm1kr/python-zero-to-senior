from python_tut.lesson.lesson import Lesson


def lessons() -> list[Lesson]:
    """Tooling: venv/pip, testing, packaging, ruff, type checking."""
    return [
        Lesson(
            id="venv-pip",
            category="Tooling & Packages",
            title="Virtual Environments &amp; pip",
            description="""<p>
  Python dependency isolation lives in <b>virtual environments</b> — the equivalent
  of per-project <code>node_modules</code> + a pinned Node version, but explicit:
  you activate one venv at a time and <code>pip</code> installs into it.
</p>

<h3>Essential commands</h3>
<ul>
  <li><code>python3 -m venv .venv</code> — create a venv in <code>.venv/</code></li>
  <li><code>source .venv/bin/activate</code> — shell hook (macOS/Linux)</li>
  <li><code>pip install httpx</code> — install a package into the active venv</li>
  <li><code>pip freeze &gt; requirements.txt</code> — lock exact versions</li>
  <li><code>pip install -r requirements.txt</code> — reproduce an environment</li>
  <li><code>pip install -e ".[dev]"</code> — editable install of your own project</li>
</ul>

<h3>vs npm</h3>
<table>
  <tr><th>Python</th><th>Node</th></tr>
  <tr><td><code>python3 -m venv .venv</code></td><td><code>nvm use 20</code> + project dir</td></tr>
  <tr><td><code>pip install pkg</code></td><td><code>npm install pkg</code></td></tr>
  <tr><td><code>requirements.txt</code></td><td><code>package-lock.json</code></td></tr>
  <tr><td><code>pyproject.toml</code></td><td><code>package.json</code></td></tr>
</table>

<h3>Senior habits</h3>
<ul>
  <li>Never install project deps globally — CI and Docker should create a fresh venv every run</li>
  <li>Commit <code>requirements.txt</code> or use a lockfile tool (<code>pip-tools</code>, <code>uv lock</code>)</li>
  <li>Add <code>.venv/</code> to <code>.gitignore</code> — environments are reproducible, not portable</li>
  <li>Use <code>python3 -m pip</code> instead of bare <code>pip</code> to guarantee the right interpreter</li>
</ul>""",
            code="""from __future__ import annotations

import os
import sys
from pathlib import Path


def show_environment() -> None:
    print("executable:", sys.executable)
    print("version:", sys.version.split()[0])
    print("prefix:", sys.prefix)
    in_venv = sys.prefix != getattr(sys, "base_prefix", sys.prefix)
    print("in virtualenv:", in_venv)
    print("VIRTUAL_ENV:", os.environ.get("VIRTUAL_ENV", "(not set)"))


def parse_requirements(text: str) -> list[tuple[str, str | None]]:
    # Minimal requirements.txt parser — pip itself is more featureful.
    specs: list[tuple[str, str | None]] = []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "==" in line:
            name, version = line.split("==", 1)
            specs.append((name.strip(), version.strip()))
        else:
            specs.append((line, None))
    return specs


def simulate_install(specs: list[tuple[str, str | None]]) -> dict[str, str]:
    # Pretend site-packages — real installs need pip in a venv.
    installed: dict[str, str] = {}
    for name, version in specs:
        installed[name.lower()] = version or "latest"
    return installed


def main() -> None:
    print("=== Current interpreter ===")
    show_environment()

    print("\\n=== Typical workflow (run in your terminal) ===")
    steps = [
        "python3 -m venv .venv",
        "source .venv/bin/activate   # Windows: .venv\\\\Scripts\\\\activate",
        "python -m pip install --upgrade pip",
        "python -m pip install httpx pytest ruff",
        "python -m pip freeze > requirements.txt",
    ]
    for i, step in enumerate(steps, 1):
        print(f"  {i}. {step}")

    print("\\n=== Parse a sample requirements.txt ===")
    sample = \"\"\"\
# web stack
httpx==0.27.0
fastapi>=0.110.0
# dev tools
ruff
\"\"\"
    specs = parse_requirements(sample)
    print("parsed:", specs)

    installed = simulate_install(specs)
    print("would install:", installed)

    print("\\n=== Project layout ===")
    layout = [
        "my-service/",
        "  pyproject.toml      # project metadata + deps (modern)",
        "  requirements.txt    # locked deps (legacy but still common)",
        "  .venv/              # local venv (gitignored)",
        "  src/my_service/",
        "  tests/",
    ]
    print("\\n".join(layout))


if __name__ == "__main__":
    main()
""",
            notes=[
                "python3 -m venv .venv creates an isolated interpreter — always prefer over global pip install.",
                "Use python -m pip (not bare pip) to ensure packages install into the interpreter you intend.",
                "requirements.txt pins exact versions; pyproject.toml declares intent — use both or a lockfile tool.",
                "Editable installs (pip install -e .) symlink your source — changes reflect immediately during development.",
                "In Docker/CI, create venv or use pip --target — never rely on a developer's global site-packages.",
            ],
        ),
        Lesson(
            id="pytest",
            category="Tooling & Packages",
            title="Testing: unittest (stdlib) &amp; pytest patterns",
            description="""<p>
  Python ships <code>unittest</code> in the stdlib (modelled on JUnit) — it runs
  everywhere with zero installs. <b>pytest</b> is the industry standard for new
  projects: less boilerplate, rich fixtures, parametrize, and a huge plugin ecosystem.
</p>

<h3>unittest (runs in this playground)</h3>
<ul>
  <li>Subclass <code>unittest.TestCase</code> or use <code>unittest.TestCase</code> methods</li>
  <li>Methods named <code>test_*</code> are discovered automatically</li>
  <li><code>self.assertEqual</code>, <code>self.assertRaises</code> — explicit assertions</li>
  <li>Run with <code>python -m unittest</code> or <code>unittest.main()</code></li>
</ul>

<h3>pytest equivalents (install separately)</h3>
<ul>
  <li>Plain <code>assert x == y</code> — pytest rewrites asserts for better failure output</li>
  <li><code>@pytest.fixture</code> — dependency injection for test setup (like beforeEach on steroids)</li>
  <li><code>@pytest.mark.parametrize("a,b,expected", [...])</code> — table-driven tests</li>
  <li><code>pytest.raises(ValueError)</code> — context manager for expected exceptions</li>
  <li><code>pytest test_file.py -k "pattern"</code> — filter tests; <code>-x</code> stop on first failure</li>
</ul>

<h3>Compare to Jest/Vitest</h3>
<p>
  pytest feels closest to Jest: minimal boilerplate, fixtures ≈ setup hooks,
  parametrize ≈ <code>test.each</code>. unittest feels like xUnit/JUnit — verbose
  but zero dependencies.
</p>""",
            code="""from __future__ import annotations

import unittest


def slugify(text: str) -> str:
    return "-".join(text.lower().split())


def parse_port(raw: str) -> int:
    port = int(raw)
    if not 1 <= port <= 65535:
        raise ValueError("port out of range")
    return port


class TestSlugify(unittest.TestCase):
    def test_basic(self) -> None:
        self.assertEqual(slugify("Hello World"), "hello-world")

    def test_extra_spaces(self) -> None:
        self.assertEqual(slugify("  foo   bar  "), "foo-bar")


class TestParsePort(unittest.TestCase):
    def test_valid(self) -> None:
        self.assertEqual(parse_port("8080"), 8080)

    def test_invalid_range(self) -> None:
        with self.assertRaises(ValueError):
            parse_port("99999")

    def test_non_numeric(self) -> None:
        with self.assertRaises(ValueError):
            parse_port("abc")


# --- pytest-style equivalents (comments — require `pip install pytest`) ---
#
# def test_slugify_basic():
#     assert slugify("Hello World") == "hello-world"
#
# @pytest.fixture
# def sample_headers():
#     return {"Authorization": "Bearer tok"}
#
# @pytest.mark.parametrize("raw,expected", [
#     ("80", 80),
#     ("443", 443),
# ])
# def test_parse_port_valid(raw, expected):
#     assert parse_port(raw) == expected
#
# def test_parse_port_invalid():
#     with pytest.raises(ValueError):
#         parse_port("0")


def main() -> None:
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    suite.addTests(loader.loadTestsFromTestCase(TestSlugify))
    suite.addTests(loader.loadTestsFromTestCase(TestParsePort))
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    if not result.wasSuccessful():
        raise SystemExit(1)
    print("\\nAll tests passed. In a real project: pytest -q")


if __name__ == "__main__":
    main()
""",
            notes=[
                "unittest is stdlib — use it when you cannot add dependencies; pytest when you can (almost always).",
                "Run tests with python -m unittest discover -s tests for a tests/ directory layout.",
                "pytest fixtures replace setUp/tearDown boilerplate — scope='module' for expensive one-time setup.",
                "Keep tests fast and isolated — no real network; use unittest.mock.patch or pytest monkeypatch.",
                "CI one-liner: pytest --cov=src --cov-report=term-missing -q (requires pytest-cov plugin).",
            ],
        ),
        Lesson(
            id="packaging",
            category="Tooling & Packages",
            title="Project Packaging with pyproject.toml",
            description="""<p>
  Modern Python projects declare metadata and dependencies in
  <code>pyproject.toml</code> — the equivalent of <code>package.json</code>.
  <code>setuptools</code> (or <code>hatchling</code>, <code>poetry</code>,
  <code>uv</code>) reads it to build wheels and install your package.
</p>

<h3>Minimal pyproject.toml</h3>
<pre><code>[project]
name = "my-service"
version = "0.1.0"
requires-python = "&gt;=3.10"
dependencies = ["httpx&gt;=0.27"]

[project.optional-dependencies]
dev = ["pytest", "ruff", "mypy"]

[build-system]
requires = ["setuptools&gt;=68"]
build-backend = "setuptools.build_meta"
</code></pre>

<h3>Layout (src layout recommended)</h3>
<pre><code>my-service/
  pyproject.toml
  src/
    my_service/
      __init__.py
      api.py
  tests/
    test_api.py
</code></pre>

<h3>Key commands</h3>
<ul>
  <li><code>pip install -e ".[dev]"</code> — editable install with dev extras</li>
  <li><code>python -m build</code> — produce sdist + wheel (needs <code>build</code> package)</li>
  <li><code>twine upload dist/*</code> — publish to PyPI</li>
</ul>

<h3>Senior tips</h3>
<ul>
  <li>Use <b>src layout</b> — prevents accidentally importing from the repo root instead of the installed package</li>
  <li>Pin <code>requires-python</code> — prevents install on unsupported interpreters</li>
  <li>Separate runtime deps from dev extras — Docker images shouldn't install pytest</li>
</ul>""",
            code="""from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType


# Simulate a small installable package living under src/my_service/
PACKAGE_SOURCE = \"\"\"\
from __future__ import annotations

__version__ = "0.1.0"

def greet(name: str) -> str:
    return f"Hello, {name}!"
\"\"\"

PYPROJECT_EXAMPLE = \"\"\"\
[project]
name = "my-service"
version = "0.1.0"
requires-python = ">=3.10"
dependencies = []

[project.optional-dependencies]
dev = ["pytest", "ruff"]

[build-system]
requires = ["setuptools>=68"]
build-backend = "setuptools.build_meta"

[tool.setuptools.packages.find]
where = ["src"]
\"\"\"


def load_inline_package(source: str, name: str = "my_service") -> ModuleType:
    \"\"\"Load package code as a module — simulates `pip install -e .`.\"\"\"
    mod = ModuleType(name)
    mod.__dict__["__version__"] = "0.1.0"
    exec(compile(source, f"<{name}>", "exec"), mod.__dict__)
    sys.modules[name] = mod
    return mod


def validate_pyproject(text: str) -> dict[str, str]:
    \"\"\"Tiny TOML-ish parser for demo — use tomllib (3.11+) or tomli in production.\"\"\"
    info: dict[str, str] = {}
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("name ="):
            info["name"] = line.split("=", 1)[1].strip().strip('"')
        if line.startswith("version ="):
            info["version"] = line.split("=", 1)[1].strip().strip('"')
        if line.startswith("requires-python ="):
            info["requires-python"] = line.split("=", 1)[1].strip().strip('"')
    return info


def main() -> None:
    print("=== Example pyproject.toml ===")
    print(PYPROJECT_EXAMPLE)

    meta = validate_pyproject(PYPROJECT_EXAMPLE)
    print("\\nparsed metadata:", meta)

    pkg = load_inline_package(PACKAGE_SOURCE)
    print("\\npackage version:", pkg.__version__)
    print("greet('Python'):", pkg.greet("Python"))

    print("\\n=== Real-world workflow ===")
    for step in [
        'pip install -e ".[dev]"     # editable install',
        "python -m build               # create dist/*.whl",
        "pip install dist/*.whl        # install the built wheel",
    ]:
        print(" ", step)

    print("\\n=== Why src/ layout? ===")
    print("  Import my_service only from site-packages, never from repo root by accident.")


if __name__ == "__main__":
    main()
""",
            notes=[
                "pyproject.toml is the single source of truth — PEP 621 [project] table replaces setup.py for metadata.",
                "src layout (src/my_service/) prevents accidental imports during development — use it for libraries.",
                "Optional dependencies ([project.optional-dependencies]) keep dev tools out of production installs.",
                "Editable install (-e) symlinks source — ideal for monorepos and local package development.",
                "Publish wheels (.whl) not just sdists — wheels install faster and don't require build tools on the client.",
            ],
        ),
        Lesson(
            id="ruff-format",
            category="Tooling & Packages",
            title="Ruff: Linting &amp; Formatting",
            description="""<p>
  <b>Ruff</b> is a Rust-based linter and formatter that replaces Flake8, isort,
  Black, and dozens of other tools — one binary, extremely fast. Think
  <b>ESLint + Prettier</b> in a single devDependency that runs in milliseconds.
</p>

<h3>Essential commands</h3>
<ul>
  <li><code>ruff check .</code> — lint (imports, bugs, style)</li>
  <li><code>ruff check . --fix</code> — auto-fix safe issues</li>
  <li><code>ruff format .</code> — format code (Black-compatible)</li>
  <li><code>ruff check . --select I</code> — isort-style import sorting</li>
</ul>

<h3>pyproject.toml configuration</h3>
<pre><code>[tool.ruff]
line-length = 88
target-version = "py310"

[tool.ruff.lint]
select = ["E", "F", "I", "UP"]  # pycodestyle, pyflakes, isort, pyupgrade
</code></pre>

<h3>CI integration</h3>
<pre><code>ruff check .          # fail on lint violations
ruff format --check . # fail if formatting differs
</code></pre>

<h3>What Ruff catches (examples in code panel)</h3>
<ul>
  <li>Unused imports (<code>F401</code>)</li>
  <li>Mutable default arguments (<code>B006</code> with flake8-bugbear rules)</li>
  <li>Old-style typing (<code>List</code> → <code>list</code> with <code>UP</code> rules)</li>
  <li>Unsorted imports (<code>I</code> rules)</li>
</ul>
<p>
  This playground runs the code as-is — comments mark what Ruff would flag or fix.
</p>""",
            code="""from __future__ import annotations

# ruff: noqa — this lesson intentionally shows patterns Ruff would fix in comments


def add(a: int, b: int) -> int:
    return a + b  # ruff format: consistent spacing, trailing commas in multiline calls


def total(values: list[int]) -> int:
    # Before ruff/pyupgrade: from typing import List; values: List[int]
    return sum(values)


def make_default_items(item: str, bucket=None) -> list[str]:  # noqa: B006 demo
    # ruff (bugbear): mutable default — use None and create inside
    if bucket is None:
        bucket = []
    bucket.append(item)
    return bucket


def first_positive(numbers: list[int]) -> int | None:
    for n in numbers:
        if n > 0:
            return n
    return None
    # ruff: unreachable code after return would be flagged if present


def main() -> None:
    print("add(2, 3) =", add(2, 3))
    print("total =", total([1, 2, 3, 4]))
    print("first_positive =", first_positive([-1, 0, 5, 2]))

    a = make_default_items("alpha")
    b = make_default_items("beta")
    print("separate lists:", a, b)

    print("\\n=== Run locally ===")
    cmds = [
        "pip install ruff",
        "ruff check . --fix",
        "ruff format .",
        "ruff check . && ruff format --check .  # CI",
    ]
    for cmd in cmds:
        print(" ", cmd)


if __name__ == "__main__":
    main()
""",
            notes=[
                "Ruff replaces Flake8 + isort + Black — one tool, sub-second runs on large codebases.",
                "ruff format is Black-compatible — switching formatters is painless.",
                "Enable pyupgrade rules (UP) to modernize typing syntax automatically (List → list).",
                "Add ruff check and ruff format --check to CI — same pattern as eslint + prettier --check.",
                "Use # noqa: CODE on the rare line where a lint is intentionally suppressed — never file-wide.",
            ],
        ),
        Lesson(
            id="type-checking",
            category="Tooling & Packages",
            title="Static Type Checking (mypy / Pyright)",
            description="""<p>
  Python type hints are optional at runtime — CPython ignores them. Static
  analyzers (<b>mypy</b>, <b>Pyright</b>/<b>Pylance</b>) use them to catch bugs
  before execution, similar to TypeScript's compile step but opt-in.
</p>

<h3>Core typing building blocks</h3>
<ul>
  <li><code>list[int]</code>, <code>dict[str, float]</code> — generics (3.9+ built-in syntax)</li>
  <li><code>X | None</code> — optional value (3.10+ union syntax)</li>
  <li><code>Callable[[int, str], bool]</code> — function signatures</li>
  <li><code>Protocol</code> — structural typing (like TS interfaces)</li>
  <li><code>TypeVar</code>, <code>Generic</code> — generic functions and classes</li>
  <li><code>TypedDict</code>, <code>NamedTuple</code> — typed dict shapes and records</li>
</ul>

<h3>Running checkers</h3>
<ul>
  <li><code>mypy src/</code> — the original static checker; strict mode catches the most</li>
  <li><code>pyright</code> / Pylance in VS Code — fast, powers editor inline errors</li>
  <li><code>pyrefly</code> — Meta's newer checker (emerging)</li>
</ul>

<h3>Senior practices</h3>
<ul>
  <li>Enable strict gradually: <code>disallow_untyped_defs</code>, <code>no_implicit_optional</code></li>
  <li>Type public APIs first — internal helpers can stay untyped early on</li>
  <li>Use <code>typing.cast</code> sparingly — it's an escape hatch, not a fix</li>
  <li>For pydantic/FastAPI, models generate runtime + static validation together</li>
</ul>""",
            code="""from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Protocol, TypeVar

T = TypeVar("T")


class SupportsClose(Protocol):
    def close(self) -> None: ...


def first(items: list[T]) -> T | None:
    return items[0] if items else None


def apply_twice(fn: Callable[[int], int], value: int) -> int:
    return fn(fn(value))


@dataclass(frozen=True)
class User:
    id: int
    email: str
    active: bool = True


def active_emails(users: list[User]) -> list[str]:
    return [u.email for u in users if u.active]


def ensure_closed(resource: SupportsClose) -> None:
    resource.close()


class FakeHandle:
    def close(self) -> None:
        print("handle closed")


def main() -> None:
    nums: list[int] = [10, 20, 30]
    print("first:", first(nums))
    print("first empty:", first([]))

    double = lambda x: x * 2
    print("apply_twice:", apply_twice(double, 3))

    users = [
        User(1, "alice@example.com"),
        User(2, "bob@example.com", active=False),
    ]
    print("active emails:", active_emails(users))

    ensure_closed(FakeHandle())

    print("\\n=== Run static checkers locally ===")
    for cmd in [
        "pip install mypy pyright",
        "mypy this_file.py --strict",
        "pyright this_file.py",
    ]:
        print(" ", cmd)

    # mypy would catch: first("not-a-list")  # error: Argument 1 has incompatible type "str"
    print("\\nTypes are erased at runtime:")
    print("  first.__annotations__ =", first.__annotations__)


if __name__ == "__main__":
    main()
""",
            notes=[
                "Type hints are not enforced at runtime — you need mypy or Pyright in CI/editor for safety.",
                "Use X | None (3.10+) instead of Optional[X] — modern, matches TypeScript union syntax.",
                "Protocol enables structural subtyping — if it has .close(), it satisfies SupportsClose.",
                "Start with public function signatures; --strict mypy on new modules, loosen legacy code gradually.",
                "Pyright/Pylance in VS Code gives TS-like inline errors — run the same checker in CI for parity.",
            ],
        ),
    ]
