"""Comprehensive pytest test suite for DSA Mentor AI reference algorithms."""
from __future__ import annotations

import pytest

from dsa_algorithms import (
    CircularQueue,
    add_polynomials,
    avl_insert,
    bfs,
    binary_search,
    bst_delete,
    bst_insert,
    bst_search,
    bubble_sort,
    delete_key,
    dfs,
    eval_postfix,
    factorial_iterative,
    factorial_recursive,
    find_max,
    hash_chaining,
    hash_double_hashing,
    hash_linear_probing,
    hash_quadratic_probing,
    heap_sort_min,
    infix_to_postfix,
    inorder,
    insert_at,
    insertion_sort,
    is_balanced_parens,
    linear_search,
    list_to_py,
    merge_sort,
    postorder,
    preorder,
    quick_sort,
    selection_sort,
    to_sparse_triplets,
    tower_of_hanoi,
)

SORT_ALGOS = [bubble_sort, selection_sort, insertion_sort, merge_sort, quick_sort, heap_sort_min]


def test_module1_foundations():
    assert find_max([12, 4, 29, 7]) == 29
    with pytest.raises(ValueError):
        find_max([])
    assert factorial_recursive(0) == 1
    assert factorial_recursive(5) == 120
    assert factorial_iterative(6) == 720
    assert len(tower_of_hanoi(3)) == 7
    assert len(tower_of_hanoi(4)) == 15


def test_sparse_and_search():
    sp = to_sparse_triplets([[0, 0, 5], [0, 8, 0], [3, 0, 0]])
    assert sp["nnz"] == 3
    assert sp["triplets"] == [(0, 2, 5), (1, 1, 8), (2, 0, 3)]

    assert linear_search([10, 45, 30, 8], 30) == 2
    assert linear_search([10, 45, 30, 8], 99) == -1
    assert linear_search([], 1) == -1

    arr = [2, 5, 8, 12, 16, 23, 38, 56, 72, 91]
    assert binary_search(arr, 23) == 5
    assert binary_search(arr, 2) == 0
    assert binary_search(arr, 91) == 9
    assert binary_search(arr, 100) == -1
    assert binary_search([], 5) == -1


@pytest.mark.parametrize("sort_fn", SORT_ALGOS)
@pytest.mark.parametrize(
    "data",
    [
        [],
        [42],
        [1, 2, 3, 4, 5],
        [5, 4, 3, 2, 1],
        [3, 1, 2, 3, 1, -5, 0, 2],
    ],
)
def test_sorting_algorithms(sort_fn, data):
    assert sort_fn(data) == sorted(data)


def test_stacks_and_queues():
    assert is_balanced_parens("{[()]}") is True
    assert is_balanced_parens("{[(])}") is False
    assert is_balanced_parens("(((") is False

    assert infix_to_postfix("A+B*C") == "ABC*+"
    assert infix_to_postfix("(A+B)*C") == "AB+C*"
    assert infix_to_postfix("2^3^2") == "232^^"

    assert eval_postfix(["5", "3", "-", "2", "*"]) == 4
    assert eval_postfix(["10", "2", "/"]) == 5

    q = CircularQueue(3)
    q.enqueue(10); q.enqueue(20); q.enqueue(30)
    with pytest.raises(OverflowError):
        q.enqueue(40)
    assert q.dequeue() == 10
    q.enqueue(40)
    assert [q.dequeue(), q.dequeue(), q.dequeue()] == [20, 30, 40]
    with pytest.raises(IndexError):
        q.dequeue()


def test_linked_lists_and_polynomials():
    h = None
    h = insert_at(h, 0, 10)
    h = insert_at(h, 1, 30)
    h = insert_at(h, 1, 20)
    assert list_to_py(h) == [10, 20, 30]
    h = delete_key(h, 20)
    assert list_to_py(h) == [10, 30]
    h = delete_key(h, 10)
    assert list_to_py(h) == [30]
    h = delete_key(h, 99)
    assert list_to_py(h) == [30]

    res = add_polynomials([(5, 2), (4, 1), (2, 0)], [(-4, 1), (5, 0)])
    assert res == [(5, 2), (7, 0)]


def test_trees_bst_and_avl():
    r = None
    for k in [50, 30, 70, 20, 40, 60, 80]:
        r = bst_insert(r, k)
    assert inorder(r) == [20, 30, 40, 50, 60, 70, 80]
    assert preorder(r) == [50, 30, 20, 40, 70, 60, 80]
    assert postorder(r) == [20, 40, 30, 60, 80, 70, 50]
    assert bst_search(r, 60) is not None
    assert bst_search(r, 99) is None
    r = bst_delete(r, 50)
    assert inorder(r) == [20, 30, 40, 60, 70, 80]

    # AVL ascending sequence must stay balanced with height <= 3
    avl = None
    for k in [10, 20, 30, 40, 50, 25]:
        avl = avl_insert(avl, k)
    assert avl is not None
    assert avl.h <= 3


def test_graphs_and_hashing():
    adj = {0: [1, 2], 1: [3], 2: [3], 3: []}
    assert bfs(adj, 0) == [0, 1, 2, 3]
    assert dfs(adj, 0) == [0, 1, 3, 2]

    # Cyclic graph must terminate
    cyc = {0: [1], 1: [2], 2: [0]}
    assert bfs(cyc, 0) == [0, 1, 2]
    assert dfs(cyc, 0) == [0, 1, 2]

    buckets = hash_chaining([12, 22, 32], m=10)
    assert buckets[2] == [12, 22, 32]

    lp = hash_linear_probing([10, 17, 24], m=7)
    assert lp[3] == 10 and lp[4] == 17 and lp[5] == 24

    qp = hash_quadratic_probing([10, 17, 24], m=7)
    assert qp[3] == 10 and qp[4] == 17 and qp[0] == 24

    dh = hash_double_hashing([10, 17, 24], m=7, r=5)
    assert dh[3] == 10 and dh[6] == 17 and dh[4] == 24
