"""Reference Python implementations for core DSA Mentor AI algorithms (Modules 1-6)."""
from __future__ import annotations

from collections import deque
import heapq
from typing import Any, Dict, List, Optional, Tuple


# --- Module 1: Recursion & Foundations ---
def find_max(arr: List[int]) -> int:
    if not arr:
        raise ValueError("Array must not be empty")
    best = arr[0]
    for x in arr[1:]:
        if x > best:
            best = x
    return best


def factorial_recursive(n: int) -> int:
    if n < 0:
        raise ValueError("n must be non-negative")
    return 1 if n <= 1 else n * factorial_recursive(n - 1)


def factorial_iterative(n: int) -> int:
    if n < 0:
        raise ValueError("n must be non-negative")
    res = 1
    for i in range(2, n + 1):
        res *= i
    return res


def tower_of_hanoi(n: int, src: str = "A", aux: str = "B", dst: str = "C") -> List[Tuple[int, str, str]]:
    if n <= 0:
        return []
    moves: List[Tuple[int, str, str]] = []

    def _solve(k: int, s: str, a: str, d: str) -> None:
        if k == 1:
            moves.append((1, s, d))
            return
        _solve(k - 1, s, d, a)
        moves.append((k, s, d))
        _solve(k - 1, a, s, d)

    _solve(n, src, aux, dst)
    return moves


# --- Module 2: Arrays, Sparse Matrices, Searching & Sorting ---
def to_sparse_triplets(matrix: List[List[int]]) -> Dict[str, Any]:
    rows = len(matrix)
    cols = len(matrix[0]) if rows else 0
    triplets = [
        (r, c, val)
        for r, row in enumerate(matrix)
        for c, val in enumerate(row)
        if val != 0
    ]
    return {"rows": rows, "cols": cols, "nnz": len(triplets), "triplets": triplets}


def linear_search(arr: List[int], target: int) -> int:
    for i, val in enumerate(arr):
        if val == target:
            return i
    return -1


def binary_search(arr: List[int], target: int) -> int:
    low, high = 0, len(arr) - 1
    while low <= high:
        mid = low + (high - low) // 2
        if arr[mid] == target:
            return mid
        if target < arr[mid]:
            high = mid - 1
        else:
            low = mid + 1
    return -1


def bubble_sort(arr: List[int]) -> List[int]:
    a = list(arr)
    n = len(a)
    for i in range(n - 1):
        swapped = False
        for j in range(n - 1 - i):
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
                swapped = True
        if not swapped:
            break
    return a


def selection_sort(arr: List[int]) -> List[int]:
    a = list(arr)
    n = len(a)
    for i in range(n - 1):
        min_idx = i
        for j in range(i + 1, n):
            if a[j] < a[min_idx]:
                min_idx = j
        a[i], a[min_idx] = a[min_idx], a[i]
    return a


def insertion_sort(arr: List[int]) -> List[int]:
    a = list(arr)
    for i in range(1, len(a)):
        key = a[i]
        j = i - 1
        while j >= 0 and a[j] > key:
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = key
    return a


def merge_sort(arr: List[int]) -> List[int]:
    if len(arr) <= 1:
        return list(arr)
    mid = len(arr) // 2
    left = merge_sort(arr[:mid])
    right = merge_sort(arr[mid:])
    res: List[int] = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            res.append(left[i]); i += 1
        else:
            res.append(right[j]); j += 1
    res.extend(left[i:])
    res.extend(right[j:])
    return res


def quick_sort(arr: List[int]) -> List[int]:
    a = list(arr)

    def _partition(low: int, high: int) -> int:
        pivot = a[high]
        i = low - 1
        for j in range(low, high):
            if a[j] <= pivot:
                i += 1
                a[i], a[j] = a[j], a[i]
        a[i + 1], a[high] = a[high], a[i + 1]
        return i + 1

    def _qs(low: int, high: int) -> None:
        if low < high:
            p = _partition(low, high)
            _qs(low, p - 1)
            _qs(p + 1, high)

    _qs(0, len(a) - 1)
    return a


# --- Module 3: Stacks & Queues ---
def is_balanced_parens(expr: str) -> bool:
    pairs = {")": "(", "]": "[", "}": "{"}
    st: List[str] = []
    for ch in expr:
        if ch in "([{":
            st.append(ch)
        elif ch in pairs:
            if not st or st.pop() != pairs[ch]:
                return False
    return not st


def infix_to_postfix(expr: str) -> str:
    prec = {"+": 1, "-": 1, "*": 2, "/": 2, "^": 3}
    st: List[str] = []
    out: List[str] = []
    for ch in expr:
        if ch.isspace():
            continue
        if ch.isalnum():
            out.append(ch)
        elif ch == "(":
            st.append(ch)
        elif ch == ")":
            while st and st[-1] != "(":
                out.append(st.pop())
            if not st:
                raise ValueError("Mismatched parentheses")
            st.pop()
        elif ch in prec:
            while st and st[-1] != "(" and (
                prec[st[-1]] > prec[ch] or (prec[st[-1]] == prec[ch] and ch != "^")
            ):
                out.append(st.pop())
            st.append(ch)
        else:
            raise ValueError(f"Unsupported token: {ch}")
    while st:
        op = st.pop()
        if op == "(":
            raise ValueError("Mismatched parentheses")
        out.append(op)
    return "".join(out)


def eval_postfix(tokens: List[str]) -> int:
    st: List[int] = []
    for t in tokens:
        if t in {"+", "-", "*", "/"}:
            b, a = st.pop(), st.pop()
            if t == "+":
                st.append(a + b)
            elif t == "-":
                st.append(a - b)
            elif t == "*":
                st.append(a * b)
            else:
                st.append(int(a / b))
        else:
            st.append(int(t))
    if len(st) != 1:
        raise ValueError("Invalid postfix expression")
    return st[0]


class CircularQueue:
    def __init__(self, cap: int) -> None:
        self.a: List[Optional[int]] = [None] * cap
        self.cap = cap
        self.front = self.rear = self.size = 0

    def enqueue(self, x: int) -> None:
        if self.size == self.cap:
            raise OverflowError("Queue overflow")
        self.a[self.rear] = x
        self.rear = (self.rear + 1) % self.cap
        self.size += 1

    def dequeue(self) -> int:
        if self.size == 0:
            raise IndexError("Queue underflow")
        val = self.a[self.front]
        self.a[self.front] = None
        self.front = (self.front + 1) % self.cap
        self.size -= 1
        assert val is not None
        return val


# --- Module 4: Linked Lists & Polynomials ---
class ListNode:
    def __init__(self, data: int, next_node: Optional["ListNode"] = None) -> None:
        self.data = data
        self.next = next_node


def list_to_py(head: Optional[ListNode]) -> List[int]:
    out: List[int] = []
    while head:
        out.append(head.data)
        head = head.next
    return out


def insert_at(head: Optional[ListNode], pos: int, val: int) -> ListNode:
    if pos == 0 or head is None:
        return ListNode(val, head)
    curr = head
    for _ in range(pos - 1):
        if curr.next is None:
            break
        curr = curr.next
    curr.next = ListNode(val, curr.next)
    return head


def delete_key(head: Optional[ListNode], key: int) -> Optional[ListNode]:
    if head is None:
        return None
    if head.data == key:
        return head.next
    curr = head
    while curr.next and curr.next.data != key:
        curr = curr.next
    if curr.next:
        curr.next = curr.next.next
    return head


def add_polynomials(a: List[Tuple[int, int]], b: List[Tuple[int, int]]) -> List[Tuple[int, int]]:
    res: List[Tuple[int, int]] = []
    i = j = 0
    while i < len(a) and j < len(b):
        if a[i][1] > b[j][1]:
            res.append(a[i]); i += 1
        elif b[j][1] > a[i][1]:
            res.append(b[j]); j += 1
        else:
            s = a[i][0] + b[j][0]
            if s != 0:
                res.append((s, a[i][1]))
            i += 1; j += 1
    res.extend(a[i:])
    res.extend(b[j:])
    return res


# --- Module 5: Trees (BST, AVL, Heap) ---
class BSTNode:
    def __init__(self, key: int) -> None:
        self.key = key
        self.left: Optional["BSTNode"] = None
        self.right: Optional["BSTNode"] = None


def bst_insert(root: Optional[BSTNode], key: int) -> BSTNode:
    if root is None:
        return BSTNode(key)
    if key < root.key:
        root.left = bst_insert(root.left, key)
    elif key > root.key:
        root.right = bst_insert(root.right, key)
    return root


def bst_search(root: Optional[BSTNode], key: int) -> Optional[BSTNode]:
    curr = root
    while curr and curr.key != key:
        curr = curr.left if key < curr.key else curr.right
    return curr


def bst_delete(root: Optional[BSTNode], key: int) -> Optional[BSTNode]:
    if root is None:
        return None
    if key < root.key:
        root.left = bst_delete(root.left, key)
    elif key > root.key:
        root.right = bst_delete(root.right, key)
    else:
        if root.left is None:
            return root.right
        if root.right is None:
            return root.left
        succ = root.right
        while succ.left:
            succ = succ.left
        root.key = succ.key
        root.right = bst_delete(root.right, succ.key)
    return root


def inorder(root: Optional[BSTNode]) -> List[int]:
    return [] if root is None else inorder(root.left) + [root.key] + inorder(root.right)


def preorder(root: Optional[BSTNode]) -> List[int]:
    return [] if root is None else [root.key] + preorder(root.left) + preorder(root.right)


def postorder(root: Optional[BSTNode]) -> List[int]:
    return [] if root is None else postorder(root.left) + postorder(root.right) + [root.key]


class AVLNode:
    def __init__(self, key: int) -> None:
        self.key = key
        self.h = 1
        self.left: Optional["AVLNode"] = None
        self.right: Optional["AVLNode"] = None


def _ht(n: Optional[AVLNode]) -> int:
    return n.h if n else 0


def _rot_right(y: AVLNode) -> AVLNode:
    assert y.left is not None
    x = y.left
    t2 = x.right
    x.right = y
    y.left = t2
    y.h = 1 + max(_ht(y.left), _ht(y.right))
    x.h = 1 + max(_ht(x.left), _ht(x.right))
    return x


def _rot_left(x: AVLNode) -> AVLNode:
    assert x.right is not None
    y = x.right
    t2 = y.left
    y.left = x
    x.right = t2
    x.h = 1 + max(_ht(x.left), _ht(x.right))
    y.h = 1 + max(_ht(y.left), _ht(y.right))
    return y


def avl_insert(root: Optional[AVLNode], key: int) -> AVLNode:
    if root is None:
        return AVLNode(key)
    if key < root.key:
        root.left = avl_insert(root.left, key)
    elif key > root.key:
        root.right = avl_insert(root.right, key)
    else:
        return root
    root.h = 1 + max(_ht(root.left), _ht(root.right))
    bf = _ht(root.left) - _ht(root.right)
    if bf > 1 and root.left and key < root.left.key:
        return _rot_right(root)
    if bf < -1 and root.right and key > root.right.key:
        return _rot_left(root)
    if bf > 1 and root.left and key > root.left.key:
        root.left = _rot_left(root.left)
        return _rot_right(root)
    if bf < -1 and root.right and key < root.right.key:
        root.right = _rot_right(root.right)
        return _rot_left(root)
    return root


def heap_sort_min(arr: List[int]) -> List[int]:
    h = list(arr)
    heapq.heapify(h)
    return [heapq.heappop(h) for _ in range(len(h))]


# --- Module 6: Graphs & Hashing ---
def bfs(adj: Dict[int, List[int]], start: int) -> List[int]:
    visited = {start}
    order: List[int] = []
    q: deque[int] = deque([start])
    while q:
        u = q.popleft()
        order.append(u)
        for v in adj.get(u, []):
            if v not in visited:
                visited.add(v)
                q.append(v)
    return order


def dfs(adj: Dict[int, List[int]], start: int) -> List[int]:
    visited: set[int] = set()
    order: List[int] = []

    def _go(u: int) -> None:
        visited.add(u)
        order.append(u)
        for v in adj.get(u, []):
            if v not in visited:
                _go(v)

    _go(start)
    return order


def hash_chaining(keys: List[int], m: int = 10) -> List[List[int]]:
    buckets: List[List[int]] = [[] for _ in range(m)]
    for k in keys:
        idx = k % m
        if k not in buckets[idx]:
            buckets[idx].append(k)
    return buckets


def hash_linear_probing(keys: List[int], m: int = 7) -> List[Optional[int]]:
    table: List[Optional[int]] = [None] * m
    for k in keys:
        i = k % m
        probes = 0
        while table[i] is not None and probes < m:
            i = (i + 1) % m
            probes += 1
        if probes == m:
            raise OverflowError("Hash table full")
        table[i] = k
    return table


def hash_quadratic_probing(keys: List[int], m: int = 7) -> List[Optional[int]]:
    table: List[Optional[int]] = [None] * m
    for k in keys:
        h = k % m
        i = 0
        while i < m and table[(h + i * i) % m] is not None:
            i += 1
        if i == m:
            raise OverflowError("Could not place key")
        table[(h + i * i) % m] = k
    return table


def hash_double_hashing(keys: List[int], m: int = 7, r: int = 5) -> List[Optional[int]]:
    table: List[Optional[int]] = [None] * m
    for k in keys:
        h1 = k % m
        h2 = r - (k % r)
        i = 0
        while i < m and table[(h1 + i * h2) % m] is not None:
            i += 1
        if i == m:
            raise OverflowError("Could not place key")
        table[(h1 + i * h2) % m] = k
    return table
