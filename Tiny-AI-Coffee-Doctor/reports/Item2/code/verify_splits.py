"""Verify the authorized historical train/validation-only CSV without using reserved rows."""

import argparse
from collections import Counter, defaultdict
import csv
import json
from pathlib import Path


def verify(path):
    expected = {"train": 2607, "validation": 529}
    counts = Counter()
    identities = {key: defaultdict(set) for key in ("file_sha256", "pixel_sha256", "group_id")}
    paths = set()
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        required = {"split", "relative_path", *identities}
        if not required <= set(reader.fieldnames or []):
            raise ValueError("Expected the private, train/validation-only historical CSV schema.")
        for row in reader:
            role = row["split"]
            if role not in expected:
                raise ValueError("Only the dedicated train/validation CSV is accepted.")
            if not row["relative_path"] or row["relative_path"] in paths:
                raise ValueError("An image path is missing or repeated.")
            paths.add(row["relative_path"])
            counts[role] += 1
            for field, groups in identities.items():
                key = row[field]
                if not key:
                    raise ValueError(f"Missing split identity field: {field}.")
                groups[key].add(role)
    if counts != expected:
        raise ValueError("Train or validation count differs for this historical snapshot.")
    for field, groups in identities.items():
        if any(len(roles) != 1 for roles in groups.values()):
            raise ValueError(f"Train and validation share {field}.")
    return {"status": "PASS", "split_counts": dict(counts), "scope": "train and validation only"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--train-validation-csv", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(verify(args.train_validation_csv), indent=2))
