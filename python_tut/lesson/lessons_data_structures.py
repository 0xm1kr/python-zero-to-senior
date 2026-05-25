from python_tut.lesson.lesson import Lesson


def lessons() -> list[Lesson]:
    """Data structures: lists, dicts, sets/tuples, collections, slicing, copy."""
    return [
        Lesson(
            id="lists",
            category="Data Structures",
            title="Lists: Methods and Idioms",
            description="""
<p>Python <code>list</code> is a dynamic array — the direct equivalent of TypeScript's
<code>Array&lt;T&gt;</code>. It is ordered, mutable, and allows duplicate elements.
Lists are the most-used collection in Python.</p>

<h3>Creation and growth</h3>
<ul>
  <li><code>[]</code> or <code>list()</code> — empty list.</li>
  <li><code>[1, 2, 3]</code> — literal.</li>
  <li><code>list(range(5))</code> — from any iterable.</li>
  <li><code>.append(x)</code> — add to end, O(1) amortized.</li>
  <li><code>.extend(iterable)</code> — add all items from another iterable.</li>
</ul>

<h3>Key methods</h3>
<ul>
  <li><code>.pop()</code> / <code>.pop(i)</code> — remove and return last (or indexed) item.</li>
  <li><code>.insert(i, x)</code> — insert at index, O(n).</li>
  <li><code>.remove(x)</code> — remove first occurrence of value (raises if missing).</li>
  <li><code>.sort()</code> — in-place sort; <code>sorted(lst)</code> returns a new list.</li>
  <li><code>.reverse()</code> — in-place reverse.</li>
  <li><code>.count(x)</code>, <code>.index(x)</code> — search helpers.</li>
</ul>

<h3>List comprehensions</h3>
<p><code>[expr for x in iterable if cond]</code> — the Python equivalent of
<code>arr.map(...).filter(...)</code> in one expression. Prefer comprehensions over manual
<code>for</code> loops when building a new list.</p>
""",
            code='''def main() -> None:
    # ── Creation ─────────────────────────────────────────────────────────
    nums: list[int] = [3, 1, 4, 1, 5, 9, 2, 6]
    print(f"original: {nums}")

    # ── Stack operations ─────────────────────────────────────────────────
    stack: list[str] = []
    stack.append("first")
    stack.append("second")
    print(f"stack pop: {stack.pop()}")  # LIFO

    # ── Mutating methods ─────────────────────────────────────────────────
    nums.append(5)
    nums.extend([7, 8])
    print(f"after append/extend: {nums}")

    removed = nums.pop(0)  # remove index 0
    print(f"popped index 0: {removed}, rest: {nums}")

    # ── Sorting ──────────────────────────────────────────────────────────
    nums.sort()
    print(f"sorted: {nums}")

    nums.sort(reverse=True)
    print(f"reverse sorted: {nums}")

    # sorted() returns new list; original unchanged if you don't reassign
    original = [3, 1, 2]
    copy_sorted = sorted(original)
    print(f"sorted copy: {copy_sorted}, original unchanged: {original}")

    # ── Search ───────────────────────────────────────────────────────────
    data = ["apple", "banana", "cherry", "banana"]
    print(f"count 'banana': {data.count('banana')}")
    print(f"index 'cherry': {data.index('cherry')}")

    # ── List comprehensions ────────────────────────────────────────────────
    squares = [x * x for x in range(1, 6)]
    evens = [x for x in range(20) if x % 2 == 0]
    print(f"squares: {squares}")
    print(f"evens:   {evens[:6]}...")

    # Nested comprehension — flatten a matrix
    matrix = [[1, 2], [3, 4], [5, 6]]
    flat = [x for row in matrix for x in row]
    print(f"flattened: {flat}")

    # ── Useful patterns ──────────────────────────────────────────────────
    # enumerate: index + value (like TS arr.forEach with index)
    for i, fruit in enumerate(["apple", "banana"]):
        print(f"  [{i}] {fruit}")

    # zip: parallel iteration over multiple sequences
    names = ["Alice", "Bob"]
    scores = [95, 87]
    pairs = list(zip(names, scores))
    print(f"zipped: {pairs}")


if __name__ == "__main__":
    main()
''',
            notes=[
                "list is a dynamic array — ordered, mutable, allows duplicates.",
                "append/pop give O(1) stack semantics; insert/remove at arbitrary index are O(n).",
                "sort() mutates in place; sorted() returns a new list without changing the original.",
                "List comprehensions [expr for x in it if cond] replace map/filter chains.",
                "enumerate and zip are essential iteration helpers — use them instead of manual indexing.",
            ],
        ),
        Lesson(
            id="dicts",
            category="Data Structures",
            title="Dicts and Comprehensions",
            description="""
<p>Python <code>dict</code> is a hash map — the equivalent of TypeScript's
<code>Record&lt;K, V&gt;</code> or JavaScript's plain object (but with proper hash semantics
and no prototype chain surprises).</p>

<h3>Basics</h3>
<ul>
  <li><code>{"key": "value"}</code> — literal syntax.</li>
  <li><code>d["key"]</code> — access; raises <code>KeyError</code> if missing.</li>
  <li><code>d.get("key", default)</code> — safe access with fallback (never raises).</li>
  <li><code>d.setdefault("key", default)</code> — get or insert default atomically.</li>
</ul>

<h3>Iteration</h3>
<p><code>d.keys()</code>, <code>d.values()</code>, <code>d.items()</code> — iterate over
keys, values, or (key, value) pairs. In modern Python 3, these return views that reflect
live changes to the dict.</p>

<h3>Dict comprehensions</h3>
<p><code>{k: v for k, v in items}</code> — build a dict from any iterable. The Python
equivalent of <code>Object.fromEntries(arr.map(...))</code>.</p>

<h3>Merge (3.9+)</h3>
<p><code>d1 | d2</code> creates a new merged dict. <code>d1 |= d2</code> updates in place.
For older code, <code>{**d1, **d2}</code> works the same way.</p>
""",
            code='''def word_count(text: str) -> dict[str, int]:
    counts: dict[str, int] = {}
    for word in text.lower().split():
        counts[word] = counts.get(word, 0) + 1
    return counts


def main() -> None:
    # ── Creation and access ──────────────────────────────────────────────
    user = {"name": "Alice", "role": "admin", "active": True}
    print(f"user: {user}")
    print(f"name: {user['name']}")
    print(f"phone: {user.get('phone', 'N/A')}")  # safe access

    # setdefault: get or create
    user.setdefault("phone", "555-0100")
    print(f"after setdefault: {user['phone']}")

    # ── Iteration ────────────────────────────────────────────────────────
    scores = {"Alice": 95, "Bob": 87, "Carol": 92}
    for name, score in scores.items():
        print(f"  {name}: {score}")

    # ── Dict comprehensions ────────────────────────────────────────────────
    squares = {n: n * n for n in range(1, 6)}
    print(f"squares: {squares}")

    # Filter during comprehension
    passing = {name: s for name, s in scores.items() if s >= 90}
    print(f"passing: {passing}")

    # Invert a dict (values must be unique)
    inv = {v: k for k, v in {"a": 1, "b": 2}.items()}
    print(f"inverted: {inv}")

    # ── Merge (Python 3.9+) ──────────────────────────────────────────────
    defaults = {"theme": "dark", "lang": "en"}
    overrides = {"lang": "fr", "font_size": 14}
    config = defaults | overrides
    print(f"merged: {config}")

    # ── Practical: word count ────────────────────────────────────────────
    text = "the cat sat on the mat the cat"
    counts = word_count(text)
    print(f"word counts: {counts}")

    # ── dict.fromkeys for initialization ─────────────────────────────────
    keys = ["x", "y", "z"]
    zeros = dict.fromkeys(keys, 0)
    print(f"fromkeys: {zeros}")


if __name__ == "__main__":
    main()
''',
            notes=[
                "dict is a hash map — O(1) average lookup, insertion, and deletion.",
                "d['key'] raises KeyError if missing; d.get('key', default) is the safe alternative.",
                "setdefault(key, default) inserts the default if key is absent — useful for grouping.",
                "Dict comprehensions {k: v for ...} build dicts concisely from iterables.",
                "Merge with d1 | d2 (3.9+) or {**d1, **d2}; |= updates in place.",
            ],
        ),
        Lesson(
            id="sets-tuples",
            category="Data Structures",
            title="Sets, Tuples, and Unpacking",
            description="""
<p>Python has two more built-in collection types that complement lists and dicts:
<b>set</b> (unordered unique elements) and <b>tuple</b> (immutable ordered sequence).</p>

<h3>Sets</h3>
<p>Like TypeScript's <code>Set&lt;T&gt;</code> but as a language builtin. Supports
mathematical operations: union (<code>|</code>), intersection (<code>&amp;</code>),
difference (<code>-</code>), symmetric difference (<code>^</code>).</p>
<ul>
  <li><code>{1, 2, 3}</code> — literal (note: <code>{}</code> is an empty dict, not set!).</li>
  <li><code>set([1, 2, 2, 3])</code> — deduplicate any iterable.</li>
  <li><code>.add(x)</code>, <code>.remove(x)</code>, <code>.discard(x)</code>.</li>
</ul>

<h3>Tuples</h3>
<p>Immutable sequences — like a frozen list or a TypeScript readonly tuple
<code>[string, number]</code>. Used for fixed-size records, dict keys, and function
return values.</p>

<h3>Unpacking</h3>
<p><code>a, b = (1, 2)</code> — destructure like TS <code>const [a, b] = [1, 2]</code>.
The <code>*rest</code> syntax captures remaining elements:
<code>first, *middle, last = [1, 2, 3, 4, 5]</code>.</p>
""",
            code='''def main() -> None:
    # ── Sets ─────────────────────────────────────────────────────────────
    tags = {"python", "tutorial", "backend"}
    tags.add("python")  # duplicate ignored
    tags.add("web")
    print(f"tags: {tags}")

    # Set operations — like mathematical set theory
    frontend = {"react", "typescript", "css"}
    fullstack = {"python", "typescript", "sql", "react"}

    print(f"union:        {frontend | fullstack}")
    print(f"intersection: {frontend & fullstack}")
    print(f"difference:   {fullstack - frontend}")
    print(f"symmetric:    {frontend ^ fullstack}")

    # Deduplicate a list
    nums = [1, 2, 2, 3, 3, 3, 4]
    unique = list(set(nums))
    print(f"deduped: {unique}")

    # Membership test — O(1) average
    print(f"'python' in tags: {'python' in tags}")

    # ── Tuples ───────────────────────────────────────────────────────────
    point = (3, 4)
    rgb = (255, 128, 0)
    print(f"point: {point}, rgb: {rgb}")

    # Tuples are immutable
    x, y = point  # unpacking
    print(f"x={x}, y={y}")

    # Named access via indexing
    r, g, b = rgb
    print(f"red={r}, green={g}, blue={b}")

    # Tuples as dict keys (lists cannot be keys — unhashable)
    grid: dict[tuple[int, int], str] = {(0, 0): "origin", (1, 2): "point"}
    print(f"grid[(0,0)]: {grid[(0, 0)]}")

    # ── Extended unpacking ───────────────────────────────────────────────
    first, *rest = [1, 2, 3, 4, 5]
    print(f"first={first}, rest={rest}")

    *beginning, last = [1, 2, 3, 4, 5]
    print(f"beginning={beginning}, last={last}")

    # Swap without temp variable
    a, b = 10, 20
    a, b = b, a
    print(f"swapped: a={a}, b={b}")

    # ── Function return: multiple values as tuple ────────────────────────
    def min_max(values: list[int]) -> tuple[int, int]:
        return min(values), max(values)

    lo, hi = min_max([3, 1, 4, 1, 5])
    print(f"min={lo}, max={hi}")


if __name__ == "__main__":
    main()
''',
            notes=[
                "set stores unique, unordered elements — use for membership tests and deduplication.",
                "Set operators | & - ^ are union, intersection, difference, symmetric difference.",
                "tuple is an immutable sequence — use for fixed records, dict keys, and multi-return.",
                "Unpacking a, b = (1, 2) destructures like TS const [a, b] = [1, 2].",
                "*rest captures remaining elements: first, *middle, last = seq.",
            ],
        ),
        Lesson(
            id="collections-module",
            category="Data Structures",
            title="collections: deque, Counter, defaultdict, namedtuple",
            description="""
<p>The <code>collections</code> module provides specialized containers that solve common
patterns more elegantly than raw dicts and lists. Think of them as Python's standard-library
"utility types" — like lodash helpers, but built in.</p>

<h3>deque — double-ended queue</h3>
<p>O(1) append/pop from <b>both</b> ends. Use instead of <code>list</code> for queues and
BFS. Lists are O(n) for <code>pop(0)</code> because elements shift.</p>

<h3>Counter — multiset / frequency map</h3>
<p>Dict subclass for counting hashable objects. Supports <code>most_common(n)</code>,
arithmetic (+, -, &amp;, |) between counters.</p>

<h3>defaultdict — dict with factory default</h3>
<p>Auto-creates missing keys using a factory function. Eliminates the
<code>if key not in d: d[key] = []</code> pattern for grouping.</p>

<h3>namedtuple — lightweight records</h3>
<p>Tuple subclass with named fields. A simpler alternative to <code>@dataclass</code> for
small immutable records. In Python 3.7+, consider <code>NamedTuple</code> from typing
for better type-checker support.</p>
""",
            code='''from collections import Counter, defaultdict, deque, namedtuple


def main() -> None:
    # ── deque: efficient queue ───────────────────────────────────────────
    queue: deque[str] = deque()
    queue.append("first")
    queue.append("second")
    queue.appendleft("priority")
    print(f"queue: {list(queue)}")

    front = queue.popleft()  # O(1) — list.pop(0) would be O(n)
    print(f"dequeued: {front}, remaining: {list(queue)}")

    # Bounded deque — auto-evicts oldest when full (ring buffer)
    recent: deque[int] = deque(maxlen=3)
    for n in range(6):
        recent.append(n)
    print(f"last 3: {list(recent)}")

    # ── Counter: frequency counting ──────────────────────────────────────
    words = "the cat sat on the mat the cat the".split()
    counts = Counter(words)
    print(f"counts: {counts}")
    print(f"top 2:  {counts.most_common(2)}")
    print(f"'the':  {counts['the']}")  # 3 — no KeyError

    # Counter arithmetic
    c1 = Counter(a=3, b=1)
    c2 = Counter(a=1, b=2, c=1)
    print(f"c1 + c2: {c1 + c2}")
    print(f"c1 - c2: {c1 - c2}")  # keeps only positive counts

    # ── defaultdict: auto-vivifying dict ─────────────────────────────────
    by_length: defaultdict[int, list[str]] = defaultdict(list)
    for word in ["hi", "cat", "dog", "at", "me"]:
        by_length[len(word)].append(word)
    print(f"by length: {dict(by_length)}")

    # int factory defaults to 0
    totals: defaultdict[str, int] = defaultdict(int)
    for item in ["apple", "banana", "apple", "cherry"]:
        totals[item] += 1
    print(f"totals: {dict(totals)}")

    # ── namedtuple: named fields on a tuple ──────────────────────────────
    Point = namedtuple("Point", ["x", "y"])
    p = Point(3, 4)
    print(f"point: {p}, x={p.x}, y={p.y}")
    print(f"as tuple: {p[0]}, {p[1]}")

    # _replace creates a new instance with changed fields
    p2 = p._replace(x=10)
    print(f"replaced: {p2}, original unchanged: {p}")


if __name__ == "__main__":
    main()
''',
            notes=[
                "deque provides O(1) append/pop at both ends — use for queues and BFS.",
                "Counter is a dict for counting; most_common(n) returns the n highest frequencies.",
                "defaultdict(factory) auto-creates missing keys — defaultdict(list) for grouping.",
                "namedtuple creates lightweight immutable records with named field access.",
                "For typed records with methods, prefer @dataclass; namedtuple for simple tuples with names.",
            ],
        ),
        Lesson(
            id="slicing",
            category="Data Structures",
            title="Slicing Idioms",
            description="""
<p>Python slicing <code>seq[start:stop:step]</code> is one of the language's most powerful
features — far more expressive than JavaScript's <code>slice()</code>. Slices work on lists,
strings, tuples, and any sequence supporting <code>__getitem__</code>.</p>

<h3>Basic syntax</h3>
<ul>
  <li><code>seq[start:stop]</code> — elements from <code>start</code> up to (not including) <code>stop</code>.</li>
  <li><code>seq[:stop]</code> — from beginning.</li>
  <li><code>seq[start:]</code> — to end.</li>
  <li><code>seq[:]</code> — shallow copy of the entire sequence.</li>
  <li>Negative indices count from the end: <code>seq[-1]</code> is the last element.</li>
</ul>

<h3>Step (stride)</h3>
<p><code>seq[::2]</code> — every second element. <code>seq[::-1]</code> — reverse.
<code>seq[1:8:2]</code> — start at 1, stop before 8, step by 2.</p>

<h3>Slice assignment</h3>
<p>Lists support slice assignment: <code>lst[1:3] = [10, 20]</code> replaces a sub-range.
You can also delete: <code>del lst[1:3]</code>.</p>

<h3>slice objects</h3>
<p><code>sl = slice(1, 5, 2)</code> creates a reusable slice object — useful when passing
slice parameters around or in data-processing pipelines.</p>
""",
            code='''def main() -> None:
    data = list(range(10))  # [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]
    print(f"original: {data}")

    # ── Basic slices ─────────────────────────────────────────────────────
    print(f"data[2:5]:   {data[2:5]}")    # [2, 3, 4]
    print(f"data[:3]:    {data[:3]}")     # first 3
    print(f"data[7:]:    {data[7:]}")     # from index 7
    print(f"data[-3:]:   {data[-3:]}")    # last 3
    print(f"data[:-2]:   {data[:-2]}")    # all but last 2

    # ── Step / stride ────────────────────────────────────────────────────
    print(f"data[::2]:    {data[::2]}")   # every 2nd
    print(f"data[1::2]:   {data[1::2]}")  # odd indices
    print(f"data[::-1]:   {data[::-1]}")  # reversed

    # ── String slicing ───────────────────────────────────────────────────
    url = "https://example.com/api/v1/users"
    protocol = url[:5]
    domain = url[8:22]
    print(f"protocol={protocol}, domain={domain}")

    # ── Slice assignment on lists ────────────────────────────────────────
    nums = [0, 1, 2, 3, 4, 5]
    nums[1:4] = [10, 20, 30]
    print(f"replaced middle: {nums}")

    nums[2:2] = [99]  # insert at index 2 without removing
    print(f"inserted: {nums}")

    # ── Reusable slice object ────────────────────────────────────────────
    every_third = slice(None, None, 3)
    print(f"every 3rd: {data[every_third]}")

    # ── Common idioms ────────────────────────────────────────────────────
    # Drop first and last
    trimmed = data[1:-1]
    print(f"trimmed: {trimmed}")

    # Check palindrome
    word = "racecar"
    is_palindrome = word == word[::-1]
    print(f"'{word}' palindrome: {is_palindrome}")

    # Chunk a list into pairs
    items = list(range(8))
    pairs = [items[i : i + 2] for i in range(0, len(items), 2)]
    print(f"pairs: {pairs}")


if __name__ == "__main__":
    main()
''',
            notes=[
                "seq[start:stop:step] — stop is exclusive, step defaults to 1.",
                "Negative indices count from the end: seq[-1] is the last element.",
                "seq[::-1] reverses any sequence — the idiomatic reverse idiom.",
                "Slice assignment lst[i:j] = new_values replaces a sub-range in place.",
                "slice(start, stop, step) creates a reusable slice object for repeated use.",
            ],
        ),
        Lesson(
            id="copy-vs-alias",
            category="Data Structures",
            title="Copy vs Alias: Shallow and Deep",
            description="""
<p>Python variables are <b>references</b> (names bound to objects), not boxes holding
values. Assignment never copies — it creates another name for the same object. This is
the single most common source of bugs for developers coming from TypeScript or Rust.</p>

<h3>Assignment = alias</h3>
<p><code>b = a</code> makes <code>b</code> point to the same list as <code>a</code>.
Mutating through either name affects both. Use <code>a is b</code> to test identity.</p>

<h3>Shallow copy</h3>
<p>Creates a new outer container, but inner objects are still shared.</p>
<ul>
  <li><code>lst.copy()</code> or <code>list(lst)</code> or <code>lst[:]</code></li>
  <li><code>dict.copy()</code> or <code>{**d}</code></li>
  <li><code>copy.copy(obj)</code> — works on any object</li>
</ul>

<h3>Deep copy</h3>
<p>Recursively copies all nested objects. Use <code>copy.deepcopy(obj)</code> when the
structure contains mutable nested containers. Equivalent to structuredClone() in modern JS.</p>

<h3>When each is needed</h3>
<ul>
  <li>Flat list of ints/strings → shallow copy is sufficient.</li>
  <li>List of lists, or dict of dicts → deep copy to avoid shared inner references.</li>
  <li>Function default arguments → never use mutable defaults; use <code>None</code> sentinel.</li>
</ul>
""",
            code='''import copy


def main() -> None:
    # ── Assignment creates an alias, not a copy ──────────────────────────
    original = [1, 2, 3]
    alias = original
    alias.append(4)
    print(f"original after alias mutation: {original}")  # [1, 2, 3, 4]
    print(f"same object: {original is alias}")            # True

    # ── Shallow copy: new outer, shared inner ────────────────────────────
    nested = [[1, 2], [3, 4]]
    shallow = nested.copy()  # or nested[:], or list(nested)

    shallow[0].append(99)  # mutates the INNER list shared with nested
    print(f"nested after shallow inner mutation: {nested}")   # [[1, 2, 99], [3, 4]]
    print(f"shallow:                               {shallow}") # [[1, 2, 99], [3, 4]]

    shallow.append([5, 6])  # adding outer element does NOT affect nested
    print(f"nested unchanged outer: {nested}")   # still 2 inner lists
    print(f"shallow has 3 outers:   {shallow}")

    # ── Deep copy: fully independent ─────────────────────────────────────
    nested2 = [[1, 2], [3, 4]]
    deep = copy.deepcopy(nested2)
    deep[0].append(99)
    print(f"nested2 unaffected: {nested2}")  # [[1, 2], [3, 4]]
    print(f"deep modified:    {deep}")       # [[1, 2, 99], [3, 4]]

    # ── Dict copies ──────────────────────────────────────────────────────
    config = {"db": {"host": "localhost", "port": 5432}}
    config_alias = config
    config_shallow = config.copy()
    config_deep = copy.deepcopy(config)

    config_shallow["db"]["port"] = 9999
    print(f"original port after shallow inner change: {config['db']['port']}")  # 9999!

    config_deep["db"]["host"] = "remote"
    print(f"original host after deep change:  {config['db']['host']}")   # localhost
    print(f"deep copy host:                   {config_deep['db']['host']}")  # remote

    # ── Identity vs equality ─────────────────────────────────────────────
    a = [1, 2, 3]
    b = [1, 2, 3]
    print(f"a == b: {a == b}")    # True  (same values)
    print(f"a is b: {a is b}")    # False (different objects)

    # ── Mutable default argument trap ────────────────────────────────────
    def bad_append(item, target=[]):  # noqa: B006 — intentional demo
        target.append(item)
        return target

    def good_append(item, target=None):
        if target is None:
            target = []
        target.append(item)
        return target

    r1 = bad_append(1)
    r2 = bad_append(2)
    print(f"bad (shared default):  r1={r1}, r2={r2}")  # both [1, 2]!

    g1 = good_append(1)
    g2 = good_append(2)
    print(f"good (None sentinel):  g1={g1}, g2={g2}")  # [1] and [2]


if __name__ == "__main__":
    main()
''',
            notes=[
                "Assignment (b = a) creates an alias — both names refer to the same object.",
                "Shallow copy (lst.copy(), dict.copy()) duplicates the outer container only.",
                "Deep copy (copy.deepcopy) recursively copies all nested mutable objects.",
                "Use 'is' for identity, '==' for value equality — they mean different things.",
                "Never use mutable defaults in function signatures; use None and create inside.",
            ],
        ),
    ]
