import csv
import random
from collections import Counter, defaultdict
from pathlib import Path
from zipfile import ZipFile

dataset = Path("Archive/Archive/dataset")
rng = random.Random(0)

# Mỗi nhóm được xác định bằng (tháng, nhãn).
plan = {
    ("201704", 1): [("detector_train", 4846), ("detector_val", 1211)],
    ("201704", 0): [("detector_train", 3154), ("detector_val", 789)],
    ("201705", 1): [("detector_test_may", 2500)],
    ("201705", 0): [("detector_test_may", 2500)],
}

groups = defaultdict(list)
names = set()

with (dataset / "label.csv").open(encoding="utf-8-sig", newline="") as f:
    for row in csv.DictReader(f):
        name = row["file_name"]
        month = name.split("_", 1)[0]
        label = int(row["is_malicious"])
        if (month, label) not in plan or name in names:
            raise ValueError(f"Dong nhan khong hop le hoac trung ten: {name}")

        names.add(name)
        groups[month, label].append(name)

with ZipFile(dataset / "dataset.zip") as archive:
    entries = [
        path for path in archive.namelist()
        if path.startswith("dataset/") and path.endswith(".npy")
    ]

expected = {f"dataset/{name}.npy" for name in names}
if len(entries) != len(expected) or set(entries) != expected:
    raise ValueError("Danh sach file .npy trong ZIP khong khop voi label.csv")

rows = []
for (month, label), assignments in plan.items():
    total = sum(size for _, size in assignments)
    selected = rng.sample(sorted(groups[month, label]), total)

    start = 0
    for split, size in assignments:
        for name in selected[start : start + size]:
            rows.append((name, month, label, split))
        start += size

if len(rows) != 15000 or len({row[0] for row in rows}) != len(rows):
    raise ValueError("Sai tong so mau hoac co mau trung lap")

with Path("splits.csv").open("w", encoding="utf-8", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["file_name", "month", "label", "split"])
    writer.writerows(rows)

counts = Counter((split, label) for _, _, label, split in rows)
for split in ("detector_train", "detector_val", "detector_test_may"):
    print(f"{split}: 1={counts[split, 1]}, 0={counts[split, 0]}")
print(f"Tong: {len(rows)} | Da ghi: splits.csv")