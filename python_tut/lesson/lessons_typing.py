from python_tut.lesson.lesson import Lesson


def lessons() -> list[Lesson]:
    """Typing: hints, generics, protocols, TypedDict/unions, mypy patterns."""
    return [
        Lesson(
            id="type-hints",
            category="Typing & Generics",
            title="Type Hints: The Basics",
            description="""
<p>Python type hints are <b>optional annotations</b> — they do not change runtime behavior.
The interpreter ignores them (unless you use a runtime checker). Think of them as
documentation that tools like <code>mypy</code> and <code>pyright</code> can verify,
similar to TypeScript types stripped at compile time.</p>

<h3>Core syntax (3.12+ style)</h3>
<ul>
  <li><code>def greet(name: str) -&gt; str:</code> — parameter and return types</li>
  <li><code>list[str]</code>, <code>dict[str, int]</code> — built-in generics (PEP 585);
      prefer these over <code>typing.List</code> / <code>typing.Dict</code> on 3.9+</li>
  <li><code>str | None</code> — union types (PEP 604); equivalent to
      <code>Optional[str]</code></li>
  <li><code>tuple[int, str]</code> — fixed-length tuple; <code>tuple[int, ...]</code>
      for homogeneous variable-length tuples</li>
</ul>

<h3>Compared to TypeScript</h3>
<table>
  <tr><th>TypeScript</th><th>Python</th></tr>
  <tr><td><code>function f(x: string): number</code></td>
      <td><code>def f(x: str) -&gt; int:</code></td></tr>
  <tr><td><code>string | null</code></td>
      <td><code>str | None</code></td></tr>
  <tr><td><code>Record&lt;string, number&gt;</code></td>
      <td><code>dict[str, int]</code></td></tr>
  <tr><td><code>readonly string[]</code></td>
      <td><code>Sequence[str]</code> or <code>tuple[str, ...]</code></td></tr>
</table>

<h3>Callable and Any</h3>
<p><code>Callable[[int, str], bool]</code> types a function taking <code>(int, str)</code>
and returning <code>bool</code>. Use <code>Any</code> sparingly — it disables checking for
that value, like TS <code>any</code>.</p>

<h3>When to annotate</h3>
<ul>
  <li>Public APIs, library boundaries, and anything teammates will call</li>
  <li>Complex data shapes where the name alone is ambiguous</li>
  <li>Skip obvious locals if they clutter the code — inference works for
      <code>x = 42</code></li>
</ul>
""",
            code='''from __future__ import annotations

from collections.abc import Callable
from typing import Any


def greet(name: str, excited: bool = False) -> str:
    msg = f"Hello, {name}"
    return msg + "!" if excited else msg


def word_count(text: str) -> dict[str, int]:
    counts: dict[str, int] = {}
    for word in text.lower().split():
        counts[word] = counts.get(word, 0) + 1
    return counts


def apply_twice(fn: Callable[[int], int], value: int) -> int:
    return fn(fn(value))


def parse_id(raw: str) -> int | None:
    try:
        return int(raw)
    except ValueError:
        return None


def legacy_api(data: Any) -> str:
    """Any disables static checking — use only at true boundaries."""
    return str(data)


def main() -> None:
    print(greet("Alice"))
    print(greet("Bob", excited=True))

    counts = word_count("the cat sat on the mat the cat")
    print("counts:", counts)

    doubled = apply_twice(lambda n: n * 2, 5)
    print("apply_twice:", doubled)

    print("parse_id('42'):", parse_id("42"))
    print("parse_id('x'):", parse_id("x"))

    print("legacy_api:", legacy_api({"a": 1}))


if __name__ == "__main__":
    main()
''',
            notes=[
                "Type hints are not enforced at runtime — Python stays dynamically typed unless you add a checker.",
                "Use built-in generics (list[str], dict[str, int]) on 3.9+ instead of typing.List / typing.Dict.",
                "str | None is preferred over Optional[str] in modern Python (3.10+).",
                "Callable[[ArgTypes], ReturnType] types first-class functions — like TS function types.",
                "Annotate public APIs; let inference handle simple local variables.",
            ],
        ),
        Lesson(
            id="generics",
            category="Typing & Generics",
            title="Generics: TypeVar and Generic",
            description="""
<p>Generics let you write functions and classes that work across types while preserving
relationships — the Python equivalent of TypeScript
<code>function identity&lt;T&gt;(x: T): T</code>.</p>

<h3>TypeVar</h3>
<p><code>T = TypeVar("T")</code> declares a type parameter. Use it when input and output
must be the <b>same</b> type:</p>
<pre><code>def first(items: list[T]) -&gt; T | None: ...</code></pre>

<h3>Bounds and constraints</h3>
<ul>
  <li><code>TypeVar("T", bound=Comparable)</code> — <code>T</code> must be a subtype of
      <code>Comparable</code> (upper bound, like TS <code>extends</code>)</li>
  <li><code>TypeVar("T", int, str)</code> — <code>T</code> must be exactly <code>int</code>
      or <code>str</code> (constraint)</li>
</ul>

<h3>Generic classes</h3>
<p>Inherit from <code>Generic[T]</code> to make a container generic — like
<code>class Stack&lt;T&gt;</code> in TS:</p>
<pre><code>class Stack(Generic[T]):
    def push(self, item: T) -&gt; None: ...
    def pop(self) -&gt; T: ...</code></pre>

<h3>PEP 695 type aliases (3.12+)</h3>
<p><code>type JsonValue = dict[str, "JsonValue"] | list["JsonValue"] | str | int | None</code>
declares a recursive alias without <code>TypeVar</code> boilerplate.</p>

<h3>Key difference from TS</h3>
<p>Python generics are <b> erased at runtime</b>. <code>Stack[int]</code> does not exist as
a distinct class at runtime — unlike TS, you cannot do <code>isinstance(x, Stack[int])</code>.
Use <code>isinstance(x, Stack)</code> only.</p>
""",
            code='''from __future__ import annotations

from typing import Generic, Protocol, TypeVar


class Comparable(Protocol):
    def __lt__(self, other: object, /) -> bool: ...


T = TypeVar("T", bound=Comparable)
NumberT = TypeVar("NumberT", int, float)


def first(items: list[T]) -> T | None:
    return items[0] if items else None


def maximum(a: NumberT, b: NumberT) -> NumberT:
    return a if a >= b else b


def min_of(items: list[T], key: T) -> T:
    """T bound to Comparable — mypy knows .__lt__ exists."""
    bound: T = key
    for item in items:
        if item < bound:
            bound = item
    return bound


class Stack(Generic[T]):
    def __init__(self) -> None:
        self._items: list[T] = []

    def push(self, item: T) -> None:
        self._items.append(item)

    def pop(self) -> T:
        if not self._items:
            raise IndexError("pop from empty stack")
        return self._items.pop()

    def peek(self) -> T | None:
        return self._items[-1] if self._items else None


# PEP 695 recursive type alias (3.12+)
type JsonValue = dict[str, JsonValue] | list[JsonValue] | str | int | float | bool | None


def main() -> None:
    nums = [10, 20, 30]
    print("first(nums):", first(nums))
    print("maximum(3.5, 2.1):", maximum(3.5, 2.1))

    words = ["cherry", "apple", "banana"]
    print("min_of(words):", min_of(words, "mango"))

    stack: Stack[str] = Stack()
    stack.push("a")
    stack.push("b")
    print("stack.pop():", stack.pop())
    print("stack.peek():", stack.peek())

    payload: JsonValue = {"users": [{"name": "Alice", "scores": [98, 87]}]}
    print("json keys:", list(payload.keys()))


if __name__ == "__main__":
    main()
''',
            notes=[
                "TypeVar('T') links input and output types — first(list[int]) -> int | None.",
                "bound= sets an upper limit (T must implement the Protocol or base class).",
                "Constrained TypeVar (int, float) limits T to those exact types.",
                "Generic[T] classes are erased at runtime — isinstance(x, Stack) works, Stack[int] does not.",
                "PEP 695 `type Alias = ...` (3.12+) replaces TypeAlias for recursive and simple aliases.",
            ],
        ),
        Lesson(
            id="protocols-typing",
            category="Typing & Generics",
            title="Protocols: Structural Typing",
            description="""
<p><code>typing.Protocol</code> is Python's answer to TypeScript <b>interfaces</b> —
<b>structural</b> (duck) typing checked statically. A class satisfies a Protocol if it
has the required methods, with no explicit <code>implements</code> keyword.</p>

<h3>Defining a Protocol</h3>
<pre><code>class Drawable(Protocol):
    def draw(self) -&gt; str: ...</code></pre>
<p>Any object with a matching <code>draw(self) -&gt; str</code> is a valid
<code>Drawable</code> — no inheritance required.</p>

<h3>Protocol vs ABC</h3>
<ul>
  <li><b>Protocol</b> — structural; checked by type checkers; no runtime enforcement
      unless decorated</li>
  <li><b>abc.ABC</b> — nominal; <code>isinstance</code> checks inheritance at runtime;
      forces subclasses to implement abstract methods</li>
</ul>

<h3>@runtime_checkable</h3>
<p>Decorating with <code>@runtime_checkable</code> enables <code>isinstance(obj, Protocol)</code>
at runtime — but only checks <b>method presence</b>, not signatures or return types.</p>

<h3>TS comparison</h3>
<table>
  <tr><th>TypeScript</th><th>Python</th></tr>
  <tr><td><code>interface Serializable { toJSON(): string }</code></td>
      <td><code>class Serializable(Protocol): def to_json(self) -&gt; str: ...</code></td></tr>
  <tr><td>Structural — shape matters</td>
      <td>Structural — method names matter</td></tr>
  <tr><td><code>implements Serializable</code> optional</td>
      <td>No keyword — satisfaction is implicit</td></tr>
</table>

<h3>When to use Protocols</h3>
<p>Accept any object that can <code>read()</code>, <code>write()</code>, or
<code>close()</code> without requiring a specific base class — ideal for test doubles
and third-party types you cannot modify.</p>
""",
            code='''from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol, runtime_checkable


class Drawable(Protocol):
    def draw(self) -> str: ...


@runtime_checkable
class Closeable(Protocol):
    def close(self) -> None: ...


@dataclass
class Circle:
    radius: float

    def draw(self) -> str:
        return f"Circle(r={self.radius})"


class TextLabel:
    """No inheritance from Drawable — still satisfies the Protocol structurally."""

    def __init__(self, text: str) -> None:
        self.text = text

    def draw(self) -> str:
        return f"Label({self.text!r})"


class Buffer:
    def __init__(self) -> None:
        self._closed = False

    def close(self) -> None:
        self._closed = True

    @property
    def closed(self) -> bool:
        return self._closed


def render_all(items: list[Drawable]) -> list[str]:
    return [item.draw() for item in items]


def safe_close(resource: Closeable) -> None:
    resource.close()


def main() -> None:
    shapes: list[Drawable] = [
        Circle(5.0),
        TextLabel("hello"),
    ]
    for line in render_all(shapes):
        print(line)

    buf = Buffer()
    safe_close(buf)
    print("buffer closed:", buf.closed)

    # @runtime_checkable enables isinstance at runtime
    print("isinstance Circle Closeable:", isinstance(Circle(1.0), Closeable))
    print("isinstance Buffer Closeable:", isinstance(buf, Closeable))


if __name__ == "__main__":
    main()
''',
            notes=[
                "Protocol is structural typing — no explicit implements; the checker verifies method shapes.",
                "Use Protocol for function parameters you want to keep flexible (like TS interface params).",
                "ABC is nominal (inheritance required); Protocol is structural (duck typing for checkers).",
                "@runtime_checkable makes isinstance work — but only checks attribute existence, not types.",
                "Prefer Protocol over Union of concrete classes when behavior, not identity, matters.",
            ],
        ),
        Lesson(
            id="typeddict-unions",
            category="Typing & Generics",
            title="TypedDict, Literal, and Discriminated Unions",
            description="""
<p>TypedDict types dict literals with known keys — the closest stdlib equivalent to
TypeScript <code>interface</code> for plain objects. Combine with <code>Literal</code>
tags for <b>discriminated unions</b> that type checkers can narrow.</p>

<h3>TypedDict basics</h3>
<pre><code>class User(TypedDict):
    id: str
    name: str
    email: str | None</code></pre>
<p>At runtime, a <code>User</code> is just a <code>dict</code>. The type exists only for
static analysis.</p>

<h3>Partial and required keys</h3>
<ul>
  <li><code>class Patch(TypedDict, total=False): ...</code> — all keys optional</li>
  <li><code>NotRequired[str]</code> / <code>Required[str]</code> (3.11+) — per-field control
      when mixing required and optional keys</li>
</ul>

<h3>Discriminated unions</h3>
<p>Add a literal <code>kind</code> or <code>type</code> field, then narrow with
<code>match</code>/<code>case</code> or <code>if event["kind"] == "click":</code> —
mirroring TS <code>switch (event.type)</code> narrowing.</p>

<h3>Union vs TypedDict</h3>
<p><code>ClickEvent | KeyEvent</code> where each TypedDict has a distinct
<code>Literal</code> discriminator gives exhaustiveness checking in
<code>match</code> statements (with <code>case _:</code> for the unreachable guard).</p>

<h3>Limitations</h3>
<p>TypedDict does not validate at runtime. For runtime validation, libraries like
<code>pydantic</code> are common — but TypedDict is stdlib-only and zero overhead.</p>
""",
            code='''from __future__ import annotations

from typing import Literal, NotRequired, TypedDict


class User(TypedDict):
    id: str
    name: str
    email: str | None


class UserPatch(TypedDict, total=False):
    name: str
    email: str | None


class Address(TypedDict):
    street: str
    city: str
    zip: NotRequired[str]


class ClickEvent(TypedDict):
    kind: Literal["click"]
    x: int
    y: int


class KeyEvent(TypedDict):
    kind: Literal["key"]
    key: str


class ScrollEvent(TypedDict):
    kind: Literal["scroll"]
    delta: int


UIEvent = ClickEvent | KeyEvent | ScrollEvent


def describe_user(user: User) -> str:
    email = user["email"] or "(no email)"
    return f"{user['name']} <{email}>"


def apply_patch(user: User, patch: UserPatch) -> User:
    updated: User = {**user, **patch}
    return updated


def handle_event(event: UIEvent) -> str:
    match event["kind"]:
        case "click":
            return f"click at ({event['x']}, {event['y']})"
        case "key":
            return f"key pressed: {event['key']!r}"
        case "scroll":
            return f"scroll delta: {event['delta']}"
        case _:
            # Exhaustiveness — mypy flags missing cases if a new kind is added
            raise AssertionError(f"unhandled event: {event!r}")


def main() -> None:
    user: User = {"id": "u1", "name": "Alice", "email": "alice@example.com"}
    print(describe_user(user))

    patched = apply_patch(user, {"email": None})
    print("patched email:", patched["email"])

    addr: Address = {"street": "1 Main St", "city": "Boston"}
    print("address:", addr)

    events: list[UIEvent] = [
        {"kind": "click", "x": 10, "y": 20},
        {"kind": "key", "key": "Enter"},
        {"kind": "scroll", "delta": -3},
    ]
    for event in events:
        print(handle_event(event))


if __name__ == "__main__":
    main()
''',
            notes=[
                "TypedDict types dict literals — runtime value is still a plain dict.",
                "total=False makes all keys optional; NotRequired/Required (3.11+) mix both in one TypedDict.",
                "Literal['click'] as a discriminator enables match/case narrowing like TS discriminated unions.",
                "Union of TypedDicts (ClickEvent | KeyEvent) gives exhaustiveness checking in match.",
                "TypedDict is static-only — add pydantic/dataclasses if you need runtime validation.",
            ],
        ),
        Lesson(
            id="mypy-patterns",
            category="Typing & Generics",
            title="Static Checking Patterns (mypy / pyright)",
            description="""
<p>Type checkers like <b>mypy</b> and <b>pyright</b> analyze your code without running it.
They catch bugs TS would catch at compile time — but Python still runs without them.
Senior engineers wire checkers into CI alongside tests.</p>

<h3>Running mypy</h3>
<pre><code>pip install mypy
mypy src/ --strict</code></pre>
<p>This lesson uses stdlib patterns that checkers understand; code runs without mypy installed.</p>

<h3>Type narrowing</h3>
<ul>
  <li><code>isinstance(x, str)</code> — classic narrowing inside the block</li>
  <li><code>match</code>/<code>case</code> — exhaustiveness on unions and Literals</li>
  <li><code>assert isinstance(x, T)</code> — tells the checker x is T after the assert</li>
</ul>

<h3>assert_type and reveal_type</h3>
<p><code>typing.assert_type(expr, Typ)</code> (3.11+) — mypy errors if <code>expr</code>
is not exactly <code>Typ</code>. <code>reveal_type(expr)</code> prints inferred types
during checking (no-op at runtime).</p>

<h3>TYPE_CHECKING guard</h3>
<p>Import types only for annotations to break circular imports:</p>
<pre><code>if TYPE_CHECKING:
    from myapp.models import User</code></pre>

<h3>cast — escape hatch</h3>
<p><code>cast(T, value)</code> tells the checker to treat <code>value</code> as <code>T</code>.
No runtime conversion — use only when you know more than the checker (like TS
<code>as</code>, but without runtime effect).</p>

<h3>Common strict-mode fixes</h3>
<ul>
  <li>Add <code>-&gt; None</code> to functions that return nothing</li>
  <li>Replace bare <code>dict</code> with <code>dict[str, int]</code></li>
  <li>Use <code>Final</code> for constants; <code>@override</code> (3.12+) for method overrides</li>
</ul>
""",
            code='''from __future__ import annotations

from typing import TYPE_CHECKING, Final, Literal, assert_type, cast, reveal_type

if TYPE_CHECKING:
    # Imported only for type checkers — avoids circular imports at runtime
    from collections.abc import Sequence


MAX_RETRIES: Final = 3
Role = Literal["admin", "viewer"]


def normalize(value: str | int) -> str:
    if isinstance(value, str):
        assert_type(value, str)
        return value.strip()
    # mypy narrows: value is int here
    assert_type(value, int)
    return str(value)


def role_label(role: Role) -> str:
    match role:
        case "admin":
            return "Administrator"
        case "viewer":
            return "Viewer"
        case _:
            raise AssertionError(f"unexpected role: {role!r}")


def parse_records(raw: list[object]) -> list[dict[str, str]]:
    """cast() when you validated at runtime but the checker cannot see it."""
    result: list[dict[str, str]] = []
    for item in raw:
        if isinstance(item, dict):
            record = cast(dict[str, str], item)
            result.append(record)
    return result


def demo_reveal() -> None:
    x = [1, 2, 3]
    reveal_type(x)  # mypy prints: Revealed type is "list[int]"


def main() -> None:
    print("normalize(42):", normalize(42))
    print("normalize('  hi  '):", normalize("  hi  "))

    for role in ("admin", "viewer"):
        print(f"{role}: {role_label(role)}")

    records = parse_records([
        {"id": "1", "name": "Alice"},
        "not a dict",
        {"id": "2", "name": "Bob"},
    ])
    print("records:", records)

    demo_reveal()
    print("MAX_RETRIES:", MAX_RETRIES)


if __name__ == "__main__":
    main()
''',
            notes=[
                "mypy/pyright are separate from Python — annotations are ignored unless you run a checker.",
                "isinstance and match/case narrow types for the checker — same mental model as TS type guards.",
                "TYPE_CHECKING imports break circular dependency chains while keeping annotations precise.",
                "cast(T, x) is a checker hint only — no runtime validation; prefer isinstance when possible.",
                "assert_type and reveal_type are debugging tools for checker output (stdlib since 3.11).",
            ],
        ),
    ]
