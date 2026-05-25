from python_tut.lesson.lesson import Lesson


def lessons() -> list[Lesson]:
    """OOP: classes, inheritance, dataclasses, dunder methods, protocols."""
    return [
        Lesson(
            id="classes-basics",
            category="OOP & Classes",
            title="Classes, __init__, and @property",
            description="""
<p>Python classes are the closest analogue to TypeScript <code>class</code> syntax, but with
important differences: every method receives <code>self</code> explicitly, there is no
<code>private</code>/<code>public</code> keyword, and attributes are created dynamically on
<code>self</code> inside <code>__init__</code>.</p>

<h3>Class syntax</h3>
<ul>
  <li><code>class Name:</code> — defines a type; instances are created with <code>Name(...)</code>.</li>
  <li><code>__init__(self, ...)</code> — constructor; called automatically after allocation.</li>
  <li><code>self</code> — the instance reference, passed explicitly (like <code>this</code> in TS,
      but as the first parameter).</li>
  <li>Instance attributes are assigned with <code>self.attr = value</code> inside <code>__init__</code>.</li>
</ul>

<h3>@property — computed attributes</h3>
<p>The <code>@property</code> decorator turns a method into a read-only attribute accessor.
In TypeScript you'd write a <code>get area()</code> getter; in Python you write
<code>@property def area(self):</code> and call it as <code>rect.area</code> (no parentheses).</p>
<p>Use <code>@property.setter</code> for validated writes — the Python equivalent of a TS setter
with validation logic.</p>

<h3>Convention vs enforcement</h3>
<p>A leading underscore (<code>_balance</code>) signals "internal use" by convention only.
Python does not enforce access control. For true encapsulation, use <code>@property</code>
to expose a controlled public interface.</p>
""",
            code='''class BankAccount:
    """Minimal class — the Python equivalent of a TS class with a constructor."""

    def __init__(self, owner: str, balance: float = 0.0) -> None:
        self.owner = owner
        self._balance = balance  # convention: "private"

    def deposit(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError("deposit must be positive")
        self._balance += amount

    def withdraw(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError("withdraw must be positive")
        if amount > self._balance:
            raise ValueError("insufficient funds")
        self._balance -= amount

    @property
    def balance(self) -> float:
        """Read-only accessor — call as account.balance, not account.balance()"""
        return self._balance


class Rectangle:
    def __init__(self, width: float, height: float) -> None:
        self._width = width
        self._height = height

    @property
    def width(self) -> float:
        return self._width

    @width.setter
    def width(self, value: float) -> None:
        if value <= 0:
            raise ValueError("width must be positive")
        self._width = value

    @property
    def height(self) -> float:
        return self._height

    @property
    def area(self) -> float:
        return self._width * self._height


def main() -> None:
    acct = BankAccount("Alice", 100.0)
    acct.deposit(50.0)
    acct.withdraw(30.0)
    print(f"{acct.owner}: ${acct.balance:.2f}")  # property — no ()

    rect = Rectangle(4.0, 3.0)
    print(f"rect {rect.width}x{rect.height} area={rect.area}")
    rect.width = 5.0
    print(f"after resize: area={rect.area}")


if __name__ == "__main__":
    main()
''',
            notes=[
                "__init__ is the constructor; self is always the first parameter of instance methods.",
                "@property exposes a method as a read-only attribute — call rect.area, not rect.area().",
                "@property.setter adds validated write access; combine both for controlled fields.",
                "Leading underscore (_balance) is a convention for internal use, not enforced privacy.",
                "Class body defines methods; instance attributes are created on self inside __init__.",
            ],
        ),
        Lesson(
            id="inheritance",
            category="OOP & Classes",
            title="Inheritance and super()",
            description="""
<p>Python supports single inheritance with straightforward syntax:
<code>class Child(Parent):</code>. Unlike TypeScript, there is no <code>extends</code> keyword —
the parent class goes in parentheses.</p>

<h3>Method overriding</h3>
<p>Define a method with the same name in the subclass to override the parent's implementation.
Call the parent version with <code>super()</code>, which returns a proxy to the parent class.</p>

<h3>super() in __init__</h3>
<p>Always call <code>super().__init__(...)</code> in subclass constructors to initialize parent
state. Forgetting this is a common bug — the parent's <code>__init__</code> never runs.</p>

<h3>isinstance and issubclass</h3>
<p><code>isinstance(obj, cls)</code> checks if an object is an instance of a class (or subclass).
<code>issubclass(Child, Parent)</code> checks the class hierarchy. These are runtime checks —
Python's type system is structural at runtime even when you add static type hints.</p>

<h3>When to inherit</h3>
<p>Use inheritance for genuine <b>is-a</b> relationships: <code>Dog is an Animal</code>.
For <b>has-a</b> relationships (a car has an engine), prefer composition (covered in a later lesson).</p>
""",
            code='''class Animal:
    def __init__(self, name: str, species: str) -> None:
        self.name = name
        self.species = species

    def describe(self) -> str:
        return f"{self.name} ({self.species})"

    def speak(self) -> str:
        return "..."


class Dog(Animal):
    def __init__(self, name: str, breed: str) -> None:
        super().__init__(name, species="dog")  # initialize parent state
        self.breed = breed

    def speak(self) -> str:
        return "woof"

    def describe(self) -> str:
        base = super().describe()  # call parent method
        return f"{base}, breed={self.breed}"


class Cat(Animal):
    def speak(self) -> str:
        return "meow"


def main() -> None:
    dog = Dog("Rex", "labrador")
    cat = Cat("Whiskers", "cat")

    for animal in [dog, cat]:
        print(f"{animal.describe()} says {animal.speak()}")

    print(f"Dog is Animal: {isinstance(dog, Animal)}")
    print(f"Dog is Cat:    {isinstance(dog, Cat)}")
    print(f"Dog subclass:  {issubclass(Dog, Animal)}")


if __name__ == "__main__":
    main()
''',
            notes=[
                "class Child(Parent): inherits all methods and attributes from Parent.",
                "super().__init__(...) must be called in subclass __init__ to initialize parent state.",
                "super().method() calls the parent's version — essential for extending, not replacing.",
                "isinstance(obj, cls) works with subclasses; issubclass(Child, Parent) checks the hierarchy.",
                "Prefer inheritance only for is-a relationships; use composition for has-a.",
            ],
        ),
        Lesson(
            id="dataclasses",
            category="OOP & Classes",
            title="Dataclasses",
            description="""
<p>The <code>@dataclass</code> decorator (stdlib <code>dataclasses</code> module) auto-generates
<code>__init__</code>, <code>__repr__</code>, and <code>__eq__</code> from class field annotations.
It is the Python equivalent of a TypeScript interface or a plain data record — but as a real
class with generated boilerplate.</p>

<h3>When to use dataclasses</h3>
<ul>
  <li>DTOs, config objects, API request/response shapes.</li>
  <li>Any class that is mostly data with little behaviour.</li>
  <li>When you want value equality (<code>__eq__</code>) without writing it by hand.</li>
</ul>

<h3>Key options</h3>
<ul>
  <li><code>frozen=True</code> — makes instances immutable (like a readonly TS interface at runtime).</li>
  <li><code>slots=True</code> — uses <code>__slots__</code> for memory efficiency (Python 3.10+).</li>
  <li><code>field(default_factory=list)</code> — safe mutable defaults (never use <code>= []</code> directly).</li>
  <li><code>order=True</code> — generates comparison methods for sortable records.</li>
</ul>

<h3>vs regular classes</h3>
<p>Reach for a dataclass when the class is a data container. Use a regular class when you need
complex lifecycle logic, multiple inheritance, or custom dunder methods beyond what the
decorator generates.</p>
""",
            code='''from dataclasses import dataclass, field


@dataclass
class Point:
    x: float
    y: float

    def distance_from_origin(self) -> float:
        return (self.x ** 2 + self.y ** 2) ** 0.5


@dataclass(frozen=True)
class User:
    """Immutable record — like a readonly TS interface."""
    id: int
    name: str
    email: str


@dataclass
class ShoppingCart:
    owner: str
    items: list[str] = field(default_factory=list)  # safe mutable default

    def add(self, item: str) -> None:
        self.items.append(item)


def main() -> None:
    p1 = Point(3.0, 4.0)
    p2 = Point(3.0, 4.0)
    print(f"p1={p1}, dist={p1.distance_from_origin():.1f}")
    print(f"p1 == p2: {p1 == p2}")  # auto-generated __eq__

    user = User(id=1, name="Alice", email="alice@example.com")
    print(f"user={user}")

    cart = ShoppingCart("Bob")
    cart.add("apples")
    cart.add("bread")
    print(f"{cart.owner}'s cart: {cart.items}")

    cart2 = ShoppingCart("Carol")
    cart2.add("milk")
    print(f"separate defaults: {cart.items} vs {cart2.items}")


if __name__ == "__main__":
    main()
''',
            notes=[
                "@dataclass auto-generates __init__, __repr__, and __eq__ from field annotations.",
                "Use field(default_factory=list) for mutable defaults — never items: list = [] in the class body.",
                "frozen=True makes instances immutable; attempts to mutate raise FrozenInstanceError.",
                "Dataclasses are ideal for DTOs and config objects; use regular classes for complex behaviour.",
                "Add methods freely — dataclasses are real classes, not just type stubs.",
            ],
        ),
        Lesson(
            id="dunder-methods",
            category="OOP & Classes",
            title="Dunder Methods: __str__, __repr__, __eq__",
            description="""
<p><b>Dunder</b> (double-underscore) methods define how your objects interact with Python's
built-in operations. They are the Python equivalent of operator overloading in C++ or
implementing <code>toString()</code> / <code>valueOf()</code> in JavaScript.</p>

<h3>__repr__ vs __str__</h3>
<ul>
  <li><code>__repr__(self)</code> — unambiguous, developer-facing representation.
      Goal: <code>eval(repr(obj))</code> should recreate the object. Used by <code>repr()</code>
      and in the debugger.</li>
  <li><code>__str__(self)</code> — human-readable string. Used by <code>print()</code> and
      <code>str()</code>. Falls back to <code>__repr__</code> if not defined.</li>
</ul>
<p>In TypeScript you'd override <code>toString()</code>; in Python you implement both, with
<code>__repr__</code> being the more important one for debugging.</p>

<h3>__eq__</h3>
<p>Defines value equality (<code>==</code>). Without it, Python uses identity comparison
(<code>is</code>) — two objects with the same data are not equal. Always implement
<code>__eq__</code> for value types; consider <code>__hash__</code> if you need to use
instances as dict keys or set members.</p>

<h3>Rule of thumb</h3>
<p>Implement <code>__repr__</code> on every class you write. Add <code>__eq__</code> for value
types. Add <code>__str__</code> only when you want a prettier print format than repr provides.</p>
""",
            code='''class Money:
    """Value type with custom equality and string representations."""

    __slots__ = ("amount", "currency")

    def __init__(self, amount: float, currency: str = "USD") -> None:
        self.amount = amount
        self.currency = currency

    def __repr__(self) -> str:
        # Developer-facing: unambiguous, ideally round-trippable
        return f"Money({self.amount!r}, {self.currency!r})"

    def __str__(self) -> str:
        # Human-facing: pretty print
        return f"{self.amount:.2f} {self.currency}"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Money):
            return NotImplemented
        return self.amount == other.amount and self.currency == other.currency

    def __add__(self, other: "Money") -> "Money":
        if self.currency != other.currency:
            raise ValueError("cannot add different currencies")
        return Money(self.amount + other.amount, self.currency)


def main() -> None:
    a = Money(10.0)
    b = Money(10.0)
    c = Money(20.0)

    print(f"repr: {a!r}")       # Money(10.0, 'USD')
    print(f"str:  {a}")         # 10.00 USD
    print(f"a == b: {a == b}")  # True  (__eq__)
    print(f"a is b:  {a is b}") # False (different objects)

    total = a + c
    print(f"sum: {total}")

    # Without __eq__, a == b would be False even with identical fields
    class Plain:
        def __init__(self, x: int) -> None:
            self.x = x

    p1, p2 = Plain(1), Plain(1)
    print(f"no __eq__: p1 == p2 is {p1 == p2}")  # False


if __name__ == "__main__":
    main()
''',
            notes=[
                "__repr__ is for developers (repr(obj)); __str__ is for users (print(obj)).",
                "Implement __repr__ on every class; make it unambiguous and ideally round-trippable.",
                "__eq__ enables value equality (==); without it Python compares object identity (is).",
                "Return NotImplemented from __eq__ when comparing against unknown types.",
                "If you define __eq__ and want hashable instances, also implement __hash__ consistently.",
            ],
        ),
        Lesson(
            id="protocols",
            category="OOP & Classes",
            title="typing.Protocol — Structural Typing",
            description="""
<p><code>typing.Protocol</code> brings <b>structural typing</b> to Python — the same model
TypeScript uses with interfaces. A class satisfies a Protocol if it has the required methods
and attributes, with no explicit <code>implements</code> declaration.</p>

<h3>Protocol vs ABC</h3>
<ul>
  <li><code>Protocol</code> — structural: "anything with a <code>.area()</code> method works."</li>
  <li><code>abc.ABC</code> — nominal: subclasses must explicitly inherit from the ABC.</li>
</ul>
<p>Protocols are checked by static type checkers (mypy, pyright). At runtime, Protocol is
essentially a documentation marker unless you use <code>@runtime_checkable</code>.</p>

<h3>@runtime_checkable</h3>
<p>Decorating a Protocol with <code>@runtime_checkable</code> enables <code>isinstance()</code>
checks at runtime — useful for duck-typing guards, but slower than nominal ABC checks.</p>

<h3>When to use Protocols</h3>
<p>Write functions that accept <code>Drawable</code> instead of a concrete <code>Circle</code> class.
Any type with the right shape works — your TS <code>interface Drawable { draw(): void }</code>
pattern, but with optional runtime enforcement.</p>
""",
            code='''from typing import Protocol, runtime_checkable


class Drawable(Protocol):
    """Structural interface — any class with draw() satisfies this."""

    def draw(self) -> str: ...


@runtime_checkable
class Sized(Protocol):
    """Can be checked at runtime with isinstance()."""

    def size(self) -> int: ...


class Circle:
    def __init__(self, radius: float) -> None:
        self.radius = radius

    def draw(self) -> str:
        return f"circle r={self.radius}"

    def size(self) -> int:
        return 1


class TextLabel:
    def __init__(self, text: str) -> None:
        self.text = text

    def draw(self) -> str:
        return f"text: {self.text}"


def render_all(items: list[Drawable]) -> None:
    """Accepts any object with a draw() method — no inheritance required."""
    for item in items:
        print(item.draw())


def describe(item: Sized) -> None:
    print(f"  size={item.size()}")


def main() -> None:
    shapes: list[Drawable] = [
        Circle(5.0),
        TextLabel("hello"),
    ]
    render_all(shapes)

    c = Circle(3.0)
    t = TextLabel("hi")

    print(f"Circle is Sized:     {isinstance(c, Sized)}")
    print(f"TextLabel is Sized:  {isinstance(t, Sized)}")

    describe(c)


if __name__ == "__main__":
    main()
''',
            notes=[
                "Protocol enables structural typing — no explicit implements or inheritance needed.",
                "Type checkers verify Protocol conformance statically; runtime needs @runtime_checkable.",
                "Use Protocol for function parameters: def render(x: Drawable) accepts any matching type.",
                "Prefer Protocol over ABC when you want duck typing with static type safety.",
                "Circle does not inherit Drawable, yet satisfies it — just like TS interface satisfaction.",
            ],
        ),
        Lesson(
            id="composition",
            category="OOP & Classes",
            title="Composition Over Inheritance",
            description="""
<p><b>Composition</b> builds complex objects by combining simpler ones ("has-a"), rather than
inheriting behaviour ("is-a"). In TypeScript you might write
<code>class Car { constructor(private engine: Engine) {} }</code> — Python follows the same
pattern.</p>

<h3>Why prefer composition</h3>
<ul>
  <li>Avoids deep inheritance hierarchies that are hard to change.</li>
  <li>Lets you swap components at runtime (dependency injection).</li>
  <li>Each component has a single responsibility.</li>
  <li>Multiple components can be combined without diamond-inheritance problems.</li>
</ul>

<h3>Delegation pattern</h3>
<p>When a composed object needs to expose some of its component's interface, use explicit
delegation methods rather than inheritance. Combine with <code>Protocol</code> to type the
component interface.</p>

<h3>When inheritance is fine</h3>
<p>Inheritance still makes sense for framework hooks (template methods), exception hierarchies,
and genuine subtype polymorphism where Liskov substitution applies.</p>
""",
            code='''from typing import Protocol


class Notifier(Protocol):
    def send(self, message: str) -> None: ...


class EmailNotifier:
    def __init__(self, address: str) -> None:
        self.address = address

    def send(self, message: str) -> None:
        print(f"EMAIL to {self.address}: {message}")


class SlackNotifier:
    def __init__(self, channel: str) -> None:
        self.channel = channel

    def send(self, message: str) -> None:
        print(f"SLACK #{self.channel}: {message}")


class OrderService:
    """Composes a Notifier — swap implementations without changing OrderService."""

    def __init__(self, notifier: Notifier) -> None:
        self._notifier = notifier
        self._orders: list[str] = []

    def place_order(self, item: str) -> None:
        self._orders.append(item)
        self._notifier.send(f"Order placed: {item}")

    @property
    def order_count(self) -> int:
        return len(self._orders)


class Engine:
    def __init__(self, horsepower: int) -> None:
        self.horsepower = horsepower

    def start(self) -> str:
        return f"engine ({self.horsepower}hp) started"


class Car:
    """Has-an Engine — not Is-an Engine."""

    def __init__(self, model: str, engine: Engine) -> None:
        self.model = model
        self._engine = engine

    def start(self) -> str:
        return f"{self.model}: {self._engine.start()}"


def main() -> None:
    email_svc = OrderService(EmailNotifier("alice@example.com"))
    email_svc.place_order("widget")
    print(f"orders: {email_svc.order_count}")

    slack_svc = OrderService(SlackNotifier("orders"))
    slack_svc.place_order("gadget")

    v8 = Engine(450)
    car = Car("Mustang", v8)
    print(car.start())


if __name__ == "__main__":
    main()
''',
            notes=[
                "Composition (has-a) is preferred over inheritance (is-a) for most code.",
                "Pass dependencies via __init__ — enables swapping implementations and testing with fakes.",
                "Combine composition with Protocol to type component interfaces without coupling.",
                "Use explicit delegation methods to expose component behaviour on the outer object.",
                "Inheritance is still appropriate for genuine subtypes and framework extension points.",
            ],
        ),
    ]
