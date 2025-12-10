"""
Quick correctness test — compares CustomCsvReader output to csv.reader for a few tricky lines.
Run: python test_compare.py
"""

import csv
from io import StringIO
from custom_csv import CustomCsvReader, CustomCsvWriter

SAMPLE = [
    ['a', 'b', 'c'],
    ['plain', 'with,comma', 'end'],
    ['quote', 'he said "hello"', 'end'],
    ['multiline', "line1\nline2", 'end'],
    ['escquotes', 'a""b', 'end'],
]

# Write using custom writer to a string
buf = StringIO()
w = CustomCsvWriter(buf)
w.writerows(SAMPLE)
content = buf.getvalue()
print("Produced CSV content:\n")
print(content)

# Read with standard csv.reader
buf.seek(0)
std_rows = list(csv.reader(buf))
print("Parsed by csv.reader:")
for r in std_rows:
    print(r)

# Read with CustomCsvReader
buf.seek(0)
r = CustomCsvReader(buf)
custom_rows = list(r)
print("\nParsed by CustomCsvReader:")
for r in custom_rows:
    print(r)

assert std_rows == custom_rows, "Mismatch between std csv and custom reader"
print("\nSuccess: custom reader matches standard csv for sample.")
