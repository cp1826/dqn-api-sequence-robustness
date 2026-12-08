"""Train a GRU on April traces and evaluate it on April validation."""

import argparse
import hashlib
import json
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import torch
from sklearn.metrics import confusion_matrix, roc_auc_score
from torch import nn
from torch.utils.data import DataLoader, TensorDataset


ROOT = Path(__file__).resolve().parent
DAY2 = ROOT / "processed" / "day2"
TRAIN_SPLIT = "detector_train"
VALIDATION_SPLIT = "detector_val"
HIDDEN_SIZE = 64
BATCH_SIZE = 64
LEARNING_RATE = 0.001
THRESHOLD = 0.5


class TraceGRU(nn.Module):
    def __init__(self, input_size, hidden_size):
        super().__init__()
        self.encoder = nn.GRU(input_size, hidden_size, batch_first=True)
        self.classifier = nn.Linear(hidden_size, 1)

    def forward(self, traces, lengths):
        # Each output depends only on this row and the preceding rows.
        outputs, _ = self.encoder(traces[:, : int(lengths.max())])
        last_valid = outputs[torch.arange(len(lengths), device=outputs.device), lengths - 1]
        return self.classifier(last_valid).squeeze(1)


def load_split(split, audit):
    folder = DAY2 / split
    info = audit["splits"][split]
    x = np.load(folder / "X.npy", mmap_mode="c", allow_pickle=False)
    y = np.load(folder / "y.npy", allow_pickle=False)
    lengths = np.load(folder / "lengths.npy", allow_pickle=False)
    if (
        x.shape != (info["samples"], audit["max_length"], audit["features"])
        or y.shape != lengths.shape
        or lengths.shape != (info["samples"],)
        or x.dtype != np.float32
        or lengths.dtype != np.int64
        or not ((lengths >= 1) & (lengths <= x.shape[1])).all()
        or not np.isin(y, (0, 1)).all()
        or np.count_nonzero(y == 1) != info["malicious"]
    ):
        raise ValueError(f"Du lieu khong khop voi audit Ngay 2: {split}")

    return TensorDataset(torch.from_numpy(x), torch.from_numpy(lengths), torch.from_numpy(y.astype(np.float32)))


@torch.inference_mode()
def evaluate(model, batches, loss_fn):
    model.eval()
    total_loss = 0.0
    scores = []
    labels = []
    for features, lengths, target in batches:
        logits = model(features, lengths)
        total_loss += loss_fn(logits, target).item() * len(target)
        scores.append(logits.sigmoid().numpy())
        labels.append(target.numpy())
    return total_loss / len(batches.dataset), np.concatenate(scores), np.concatenate(labels)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--epochs", type=int, default=5)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "processed" / "day4_gru")
    args = parser.parse_args()
    output = args.output_dir.resolve()
    if args.epochs < 1:
        parser.error("--epochs phai lon hon hoac bang 1")
    if output.exists():
        parser.error(f"Thu muc dau ra da ton tai: {output}. Hay chon --output-dir khac.")

    audit = json.loads((DAY2 / "audit.json").read_text(encoding="utf-8"))
    manifest_hash = hashlib.sha256((ROOT / "splits.csv").read_bytes()).hexdigest().upper()
    if audit["splits_csv_sha256"] != manifest_hash or audit["scaler_fit_split"] != TRAIN_SPLIT:
        raise ValueError("Audit Ngay 2 khong khop voi splits.csv hoac tap fit scaler")

    torch.set_num_threads(4)
    torch.manual_seed(args.seed)
    train = load_split(TRAIN_SPLIT, audit)
    val = load_split(VALIDATION_SPLIT, audit)
    train_batches = DataLoader(
        train, batch_size=BATCH_SIZE, shuffle=True, generator=torch.Generator().manual_seed(args.seed)
    )
    val_batches = DataLoader(val, batch_size=BATCH_SIZE)
    model_args = {"input_size": audit["features"], "hidden_size": HIDDEN_SIZE}
    model = TraceGRU(**model_args)
    loss_fn = nn.BCEWithLogitsLoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=LEARNING_RATE)
    print(f"Train GRU: {len(train)} train, {len(val)} validation, seed {args.seed}", flush=True)

    history = []
    best_loss = float("inf")
    for epoch in range(1, args.epochs + 1):
        model.train()
        total_loss = 0.0
        for features, lengths, labels in train_batches:
            optimizer.zero_grad(set_to_none=True)
            loss = loss_fn(model(features, lengths), labels)
            loss.backward()
            optimizer.step()
            total_loss += loss.item() * len(labels)

        train_loss = total_loss / len(train)
        val_loss, _, _ = evaluate(model, val_batches, loss_fn)
        if not np.isfinite([train_loss, val_loss]).all():
            raise ValueError(f"Loss khong huu han o epoch {epoch}")
        if val_loss < best_loss:
            best_loss = val_loss
            best_epoch = epoch
            best_state = deepcopy(model.state_dict())
        history.append({"epoch": epoch, "train_loss": train_loss, "validation_loss": val_loss})
        print(f"Epoch {epoch}/{args.epochs} | train loss={train_loss:.5f} | val loss={val_loss:.5f}", flush=True)

    model.load_state_dict(best_state)
    _, scores, labels = evaluate(model, val_batches, loss_fn)
    predictions = scores >= THRESHOLD
    tn, fp, fn, tp = map(int, confusion_matrix(labels, predictions, labels=[0, 1]).ravel())
    metrics = {
        "accuracy": (tn + tp) / len(val),
        "malware_recall": tp / (tp + fn),
        "fpr": fp / (fp + tn),
        "roc_auc": float(roc_auc_score(labels, scores)),
    }
    report = {
        "train_split": TRAIN_SPLIT,
        "validation_split": VALIDATION_SPLIT,
        "train_samples": len(train),
        "validation_samples": len(val),
        "splits_csv_sha256": manifest_hash,
        "scaler_sha256": hashlib.sha256((DAY2 / "scaler.npz").read_bytes()).hexdigest().upper(),
        "device": "cpu",
        "pytorch_version": str(torch.__version__),
        "seed": args.seed,
        "model": model_args,
        "batch_size": BATCH_SIZE,
        "learning_rate": LEARNING_RATE,
        "malware_threshold": THRESHOLD,
        "best_epoch": best_epoch,
        "history": history,
        "confusion_matrix": {"tn": tn, "fp": fp, "fn": fn, "tp": tp},
        "metrics": metrics,
    }

    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".day4-", dir=output.parent) as temporary:
        stage = Path(temporary) / "data"
        stage.mkdir()
        checkpoint = stage / "gru.pt"
        torch.save({"model": model_args, "state_dict": best_state}, checkpoint)
        restored_data = torch.load(checkpoint, map_location="cpu", weights_only=True)
        restored = TraceGRU(**restored_data["model"])
        restored.load_state_dict(restored_data["state_dict"])
        _, restored_scores, _ = evaluate(restored, val_batches, loss_fn)
        np.testing.assert_allclose(restored_scores, scores, rtol=0, atol=1e-7)
        np.testing.assert_array_equal(restored_scores >= THRESHOLD, predictions)
        report["checkpoint_reload_verified"] = True
        (stage / "gru_val_report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        stage.rename(output)

    print(f"Best epoch: {best_epoch} | TN={tn} | FP={fp} | FN={fn} | TP={tp}")
    print(
        f"Accuracy={metrics['accuracy']:.2%} | Recall={metrics['malware_recall']:.2%} "
        f"| FPR={metrics['fpr']:.2%} | ROC-AUC={metrics['roc_auc']:.4f}"
    )
    print(f"Da kiem tra nap lai checkpoint. Hoan thanh: {output}")


if __name__ == "__main__":
    main()
