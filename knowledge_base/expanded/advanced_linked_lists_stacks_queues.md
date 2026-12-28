---
doc_id: exp-ll-monotonic
domain: Linked Lists and Stacks/Queues
title: Fast and Slow Pointers, Monotonic Stack and Monotonic Queue
source_type: expanded
tags: fast and slow pointers, floyd cycle detection, monotonic stack, monotonic queue, next greater element, sliding window maximum
---

# Fast and Slow Pointers, Monotonic Stack and Monotonic Queue

## Fast and Slow Pointers (Floyd's Cycle Detection)
**Definition:** Two pointers traverse a linked list at different speeds (`slow` moves 1 step, `fast` moves 2 steps) to detect cycles or locate midpoints in $O(1)$ extra space.

**Working Principle:** If a cycle exists, `fast` laps `slow` and they meet inside the cycle. To find the cycle entry node, reset one pointer to `head` and advance both 1 step at a time until they meet again.

**Complexity:** Time $O(n)$, Space $O(1)$.

**Applications:** Cycle detection, finding middle node, palindrome linked list check, happy number detection.

## Monotonic Stack
**Definition:** A stack whose elements are maintained in strictly or weakly increasing (or decreasing) order by popping elements that violate the invariant before pushing the new element.

**Applications:** Next Greater Element, Daily Temperatures, Stock Span, Largest Rectangle in Histogram, Trapping Rain Water.

**Complexity:** Each index is pushed once and popped at most once $\implies$ Time $O(n)$, Space $O(n)$.

## Monotonic Queue (Deque)
**Definition:** A double-ended queue maintaining elements in monotonic order to query the minimum or maximum of a sliding window in $O(1)$.

**Working Principle:** Pop expired indices from the front and pop dominated elements from the back before pushing the new index.

**Complexity:** Time $O(n)$ total for Sliding Window Maximum, Space $O(k)$ where $k$ is window size.
