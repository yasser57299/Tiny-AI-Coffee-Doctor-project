"""Recompute quartiles and peak working-set statistics from archived raw logs."""
from pathlib import Path
from collections import Counter
import csv
import statistics
import sys

root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()

def read(path):
    with (root / path).open(newline='', encoding='utf-8') as stream:
        return list(csv.DictReader(stream))

def percentile(values, proportion):
    index = (len(values) - 1) * proportion
    left = int(index)
    return values[left] + (index - left) * (values[left + 1] - values[left])

calls = read('data/memory_benchmark_latency_calls.csv')
runs = read('data/memory_benchmark_runs.csv')
table = read('ITEM3_BENCHMARK.csv')
writer = csv.writer(sys.stdout)
writer.writerow(['model', 'median_ms', 'q1_ms', 'q3_ms', 'iqr_ms', 'p95_ms',
                 'median_worker_peak_MiB', 'max_worker_peak_MiB'])
for row in table:
    model = row['model']
    name = 'E4' if model == 'E4' else model + ' Recovery'
    selected = [x for x in calls if x['model'] == name]
    assert Counter(x['round'] for x in selected) == {str(i): 200 for i in range(1, 9)}
    values = sorted(int(x['duration_ns']) / 1_000_000 for x in selected)
    peaks = [int(x['peak_rss_bytes']) / 2**20 for x in runs if x['model'] == name]
    assert len(peaks) == 8
    median, q1, q3, p95 = [percentile(values, q) for q in (.5, .25, .75, .95)]
    result = dict(median_ms=median, q1_ms=q1, q3_ms=q3, iqr_ms=q3-q1, p95_ms=p95,
                  median_worker_peak_MiB=statistics.median(peaks), max_worker_peak_MiB=max(peaks))
    assert all(abs(float(row[k])-v) < 1e-9 for k, v in result.items())
    writer.writerow([model, *result.values()])
