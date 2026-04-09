"""
Lab 07: Implementing Sorting Algorithms
========================================
Algorithms covered:
  1. Bubble Sort      - O(n^2)
  2. Selection Sort   - O(n^2)
  3. Insertion Sort   - O(n^2)
  4. Heap Sort        - O(n log n)
  5. Merge Sort       - O(n log n)
  6. Quick Sort       - O(n^2) worst / O(n log n) average
  7. Python Built-in  - O(n log n)  [Timsort]

Exercise: Smart Sorting Framework
  - Analyses the input list and automatically selects the best algorithm.
"""

import heapq
import math
import random
import time


# ─────────────────────────────────────────────
# 1. Bubble Sort
# ─────────────────────────────────────────────
def bubble_sort(arr):
    """O(n^2) – swaps adjacent elements until sorted."""
    n = len(arr)
    for i in range(n):
        swapped = False
        for j in range(0, n - i - 1):
            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
                swapped = True
        if not swapped:
            break
    return arr


# ─────────────────────────────────────────────
# 2. Selection Sort
# ─────────────────────────────────────────────
def selection_sort(arr):
    """O(n^2) – repeatedly picks the minimum from the unsorted segment."""
    n = len(arr)
    for i in range(n):
        min_index = i
        for j in range(i + 1, n):
            if arr[j] < arr[min_index]:
                min_index = j
        arr[i], arr[min_index] = arr[min_index], arr[i]
    return arr


# ─────────────────────────────────────────────
# 3. Insertion Sort
# ─────────────────────────────────────────────
def insertion_sort(arr):
    """O(n^2) – inserts each element into its correct position in the sorted part."""
    for i in range(1, len(arr)):
        key = arr[i]
        j = i - 1
        while j >= 0 and arr[j] > key:
            arr[j + 1] = arr[j]
            j -= 1
        arr[j + 1] = key
    return arr


# ─────────────────────────────────────────────
# 4. Heap Sort
# ─────────────────────────────────────────────
def heap_sort(arr):
    """O(n log n) – uses a min-heap to extract elements in sorted order."""
    heap = arr.copy()
    heapq.heapify(heap)
    sorted_list = []
    while heap:
        sorted_list.append(heapq.heappop(heap))
    return sorted_list


# ─────────────────────────────────────────────
# 5. Merge Sort
# ─────────────────────────────────────────────
def merge_sort(arr):
    """O(n log n) – divide-and-conquer; merges sorted halves."""
    if len(arr) <= 1:
        return arr

    mid = len(arr) // 2
    left = merge_sort(arr[:mid])
    right = merge_sort(arr[mid:])

    merged = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i] < right[j]:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1

    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


# ─────────────────────────────────────────────
# 6. Quick Sort
# ─────────────────────────────────────────────
def quick_sort(arr):
    """O(n log n) average – partitions around a pivot element."""
    if len(arr) <= 1:
        return arr

    pivot = arr[len(arr) // 2]
    left   = [x for x in arr if x < pivot]
    middle = [x for x in arr if x == pivot]
    right  = [x for x in arr if x > pivot]

    return quick_sort(left) + middle + quick_sort(right)


# ─────────────────────────────────────────────
# 7. Python Built-in Sort
# ─────────────────────────────────────────────
def builtin_sort(arr):
    """O(n log n) – Python's Timsort (hybrid merge + insertion sort)."""
    result = arr.copy()
    result.sort()
    return result


# ═══════════════════════════════════════════════════════════════════════════════
# EXERCISE: Smart Sorting Framework
# ═══════════════════════════════════════════════════════════════════════════════

def _sample_inversion_ratio(arr, samples=300):
    """
    Estimate the inversion ratio by sampling random pairs.
    Returns a value in [0, 1] where 0 = already sorted, 1 = reverse sorted.
    Much faster than the exact O(n²) count for large arrays.
    """
    n = len(arr)
    if n < 2:
        return 0.0
    count = 0
    actual_samples = min(samples, n * (n - 1) // 2)
    for _ in range(actual_samples):
        i, j = random.sample(range(n), 2)
        if i > j:
            i, j = j, i
        if arr[i] > arr[j]:
            count += 1
    return count / actual_samples


def _analyse(arr):
    """
    Analyse the input list and return a dict of characteristics:
      - size         : number of elements
      - is_sorted    : True if already sorted
      - is_reverse   : True if sorted in descending order
      - nearly_sorted: True if sampled inversion ratio < 5 %
      - has_duplicates: True if any duplicate values exist
      - value_range  : max - min  (spread of values)
    """
    n = len(arr)
    stats = {
        "size": n,
        "is_sorted": False,
        "is_reverse": False,
        "nearly_sorted": False,
        "has_duplicates": len(set(arr)) < n,
        "value_range": max(arr) - min(arr) if n else 0,
    }

    # Check sorted / reverse-sorted using a single linear pass
    asc = desc = True
    for k in range(n - 1):
        if arr[k] > arr[k + 1]:
            asc = False
        if arr[k] < arr[k + 1]:
            desc = False
        if not asc and not desc:
            break
    stats["is_sorted"] = asc
    stats["is_reverse"] = desc and not asc

    # Nearness check only for mid-size arrays (avoid O(n) overhead on huge ones)
    if not stats["is_sorted"] and not stats["is_reverse"] and n <= 100_000:
        ratio = _sample_inversion_ratio(arr)
        stats["nearly_sorted"] = ratio < 0.05

    return stats


def smart_sort(arr):
    """
    Smart Sorting Framework
    ========================
    Analyses the input list and automatically selects the most suitable
    sorting algorithm based on the data's characteristics.

    Selection rules
    ---------------
    | Condition                              | Algorithm chosen   |
    |----------------------------------------|--------------------|
    | n <= 10                                | Insertion Sort     |
    | Already sorted                         | Bubble Sort*       |
    | Reverse sorted                         | Selection Sort     |
    | Nearly sorted  (< 5 % inversions)      | Insertion Sort     |
    | Small n (≤ 1 000)                      | Insertion Sort     |
    | Large n with duplicates (≤ 50 000)     | Merge Sort         |
    | Large n, no duplicates (≤ 50 000)      | Quick Sort         |
    | Very large n  (> 50 000)               | Heap Sort          |

    * Bubble Sort on an already-sorted list runs in O(n) due to the
      early-exit 'swapped' flag – making it optimal for that case.

    Returns
    -------
    tuple: (sorted_list, algorithm_name, reason)
    """
    if not arr:
        return [], "none", "Empty list – nothing to sort."

    stats = _analyse(arr)
    n = stats["size"]

    # ── Decision tree ──────────────────────────────────────────
    if n <= 10:
        algo, name = insertion_sort, "Insertion Sort"
        reason = f"Tiny list (n={n} ≤ 10) – Insertion Sort has minimal overhead."

    elif stats["is_sorted"]:
        algo, name = bubble_sort, "Bubble Sort"
        reason = "Already sorted – Bubble Sort exits in O(n) via the early-break flag."

    elif stats["is_reverse"]:
        algo, name = selection_sort, "Selection Sort"
        reason = "Reverse-sorted – Selection Sort performs a predictable O(n²) pass."

    elif stats["nearly_sorted"]:
        algo, name = insertion_sort, "Insertion Sort"
        reason = "Nearly sorted (< 5 % inversions) – Insertion Sort is near-linear here."

    elif n <= 1_000:
        algo, name = insertion_sort, "Insertion Sort"
        reason = f"Small list (n={n} ≤ 1 000) – Insertion Sort's simplicity wins."

    elif n <= 50_000:
        if stats["has_duplicates"]:
            algo, name = merge_sort, "Merge Sort"
            reason = f"Medium list (n={n}) with duplicates – stable Merge Sort is reliable."
        else:
            algo, name = quick_sort, "Quick Sort"
            reason = f"Medium list (n={n}), no duplicates – Quick Sort is fastest in practice."

    else:
        algo, name = heap_sort, "Heap Sort"
        reason = f"Very large list (n={n} > 50 000) – Heap Sort guarantees O(n log n) in-place."

    # Run the chosen algorithm
    sorted_arr = algo(arr.copy())
    return sorted_arr, name, reason


# ─────────────────────────────────────────────
# Demo / test runner
# ─────────────────────────────────────────────
def _demo_all():
    print("=" * 60)
    print("  Lab 07 – Sorting Algorithms Demo")
    print("=" * 60)

    # --- Individual algorithms ---
    tests = [
        ("Bubble Sort",    bubble_sort,    [64, 34, 25, 12, 22, 11, 90]),
        ("Selection Sort", selection_sort, [29, 10, 14, 37, 13]),
        ("Insertion Sort", insertion_sort, [12, 11, 13,  5,  6]),
        ("Heap Sort",      heap_sort,      [12, 11, 13,  5,  6,  7]),
        ("Merge Sort",     merge_sort,     [38, 27, 43,  3,  9, 82, 10]),
        ("Quick Sort",     quick_sort,     [10,  7,  8,  9,  1,  5]),
        ("Built-in Sort",  builtin_sort,   [ 2,  1,  1,  3,  1,  2,  2]),
    ]

    for label, fn, numbers in tests:
        print(f"\n{label}")
        print(f"  Original : {numbers}")
        result = fn(numbers.copy())
        print(f"  Sorted   : {result}")

    # --- Smart Sorting Framework ---
    print("\n" + "=" * 60)
    print("  Smart Sorting Framework – Decision Showcase")
    print("=" * 60)

    scenarios = [
        ("Tiny list",              [5, 3, 8, 1, 9]),
        ("Already sorted",         list(range(1, 50))),
        ("Reverse sorted",         list(range(100, 0, -1))),
        ("Nearly sorted",          list(range(1, 100)) + [99, 98]),
        ("Small list (≤ 1 000)",   random.sample(range(1, 5000), 800)),
        ("Medium w/ dupes",        [random.randint(1, 500) for _ in range(5_000)]),
        ("Medium, no dupes",       random.sample(range(1, 50_001), 5_000)),
        ("Large list (> 50 000)",  [random.randint(1, 200_000) for _ in range(60_000)]),
    ]

    for label, data in scenarios:
        sorted_data, chosen, reason = smart_sort(data)
        # Verify correctness
        assert sorted_data == sorted(data), f"Sort failed for '{label}'!"
        print(f"\n[{label}]")
        print(f"  Size     : {len(data)}")
        print(f"  Algorithm: {chosen}")
        print(f"  Reason   : {reason}")
        if len(data) <= 10:
            print(f"  Input    : {data}")
            print(f"  Output   : {sorted_data}")

    print("\n✅  All scenarios verified successfully!")


if __name__ == "__main__":
    _demo_all()
