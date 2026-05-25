from python_tut.lesson.lesson import Lesson


def lessons() -> list[Lesson]:
    """Memory: reference semantics, __slots__, profiling."""
    return [
        Lesson(
            id="reference-semantics",
            category="Memory & Performance",
            title="Reference Semantics: Identity vs Equality",
            description="""
<p>Python variables are <b>names bound to objects</b>, not boxes holding values.
Unlike TypeScript primitives (which copy by value), most Python objects are passed
<b>by reference</b> — assignment and function calls share the same object in memory.</p>

<h3>is vs ==</h3>
<ul>
  <li><code>==</code> — value equality (calls <code>__eq__</code>)</li>
  <li><code>is</code> — identity: same object in memory (like comparing pointers)</li>
</ul>
<p>Never use <code>is</code> for string or int comparison except with sentinel objects
like <code>None</code>, <code>True</code>, <code>False</code>.</p>

<h3>Mutable aliasing</h3>
<p>Two names can refer to the same list. Mutating through one name affects the other —
the classic source of "why did my data change?" bugs:</p>
<pre><code>a = [1, 2, 3]
b = a          # b points to the same list
b.append(4)    # a is now [1, 2, 3, 4]</code></pre>

<h3>Copy strategies</h3>
<ul>
  <li><code>list.copy()</code> / <code>dict.copy()</code> — shallow copy (nested objects shared)</li>
  <li><code>copy.deepcopy(obj)</code> — recursive copy for nested structures</li>
</ul>

<h3>Small ints and interned strings</h3>
<p>CPython caches small integers and some strings, so <code>is</code> may appear to work
for <code>a = 256; b = 256; a is b</code> — but this is an implementation detail.
Always use <code>==</code> for value comparison.</p>

<h3>TS comparison</h3>
<p>Python lists/dicts behave like TS arrays/objects passed without spreading —
mutations are visible to all holders of the reference.</p>
""",
            code='''from __future__ import annotations

import copy


def mutate_in_place(items: list[int]) -> None:
    items.append(99)


def main() -> None:
    a = [1, 2, 3]
    b = a
    b.append(4)
    print("a after b.append(4):", a)
    print("a is b:", a is b)

    c = a.copy()
    c.append(5)
    print("a after c.append(5):", a)
    print("a is c:", a is c)

    nested = {"users": [{"name": "Alice"}]}
    shallow = nested.copy()
    shallow["users"][0]["name"] = "Bob"
    print("nested after shallow mutate:", nested)

    deep = copy.deepcopy(nested)
    deep["users"][0]["name"] = "Carol"
    print("nested after deepcopy mutate:", nested)
    print("deep name:", deep["users"][0]["name"])

    x = 256
    y = 256
    print("256 is 256 (cached):", x is y)
    big_a = 1000
    big_b = 1000
    print("1000 is 1000 (not guaranteed):", big_a is big_b)
    print("1000 == 1000:", big_a == big_b)

    original = [10, 20]
    mutate_in_place(original)
    print("after mutate_in_place:", original)


if __name__ == "__main__":
    main()
''',
            notes=[
                "Variables bind names to objects — assignment does not copy mutable objects.",
                "Use == for value equality; reserve `is` for None and sentinel identity checks.",
                "list.copy() / dict.copy() are shallow — nested mutable objects are still shared.",
                "copy.deepcopy() recursively copies nested structures when isolation is required.",
                "Small-int caching makes `is` misleading — never rely on identity for numeric equality.",
            ],
        ),
        Lesson(
            id="slots-and-optimization",
            category="Memory & Performance",
            title="__slots__ and Instance Memory",
            description="""
<p>By default, Python instances store attributes in a per-object <code>__dict__</code>
— a hash map that adds memory overhead per instance. For classes with a fixed set of
attributes created at scale (millions of rows), <code>__slots__</code> can cut memory
significantly.</p>

<h3>How __slots__ works</h3>
<pre><code>class Point:
    __slots__ = ("x", "y")
    def __init__(self, x: float, y: float) -> None:
        self.x = x
        self.y = y</code></pre>
<p>Instances get fixed C-level slots instead of a <code>__dict__</code>. You cannot add
arbitrary attributes at runtime.</p>

<h3>Trade-offs</h3>
<ul>
  <li><b>Pros:</b> lower memory, slightly faster attribute access, catches typos
      (<code>self.z = 1</code> raises <code>AttributeError</code>)</li>
  <li><b>Cons:</b> no dynamic attributes, no weakrefs by default (unless
      <code>"__weakref__"</code> in slots), multiple inheritance gets tricky</li>
</ul>

<h3>When to use</h3>
<p>Data classes holding millions of records (ORM rows, game entities, parsed CSV rows).
For typical application code with dozens of instances, the savings are negligible —
profile first.</p>

<h3>dataclass(slots=True)</h3>
<p>Python 3.10+ <code>@dataclass(slots=True)</code> generates <code>__slots__</code>
automatically — preferred over hand-writing slots for data containers.</p>

<h3>Measuring</h3>
<p>Use <code>sys.getsizeof</code> for a rough per-object size comparison. It does not
include referenced object memory — pair with profiling for real workloads.</p>
""",
            code='''from __future__ import annotations

import sys
from dataclasses import dataclass


class PointDict:
    def __init__(self, x: float, y: float, label: str) -> None:
        self.x = x
        self.y = y
        self.label = label


class PointSlots:
    __slots__ = ("x", "y", "label")

    def __init__(self, x: float, y: float, label: str) -> None:
        self.x = x
        self.y = y
        self.label = label


@dataclass(slots=True)
class PointDataclass:
    x: float
    y: float
    label: str


def build_many(cls: type, n: int) -> list[object]:
    return [cls(float(i), float(i + 1), f"p{i}") for i in range(n)]


def main() -> None:
    p_dict = PointDict(1.0, 2.0, "a")
    p_slots = PointSlots(1.0, 2.0, "a")
    p_dc = PointDataclass(1.0, 2.0, "a")

    print("PointDict has __dict__:", hasattr(p_dict, "__dict__"))
    print("PointSlots has __dict__:", hasattr(p_slots, "__dict__"))

    print("sizeof PointDict:     ", sys.getsizeof(p_dict))
    print("sizeof PointSlots:    ", sys.getsizeof(p_slots))
    print("sizeof PointDataclass:", sys.getsizeof(p_dc))

    try:
        p_slots.extra = 1  # type: ignore[attr-defined]
    except AttributeError as e:
        print("slots blocks dynamic attrs:", e)

    n = 100_000
    dict_objs = build_many(PointDict, n)
    slot_objs = build_many(PointSlots, n)
    dc_objs = build_many(PointDataclass, n)

    dict_bytes = sum(sys.getsizeof(o) for o in dict_objs)
    slot_bytes = sum(sys.getsizeof(o) for o in slot_objs)
    dc_bytes = sum(sys.getsizeof(o) for o in dc_objs)

    print()
    print(f"{n} instances — sum of getsizeof (approximate):")
    print(f"  PointDict:      {dict_bytes:,} bytes")
    print(f"  PointSlots:     {slot_bytes:,} bytes")
    print(f"  PointDataclass: {dc_bytes:,} bytes")
    print(f"  slots savings:  {dict_bytes - slot_bytes:,} bytes ({100*(dict_bytes-slot_bytes)/dict_bytes:.0f}%)")


if __name__ == "__main__":
    main()
''',
            notes=[
                "Default instances use __dict__ — flexible but heavier per object.",
                "__slots__ replaces __dict__ with fixed attribute slots — faster and smaller at scale.",
                "@dataclass(slots=True) (3.10+) is the modern way to opt into slots for data classes.",
                "Slots prevent adding arbitrary attributes — typos fail fast with AttributeError.",
                "Only optimize with slots after profiling — premature micro-optimization adds rigidity.",
            ],
        ),
        Lesson(
            id="profiling",
            category="Memory & Performance",
            title="Profiling with cProfile and timeit",
            description="""
<p>Senior Python engineers <b>measure before optimizing</b>. The stdlib provides
<code>cProfile</code> for where time goes and <code>timeit</code> for micro-benchmarks
of small snippets.</p>

<h3>cProfile — find hot functions</h3>
<pre><code>python -m cProfile -s cumulative script.py</code></pre>
<p>Sort by <code>cumulative</code> to see total time including callees, or
<code>tottime</code> for time spent in the function body itself.</p>

<h3>timeit — compare implementations</h3>
<p>Runs a statement in a tight loop, disabling GC for stability. Use to compare two
approaches — not to predict absolute production latency.</p>

<h3>Common workflow</h3>
<ol>
  <li>Reproduce the slow case with realistic input size</li>
  <li>Profile with <code>cProfile</code> — identify the top 1–2 functions</li>
  <li>Fix the bottleneck (algorithm, allocation, I/O)</li>
  <li>Re-profile to confirm improvement</li>
</ol>

<h3>What to avoid</h3>
<ul>
  <li>Optimizing cold paths that never run in production</li>
  <li>Replacing readable code with clever tricks for nanosecond gains</li>
  <li>Benchmarking without warmup or with debug logging enabled</li>
</ul>

<h3>Beyond stdlib (describe only)</h3>
<p><code>py-spy</code> samples production processes without code changes.
<code>memray</code> tracks allocations. Use when stdlib profiling points to memory
pressure but not the source.</p>
""",
            code='''from __future__ import annotations

import cProfile
import io
import pstats
import timeit


def sum_squares_loop(n: int) -> int:
    total = 0
    for i in range(n):
        total += i * i
    return total


def sum_squares_builtin(n: int) -> int:
    return sum(i * i for i in range(n))


def run_profile(n: int) -> None:
    profiler = cProfile.Profile()
    profiler.enable()
    result = sum_squares_loop(n)
    profiler.disable()
    print(f"sum_squares_loop({n}) = {result}")

    stream = io.StringIO()
    stats = pstats.Stats(profiler, stream=stream)
    stats.strip_dirs().sort_stats("cumulative").print_stats(5)
    print("Top 5 by cumulative time:")
    print(stream.getvalue())


def benchmark(n: int, repeats: int = 5) -> None:
    loop_time = timeit.timeit(
        stmt="sum_squares_loop(n)",
        setup="from __main__ import sum_squares_loop",
        globals={"n": n},
        number=repeats,
    )
    builtin_time = timeit.timeit(
        stmt="sum_squares_builtin(n)",
        setup="from __main__ import sum_squares_builtin",
        globals={"n": n},
        number=repeats,
    )
    print(f"timeit ({repeats} runs, n={n}):")
    print(f"  loop:    {loop_time:.4f}s total")
    print(f"  builtin: {builtin_time:.4f}s total")
    if loop_time > 0:
        ratio = loop_time / builtin_time if builtin_time else float("inf")
        print(f"  builtin is ~{ratio:.1f}x faster")


def main() -> None:
    n = 200_000
    run_profile(n)
    print()
    benchmark(n)


if __name__ == "__main__":
    main()
''',
            notes=[
                "cProfile shows where time is spent — sort by cumulative to find the real bottlenecks.",
                "timeit is for comparing two implementations of the same logic, not absolute latency.",
                "Profile with production-like data sizes — micro-inputs hide O(n²) surprises.",
                "Fix algorithms and allocations before micro-optimizing syntax.",
                "Run `python -m cProfile -s cumulative script.py` from the CLI for quick ad-hoc profiling.",
            ],
        ),
    ]
