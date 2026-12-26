# benchmark.py
# Empirical performance testing for Linked List vs BST operations.
# Uses real custom data structures, synthetic data, and time.perf_counter().
# Run:  python benchmark.py
# Results are saved to results/benchmark_results.csv

import time
import random
import os
import csv
import sys

sys.path.insert(0, os.path.dirname(__file__))

from account     import Account
from linked_list import LinkedList
from bst         import BST


RESULTS_DIR = os.path.join(os.path.dirname(__file__), "results")
CSV_FILE    = os.path.join(RESULTS_DIR, "benchmark_results.csv")

# How many times to repeat each measurement to reduce noise
REPETITIONS = 5

# Test input sizes
INPUT_SIZES = [100, 500, 1000, 5000]


def make_account(acc_num):
    """Create a synthetic Account object for testing. Does not touch real data."""
    return Account(
        account_number = acc_num,
        customer_name  = f"TestUser{acc_num}",
        cnic           = "12345-1234567-1",
        account_type   = "Savings",
        balance        = 1000.0
    )


def build_structures(size):
    """
    Create a LinkedList and BST each containing 'size' synthetic accounts.
    Account numbers are shuffled so the BST is not degenerate (not sorted input).
    Returns (linked_list, bst, shuffled_account_numbers).
    """
    account_numbers = list(range(100001, 100001 + size))
    random.shuffle(account_numbers)   # Shuffled to give BST average-case behaviour

    ll  = LinkedList()
    bst = BST()

    for acc_num in account_numbers:
        acc = make_account(acc_num)
        ll.insert(acc)
        bst.insert(acc)

    return ll, bst, account_numbers


def measure_search(ll, bst, targets, repetitions):
    """
    Measure average search time in the linked list and BST
    for a given list of target account numbers.
    Returns (avg_ll_seconds, avg_bst_seconds).
    """
    ll_times  = []
    bst_times = []

    for _ in range(repetitions):
        # Linked list search
        start = time.perf_counter()
        for target in targets:
            ll.search(target)
        ll_times.append(time.perf_counter() - start)

        # BST search
        start = time.perf_counter()
        for target in targets:
            bst.search(target)
        bst_times.append(time.perf_counter() - start)

    avg_ll  = sum(ll_times)  / len(ll_times)
    avg_bst = sum(bst_times) / len(bst_times)
    return avg_ll, avg_bst


def measure_insertion(size, repetitions):
    """
    Measure average time to insert 'size' accounts into a fresh LinkedList and BST.
    Returns (avg_ll_seconds, avg_bst_seconds).
    """
    account_numbers = list(range(100001, 100001 + size))
    random.shuffle(account_numbers)

    ll_times  = []
    bst_times = []

    for _ in range(repetitions):
        # Linked list insertion
        ll = LinkedList()
        start = time.perf_counter()
        for acc_num in account_numbers:
            ll.insert(make_account(acc_num))
        ll_times.append(time.perf_counter() - start)

        # BST insertion
        bst = BST()
        start = time.perf_counter()
        for acc_num in account_numbers:
            bst.insert(make_account(acc_num))
        bst_times.append(time.perf_counter() - start)

    avg_ll  = sum(ll_times)  / len(ll_times)
    avg_bst = sum(bst_times) / len(bst_times)
    return avg_ll, avg_bst


def run_benchmark():
    print("=" * 70)
    print("  Digital Banking System — Performance Benchmark")
    print("=" * 70)
    print(f"  Repetitions per measurement : {REPETITIONS}")
    print(f"  Input sizes tested          : {INPUT_SIZES}")
    print()
    print("  NOTE: Times depend on hardware and current system load.")
    print("        These results show TRENDS, not proof of exact complexity.")
    print("=" * 70)
    print()

    all_rows = []

    # ── SEARCH BENCHMARK ────────────────────────────────────────────────────
    print("SEARCH BENCHMARK (Linked List linear search vs BST search)")
    print("-" * 70)
    print(f"{'Size':>8}  {'LL Avg (s)':>14}  {'BST Avg (s)':>14}  {'Speedup':>10}")
    print("-" * 70)

    for size in INPUT_SIZES:
        ll, bst, acc_nums = build_structures(size)

        # Pick 50 random targets (or all if size < 50)
        sample_count = min(50, size)
        targets = random.sample(acc_nums, sample_count)

        avg_ll, avg_bst = measure_search(ll, bst, targets, REPETITIONS)
        speedup = avg_ll / avg_bst if avg_bst > 0 else float("inf")

        print(f"{size:>8}  {avg_ll:>14.6f}  {avg_bst:>14.6f}  {speedup:>9.2f}x")
        all_rows.append({
            "Operation":    "Search",
            "Size":         size,
            "LL_avg_sec":   round(avg_ll,  8),
            "BST_avg_sec":  round(avg_bst, 8),
            "Speedup":      round(speedup, 4)
        })

    print()

    # ── INSERTION BENCHMARK ─────────────────────────────────────────────────
    print("INSERTION BENCHMARK (Linked List vs BST bulk insert)")
    print("-" * 70)
    print(f"{'Size':>8}  {'LL Avg (s)':>14}  {'BST Avg (s)':>14}  {'Ratio':>10}")
    print("-" * 70)

    for size in INPUT_SIZES:
        avg_ll, avg_bst = measure_insertion(size, REPETITIONS)
        ratio = avg_bst / avg_ll if avg_ll > 0 else float("inf")

        print(f"{size:>8}  {avg_ll:>14.6f}  {avg_bst:>14.6f}  {ratio:>9.2f}x")
        all_rows.append({
            "Operation":    "Insertion",
            "Size":         size,
            "LL_avg_sec":   round(avg_ll,  8),
            "BST_avg_sec":  round(avg_bst, 8),
            "Speedup":      round(ratio,   4)
        })

    print()
    print("=" * 70)
    print()

    # ── TREND EXPLANATION ───────────────────────────────────────────────────
    print("EXPLANATION OF RESULTS")
    print("-" * 70)
    print(
        "Search:\n"
        "  Linked list search is O(n): every element must be visited in the\n"
        "  worst case. Time grows linearly with size.\n\n"
        "  BST search is O(log n) on average with randomly ordered input\n"
        "  (which is what we used here). The BST discards roughly half\n"
        "  the remaining nodes at each comparison step.\n\n"
        "  Therefore: as size grows, the BST speedup should increase.\n\n"
        "Insertion:\n"
        "  Linked list insertion is O(1) — we always add at the tail.\n"
        "  BST insertion is O(log n) average — must find the correct leaf.\n"
        "  So insertion into the linked list is faster than into the BST.\n\n"
        "  The app uses BOTH structures together so it gets O(1) insertion\n"
        "  AND O(log n) average search.\n\n"
        "IMPORTANT:\n"
        "  Measured times DO NOT prove algorithmic complexity.\n"
        "  They show empirical trends on this specific machine and input.\n"
        "  Worst-case BST (sorted input) would degrade to O(n).\n"
        "  We used shuffled input to simulate average-case conditions."
    )
    print()

    # ── SAVE TO CSV ─────────────────────────────────────────────────────────
    os.makedirs(RESULTS_DIR, exist_ok=True)
    with open(CSV_FILE, "w", newline="", encoding="utf-8") as f:
        fieldnames = ["Operation", "Size", "LL_avg_sec", "BST_avg_sec", "Speedup"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(all_rows)

    print(f"Results saved to: {CSV_FILE}")
    print()


if __name__ == "__main__":
    run_benchmark()
