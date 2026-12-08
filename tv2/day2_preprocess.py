"""Prepare the Day 1 manifest for offline RF and GRU classification."""

import argparse
import csv
import hashlib
import io
import json
import re
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import numpy as np


ROOT = Path(__file__).resolve().parent
MANIFEST = ROOT / "splits.csv"
ARCHIVE = ROOT / "Archive" / "Archive" / "dataset" / "dataset.zip"
MAX_LENGTH = 200
FEATURES = 102
SPLITS = {
    "detector_train": ("201704", {0: 3154, 1: 4846}),
    "detector_val": ("201704", {0: 789, 1: 1211}),
    "detector_test_may": ("201705", {0: 2500, 1: 2500}),
}


def read_manifest():
    contents = MANIFEST.read_bytes()
    partitions = {split: [] for split in SPLITS}
    seen = set()
    reader = csv.DictReader(io.StringIO(contents.decode("utf-8-sig"), newline=""))
    if reader.fieldnames != ["file_name", "month", "label", "split"]:
        raise ValueError("Cot trong splits.csv phai la file_name,month,label,split")

    for row in reader:
        name, month, split = row["file_name"], row["month"], row["split"]
        label = int(row["label"])
        if (
            split not in SPLITS
            or month != SPLITS[split][0]
            or label not in (0, 1)
            or not re.fullmatch(rf"{month}_[0-9]+", name)
            or name in seen
        ):
            raise ValueError(f"Dong {reader.line_num} trong splits.csv khong hop le: {row}")
        seen.add(name)
        partitions[split].append((name, label))

    for split, samples in partitions.items():
        if Counter(label for _, label in samples) != SPLITS[split][1]:
            raise ValueError(f"So mau theo nhan cua {split} khong khop Ngay 1")
    return partitions, hashlib.sha256(contents).hexdigest().upper()


def read_trace(archive, name):
    entry = f"dataset/{name}.npy"
    with archive.open(entry) as stream:
        trace = np.load(stream, allow_pickle=False)
    if (
        trace.ndim != 2
        or not 1 <= len(trace) <= 1000
        or trace.shape[1] != FEATURES
        or trace.dtype != np.float32
    ):
        raise ValueError(f"{entry}: shape hoac dtype sai ({trace.shape}, {trace.dtype})")
    if not np.isfinite(trace).all():
        raise ValueError(f"{entry}: co NaN hoac Inf")
    return trace


def fit_scaler(archive, train_samples):
    count = 0
    mean = np.zeros(FEATURES, dtype=np.float64)
    squared_deviations = np.zeros_like(mean)

    for name, _ in train_samples:
        values = read_trace(archive, name)[:MAX_LENGTH].astype(np.float64)
        size = len(values)
        batch_mean = values.mean(axis=0)
        delta = batch_mean - mean
        total = count + size
        # Merge the moments for this trace with those of the preceding traces.
        squared_deviations += np.square(values - batch_mean).sum(axis=0)
        squared_deviations += np.square(delta) * (count * size / total)
        mean += delta * (size / total)
        count = total

    scale = np.sqrt(squared_deviations / count)
    constant = scale == 0
    scale[constant] = 1
    return mean, scale, count, int(constant.sum())


def write_split(archive, folder, samples, mean, scale):
    folder.mkdir()
    size = len(samples)
    input_shape = (size, MAX_LENGTH, FEATURES)
    features = np.lib.format.open_memmap(
        folder / "X.npy", mode="w+", dtype=np.float32, shape=input_shape
    )
    raw_lengths = np.empty(size, dtype=np.int64)

    try:
        for index, (name, _) in enumerate(samples):
            trace = read_trace(archive, name)
            raw_lengths[index] = len(trace)
            valid = min(len(trace), MAX_LENGTH)
            features[index, :valid] = (trace[:valid] - mean) / scale
            features[index, valid:] = 0
    finally:
        features.flush()
        del features

    labels = np.array([label for _, label in samples], dtype=np.int64)
    lengths = np.minimum(raw_lengths, MAX_LENGTH)
    np.save(folder / "y.npy", labels, allow_pickle=False)
    np.save(folder / "lengths.npy", lengths, allow_pickle=False)

    return {
        "samples": size,
        "benign": int((labels == 0).sum()),
        "malicious": int((labels == 1).sum()),
        "X_shape": input_shape,
        "padded": int((raw_lengths < MAX_LENGTH).sum()),
        "truncated": int((raw_lengths > MAX_LENGTH).sum()),
        "exact_length": int((raw_lengths == MAX_LENGTH).sum()),
        "original_length_median": float(np.median(raw_lengths)),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "processed" / "day2")
    output = parser.parse_args().output_dir.resolve()
    if output.exists():
        parser.error(f"Thu muc dau ra da ton tai: {output}. Hay chon --output-dir khac.")

    partitions, manifest_hash = read_manifest()
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".day2-", dir=output.parent) as temporary:
        stage = Path(temporary) / "data"
        stage.mkdir()
        summary = {}
        with ZipFile(ARCHIVE) as archive:
            print("Fit scaler tu detector_train...", flush=True)
            mean, scale, fitted_rows, constant_columns = fit_scaler(
                archive, partitions["detector_train"]
            )
            np.savez(stage / "scaler.npz", mean=mean, scale=scale)

            for split, samples in partitions.items():
                result = write_split(archive, stage / split, samples, mean, scale)
                summary[split] = result
                print(
                    f"{split}: {result['X_shape']} | "
                    f"pad={result['padded']} | cat={result['truncated']}",
                    flush=True,
                )

        audit = {
            "splits_csv_sha256": manifest_hash,
            "scaler_fit_split": "detector_train",
            "scaler_fit_rows": fitted_rows,
            "zero_variance_columns": constant_columns,
            "max_length": MAX_LENGTH,
            "features": FEATURES,
            "splits": summary,
        }
        (stage / "audit.json").write_text(json.dumps(audit, indent=2) + "\n", encoding="utf-8")
        stage.rename(output)

    print(f"Hoan thanh: {output}")


if __name__ == "__main__":
    main()
