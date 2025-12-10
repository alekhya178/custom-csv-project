"""
benchmark.py

Generates a synthetic CSV dataset and benchmarks:
 - reading using CustomCsvReader vs csv.reader
 - writing using CustomCsvWriter vs csv.writer

Prints average timings over several trials.

Run: python benchmark.py
"""

import csv
import os
import random
import statistics
import time
from typing import List

from custom_csv import CustomCsvReader, CustomCsvWriter


DATA_FILE = "benchmark_test.csv"
ROWS = 10_000
COLS = 5
TRIALS = 5


def generate_field(i: int, j: int) -> str:
    """
    Generate varied fields:
     - plain text
     - include commas
     - include quotes
     - include newlines
     - random numeric
    """
    base = f"r{i}c{j}"
    t = i % 5
    if t == 0:
        return base
    if t == 1:
        return f"{base},with,commas"
    if t == 2:
        return f'{base}"with"quotes'
    if t == 3:
        # multi-line field
        return f"{base}\nmultiline\nend"
    return str(random.randint(0, 1000000))


def generate_dataset(path: str, rows: int = ROWS, cols: int = COLS) -> None:
    """
    Generate the dataset using Python's csv.writer (so the file is valid).
    """
    print(f"Generating dataset: {path} rows={rows} cols={cols}")
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        for i in range(rows):
            row = [generate_field(i, j) for j in range(cols)]
            writer.writerow(row)


def time_read_custom(path: str) -> float:
    t0 = time.perf_counter()
    with open(path, "r", encoding="utf-8", newline="") as fh:
        r = CustomCsvReader(fh)
        count = 0
        for row in r:
            # simple sanity use to prevent optimizations
            count += len(row)
    t1 = time.perf_counter()
    return t1 - t0


def time_read_std(path: str) -> float:
    t0 = time.perf_counter()
    with open(path, "r", encoding="utf-8", newline="") as fh:
        r = csv.reader(fh)
        count = 0
        for row in r:
            count += len(row)
    t1 = time.perf_counter()
    return t1 - t0


def time_write_custom(rows: List[List[str]], path: str) -> float:
    t0 = time.perf_counter()
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = CustomCsvWriter(fh)
        w.writerows(rows)
    t1 = time.perf_counter()
    return t1 - t0


def time_write_std(rows: List[List[str]], path: str) -> float:
    t0 = time.perf_counter()
    with open(path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerows(rows)
    t1 = time.perf_counter()
    return t1 - t0


def load_rows_to_memory(path: str, limit: int = None) -> List[List[str]]:
    """
    Load the CSV into memory using the standard csv module so we can re-use rows for write benchmarks.
    """
    rows = []
    with open(path, "r", encoding="utf-8", newline="") as fh:
        r = csv.reader(fh)
        for i, row in enumerate(r):
            rows.append(row)
            if limit and i + 1 >= limit:
                break
    return rows


def run_bench():
    # 1. Generate dataset
    generate_dataset(DATA_FILE, ROWS, COLS)
    # 2. Read benchmarks
    read_custom_times = []
    read_std_times = []
    for _ in range(TRIALS):
        read_custom_times.append(time_read_custom(DATA_FILE))
        read_std_times.append(time_read_std(DATA_FILE))
    # 3. Prepare rows in memory for write benchmarks (limit to avoid massive memory use)
    rows = load_rows_to_memory(DATA_FILE)
    write_custom_path = "write_custom_out.csv"
    write_std_path = "write_std_out.csv"
    write_custom_times = []
    write_std_times = []
    for _ in range(TRIALS):
        write_custom_times.append(time_write_custom(rows, write_custom_path))
        write_std_times.append(time_write_std(rows, write_std_path))

    # Print results
    def pretty(name, times):
        return (f"{name}: mean={statistics.mean(times):.4f}s, "
                f"median={statistics.median(times):.4f}s, runs={len(times)}")

    print("\n--- Read benchmark ---")
    print(pretty("CustomCsvReader", read_custom_times))
    print(pretty("csv.reader", read_std_times))

    print("\n--- Write benchmark ---")
    print(pretty("CustomCsvWriter", write_custom_times))
    print(pretty("csv.writer", write_std_times))

    # Cleanup (optionally)
    print("\nGenerated files:")
    print(" ", DATA_FILE)
    print(" ", write_custom_path)
    print(" ", write_std_path)
    print("\nBenchmark complete.")


if __name__ == "__main__":
    run_bench()
