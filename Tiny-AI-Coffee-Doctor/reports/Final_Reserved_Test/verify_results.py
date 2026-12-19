"""Recalculate the released 502-image aggregate results without models or images."""
from collections import Counter, defaultdict
from math import isclose
from pathlib import Path
from statistics import mean, stdev
import csv

ROOT = Path(__file__).resolve().parent

def read(name):
    with (ROOT / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))

def same(got, want):
    if (got is None and want != "") or (got is not None and not isclose(got, float(want), abs_tol=1e-12)):
        raise ValueError(f"Incorrect archive value: {got!r} != {want!r}")

cohort = {r["label"]: int(r["retained"]) for r in read("COHORT_COUNTS.csv")}
assert sum(cohort.values()) == 502
matrices = defaultdict(dict)
for row in read("CONFUSION_COUNTS.csv"):
    key = row["model"], row["seed"]
    cell = row["actual"], row["predicted"]
    assert cell not in matrices[key]
    matrices[key][cell] = int(row["count"])
checks = {(r["model"],r["seed"],r["label"]): r for r in read("PER_CLASS_METRICS.csv")}
values = defaultdict(list)
for row in read("PER_SEED_RESULTS.csv"):
    key = row["model"], row["seed"]
    matrix = matrices.pop(key)
    assert len(matrix) == 25 and min(matrix.values()) >= 0
    for label, support in cohort.items():
        true_positive = matrix[label, label]
        predicted = sum(matrix[k, label] for k in cohort)
        assert sum(matrix[label,k] for k in cohort) == support
        cell = checks.pop((*key, label))
        assert int(cell["support"]) == support and int(cell["predicted"]) == predicted
        same(true_positive / predicted if predicted else None, cell["precision"])
        same(true_positive / support, cell["recall"])
        same(2 * true_positive / (support + predicted), cell["f1"])
    accuracy = sum(matrix[l,l] for l in cohort) / 502
    macro = mean(2 * matrix[l,l] / (cohort[l]+sum(matrix[k,l] for k in cohort)) for l in cohort)
    same(accuracy, row["accuracy"])
    same(macro, row["macro_f1"])
    values[row["model"]].append((accuracy, macro))
assert not matrices and not checks
for row in read("COMPARISON.csv"):
    a, b = zip(*values.pop(row["model"]))
    assert len(a) == int(row["runs"])
    for numbers, field in ((a,"accuracy"),(b,"macro_f1")):
        same(mean(numbers), row[field+"_mean"])
        same(stdev(numbers) if len(numbers)>1 else None, row[field+"_sample_sd"])
assert not values
print("Verified all 19 evaluations, 475 confusion cells, 95 class rows, and 7 summaries.")
