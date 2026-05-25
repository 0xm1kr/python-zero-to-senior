from python_tut.lesson.lesson import Lesson


def lessons() -> list[Lesson]:
    """Senior pitfalls: mutable defaults, late-binding closures, class attrs."""
    return [
        Lesson(
            id="mutable-defaults",
            category="Senior Pitfalls",
            title="Mutable Default Arguments",
            description="""
<p>Default argument values are evaluated <b>once</b> when the function is defined —
not on each call. If the default is a mutable object (<code>list</code>,
<code>dict</code>, <code>set</code>), every call that omits that argument shares
the <b>same object</b>.</p>

<h3>The bug</h3>
<pre><code>def add_item(item, bucket=[]):  # BUG: one list for all calls
    bucket.append(item)
    return bucket</code></pre>
<pre><code>&gt;&gt;&gt; add_item("a")
['a']
&gt;&gt;&gt; add_item("b")
['a', 'b']  # surprise — state leaked from the first call</code></pre>

<h3>The fix</h3>
<p>Use <code>None</code> as the sentinel and create a fresh mutable inside the function:</p>
<pre><code>def add_item(item, bucket=None):
    if bucket is None:
        bucket = []
    bucket.append(item)
    return bucket</code></pre>

<h3>Why it happens</h3>
<p>Function defaults live in the function object's <code>__defaults__</code> tuple.
Python does not clone them per invocation — identical to a module-level variable
referenced from multiple call sites.</p>

<h3>Also watch for</h3>
<ul>
  <li><code>def configure(opts: dict = {})</code> — same trap</li>
  <li>Dataclass <code>field(default_factory=list)</code> — correct pattern for mutable
      defaults on classes</li>
  <li>Decorator factories that capture mutable closure state unintentionally</li>
</ul>

<h3>Interview tip</h3>
<p>Explain <b>when</b> defaults are bound (definition time) and show the
<code>None</code> sentinel fix — interviewers want the mechanism, not just the meme.</p>
""",
            code='''from __future__ import annotations

from dataclasses import dataclass, field


def add_item_buggy(item: str, bucket: list[str] = []) -> list[str]:
    bucket.append(item)
    return bucket


def add_item_fixed(item: str, bucket: list[str] | None = None) -> list[str]:
    if bucket is None:
        bucket = []
    bucket.append(item)
    return bucket


@dataclass
class RequestContext:
    tags: list[str] = field(default_factory=list)


def demonstrate_defaults() -> None:
    print("=== Buggy: shared default list ===")
    print("call 1:", add_item_buggy("alpha"))
    print("call 2:", add_item_buggy("beta"))

    print()
    print("=== Fixed: fresh list each call ===")
    print("call 1:", add_item_fixed("alpha"))
    print("call 2:", add_item_fixed("beta"))

    print()
    print("=== Explicit bucket is shared (intentionally) ===")
    shared: list[str] = []
    add_item_fixed("x", shared)
    add_item_fixed("y", shared)
    print("shared bucket:", shared)


def inspect_function_defaults() -> None:
    print()
    print("=== __defaults__ is evaluated once at definition time ===")
    print("add_item_buggy.__defaults__:", add_item_buggy.__defaults__)
    d0 = add_item_buggy.__defaults__[0]
    add_item_buggy("probe")
    d1 = add_item_buggy.__defaults__[0]
    print("same list object?", d0 is d1)


def main() -> None:
    demonstrate_defaults()
    inspect_function_defaults()

    ctx1 = RequestContext()
    ctx2 = RequestContext()
    ctx1.tags.append("auth")
    print()
    print("=== dataclass default_factory ===")
    print("ctx1.tags:", ctx1.tags)
    print("ctx2.tags:", ctx2.tags)
    print("independent lists:", ctx1.tags is not ctx2.tags)


if __name__ == "__main__":
    main()
''',
            notes=[
                "Default arguments are bound at function definition time — not per call.",
                "Never use mutable literals ( [], {}, set() ) as default parameter values.",
                "Use None as sentinel and allocate the mutable object inside the function body.",
                "dataclass field(default_factory=list) is the correct pattern for mutable class defaults.",
                "Inspect fn.__defaults__ to see the shared object — useful when debugging state leaks.",
            ],
        ),
        Lesson(
            id="late-binding-closures",
            category="Senior Pitfalls",
            title="Late-Binding Closures in Loops",
            description="""
<p>Closures capture <b>variables by reference</b>, not by value. When you create
functions inside a loop, they all see the <b>final</b> value of the loop variable
when they eventually run — classic late binding.</p>

<h3>The bug</h3>
<pre><code>funcs = []
for i in range(3):
    funcs.append(lambda: i)
[f() for f in funcs]  # [2, 2, 2] — not [0, 1, 2]</code></pre>

<h3>Why</h3>
<p>All three lambdas close over the same name <code>i</code>. When called after the
loop, <code>i</code> is <code>2</code>.</p>

<h3>Fix 1: default argument binding</h3>
<pre><code>lambda i=i: i</code></pre>
<p>Default arguments are evaluated at <b>function creation</b> time — each lambda
gets its own frozen copy of <code>i</code>.</p>

<h3>Fix 2: functools.partial</h3>
<pre><code>from functools import partial
partial(lambda x: x, i)</code></pre>

<h3>Fix 3: factory function</h3>
<pre><code>def make_fn(n): return lambda: n</code></pre>

<h3>Also appears in</h3>
<ul>
  <li><code>tkinter</code> / GUI callbacks registered in loops</li>
  <li><code>asyncio</code> tasks capturing loop variables</li>
  <li>Decorators defined inside loops</li>
</ul>

<h3>TS comparison</h3>
<p><code>var</code> in a JS for-loop had the same issue; <code>let</code> creates a
new binding per iteration. Python has no <code>let</code> — you must bind explicitly.</p>
""",
            code='''from __future__ import annotations

from functools import partial


def make_buggy() -> list:
    funcs = []
    for i in range(3):
        funcs.append(lambda: i)
    return funcs


def make_fixed_default() -> list:
    funcs = []
    for i in range(3):
        funcs.append(lambda i=i: i)
    return funcs


def make_fixed_partial() -> list:
    funcs = []
    for i in range(3):
        funcs.append(partial(lambda x: x, i))
    return funcs


def make_fixed_factory() -> list:
    def make_fn(n: int):
        return lambda: n

    return [make_fn(i) for i in range(3)]


def run_batch(label: str, funcs: list) -> None:
    results = [f() for f in funcs]
    print(f"{label}: {results}")


def async_style_demo() -> None:
    """Same bug pattern with deferred callbacks."""
    callbacks = []
    for name in ("alice", "bob", "carol"):
        callbacks.append(lambda: f"hello {name}")
    print("deferred callbacks (buggy):", [cb() for cb in callbacks])

    fixed = []
    for name in ("alice", "bob", "carol"):
        fixed.append(lambda name=name: f"hello {name}")
    print("deferred callbacks (fixed):", [cb() for cb in fixed])


def main() -> None:
    print("=== Late-binding closure bug ===")
    run_batch("buggy", make_buggy())
    run_batch("default arg", make_fixed_default())
    run_batch("partial", make_fixed_partial())
    run_batch("factory", make_fixed_factory())

    print()
    async_style_demo()


if __name__ == "__main__":
    main()
''',
            notes=[
                "Closures capture variable names, not values — loop variable is shared across all lambdas.",
                "lambda i=i: ... binds i at lambda creation via default-arg evaluation.",
                "functools.partial and factory functions are readable alternatives to default-arg binding.",
                "Same bug hits GUI callbacks, asyncio.create_task in loops, and decorator factories.",
                "JavaScript `let` per-iteration binding has no Python equivalent — bind explicitly.",
            ],
        ),
        Lesson(
            id="class-mutable-attrs",
            category="Senior Pitfalls",
            title="Class-Level Mutable Attributes",
            description="""
<p>Attributes assigned in the <b>class body</b> are shared by all instances unless
shadowed on <code>self</code>. Mutable class attributes (<code>list</code>,
<code>dict</code>, <code>set</code>) create hidden shared state — one instance mutates
everyone's data.</p>

<h3>The bug</h3>
<pre><code>class Team:
    members = []  # ONE list shared by all Team instances

    def add(self, name):
        self.members.append(name)</code></pre>

<h3>Class vs instance namespace</h3>
<p>Reading <code>self.members</code> walks the MRO: instance dict first, then class
dict. <code>self.members.append(...)</code> finds the class-level list and mutates it
in place — no instance shadowing occurs.</p>

<h3>The fix</h3>
<p>Initialize mutable state in <code>__init__</code>:</p>
<pre><code>def __init__(self):
    self.members = []</code></pre>

<h3>Immutable class attrs are fine</h3>
<p><code>MAX_SIZE = 100</code> or <code>DEFAULT_ROLE = "viewer"</code> at class level
is idiomatic — immutables do not leak cross-instance state.</p>

<h3>Related: dataclass pitfalls</h3>
<p>Python 3.12+ <code>@dataclass</code> rejects <code>tags: list = []</code> at class
definition time — use <code>field(default_factory=list)</code>. The same shared-state
bug still appears on plain classes and on dataclasses created before that guard existed.</p>

<h3>Debugging tip</h3>
<p><code>obj.__dict__</code> vs <code>ClassName.__dict__</code> — if the mutable
lives only on the class, you found the leak.</p>
""",
            code='''from __future__ import annotations

from dataclasses import dataclass, field


class TeamBuggy:
    members: list[str] = []

    def add(self, name: str) -> None:
        self.members.append(name)


class TeamFixed:
    MAX_SIZE: int = 50  # immutable class constant — safe to share

    def __init__(self, name: str) -> None:
        self.name = name
        self.members: list[str] = []

    def add(self, name: str) -> None:
        self.members.append(name)


class SessionBuggy:
    """Plain class — mutable class attribute shared across instances."""
    tags: list[str] = []


@dataclass
class SessionFixed:
    tags: list[str] = field(default_factory=list)


def inspect_namespaces(a: TeamBuggy, b: TeamBuggy) -> None:
    print("=== Namespace inspection (buggy Team) ===")
    print("a.members is b.members:", a.members is b.members)
    print("'members' in a.__dict__:", "members" in a.__dict__)
    print("'members' in TeamBuggy.__dict__:", "members" in TeamBuggy.__dict__)


def main() -> None:
    print("=== Class-level mutable list (bug) ===")
    alpha = TeamBuggy()
    beta = TeamBuggy()
    alpha.add("Alice")
    beta.add("Bob")
    print("alpha.members:", alpha.members)
    print("beta.members:", beta.members)
    inspect_namespaces(alpha, beta)

    print()
    print("=== Instance-level list in __init__ (fix) ===")
    t1 = TeamFixed("platform")
    t2 = TeamFixed("mobile")
    t1.add("Alice")
    t2.add("Bob")
    print("t1.members:", t1.members)
    print("t2.members:", t2.members)
    print("shared MAX_SIZE:", t1.MAX_SIZE, t2.MAX_SIZE)

    print()
    print("=== dataclass mutable default (bug vs fix) ===")
    s1 = SessionBuggy()
    s2 = SessionBuggy()
    s1.tags.append("auth")
    print("SessionBuggy s1.tags:", s1.tags)
    print("SessionBuggy s2.tags:", s2.tags)

    f1 = SessionFixed()
    f2 = SessionFixed()
    f1.tags.append("auth")
    print("SessionFixed f1.tags:", f1.tags)
    print("SessionFixed f2.tags:", f2.tags)


if __name__ == "__main__":
    main()
''',
            notes=[
                "Class body assignments are shared across instances — mutable ones leak state.",
                "self.items.append(x) mutates a class-level list if no instance-level shadow exists.",
                "Initialize mutable per-instance state in __init__, not in the class body.",
                "Immutable class constants (int, str, tuple) at class level are idiomatic and safe.",
                "Check obj.__dict__ vs Class.__dict__ to see whether an attribute is instance or class level.",
            ],
        ),
    ]
