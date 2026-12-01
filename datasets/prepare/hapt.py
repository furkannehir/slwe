"""HAPT: Smartphone-Based Recognition of Human Activities and Postural Transitions (UCI 341).

30 people, 61 recordings ("experiments"), a Samsung Galaxy S II on the waist, 50 Hz.
Six activities (walking, upstairs, downstairs, sitting, standing, lying) and six
short postural transitions (stand-to-sit, ...), labelled by hand from video.

One sequence per recording: the raw 3-axis accelerometer (in g) from
RawData/acc_expXX_userYY.txt, prepared with the HASC protocol (prepare/common.py).
Labelled intervals come from RawData/labels.txt (1-based, end inclusive).

    python -m datasets.prepare.hapt data/raw/hapt
"""

import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from datasets import DATA, save
from .common import K_RANGE, choose_k, references, segments_from_intervals, update_catalog

NAMES = {1: "walking", 2: "upstairs", 3: "downstairs", 4: "sitting", 5: "standing", 6: "lying",
         7: "stand_to_sit", 8: "sit_to_stand", 9: "sit_to_lie", 10: "lie_to_sit", 11: "stand_to_lie",
         12: "lie_to_stand"}


def prepare(root):
    root = Path(root).expanduser()
    labels = pd.read_csv(root / "RawData" / "labels.txt", sep=r"\s+", header=None,
                         names=["exp", "user", "activity", "start", "end"])
    rows, k_tables = [], []
    for path in sorted((root / "RawData").glob("acc_exp*_user*.txt")):
        exp, user = map(int, re.findall(r"\d+", path.stem))
        raw = np.loadtxt(path)
        lab = labels[(labels.exp == exp) & (labels.user == user)].sort_values("start")
        intervals = [(r.start - 1, r.end, r.activity) for r in lab.itertuples()]
        segments = segments_from_intervals(intervals, NAMES)
        k, centroids, obs, table = choose_k(raw)
        reference, mask = references(obs, k, segments)
        name, subject = f"exp{exp:02d}_user{user:02d}", f"user{user:02d}"
        meta = {"subject": subject, "device": "Samsung Galaxy S II, waist", "rate_hz": 50,
                "preprocessing": (f"BKMeans (m=4, random_state=0) on the raw 3-axis accelerometer (g) of this "
                                  f"recording; K={k} = lowest Davies–Bouldin index over K={K_RANGE.start}.."
                                  f"{K_RANGE.stop - 1}."),
                "noise": "recorded signal, no added noise",
                "reference": "empirical category frequencies of each labelled interval"}
        save(DATA / "hapt" / f"{name}.npz", k=k, segments=segments, reference=reference, mask=mask,
             observations={"clean": obs}, meta=meta, raw=raw, centroids=centroids,
             channels=np.array(["Acceleration x", "Acceleration y", "Acceleration z"]), raw_per_input=np.int64(1),
             timestamps=np.arange(len(obs)) / 50.0)
        rows.append({"dataset": "HAPT", "sequence": name, "subject": subject, "condition": "clean", "k": k,
                     "n": len(obs)})
        k_tables.append(table.assign(sequence=name))
        print(f"{name}: n={len(obs)}, K={k}, segments={len(segments)}")
    update_catalog("HAPT", rows)
    pd.concat(k_tables).to_csv(DATA / "hapt" / "davies_bouldin.csv", index=False)


if __name__ == "__main__":
    prepare(sys.argv[1] if len(sys.argv) > 1 else "data/raw/hapt")
