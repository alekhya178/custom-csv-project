# Custom CSV Reader & Writer (Python)

## Overview
This project implements a custom CSV reader (`CustomCsvReader`) and writer (`CustomCsvWriter`) from scratch in Python to demonstrate low-level parsing and serialization. The reader is implemented as an iterator and supports quoted fields, escaped quotes, and embedded newlines while streaming the input. The writer quotes fields and escapes internal quotes when required.

## Files
- `custom_csv.py` — Implementation of `CustomCsvReader` & `CustomCsvWriter`.
- `benchmark.py` — Generates synthetic CSV data and benchmarks custom implementation vs built-in `csv`.
- `test_compare.py` — Small correctness test comparing parsing results.
- `requirements.txt` — Standard library only (no external dependencies).

## Setup
1. Ensure Python 3.8+ is installed.
2. Create a virtual environment (optional but recommended):

```bash
python -m venv venv
source venv/bin/activate   # macOS / Linux
venv\Scripts\activate      # Windows
```

## Usage Examples

### Read CSV with CustomCsvReader
```python
from custom_csv import CustomCsvReader

with open("path/to/file.csv", "r", encoding="utf-8", newline="") as fh:
    reader = CustomCsvReader(fh)
    for row in reader:
        print(row)
```

### Write CSV with CustomCsvWriter
```python
from custom_csv import CustomCsvWriter

rows = [
    ["simple", "a,comma", "a\"quote"],
    ["multiline", "line1\nline2", None]
]

with open("out.csv", "w", encoding="utf-8", newline="") as fh:
    writer = CustomCsvWriter(fh)
    writer.writerows(rows)

```

### Quick correctness check

Run:
```
    python test_compare.py
```

## Benchmark (results)

I generated a synthetic CSV with **10,000 rows × 5 columns** (fields include commas, quotes, and newlines) and ran each test **5 trials**. Results below are the mean and median times across runs on my machine (Windows).

--- Read benchmark ---
- CustomCsvReader: **mean=0.4157 s**, median=0.3874 s, runs=5
- csv.reader (stdlib): **mean=0.0271 s**, median=0.0266 s, runs=5

--- Write benchmark ---
- CustomCsvWriter: **mean=0.0668 s**, median=0.0712 s, runs=5
- csv.writer (stdlib): **mean=0.0338 s**, median=0.0338 s, runs=5

### Analysis
- The standard library `csv` implementation is significantly faster for **reading** (about an order of magnitude faster). This is expected because the stdlib reader is implemented in C and operates on native buffers rather than doing Python-level character dispatch for each character.
- For **writing**, the speed gap is smaller (about 2×). The custom writer does more Python-level string work (escaping and conditional quoting), while `csv.writer` benefits from optimized internals and lower-level buffering.
- **Conclusion:** The custom implementation is excellent for learning and for handling custom/malformed CSV needs where you must control behavior. For high-throughput production tasks, prefer `csv` from the standard library or a C-optimized solution.

