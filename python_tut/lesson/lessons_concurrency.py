from python_tut.lesson.lesson import Lesson


def lessons() -> list[Lesson]:
    """Concurrency: threading, asyncio, multiprocessing, sync, GIL."""
    return [
        Lesson(
            id="threading",
            category="Concurrency",
            title="Threading with the GIL in Mind",
            description="""<p>
  Python's <code>threading</code> module spawns OS threads — similar in spirit to
  Node's <code>worker_threads</code>, but with a critical difference: CPython's
  <b>Global Interpreter Lock (GIL)</b> allows only one thread to execute Python
  bytecode at a time. Threads still help for <b>I/O-bound</b> work (network, disk)
  where threads block on syscalls and release the GIL.
</p>

<h3>Core API</h3>
<ul>
  <li><code>threading.Thread(target=fn, args=(...))</code> — start a thread</li>
  <li><code>.start()</code> — begin execution (non-blocking)</li>
  <li><code>.join(timeout=...)</code> — wait for completion</li>
  <li><code>threading.current_thread().name</code> — identify threads in logs</li>
</ul>

<h3>When threads make sense in Python</h3>
<ul>
  <li>Concurrent I/O: fetching multiple URLs, reading files, waiting on sockets</li>
  <li>Background work in a GUI or server where blocking the main thread is unacceptable</li>
  <li><b>Not</b> CPU-bound parallelism — use <code>multiprocessing</code> or native
      extensions (NumPy, Rust) instead</li>
</ul>

<h3>Thread safety</h3>
<p>
  Python data structures are not automatically thread-safe. Protect shared mutable
  state with <code>threading.Lock</code> or use message-passing via
  <code>queue.Queue</code> (covered in sync-primitives). Compare to JS where a
  single event loop avoids shared-memory races — in Python threads, races are real.
</p>""",
            code="""from __future__ import annotations

import threading
import time
from queue import Queue


def io_bound_task(name: str, delay: float, out: Queue[tuple[str, float]]) -> None:
    # Simulate I/O wait — threads overlap even with the GIL.
    time.sleep(delay)
    out.put((name, delay))


def main() -> None:
    results: Queue[tuple[str, float]] = Queue()
    threads: list[threading.Thread] = []

    # Launch three "I/O" tasks concurrently
    specs = [("fetch-a", 0.05), ("fetch-b", 0.03), ("fetch-c", 0.04)]
    start = time.perf_counter()

    for name, delay in specs:
        t = threading.Thread(target=io_bound_task, args=(name, delay, results), name=name)
        t.start()
        threads.append(t)

    for t in threads:
        t.join(timeout=2.0)
        if t.is_alive():
            raise RuntimeError(f"thread {t.name} did not finish")

    elapsed = time.perf_counter() - start
    collected = [results.get_nowait() for _ in range(len(specs))]
    print("completed:", collected)
    print(f"wall time {elapsed:.3f}s (sequential would be ~0.12s)")

    # Daemon threads exit when main exits — use for background housekeeping only
    stop = threading.Event()

    def watcher() -> None:
        print("watcher started on", threading.current_thread().name)
        stop.wait(timeout=0.02)
        print("watcher stopping")

    bg = threading.Thread(target=watcher, name="watcher", daemon=True)
    bg.start()
    bg.join(timeout=0.1)
    print("main done")


if __name__ == "__main__":
    main()
""",
            notes=[
                "threading.Thread.start() is non-blocking; always join() (or use a Queue) before reading shared results.",
                "The GIL prevents true CPU parallelism in pure Python — threads shine for I/O-bound overlap.",
                "Use daemon=True only for threads that may be abandoned at shutdown — never for work that must finish.",
                "queue.Queue is thread-safe; prefer passing messages over sharing mutable lists without locks.",
                "Compare to Node worker_threads: Python threads share memory (need locks); workers have isolated heaps.",
            ],
        ),
        Lesson(
            id="asyncio-basics",
            category="Concurrency",
            title="asyncio Basics: coroutines &amp; await",
            description="""<p>
  <code>asyncio</code> is Python's stdlib async runtime — the closest analogue to
  JavaScript's event loop + Promises, but <b>explicit</b>: coroutines do nothing
  until an event loop drives them.
</p>

<h3>Core concepts</h3>
<ul>
  <li><code>async def</code> — defines a coroutine function; calling it returns a coroutine object (lazy)</li>
  <li><code>await</code> — suspends the current coroutine until the awaited thing completes</li>
  <li><code>asyncio.run(main())</code> — create a loop, run <code>main()</code>, clean up (entry point for scripts)</li>
  <li><code>asyncio.sleep(n)</code> — non-blocking sleep; other tasks run while waiting</li>
</ul>

<h3>vs TypeScript async/await</h3>
<ul>
  <li>TS Promises start executing immediately; Python coroutines are lazy until awaited</li>
  <li>Python has one event loop per thread; <code>asyncio.run()</code> sets it up for you</li>
  <li>Never call <code>time.sleep()</code> inside async code — it blocks the entire loop</li>
  <li>Use <code>await asyncio.sleep()</code> or async libraries (httpx, aiofiles) for I/O</li>
</ul>

<h3>When to choose asyncio</h3>
<p>
  Thousands of concurrent I/O connections (HTTP servers, websockets, DB pools) on
  a single thread. For CPU-bound work, use <code>asyncio.to_thread()</code> or
  <code>ProcessPoolExecutor</code> to avoid blocking the loop.
</p>""",
            code="""from __future__ import annotations

import asyncio
import time


async def fetch_user(user_id: int) -> dict[str, object]:
    # In production: await httpx.AsyncClient().get(...)
    await asyncio.sleep(0.03)  # simulate network latency
    return {"id": user_id, "name": f"user-{user_id}"}


async def fetch_all(user_ids: list[int]) -> list[dict[str, object]]:
    # Sequential awaits — simple but slow
    results: list[dict[str, object]] = []
    for uid in user_ids:
        user = await fetch_user(uid)
        results.append(user)
    return results


async def main() -> None:
    print("event loop:", asyncio.get_running_loop())

    # Basic await
    alice = await fetch_user(1)
    print("one user:", alice)

    # Sequential vs concurrent timing
    ids = [1, 2, 3, 4]

    t0 = time.perf_counter()
    seq = await fetch_all(ids)
    seq_time = time.perf_counter() - t0
    print(f"sequential {len(seq)} users in {seq_time:.3f}s")

    t0 = time.perf_counter()
    concurrent = await asyncio.gather(*(fetch_user(i) for i in ids))
    par_time = time.perf_counter() - t0
    print(f"gather {len(concurrent)} users in {par_time:.3f}s")

    # Coroutine objects are lazy until awaited
    coro = fetch_user(99)
    print("coroutine before await:", type(coro).__name__)
    result = await coro
    print("coroutine result:", result["name"])


if __name__ == "__main__":
    asyncio.run(main())
""",
            notes=[
                "asyncio.run(main()) is the script entry point — it creates and closes the loop for you (Python 3.7+).",
                "await asyncio.sleep() yields to the loop; time.sleep() blocks ALL coroutines on that loop.",
                "asyncio.gather(*coros) runs coroutines concurrently — the first lesson in speeding up async code.",
                "Coroutines are lazy: calling fetch_user(1) returns a coroutine object; nothing runs until await.",
                "Use async-native libraries end-to-end — mixing blocking I/O in async handlers stalls the whole server.",
            ],
        ),
        Lesson(
            id="asyncio-advanced",
            category="Concurrency",
            title="asyncio Advanced: tasks, timeouts &amp; queues",
            description="""<p>
  Production async code needs structured concurrency: spawning background tasks,
  enforcing deadlines, and coordinating producers/consumers. This lesson covers
  the patterns you'll use in FastAPI, aiohttp, and async service workers.
</p>

<h3>Tasks</h3>
<ul>
  <li><code>asyncio.create_task(coro)</code> — schedule a coroutine on the loop immediately</li>
  <li><code>asyncio.gather(a, b, return_exceptions=True)</code> — wait for many; optionally capture errors</li>
  <li>Keep references to tasks until they complete — fire-and-forget tasks can be garbage-collected mid-flight (3.12+ warns)</li>
</ul>

<h3>Timeouts &amp; cancellation</h3>
<ul>
  <li><code>asyncio.wait_for(coro, timeout=...)</code> — raise <code>TimeoutError</code> on deadline</li>
  <li><code>task.cancel()</code> — request cancellation; await the task to observe <code>CancelledError</code></li>
  <li>Always clean up in <code>try/finally</code> when holding sockets or DB connections</li>
</ul>

<h3>asyncio.Queue</h3>
<p>
  Async-safe FIFO queue for producer/consumer pipelines — like a channel in Go or
  an async version of <code>queue.Queue</code>. <code>await q.get()</code> suspends
  without blocking the thread.
</p>

<h3>Python 3.11+ note</h3>
<p>
  <code>asyncio.TaskGroup</code> provides structured concurrency (like Swift's
  task groups). Requires 3.11+; this example sticks to <code>gather</code> and
  <code>create_task</code> for 3.10 compatibility.
</p>""",
            code="""from __future__ import annotations

import asyncio


async def slow_service(label: str, delay: float) -> str:
    await asyncio.sleep(delay)
    return f"{label}-done"


async def producer(queue: asyncio.Queue[int], count: int) -> None:
    for i in range(count):
        await asyncio.sleep(0.01)
        await queue.put(i)
        print("produced", i)
    await queue.put(-1)  # sentinel


async def consumer(queue: asyncio.Queue[int], name: str) -> list[int]:
    items: list[int] = []
    while True:
        item = await queue.get()
        if item == -1:
            await queue.put(-1)  # re-queue sentinel for other consumers
            break
        items.append(item)
        print(f"{name} consumed", item)
    return items


async def main() -> None:
    # create_task: start work in the background, await later
    bg = asyncio.create_task(slow_service("background", 0.05))
    fg = await slow_service("foreground", 0.02)
    print("foreground:", fg)
    print("background:", await bg)

    # Timeout with wait_for
    try:
        await asyncio.wait_for(slow_service("too-slow", 0.2), timeout=0.05)
    except (TimeoutError, asyncio.TimeoutError):
        print("timed out as expected")

    # gather with return_exceptions
    results = await asyncio.gather(
        slow_service("a", 0.02),
        slow_service("b", 0.01),
        return_exceptions=True,
    )
    print("gather results:", results)

    # Cancellation
    long_task = asyncio.create_task(slow_service("cancel-me", 1.0))
    await asyncio.sleep(0.01)
    long_task.cancel()
    try:
        await long_task
    except asyncio.CancelledError:
        print("task cancelled cleanly")

    # Async queue pipeline
    q: asyncio.Queue[int] = asyncio.Queue(maxsize=4)
    prod = asyncio.create_task(producer(q, 5))
    cons = asyncio.create_task(consumer(q, "worker-1"))
    _, consumed = await asyncio.gather(prod, cons)
    print("consumer got:", consumed)


if __name__ == "__main__":
    asyncio.run(main())
""",
            notes=[
                "create_task schedules immediately; gather waits for completion — use both for structured pipelines.",
                "asyncio.wait_for enforces SLAs; on timeout the underlying task is cancelled — await it to confirm cleanup.",
                "CancelledError is a BaseException in 3.8+ — catch it only to cleanup, then re-raise or return.",
                "asyncio.Queue(maxsize=n) applies back-pressure: producers await when the queue is full.",
                "TaskGroup (3.11+) is the modern structured-concurrency API; gather + create_task works on 3.10.",
            ],
        ),
        Lesson(
            id="multiprocessing",
            category="Concurrency",
            title="Multiprocessing for CPU-Bound Work",
            description="""<p>
  When you need true parallelism for CPU-heavy Python code, spawn separate
  <b>processes</b> — each gets its own Python interpreter and GIL. Compare to
  Node's <code>cluster</code> module or running multiple worker processes behind
  a load balancer.
</p>

<h3>Core API</h3>
<ul>
  <li><code>multiprocessing.Process(target=fn, args=(...))</code> — spawn a child process</li>
  <li><code>multiprocessing.Pool</code> — process pool for map/apply patterns</li>
  <li><code>if __name__ == "__main__":</code> — <b>required</b> on macOS/Windows (spawn start method)</li>
</ul>

<h3>Process vs thread</h3>
<table>
  <tr><th></th><th>Thread</th><th>Process</th></tr>
  <tr><td>Memory</td><td>Shared</td><td>Isolated (copy-on-write)</td></tr>
  <tr><td>GIL</td><td>One bytecode runner</td><td>One GIL per process</td></tr>
  <tr><td>Best for</td><td>I/O-bound</td><td>CPU-bound pure Python</td></tr>
  <tr><td>Overhead</td><td>Low</td><td>Higher (pickling IPC)</td></tr>
</table>

<h3>IPC patterns</h3>
<ul>
  <li><code>Queue</code> / <code>Pipe</code> — pass picklable objects between processes</li>
  <li><code>Pool.map(func, items)</code> — embarrassingly parallel workloads</li>
  <li>For large data, consider shared memory (<code>multiprocessing.shared_memory</code>, 3.8+)
      or process pools with chunking to avoid pickling overhead</li>
</ul>""",
            code="""from __future__ import annotations

import multiprocessing as mp
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    if n == 2:
        return True
    if n % 2 == 0:
        return False
    d = 3
    while d * d <= n:
        if n % d == 0:
            return False
        d += 2
    return True


def count_primes(start: int, end: int) -> int:
    return sum(1 for n in range(start, end) if is_prime(n))


# Runnable in the playground: spawn child interpreters via subprocess.
# In a real module file, prefer mp.Process(target=worker, ...) directly.
CHILD_SCRIPT = '''
import sys
start, end = (int(x) for x in sys.argv[1:3])
def is_prime(n):
    if n < 2: return False
    if n == 2: return True
    if n % 2 == 0: return False
    d = 3
    while d * d <= n:
        if n % d == 0: return False
        d += 2
    return True
print(sum(1 for n in range(start, end) if is_prime(n)))
'''


def run_prime_subprocess(start: int, end: int) -> tuple[int, int]:
    proc = subprocess.run(
        [sys.executable, "-c", CHILD_SCRIPT, str(start), str(end)],
        capture_output=True,
        text=True,
        timeout=5,
        check=True,
    )
    return start, int(proc.stdout.strip())


def main() -> None:
    print("parent pid:", os.getpid())
    print("cpu_count:", mp.cpu_count())

    # Parallel via subprocess (works when code is exec'd in the playground)
    chunks = [(0, 1000), (1000, 2000), (2000, 3000), (3000, 4000)]
    t0 = time.perf_counter()
    results: list[tuple[int, int]] = []
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(run_prime_subprocess, s, e) for s, e in chunks]
        for fut in as_completed(futures):
            results.append(fut.result())
    elapsed = time.perf_counter() - t0
    print("subprocess workers:", sorted(results), f"in {elapsed:.3f}s")

    # Same logic sequentially for comparison
    t0 = time.perf_counter()
    seq = [count_primes(s, e) for s, e in chunks]
    seq_time = time.perf_counter() - t0
    print("sequential counts:", seq, f"in {seq_time:.3f}s")

    print("\\nIn a saved .py file you would write:")
    print("  p = mp.Process(target=worker, args=(task_id, queue))")
    print("  with mp.Pool(2) as pool: pool.map(count_primes, chunks)")


if __name__ == "__main__":
    mp.freeze_support()
    main()
""",
            notes=[
                "Always guard with if __name__ == '__main__' — spawn re-imports the module in child processes.",
                "Processes bypass the GIL but pay IPC cost — only worth it when CPU work dominates.",
                "Arguments and return values must be picklable — lambdas and open file handles won't work.",
                "Pool context manager (with Pool(...) as p) joins workers on exit — don't leak zombie processes.",
                "For mixed workloads in async servers, use asyncio.to_thread or ProcessPoolExecutor from concurrent.futures.",
            ],
        ),
        Lesson(
            id="sync-primitives",
            category="Concurrency",
            title="Synchronization Primitives",
            description="""<p>
  When threads share mutable state, you need explicit synchronization. Python's
  <code>threading</code> module provides the same primitives you'd recognize from
  Java or pthreads — locks, reentrant locks, semaphores, events, and conditions.
</p>

<h3>Primitives</h3>
<ul>
  <li><b>Lock</b> — mutual exclusion; only one thread holds it at a time</li>
  <li><b>RLock</b> — reentrant lock; same thread can acquire multiple times</li>
  <li><b>Semaphore</b> — limit concurrent access to N resources (connection pools)</li>
  <li><b>Event</b> — one thread signals others to proceed (startup/shutdown coordination)</li>
  <li><b>Condition</b> — wait for a predicate while holding a lock (producer/consumer)</li>
</ul>

<h3>Prefer message passing</h3>
<p>
  <code>queue.Queue</code> is lock-based internally but gives you a clean API —
  many concurrent bugs disappear when threads communicate through queues instead
  of shared lists. Reach for shared state + Lock only when queues are awkward.
</p>

<h3>Async note</h3>
<p>
  Use <code>asyncio.Lock</code>, <code>asyncio.Semaphore</code>, and
  <code>asyncio.Event</code> in coroutine code — <code>threading.Lock</code>
  blocks the entire event loop if contended.
</p>""",
            code="""from __future__ import annotations

import threading
import time
from queue import Empty, Queue


def demo_lock() -> None:
    counter = 0
    lock = threading.Lock()

    def increment() -> None:
        nonlocal counter
        for _ in range(10_000):
            with lock:
                counter += 1

    threads = [threading.Thread(target=increment) for _ in range(4)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    print("lock counter:", counter)  # 40000


def demo_semaphore() -> None:
    sem = threading.Semaphore(2)  # at most 2 concurrent "connections"

    def connect(worker_id: int) -> None:
        with sem:
            print(f"worker {worker_id} connected")
            time.sleep(0.02)
            print(f"worker {worker_id} released")

    threads = [threading.Thread(target=connect, args=(i,)) for i in range(5)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()


def demo_event() -> None:
    ready = threading.Event()

    def waiter() -> None:
        print("waiter blocking...")
        ready.wait(timeout=1.0)
        print("waiter proceeding")

    t = threading.Thread(target=waiter)
    t.start()
    time.sleep(0.02)
    print("main signaling ready")
    ready.set()
    t.join()


def demo_queue() -> None:
    work: Queue[int] = Queue()
    for i in range(6):
        work.put(i)

    def consumer(name: str) -> None:
        while True:
            try:
                item = work.get(timeout=0.05)
            except Empty:
                return
            print(f"{name} processed {item}")
            work.task_done()

    threads = [threading.Thread(target=consumer, args=(f"c-{i}",)) for i in range(2)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()


def main() -> None:
    demo_lock()
    demo_semaphore()
    demo_event()
    demo_queue()
    print("all sync demos finished")


if __name__ == "__main__":
    main()
""",
            notes=[
                "Always use `with lock:` — guarantees release even if the block raises.",
                "RLock allows nested acquisition by the same thread; Lock would deadlock.",
                "Semaphore(N) caps concurrency — ideal for rate-limited API calls or DB pool slots.",
                "queue.Queue is the safest default for thread communication — battle-tested and simple.",
                "In asyncio code, use asyncio.Lock/Semaphore — never block the event loop with threading.Lock.",
            ],
        ),
        Lesson(
            id="gil",
            category="Concurrency",
            title="The GIL: What It Means in Practice",
            description="""<p>
  The <b>Global Interpreter Lock (GIL)</b> is a mutex in CPython that protects
  access to Python objects, allowing only one thread to execute Python bytecode
  at a time. It's the #1 concurrency interview topic for senior Python roles.
</p>

<h3>Why it exists</h3>
<p>
  CPython's reference counting memory model is not thread-safe without the GIL.
  Removing it (the "free-threading" / nogil effort, experimental in 3.13+) requires
  a new garbage collection strategy.
</p>

<h3>Practical implications</h3>
<ul>
  <li><b>CPU-bound + threads</b> — little or no speedup; may even be slower due to contention</li>
  <li><b>I/O-bound + threads</b> — works well; threads release the GIL while waiting on I/O</li>
  <li><b>CPU-bound + processes</b> — true parallelism; each process has its own GIL</li>
  <li><b>C extensions</b> (NumPy, cryptography) — can release the GIL during heavy native work</li>
  <li><b>asyncio</b> — single-threaded concurrency; no GIL contention between coroutines,
      but still one CPU core for Python bytecode</li>
</ul>

<h3>Decision guide</h3>
<pre><code>I/O-bound, many connections  → asyncio (or threads for blocking libs)
I/O-bound, blocking stdlib     → threads + ThreadPoolExecutor
CPU-bound pure Python          → multiprocessing / ProcessPoolExecutor
CPU-bound numeric              → NumPy / Cython / Rust extension (releases GIL)
</code></pre>

<h3>Interview sound bite</h3>
<p>
  "The GIL is a CPython implementation detail, not a Python language feature.
  I choose concurrency models based on whether work is I/O-bound or CPU-bound,
  and whether libraries are async-native."
</p>""",
            code="""from __future__ import annotations

import threading
import time
from concurrent.futures import ThreadPoolExecutor


def cpu_work(n: int) -> int:
    # Pure Python CPU loop — GIL prevents parallel speedup with threads.
    total = 0
    for i in range(n):
        total += i * i
    return total


def io_work(delay: float) -> str:
    time.sleep(delay)  # releases the GIL during the syscall
    return f"slept {delay}s"


def bench(label: str, fn, *args) -> float:
    t0 = time.perf_counter()
    result = fn(*args)
    elapsed = time.perf_counter() - t0
    print(f"{label}: result={result} elapsed={elapsed:.3f}s")
    return elapsed


def run_threads(fn, arg, workers: int) -> int:
    with ThreadPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(fn, [arg] * workers))
    return sum(results)


def main() -> None:
    n = 200_000
    workers = 2

    print("=== CPU-bound (threads do not help — GIL) ===")
    seq = bench("sequential cpu", cpu_work, n)

    t0 = time.perf_counter()
    thread_total = run_threads(cpu_work, n, workers)
    thread_time = time.perf_counter() - t0
    print(f"threads x{workers}: total={thread_total} elapsed={thread_time:.3f}s "
          f"(speedup vs seq: {seq / thread_time:.2f}x)")
    print("note: use multiprocessing.Process or ProcessPoolExecutor for CPU parallelism")

    print("\\n=== I/O-bound (threads help) ===")
    delays = [0.04, 0.04]
    t0 = time.perf_counter()
    for d in delays:
        io_work(d)
    seq_io = time.perf_counter() - t0

    t0 = time.perf_counter()
    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(io_work, delays))
    par_io = time.perf_counter() - t0
    print(f"sequential I/O: {seq_io:.3f}s, threaded I/O: {par_io:.3f}s")

    print("\\nmain thread:", threading.current_thread().name)


if __name__ == "__main__":
    main()
""",
            notes=[
                "The GIL is per-process — multiprocessing is the stdlib way to parallelize CPU-bound pure Python.",
                "Threads release the GIL during I/O syscalls and in many C extensions — that's why threaded I/O works.",
                "asyncio avoids thread overhead for I/O but doesn't parallelize CPU — offload with to_thread or processes.",
                "ProcessPoolExecutor has startup overhead — amortize with enough work per task.",
                "Free-threading (nogil) may change this landscape — know the current CPython default behavior for interviews.",
            ],
        ),
    ]
