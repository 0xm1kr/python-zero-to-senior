from python_tut.lesson.lesson import Lesson


def lessons() -> list[Lesson]:
    """Interview prep: senior Python cheatsheet."""
    return [
        Lesson(
            id="senior-python-interview-cheatsheet",
            category="Interview Prep",
            title="Senior Python Interview Cheatsheet",
            description="""<p>You've made it through the curriculum. Condensed prep list to keep in your
head the day of the interview — written for <b>senior TypeScript engineers</b>
transitioning to Python backend roles.</p>

<h3>Things they'll ask you to articulate</h3>
<ul>
  <li><b>The GIL</b> — one bytecode-interpreter lock per process; threads help I/O-bound work, not CPU-bound parallelism. Use <code>multiprocessing</code> or native extensions for CPU work.</li>
  <li><b>asyncio vs threading vs multiprocessing</b> — asyncio for concurrent I/O on one thread; threads for blocking I/O libraries; processes for CPU parallelism.</li>
  <li><b>list vs tuple</b> — list is mutable dynamic array; tuple is immutable, hashable when contents are hashable, cheaper and safer as dict keys.</li>
  <li><b>dict internals</b> — hash table, insertion-ordered since 3.7, O(1) average lookup; not thread-safe without a lock.</li>
  <li><b>is vs ==</b> — <code>==</code> value equality; <code>is</code> identity (like <code>Object.is</code> for references). Never <code>x is None</code> vs <code>x == None</code> confusion in reverse.</li>
  <li><b>Mutable default arguments</b> — <code>def f(x=[])</code> is a classic footgun; use <code>None</code> sentinel + fresh list inside.</li>
  <li><b>Context managers</b> — <code>with open(...) as f:</code> guarantees cleanup; implement via <code>__enter__/__exit__</code> or <code>@contextmanager</code>.</li>
  <li><b>Typing philosophy</b> — gradual typing with <code>Protocol</code>, <code>TypedDict</code>, <code>Generic</code>; runtime ignores hints unless you run mypy/pyright.</li>
  <li><b>Exception hierarchy</b> — catch specific exceptions; <code>raise ... from err</code> chains causes (like <code>cause</code> in TS).</li>
  <li><b>Reference counting + cyclic GC</b> — most objects freed immediately; cycles need the generational GC collector.</li>
</ul>

<h3>Things they'll ask you to write</h3>
<ul>
  <li>LRU cache (<code>OrderedDict</code> or dict + linked list).</li>
  <li>Producer/consumer or thread pool with graceful shutdown.</li>
  <li>Rate limiter (token bucket or sliding window).</li>
  <li>Context manager or decorator (timing, retry, caching).</li>
  <li>One algorithm — typically two-pointers, BFS, or DP-easy.</li>
  <li>Parse/transform data with stdlib (<code>json</code>, <code>csv</code>, <code>pathlib</code>).</li>
</ul>

<h3>Phrases that signal seniority</h3>
<ul>
  <li>"I'd run mypy/pyright in CI and ruff for lint + format."</li>
  <li>"CPU-bound work belongs in <code>ProcessPoolExecutor</code>, not threads — the GIL."</li>
  <li>"I'd add timeouts to HTTP calls and propagate cancellation with <code>asyncio</code> tasks."</li>
  <li>"Typed dataclasses at the API boundary, plain dicts only at serialization edges."</li>
  <li>"I'd profile with <code>cProfile</code> / <code>py-spy</code> before optimizing."</li>
  <li>"Secrets from env vars via <code>os.environ</code> or pydantic-settings — never hard-coded."</li>
</ul>

<h3>Final-skim docs</h3>
<ul>
  <li><a href="https://docs.python.org/3/tutorial/">The Python Tutorial</a> — official baseline.</li>
  <li><a href="https://docs.python.org/3/library/asyncio.html">asyncio docs</a> — event loop, tasks, gather.</li>
  <li><a href="https://typing.python.org/en/latest/">typing documentation</a> — Protocol, Generics, TypedDict.</li>
  <li><a href="https://docs.astral.sh/ruff/">Ruff</a> — modern linter/formatter replacing flake8 + black.</li>
  <li><a href="https://fastapi.tiangolo.com/">FastAPI</a> — if the role mentions async web APIs.</li>
</ul>

<p>Good luck.</p>""",
            code='''"""One-page senior-Python reference: idioms that show up in interviews."""

from __future__ import annotations

import asyncio
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Protocol


# 1. dataclass — like a TS interface + constructor in one
@dataclass(frozen=True)
class User:
    id: int
    name: str


# 2. Protocol — structural typing (TS interface equivalent)
class Greeter(Protocol):
    def greet(self, name: str) -> str: ...


def say_hello(g: Greeter, name: str) -> str:
    return g.greet(name)


# 3. Context manager — guaranteed cleanup (like using/disposable pattern)
@contextmanager
def tag(label: str) -> Iterator[None]:
    print(f"[{label}] start")
    try:
        yield
    finally:
        print(f"[{label}] done")


# 4. Comprehensions + enumerate + zip — core iteration idioms
def demo_collections() -> None:
    nums = [1, 2, 3, 4, 5]
    squares = [x * x for x in nums]
    evens = {x for x in nums if x % 2 == 0}  # set comprehension
    index_map = {name: i for i, name in enumerate(["alice", "bob", "carol"])}

    pairs = list(zip(["a", "b"], [1, 2]))
    print("squares:", squares)
    print("evens:", evens)
    print("index_map:", index_map)
    print("pairs:", pairs)


# 5. dict get / setdefault / defaultdict patterns
def demo_dict() -> None:
    counts: dict[str, int] = {}
    for word in ("the", "cat", "the", "sat"):
        counts[word] = counts.get(word, 0) + 1
    print("word counts:", counts)


# 6. asyncio skeleton — concurrent I/O without threads
async def fetch_all(urls: list[str]) -> list[str]:
    async def fetch(url: str) -> str:
        await asyncio.sleep(0.01)  # stand-in for I/O
        return f"body:{url}"

    return list(await asyncio.gather(*(fetch(u) for u in urls)))


def main() -> None:
    user = User(1, "Ada")
    print("user:", user)

    class EnGreeter:
        def greet(self, name: str) -> str:
            return f"Hello, {name}!"

    print("greet:", say_hello(EnGreeter(), "world"))

    with tag("demo"):
        demo_collections()
        demo_dict()

    results = asyncio.run(fetch_all(["/a", "/b", "/c"]))
    print("async results:", results)

    # 7. EAFP vs LBYLE — Python prefers try/except over guard clauses
    data = {"key": "value"}
    try:
        print("data['missing']:", data["missing"])
    except KeyError:
        print("KeyError caught — use data.get('missing') in production")

    # 8. __main__ guard — script vs import safety (like if (require.main === module))
    print("\\nReady for senior Python interviews.")


if __name__ == "__main__":
    main()
''',
            notes=[
                "Walk in able to explain GIL + when to pick asyncio vs threading vs multiprocessing without hesitation.",
                "Saying 'I'd add logging/metrics/tracing here' marks you as senior — Python shops expect observability.",
                "Mutable default args, late-binding closures in loops, and 'is' vs '==' are the top three gotcha questions.",
                "Read your code aloud during the interview — Python's explicit style catches bugs quickly.",
            ],
        ),
    ]
