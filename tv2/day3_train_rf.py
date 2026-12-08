"""Train a Random Forest on April traces and evaluate it on April validation."""

import argparse
import hashlib
import json
import platform
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

import numpy as np


ROOT = Path(__file__).resolve().parent
DAY2 = ROOT / "processed" / "day2"
TRAIN_SPLIT = "detector_train"
VALIDATION_SPLIT = "detector_val"
MAX_LENGTH = 200
FEATURES = 102
STATISTICS = ("mean", "std", "max")
THRESHOLD = 0.5


def extract_features(folder):
    """Return features and labels in the same order as the Day 2 arrays."""
    traces = np.load(folder / "X.npy", mmap_mode="r", allow_pickle=False)
    lengths = np.load(folder / "lengths.npy", allow_pickle=False)
    labels = np.load(folder / "y.npy", allow_pickle=False)
    size = len(traces)
    if (
        traces.shape != (size, MAX_LENGTH, FEATURES)
        or lengths.shape != (size,)
        or labels.shape != (size,)
        or not np.issubdtype(lengths.dtype, np.integer)
        or not np.issubdtype(labels.dtype, np.integer)
        or not ((1 <= lengths) & (lengths <= MAX_LENGTH)).all()
        or not np.array_equal(np.unique(labels), [0, 1])
    ):
        raise ValueError(f"Shape, length hoac nhan khong hop le: {folder}")

    features = np.empty((size, len(STATISTICS) * FEATURES), dtype=np.float32)
    for i, length in enumerate(lengths):
        real_rows = traces[i, :length]
        features[i, :FEATURES] = real_rows.mean(axis=0, dtype=np.float64)
        features[i, FEATURES : 2 * FEATURES] = real_rows.std(axis=0, dtype=np.float64)
        features[i, 2 * FEATURES :] = real_rows.max(axis=0)
    if not np.isfinite(features).all():
        raise ValueError(f"Dac trung RF co NaN hoac Inf: {folder}")
    return features, labels


def main():
    import joblib
    import sklearn
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.metrics import confusion_matrix, roc_auc_score

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "processed" / "day3_rf")
    args = parser.parse_args()
    output = args.output_dir.resolve()
    if output.exists():
        parser.error(f"Thu muc dau ra da ton tai: {output}. Hay chon --output-dir khac.")

    audit = json.loads((DAY2 / "audit.json").read_text(encoding="utf-8"))
    manifest_hash = hashlib.sha256((ROOT / "splits.csv").read_bytes()).hexdigest().upper()
    if audit["splits_csv_sha256"] != manifest_hash or audit["scaler_fit_split"] != TRAIN_SPLIT:
        raise ValueError("Audit Ngay 2 khong khop voi splits.csv hoac tap fit scaler")

    arrays = {}
    for split in (TRAIN_SPLIT, VALIDATION_SPLIT):
        features, labels = extract_features(DAY2 / split)
        expected = audit["splits"][split]
        if len(labels) != expected["samples"] or int(labels.sum()) != expected["malicious"]:
            raise ValueError(f"So mau theo nhan khong khop audit Ngay 2: {split}")
        arrays[split] = (features, labels)
        print(f"{split}: {features.shape}", flush=True)

    x_train, y_train = arrays[TRAIN_SPLIT]
    x_val, y_val = arrays[VALIDATION_SPLIT]
    parameters = {"n_estimators": 200, "max_features": "sqrt", "random_state": args.seed, "n_jobs": 4}
    print(f"Train Random Forest: {parameters['n_estimators']} cay, seed {args.seed}...", flush=True)
    model = RandomForestClassifier(**parameters)
    start = perf_counter()
    model.fit(x_train, y_train)
    fit_seconds = round(perf_counter() - start, 2)

    malware_column = model.classes_.tolist().index(1)
    scores = model.predict_proba(x_val)[:, malware_column]
    predictions = scores >= THRESHOLD
    tn, fp, fn, tp = map(int, confusion_matrix(y_val, predictions, labels=[0, 1]).ravel())
    metrics = {
        "accuracy": (tn + tp) / len(y_val),
        "malware_recall": tp / (tp + fn),
        "fpr": fp / (fp + tn),
        "roc_auc": float(roc_auc_score(y_val, scores)),
    }
    report = {
        "train_split": TRAIN_SPLIT,
        "validation_split": VALIDATION_SPLIT,
        "splits_csv_sha256": manifest_hash,
        "scaler_sha256": hashlib.sha256((DAY2 / "scaler.npz").read_bytes()).hexdigest().upper(),
        "train_shape": list(x_train.shape),
        "validation_shape": list(x_val.shape),
        "feature_blocks": list(STATISTICS),
        "rf_parameters": parameters,
        "malware_threshold": THRESHOLD,
        "fit_seconds": fit_seconds,
        "software": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "scikit_learn": sklearn.__version__,
            "joblib": joblib.__version__,
        },
        "confusion_matrix": {"tn": tn, "fp": fp, "fn": fn, "tp": tp},
        "metrics": metrics,
    }

    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".day3-", dir=output.parent) as temporary:
        stage = Path(temporary) / "data"
        stage.mkdir()
        checkpoint = stage / "rf.joblib"
        joblib.dump(model, checkpoint, compress=3)
        restored = joblib.load(checkpoint)
        restored_scores = restored.predict_proba(x_val)[:, malware_column]
        np.testing.assert_allclose(restored_scores, scores, rtol=0, atol=1e-12)
        np.testing.assert_array_equal(restored_scores >= THRESHOLD, predictions)
        report["checkpoint_reload_verified"] = True
        (stage / "rf_val_report.json").write_text(
            json.dumps(report, indent=2) + "\n", encoding="utf-8"
        )
        stage.rename(output)

    print(f"TN={tn} | FP={fp} | FN={fn} | TP={tp}")
    print(
        f"Accuracy={metrics['accuracy']:.2%} | Recall={metrics['malware_recall']:.2%} "
        f"| FPR={metrics['fpr']:.2%} | ROC-AUC={metrics['roc_auc']:.4f}"
    )
    print(f"Da kiem tra nap lai checkpoint. Hoan thanh: {output}")


if __name__ == "__main__":
    main()
