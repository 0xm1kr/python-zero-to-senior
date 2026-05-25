from python_tut.lesson.lesson import Lesson


def lessons() -> list[Lesson]:
    """Interview algorithms: two pointers through LRU cache."""
    return [
        # ── 1. two-pointers ─────────────────────────────────────────────────
        Lesson(
            id="two-pointers",
            category="Interview Algorithms",
            title="Two Pointers",
            description="""<p>The <b>two-pointer</b> pattern walks a sequence with two indices —
typically converging from both ends or moving at different speeds through a
sorted array. Many O(n²) brute-force pair searches collapse to <b>O(n)</b> with
two pointers and <b>O(1)</b> extra space.</p>

<h3>When to reach for it</h3>
<ul>
  <li>Input is <b>sorted</b> (or can be sorted) — classic: two-sum, 3-sum, container with most water.</li>
  <li>In-place mutation on a sorted array — remove duplicates, partition, reverse.</li>
  <li>Palindrome checks on strings — skip non-alphanumeric chars with inward pointers.</li>
</ul>

<h3>Python notes for TS engineers</h3>
<ul>
  <li><code>while lo &lt; hi:</code> is the converging pattern; <code>for right in range(n):</code> with a <code>left</code> variable is the same-direction variant (sibling to sliding window).</li>
  <li><code>nums[lo], nums[hi] = nums[hi], nums[lo]</code> swaps in place — no temp variable needed.</li>
  <li>Sorted input + pair search? Try two pointers before reaching for a <code>dict</code> hash map.</li>
</ul>""",
            code='''"""Two pointers: two-sum on sorted array + valid palindrome."""

from __future__ import annotations


def two_sum_sorted(nums: list[int], target: int) -> tuple[int, int] | None:
    """Return indices (lo, hi) where nums[lo] + nums[hi] == target. O(n)."""
    lo, hi = 0, len(nums) - 1
    while lo < hi:
        total = nums[lo] + nums[hi]
        if total == target:
            return lo, hi
        if total < target:
            lo += 1
        else:
            hi -= 1
    return None


def is_palindrome(s: str) -> bool:
    """Case-insensitive, ignore non-alphanumeric. O(n)."""
    lo, hi = 0, len(s) - 1
    while lo < hi:
        while lo < hi and not s[lo].isalnum():
            lo += 1
        while lo < hi and not s[hi].isalnum():
            hi -= 1
        if s[lo].lower() != s[hi].lower():
            return False
        lo += 1
        hi -= 1
    return True


def remove_duplicates_sorted(nums: list[int]) -> int:
    """In-place dedup on sorted nums; return count of unique elements. O(n)."""
    if not nums:
        return 0
    write = 1
    for read in range(1, len(nums)):
        if nums[read] != nums[write - 1]:
            nums[write] = nums[read]
            write += 1
    del nums[write:]
    return write


def main() -> None:
    nums = [1, 3, 4, 5, 7, 11]
    pair = two_sum_sorted(nums, 9)
    print(f"two_sum_sorted({nums}, 9) -> {pair}  values: {nums[pair[0]]}+{nums[pair[1]]}" if pair else "not found")

    for text in ("A man, a plan, a canal: Panama", "race a car"):
        print(f"is_palindrome({text!r}) -> {is_palindrome(text)}")

    dupes = [1, 1, 2, 3, 3, 4, 5, 5]
    k = remove_duplicates_sorted(dupes)
    print(f"remove_duplicates_sorted -> k={k}, nums={dupes}")


if __name__ == "__main__":
    main()
''',
            notes=[
                "Sorted input is the signal for converging two pointers; unsorted two-sum usually needs a hash map first.",
                "Same-direction two pointers (fast/slow) is the sliding-window sibling — both pointers move left-to-right.",
                "3-sum: sort, fix the first element, two-pointer the remainder — O(n²) total.",
                "Always test: empty input, all duplicates, target unreachable.",
            ],
        ),

        # ── 2. sliding-window ─────────────────────────────────────────────
        Lesson(
            id="sliding-window",
            category="Interview Algorithms",
            title="Sliding Window",
            description="""<p>A <b>sliding window</b> maintains a contiguous sub-array or sub-string
<code>[left, right]</code> and expands or contracts it to satisfy a constraint.
Despite nested-looking loops, each pointer advances at most <code>n</code> times —
<b>O(n)</b> amortized.</p>

<h3>Two variants</h3>
<ul>
  <li><b>Fixed-size window</b> — both ends advance together. Classic: max sum of a size-<code>k</code> sub-array.</li>
  <li><b>Variable-size window</b> — expand <code>right</code>, shrink <code>left</code> when a constraint breaks. Classic: longest substring without repeating characters.</li>
</ul>

<h3>Python notes for TS engineers</h3>
<ul>
  <li>Signal phrase: "longest/shortest/max/min contiguous sub-array satisfying X."</li>
  <li><code>dict[str, int]</code> tracks last-seen index (like a <code>Map</code>) — lets you jump <code>left</code> past a duplicate in O(1).</li>
  <li>Fixed window update: <code>window += nums[i] - nums[i - k]</code> — add the newcomer, subtract the evicted element.</li>
</ul>""",
            code='''"""Sliding window: longest unique substring + max sum of size-k sub-array."""

from __future__ import annotations


def longest_unique(s: str) -> int:
    """Longest substring without repeating characters. O(n)."""
    last: dict[str, int] = {}
    best = 0
    left = 0
    for right, ch in enumerate(s):
        if ch in last and last[ch] >= left:
            left = last[ch] + 1
        last[ch] = right
        best = max(best, right - left + 1)
    return best


def max_sum_k(nums: list[int], k: int) -> int:
    """Max sum of any contiguous sub-array of length k. O(n)."""
    if len(nums) < k:
        return 0
    window = sum(nums[:k])
    best = window
    for i in range(k, len(nums)):
        window += nums[i] - nums[i - k]
        best = max(best, window)
    return best


def main() -> None:
    for s in ("abcabcbb", "bbbbb", "pwwkew"):
        print(f"longest_unique({s!r}) -> {longest_unique(s)}")

    nums = [1, 4, 2, 10, 23, 3, 1, 0, 20]
    print(f"max_sum_k({nums}, 4) -> {max_sum_k(nums, 4)}")


if __name__ == "__main__":
    main()
''',
            notes=[
                "Track `best` inside the loop — easy to forget the final window state.",
                "Map + variable window handles 'no repeats' and 'at most K distinct chars' variants.",
                "For numeric problems, prefix sums are the alternative — pick whichever is cleaner.",
                "Each pointer moves at most n times total — that's why it's O(n) despite the inner shrink loop.",
            ],
        ),

        # ── 3. binary-search ────────────────────────────────────────────────
        Lesson(
            id="binary-search",
            category="Interview Algorithms",
            title="Binary Search & Variants",
            description="""<p>Vanilla binary search finds a target in a sorted array in
<b>O(log n)</b>. Senior interviews ask the <b>variants</b>:</p>

<ul>
  <li><b>Lower bound</b> — first index where <code>nums[i] &gt;= target</code>.</li>
  <li><b>Upper bound</b> — first index where <code>nums[i] &gt; target</code>.</li>
  <li><b>Binary search on the answer</b> — search a monotonic predicate, not an explicit array (e.g., min capacity to ship in K days).</li>
  <li><b>Rotated sorted array</b> — identify which half is sorted, search in O(log n).</li>
</ul>

<h3>Python stdlib</h3>
<ul>
  <li><code>bisect.bisect_left(a, x)</code> — lower bound (first insertion point).</li>
  <li><code>bisect.bisect_right(a, x)</code> — upper bound (one past last equal element).</li>
  <li>Prefer half-open interval <code>[lo, hi)</code> in hand-rolled loops — fewer off-by-one bugs than <code>[lo, hi]</code>.</li>
</ul>""",
            code='''"""Binary search variants + rotated array search."""

from __future__ import annotations

import bisect


def lower_bound(nums: list[int], target: int) -> int:
    """Smallest i such that nums[i] >= target. O(log n)."""
    lo, hi = 0, len(nums)
    while lo < hi:
        mid = lo + (hi - lo) // 2
        if nums[mid] < target:
            lo = mid + 1
        else:
            hi = mid
    return lo


def search_rotated(nums: list[int], target: int) -> int:
    """Search in a rotated sorted array. O(log n)."""
    lo, hi = 0, len(nums) - 1
    while lo <= hi:
        mid = lo + (hi - lo) // 2
        if nums[mid] == target:
            return mid
        if nums[lo] <= nums[mid]:  # left half sorted
            if nums[lo] <= target < nums[mid]:
                hi = mid - 1
            else:
                lo = mid + 1
        else:  # right half sorted
            if nums[mid] < target <= nums[hi]:
                lo = mid + 1
            else:
                hi = mid - 1
    return -1


def main() -> None:
    nums = [1, 3, 3, 5, 7, 9]
    print(f"lower_bound(3): {lower_bound(nums, 3)}")
    print(f"lower_bound(4): {lower_bound(nums, 4)}")
    print(f"bisect_left(3): {bisect.bisect_left(nums, 3)}")
    print(f"bisect_right(3): {bisect.bisect_right(nums, 3)}")

    rotated = [4, 5, 6, 7, 0, 1, 2]
    print(f"search_rotated({rotated}, 0) -> {search_rotated(rotated, 0)}")


if __name__ == "__main__":
    main()
''',
            notes=[
                "Use lo + (hi - lo) // 2 for mid — (lo + hi) // 2 can overflow in other languages; Python ints are unbounded but the idiom is universal.",
                "bisect_left/right are the production answer when you just need insertion points.",
                "Binary search on the answer: predicate must be monotonic — false-false-...-true-true.",
                "Rotated array: compare nums[lo] to nums[mid] to learn which half is sorted.",
            ],
        ),

        # ── 4. backtracking ─────────────────────────────────────────────────
        Lesson(
            id="backtracking",
            category="Interview Algorithms",
            title="Backtracking (Subsets, Permutations)",
            description="""<p><b>Backtracking</b> is DFS over a decision tree: mutate state in place,
recurse, then undo ("backtrack") as you unwind. Templates map cleanly to interview classics:</p>

<ul>
  <li><b>Subsets / combinations</b> — include or skip each element.</li>
  <li><b>Permutations</b> — at each step pick any unused element.</li>
  <li><b>N-Queens / word search</b> — place a choice, recurse, remove it.</li>
</ul>

<h3>Python notes for TS engineers</h3>
<ul>
  <li><code>path.copy()</code> or <code>list(path)</code> before storing results — the path list is mutated in place.</li>
  <li><code>path.append(x)</code> / <code>path.pop()</code> is the push/pop stack for undo.</li>
  <li>Nested functions capture <code>path</code> and <code>out</code> from enclosing scope — like closures in TS.</li>
  <li>Worst-case exponential time is expected — pruning dead branches is the senior move.</li>
</ul>""",
            code='''"""Backtracking: all subsets and all permutations."""

from __future__ import annotations


def subsets(nums: list[int]) -> list[list[int]]:
    """All subsets of nums. 2^n results."""
    out: list[list[int]] = []
    path: list[int] = []

    def dfs(i: int) -> None:
        if i == len(nums):
            out.append(path.copy())
            return
        dfs(i + 1)  # skip nums[i]
        path.append(nums[i])
        dfs(i + 1)  # take nums[i]
        path.pop()

    dfs(0)
    return out


def permutations(nums: list[int]) -> list[list[int]]:
    """All permutations of nums. n! results."""
    out: list[list[int]] = []
    path: list[int] = []
    used = [False] * len(nums)

    def dfs() -> None:
        if len(path) == len(nums):
            out.append(path.copy())
            return
        for i, value in enumerate(nums):
            if used[i]:
                continue
            used[i] = True
            path.append(value)
            dfs()
            path.pop()
            used[i] = False

    dfs()
    return out


def main() -> None:
    print("subsets [1,2,3]:", subsets([1, 2, 3]))
    print("permutations [1,2,3]:", permutations([1, 2, 3]))


if __name__ == "__main__":
    main()
''',
            notes=[
                "ALWAYS copy path before appending to results — it's mutated in place.",
                "For unique variants, sort input first and skip duplicates at the SAME tree depth.",
                "Pruning: if current_sum > target: return early-exits dead branches.",
                "Know runtimes cold: subsets 2^n, permutations n!, combinations C(n,k).",
            ],
        ),

        # ── 5. dynamic-programming ──────────────────────────────────────────
        Lesson(
            id="dynamic-programming",
            category="Interview Algorithms",
            title="Dynamic Programming Essentials",
            description="""<p><b>Dynamic programming</b> breaks a problem into overlapping subproblems with optimal substructure. Interview recipe:</p>

<ol>
  <li><b>State</b> — what does <code>dp[i]</code> (or <code>dp[i][j]</code>) mean? Write it in English first.</li>
  <li><b>Transition</b> — how does <code>dp[i]</code> depend on smaller states?</li>
  <li><b>Base case</b> — what's <code>dp[0]</code>?</li>
  <li><b>Order</b> — iterate so dependencies are computed first.</li>
</ol>

<h3>Three patterns to know</h3>
<ul>
  <li><b>1D DP</b> — climbing stairs, house robber, coin change.</li>
  <li><b>2D DP</b> — longest common subsequence, edit distance, unique paths.</li>
  <li><b>Knapsack</b> — pick items subject to a capacity constraint.</li>
</ul>

<h3>Python notes</h3>
<ul>
  <li><code>@functools.lru_cache</code> gives top-down memoization in one decorator — great for prototyping, mention tabulation for production hot paths.</li>
  <li>Initialize with <code>float('inf')</code> for minimization DP; check <code>dp[n] != inf</code> before returning.</li>
  <li>Many 2D DPs space-optimize to two rows or one — worth mentioning in interviews.</li>
</ul>""",
            code='''"""DP classics: coin change (1D) and longest common subsequence (2D)."""

from __future__ import annotations


def coin_change(coins: list[int], amount: int) -> int:
    """Fewest coins to make amount; return -1 if impossible. O(amount * len(coins))."""
    inf = amount + 1
    dp = [inf] * (amount + 1)
    dp[0] = 0
    for a in range(1, amount + 1):
        for c in coins:
            if a - c >= 0:
                dp[a] = min(dp[a], dp[a - c] + 1)
    return -1 if dp[amount] == inf else dp[amount]


def lcs(a: str, b: str) -> int:
    """Longest common subsequence length. O(len(a) * len(b))."""
    m, n = len(a), len(b)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
    return dp[m][n]


def climb_stairs(n: int) -> int:
    """Ways to reach step n (1 or 2 steps at a time). Space-optimized 1D DP."""
    if n <= 1:
        return 1
    prev, curr = 1, 1
    for _ in range(2, n + 1):
        prev, curr = curr, prev + curr
    return curr


def main() -> None:
    print("coin_change([1,2,5], 11):", coin_change([1, 2, 5], 11))
    print("coin_change([2], 3):", coin_change([2], 3))
    print("lcs('ABCBDAB', 'BDCABA'):", lcs("ABCBDAB", "BDCABA"))
    print("climb_stairs(10):", climb_stairs(10))


if __name__ == "__main__":
    main()
''',
            notes=[
                "Articulate the state in English BEFORE coding: 'dp[a] = fewest coins for amount a.'",
                "Memoization (top-down) and tabulation (bottom-up) are equivalent — pick what's easier to derive.",
                "Space-optimize when dp[i] only depends on dp[i-1] and dp[i-2] — keep two variables.",
                "Can't derive the recurrence? Hand-trace a tiny example — the pattern usually jumps out.",
            ],
        ),

        # ── 6. graph-traversal ──────────────────────────────────────────────
        Lesson(
            id="graph-traversal",
            category="Interview Algorithms",
            title="Graph Traversal (BFS / DFS)",
            description="""<p>Graph traversal visits every reachable node once. The two canonical strategies differ only in the frontier data structure:</p>

<ul>
  <li><b>BFS</b> — <code>collections.deque</code> as a queue → layer-by-layer → <b>shortest path</b> in unweighted graphs.</li>
  <li><b>DFS</b> — list as a stack (or recursion) → explore deep first → cycles, components, topological sort.</li>
</ul>

<h3>Representation</h3>
<ul>
  <li><b>Adjacency list</b> — <code>dict[int, list[int]]</code> or <code>list[list[int]]</code>. Default pick for sparse graphs.</li>
  <li><b>Grid as implicit graph</b> — neighbors are the 4 (or 8) cardinal directions.</li>
</ul>

<h3>Python notes for TS engineers</h3>
<ul>
  <li><code>deque.popleft()</code> is O(1) — never BFS with <code>list.pop(0)</code> (O(n) per pop).</li>
  <li><code>defaultdict(list)</code> builds adjacency lists cleanly; plain <code>dict</code> works fine too.</li>
  <li>Both BFS and DFS are <b>O(V + E)</b>. A <code>set</code> or <code>dict</code> visited tracker prevents infinite loops on cycles.</li>
</ul>""",
            code='''"""Graph BFS (shortest distances) and iterative DFS (connected component)."""

from __future__ import annotations

from collections import deque


class Graph:
    def __init__(self) -> None:
        self.adj: dict[int, list[int]] = {}

    def add_edge(self, u: int, v: int) -> None:
        self.adj.setdefault(u, []).append(v)
        self.adj.setdefault(v, []).append(u)  # undirected

    def bfs(self, src: int) -> dict[int, int]:
        """Shortest path (in edges) from src. O(V + E)."""
        dist: dict[int, int] = {src: 0}
        q: deque[int] = deque([src])
        while q:
            u = q.popleft()
            for v in self.adj.get(u, []):
                if v not in dist:
                    dist[v] = dist[u] + 1
                    q.append(v)
        return dist

    def component(self, src: int) -> list[int]:
        """Iterative DFS — nodes in the connected component containing src."""
        out: list[int] = []
        seen: set[int] = set()
        stack = [src]
        while stack:
            u = stack.pop()
            if u in seen:
                continue
            seen.add(u)
            out.append(u)
            for v in self.adj.get(u, []):
                if v not in seen:
                    stack.append(v)
        return sorted(out)


def main() -> None:
    g = Graph()
    for u, v in [(1, 2), (1, 3), (2, 4), (3, 4), (4, 5), (6, 7)]:
        g.add_edge(u, v)

    print("BFS dists from 1:", g.bfs(1))
    print("Component of 1:", g.component(1))
    print("Component of 6:", g.component(6))


if __name__ == "__main__":
    main()
''',
            notes=[
                "BFS uses deque.popleft(); DFS uses list.pop() as a stack or recursion.",
                "For grids: dirs = [(1,0), (-1,0), (0,1), (0,-1)] — clean neighbor loop body.",
                "Topological sort: DFS postorder stack OR Kahn's algorithm (in-degree BFS).",
                "Visited set is mandatory — without it, cycles cause infinite loops.",
            ],
        ),

        # ── 7. heaps-top-k ──────────────────────────────────────────────────
        Lesson(
            id="heaps-top-k",
            category="Interview Algorithms",
            title="Heaps & Top-K Problems",
            description="""<p>"Top-K largest", "K closest points", "median of a stream", "merge K sorted lists" —
all heap problems. Python's <code>heapq</code> module implements a <b>min-heap</b>.</p>

<h3>Top-K patterns</h3>
<ul>
  <li><b>Top-K largest</b> — maintain a <b>min-heap</b> of size K. Root is the smallest of your candidates; replace when a new element is larger.</li>
  <li><b>Top-K smallest</b> — maintain a <b>max-heap</b> of size K. Negate values (<code>-x</code>) to simulate max-heap with <code>heapq</code>.</li>
  <li><b>Streaming median</b> — two heaps: max-heap for lower half, min-heap for upper, keep sizes balanced.</li>
</ul>

<h3>Python notes for TS engineers</h3>
<ul>
  <li><code>heapq.heappush(h, x)</code> / <code>heapq.heappop(h)</code> — O(log n). <code>h[0]</code> peeks at the min in O(1).</li>
  <li><code>heapq.heapify(nums)</code> builds a heap in O(n) — faster than n individual pushes.</li>
  <li>There is no built-in max-heap — negate on push/pop, or use a wrapper with inverted <code>__lt__</code>.</li>
</ul>""",
            code='''"""Top-K largest with heapq (min-heap of size k)."""

from __future__ import annotations

import heapq


def top_k_largest(nums: list[int], k: int) -> list[int]:
    """Return the k largest elements. O(n log k) time, O(k) space."""
    heap: list[int] = []
    for n in nums:
        if len(heap) < k:
            heapq.heappush(heap, n)
        elif n > heap[0]:
            heapq.heapreplace(heap, n)
    return sorted(heap)


def top_k_smallest(nums: list[int], k: int) -> list[int]:
    """Return the k smallest using a max-heap via negation."""
    heap: list[int] = []
    for n in nums:
        if len(heap) < k:
            heapq.heappush(heap, -n)
        elif n < -heap[0]:
            heapq.heapreplace(heap, -n)
    return sorted(-x for x in heap)


def kth_largest(nums: list[int], k: int) -> int:
    """Kth largest element (1-indexed). O(n log k)."""
    heap = nums[:k]
    heapq.heapify(heap)
    for n in nums[k:]:
        if n > heap[0]:
            heapq.heapreplace(heap, n)
    return heap[0]


def main() -> None:
    nums = [3, 2, 1, 5, 6, 4, 9, 0, 7, 8]
    print("top 3 largest:", top_k_largest(nums, 3))
    print("top 3 smallest:", top_k_smallest(nums, 3))
    print("3rd largest:", kth_largest(nums, 3))

    # heapq is a min-heap — smallest pops first
    h = [5, 1, 8, 3, 7]
    heapq.heapify(h)
    print("min-heap pop order:", [heapq.heappop(h) for _ in range(5)])


if __name__ == "__main__":
    main()
''',
            notes=[
                "Min-heap of size K → top-K LARGEST. Max-heap (via negation) of size K → top-K SMALLEST.",
                "heapreplace is push+pop in one step — slightly faster than separate heappush/heappop.",
                "Streaming median: two heaps — max-heap of lower half, min-heap of upper, rebalance sizes.",
                "heapify is O(n); pushing n elements one-by-one is O(n log n).",
            ],
        ),

        # ── 8. linked-list-patterns ─────────────────────────────────────────
        Lesson(
            id="linked-list-patterns",
            category="Interview Algorithms",
            title="Linked List Patterns",
            description="""<p>Three linked-list problems show up repeatedly: <b>reverse</b>,
<b>detect cycle</b> (Floyd's tortoise &amp; hare), and <b>merge two sorted lists</b>.
Master these and most variants are straightforward.</p>

<h3>The dummy-head trick</h3>
<p>A sentinel <code>Node(0)</code> before the real head eliminates "first node is special" edge cases when building or merging lists — same idea as a linked-list cursor in TypeScript interview prep.</p>

<h3>Python notes for TS engineers</h3>
<ul>
  <li>Python has no built-in linked list in the stdlib — define a small <code>Node</code> class (like a TS <code>class ListNode</code>).</li>
  <li>Lists are reference types — reassigning <code>cur.next</code> mutates the chain in place.</li>
  <li>Always save <code>next</code> before reversing a pointer — otherwise you lose the rest of the list.</li>
  <li>For production code prefer Python <code>list</code> or <code>deque</code>; linked lists are an interview pattern, not a Python idiom.</li>
</ul>""",
            code='''"""Linked list classics: reverse, Floyd cycle detection, merge sorted."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Node:
    val: int
    next: Node | None = None


def from_list(values: list[int]) -> Node | None:
    dummy = Node(0)
    tail = dummy
    for v in values:
        tail.next = Node(v)
        tail = tail.next
    return dummy.next


def to_list(head: Node | None) -> list[int]:
    out: list[int] = []
    while head:
        out.append(head.val)
        head = head.next
    return out


def reverse(head: Node | None) -> Node | None:
    """Reverse in place. O(n) time, O(1) space."""
    prev: Node | None = None
    cur = head
    while cur:
        nxt = cur.next
        cur.next = prev
        prev = cur
        cur = nxt
    return prev


def has_cycle(head: Node | None) -> bool:
    """Floyd's tortoise and hare. O(n) time, O(1) space."""
    slow = fast = head
    while fast and fast.next:
        slow = slow.next  # type: ignore[union-attr]
        fast = fast.next.next
        if slow is fast:
            return True
    return False


def merge(a: Node | None, b: Node | None) -> Node | None:
    """Merge two sorted linked lists. O(n + m)."""
    dummy = Node(0)
    tail = dummy
    while a and b:
        if a.val <= b.val:
            tail.next = a
            a = a.next
        else:
            tail.next = b
            b = b.next
        tail = tail.next
    tail.next = a or b
    return dummy.next


def main() -> None:
    print("reverse:", to_list(reverse(from_list([1, 2, 3, 4, 5]))))
    print("merge:", to_list(merge(from_list([1, 3, 5]), from_list([2, 4, 6]))))
    print("cycle in [1,2,3]?", has_cycle(from_list([1, 2, 3])))

    # Build a cycle: 1 -> 2 -> 3 -> 2
    n1 = Node(1)
    n2 = Node(2)
    n3 = Node(3)
    n1.next = n2
    n2.next = n3
    n3.next = n2
    print("cycle in 1->2->3->2?", has_cycle(n1))


if __name__ == "__main__":
    main()
''',
            notes=[
                "Dummy-head pattern eliminates first-node edge cases when building or merging.",
                "Floyd's cycle detection: slow +1 step, fast +2 steps; they meet inside any cycle.",
                "To find cycle START: after meeting, reset one pointer to head; advance both 1 step at a time.",
                "Reversing: ALWAYS save next before rewriting cur.next.",
            ],
        ),

        # ── 9. lru-cache ────────────────────────────────────────────────────
        Lesson(
            id="lru-cache",
            category="Interview Algorithms",
            title="LRU Cache (Design Classic)",
            description="""<p>"Design an LRU cache" is one of the most common senior interview design
problems. The canonical answer: a <b>hash map</b> (O(1) lookup) plus a structure
that tracks recency order with O(1) move-to-front and evict-least-recent.</p>

<h3>Python's winning combo: dict + OrderedDict</h3>
<p><code>collections.OrderedDict</code> maintains insertion order and provides
<code>move_to_end(key)</code> and <code>popitem(last=False)</code> in O(1).
Combined with a plain <code>dict</code> (or using OrderedDict alone), you get a
clean O(1) get/put without implementing a doubly linked list by hand.</p>

<ul>
  <li><b>get(key):</b> lookup; on hit, <code>move_to_end(key)</code> (mark MRU); return value.</li>
  <li><b>put(key, value):</b> insert/update + move to end; if over capacity, <code>popitem(last=False)</code> evicts LRU from the front.</li>
</ul>

<h3>Production follow-ups</h3>
<ul>
  <li>Thread safety: wrap with <code>threading.Lock</code> or use <code>functools.lru_cache</code> for function memoization (different use case, same name).</li>
  <li>TTL eviction, 2-tier (memory + disk), distributed (Redis) — common senior extensions.</li>
</ul>""",
            code='''"""LRU cache with OrderedDict — O(1) get and put."""

from __future__ import annotations

from collections import OrderedDict


class LRUCache:
    def __init__(self, capacity: int) -> None:
        if capacity <= 0:
            raise ValueError("capacity must be positive")
        self.capacity = capacity
        self.cache: OrderedDict[int, int] = OrderedDict()

    def get(self, key: int) -> int | None:
        if key not in self.cache:
            return None
        self.cache.move_to_end(key)  # mark most recently used
        return self.cache[key]

    def put(self, key: int, value: int) -> None:
        if key in self.cache:
            self.cache.move_to_end(key)
        self.cache[key] = value
        if len(self.cache) > self.capacity:
            self.cache.popitem(last=False)  # evict least recently used (front)


def main() -> None:
    cache = LRUCache(2)
    cache.put(1, 10)
    cache.put(2, 20)
    print("get(1):", cache.get(1))  # 10 — key 1 is now MRU

    cache.put(3, 30)  # evicts key 2 (LRU)
    print("get(2):", cache.get(2))  # None
    print("get(3):", cache.get(3))  # 30

    cache.put(4, 40)  # evicts key 1
    print("get(1):", cache.get(1))  # None
    print("get(3):", cache.get(3))  # 30
    print("get(4):", cache.get(4))  # 40


if __name__ == "__main__":
    main()
''',
            notes=[
                "OrderedDict.move_to_end(key) marks MRU; popitem(last=False) evicts LRU from the front.",
                "Regular dict is insertion-ordered since 3.7 — but OrderedDict alone still gives move_to_end/popitem semantics you need.",
                "Store the key inside list nodes when implementing with a hand-rolled doubly linked list — needed for map cleanup on eviction.",
                "functools.lru_cache is for function memoization — different problem, same acronym.",
            ],
        ),
    ]
