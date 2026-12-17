"""Verify released development metrics and CPU archives without loading models or images."""
from collections import defaultdict
from pathlib import Path
import csv
import math
from statistics import mean, median, stdev


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


def check_equal(observed, recorded):
    if not math.isclose(observed, float(recorded), rel_tol=1e-10, abs_tol=1e-10):
        raise ValueError(f"Archive mismatch: {observed} != {recorded}")


def percentile(values, p):
    ordered = sorted(values)
    i = (len(ordered) - 1) * p
    a, b = math.floor(i), math.ceil(i)
    return ordered[a] + (i - a) * (ordered[b] - ordered[a])


def verify_metrics(evidence):
    fields = ("dataset", "model", "seed", "split")

    def key(record):
        return tuple(record[field] for field in fields)

    matrices = defaultdict(dict)
    for record in rows(evidence / "CONFUSION_COUNTS.csv"):
        matrix = matrices[key(record)]
        cell = (record["actual"], record["predicted"])
        if cell in matrix:
            raise ValueError(f"Duplicate confusion cell: {key(record)}, {cell}")
        matrix[cell] = int(record["count"])

    per_class = {
        key(record) + (record["label"],): record
        for record in rows(evidence / "PER_CLASS_METRICS.csv")
    }
    summary = defaultdict(list)
    for record in rows(evidence / "PER_SEED_RESULTS.csv"):
        assert record["split"] == "development"
        matrix = matrices[key(record)]
        labels = sorted({actual for actual, _ in matrix})
        assert len(labels) == 5 and len(matrix) == 25
        size = sum(matrix.values())
        assert size == int(record["n"])
        correct = 0
        supported_f1 = []
        unsupported_predictions = 0
        for label in labels:
            tp = matrix[label, label]
            support = sum(matrix[label, predicted] for predicted in labels)
            predicted = sum(matrix[actual, label] for actual in labels)
            correct += tp
            archived = per_class.pop(key(record) + (label,))
            assert support == int(archived["support"])
            assert predicted == int(archived["prediction_count"])
            if predicted:
                check_equal(tp / predicted, archived["precision"])
            else:
                assert archived["precision"] == ""
            if support:
                f1 = 2 * tp / (support + predicted)
                check_equal(tp / support, archived["recall"])
                check_equal(f1, archived["f1"])
                supported_f1.append(f1)
            else:
                assert archived["recall"] == archived["f1"] == ""
                unsupported_predictions += predicted
        accuracy, macro_f1 = correct / size, mean(supported_f1)
        assert len(supported_f1) == int(record["reference_classes"])
        assert unsupported_predictions == int(record["unsupported_prediction_count"])
        check_equal(accuracy, record["accuracy"])
        check_equal(macro_f1, record["macro_f1"])
        summary[key(record)[:2]].append((accuracy, macro_f1))

    assert not per_class
    for record in rows(evidence / "DEVELOPMENT_SUMMARY.csv"):
        accuracy, macro_f1 = zip(*summary.pop((record["dataset"], record["model"])))
        assert len(accuracy) == int(record["seed_runs"])
        for values, field in ((accuracy, "accuracy"), (macro_f1, "macro_f1")):
            check_equal(mean(values), record[field + "_mean"])
            if len(values) > 1:
                check_equal(stdev(values), record[field + "_sample_sd"])
            else:
                assert record[field + "_sample_sd"] == ""
    assert not summary
    return len(matrices)


def verify_benchmarks(evidence, item3):
    historical_names = {
        "MobileNetV3-Small FP32": "M0 Recovery",
        "MobileNetV3-Small + CBAM FP32": "M1 Recovery",
        "MobileNetV3-Small + CBAM selective INT8 QDQ": "M2 Recovery",
        "MobileNetV3-Small + channel attention FP32": "E4",
    }
    sources = {
        "historical": (item3 / "data/memory_benchmark_latency_calls.csv",
                       item3 / "data/memory_benchmark_runs.csv"),
        "controlled_replay": (evidence / "replay_raw_latency_calls.csv",
                              evidence / "replay_raw_worker_peaks.csv"),
    }
    totals = []
    for run, (call_file, worker_file) in sources.items():
        calls, peaks = defaultdict(list), defaultdict(list)
        for row in rows(call_file):
            calls[row["model"]].append(int(row["duration_ns"]) / 1_000_000)
        for row in rows(worker_file):
            peaks[row["model"]].append(int(row["peak_rss_bytes"]) / (1024 ** 2))
        for row in rows(evidence / "EFFICIENCY_BENCHMARK.csv"):
            if row["run"] != run:
                continue
            model = historical_names[row["model"]] if run == "historical" else row["model"]
            elapsed, rss = calls.pop(model), peaks.pop(model)
            assert len(elapsed) == int(row["call_count"])
            assert len(rss) == int(row["worker_repetitions"])
            q1, q3 = percentile(elapsed, .25), percentile(elapsed, .75)
            for actual, field in (
                (median(elapsed), "p50_ms"), (q1, "q1_ms"), (q3, "q3_ms"),
                (q3 - q1, "iqr_ms"), (percentile(elapsed, .95), "p95_ms"),
                (median(rss), "median_worker_peak_MiB"), (max(rss), "max_worker_peak_MiB"),
            ):
                check_equal(actual, row[field])
            totals.append((len(elapsed), len(rss)))
        assert not calls and not peaks
    return sum(t[0] for t in totals), sum(t[1] for t in totals)


if __name__ == "__main__":
    reports = Path(__file__).resolve().parent.parent
    evidence = reports / "Conference_IntelliSecAI_2027"
    cohort_count = verify_metrics(evidence)
    call_count, worker_count = verify_benchmarks(evidence, reports / "Item3")
    print(f"Verified {cohort_count} development matrices and {call_count} CPU calls "
          f"from {worker_count} isolated workers.")
