"""Build data/ from the prepared files of the old Thesis261118 project.

The category streams, cluster centres, scoring references and raw signals are
copied as they are, so every earlier result can be reproduced exactly. No
clustering is rerun.

    python -m datasets.prepare.from_legacy ~/workspace/Thesis261118/pearl

Reads (old project):
    experiments/hasc_realworld/   runs/<seq>_preprocessing.npz, _references.json, _clean.npz, config.json
    test/data/hasc/0_sequence/    original HASC .meta files (device, sample rate)
    experiments/emc_realworld/    prepared/cwru, prepared/eeg, results/runs, raw/eeg (optional)
"""

import ast
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from datasets import DATA, Segment, save

CHANNELS_HASC = ("Acceleration x", "Acceleration y", "Acceleration z")


def hasc(old, rows):
    root = old / "experiments" / "hasc_realworld"
    config = json.loads((root / "config.json").read_text())
    for r in pd.read_csv(root / "dataset_sequences.csv").itertuples():
        seq = r.sequence
        with np.load(root / "runs" / f"{seq}_preprocessing.npz") as z:
            pre = {key: z[key] for key in z.files}
        with np.load(root / "runs" / f"{seq}_clean.npz") as z:
            reference, mask = z["empirical_reference"], z["score_mask"]
            assert np.array_equal(z["observations"], pre["clean_observations"])
        refs = json.loads((root / "runs" / f"{seq}_references.json").read_text())
        segments, previous = [], None
        for s in refs["segments"]:
            kind = "initial" if previous is None else (
                "same_activity_boundary" if previous == s["activity"] else "activity_change")
            segments.append(Segment(int(s["start"]), int(s["end"]), s["activity"], kind))
            previous = s["activity"]
        meta = {"subject": r.subject, "device": None, "declared_rate_hz": None}
        source = old / "test" / "data" / "hasc" / "0_sequence" / r.subject / f"{seq}.meta"
        if source.exists():
            for line in source.read_text(errors="replace").splitlines():
                if line.startswith("Frequency(Hz):"):
                    meta["declared_rate_hz"] = float(line.split(":", 1)[1])
                if line.startswith("TerminalType:"):
                    meta["device"] = line.split(":", 1)[1]
        k = int(config["clustering"]["n_clusters"][seq])
        assert k == len(pre["centroids"])
        meta.update(
            preprocessing=("BKMeans (m=4, random_state=0) fitted per clean recording; K chosen by the Davies–Bouldin "
                           "index. Noisy rows are assigned to the nearest clean centre."),
            noise=("noisy = 20% of rows get Uniform(min, max) added per axis (PeARL fixed_omega, seed 261271, "
                   "drawn for all 18 recordings in subject/sequence order)"),
            reference="empirical category frequencies of each annotated segment of the clean stream",
        )
        save(DATA / "hasc" / f"{seq}.npz", k=k, segments=segments, reference=reference, mask=mask,
             observations={"clean": pre["clean_observations"], "noisy": pre["noisy_observations"]}, meta=meta,
             raw_clean=pre["raw_clean"], raw_noisy=pre["raw_noisy"], timestamps=pre["timestamps"],
             noise_flags=pre["noise_flags"].astype(bool), centroids=pre["centroids"],
             channels=np.array(CHANNELS_HASC), raw_per_input=np.int64(1))
        for condition in ("clean", "noisy"):
            rows.append({"dataset": "HASC", "sequence": seq, "subject": r.subject, "condition": condition,
                         "k": k, "n": len(pre["clean_observations"])})


def cwru(old, rows):
    root = old / "experiments" / "emc_realworld"
    manifest = json.loads((root / "prepared" / "cwru" / "manifest.json").read_text())
    tree = ast.parse((root / "upstream" / "snapshot" / "src" / "emc" / "utils" / "loader.py").read_text())
    ids = next(ast.literal_eval(n.value) for n in ast.walk(tree) if isinstance(n, ast.Assign)
               and any(isinstance(t, ast.Name) and t.id == "cnd_id_map" for t in n.targets))
    recordings = {x["id"]: x for x in manifest["recordings"]}
    for s in manifest["scenarios"]:
        with np.load(root / s["path"]) as z:
            obs, bounds = z["observations"], z["boundaries"]
        with np.load(root / "results" / "runs" / f"{s['id']}.npz") as z:
            assert np.array_equal(z["observations"], obs)
            reference, mask = z["reference_primary_all"], z["mask_primary_all"]
        segments, raw, source = [], [], []
        for i, condition in enumerate(s["conditions"]):
            ident = ids[condition]
            a, b = int(bounds[i]), int(bounds[i + 1])
            segments.append(Segment(a, b, f"{condition} · MAT {ident}", "initial" if i == 0 else "artificial_concatenation"))
            with np.load(root / "prepared" / "cwru" / f"{ident}.npz") as z:
                assert np.array_equal(z["symbols"], obs[a:b])
                raw.append(z["drive_end"])
            source += [ident] * (b - a)
        meta = {"conditions": s["conditions"], "recordings": [recordings[ids[c]]["file"] for c in s["conditions"]],
                "preprocessing": ("first 12,000 drive-end samples per recording, concatenated in the EMC scenario "
                                  "order; non-overlapping pairs of samples clustered by BKMeans (27 centres, one "
                                  "model for all recordings)"),
                "noise": "recorded signal, no added noise",
                "reference": "empirical category frequencies of each recording segment (EMC primary target)"}
        save(DATA / "cwru" / f"{s['id']}.npz", k=s["cardinality"], segments=segments, reference=reference, mask=mask,
             observations={"recorded": obs}, meta=meta, raw=np.concatenate(raw)[:, None],
             channels=np.array(["Drive-end vibration"]), raw_per_input=np.int64(2),
             source_recording=np.array(source), centroids=np.array(manifest["centers"]))
        rows.append({"dataset": "CWRU", "sequence": s["id"], "subject": "", "condition": "recorded",
                     "k": s["cardinality"], "n": len(obs)})


def read_arff(path, channels):
    """Numeric columns of a plain ARFF file, in the order of `channels` (no scipy needed)."""
    names, rows, data = [], [], False
    for line in path.read_text(errors="replace").splitlines():
        line = line.strip()
        if not line or line.startswith("%"):
            continue
        low = line.lower()
        if low.startswith("@attribute"):
            names.append(line.split()[1].strip("'\""))
        elif low.startswith("@data"):
            data = True
        elif data:
            rows.append([float(v) for v in line.split(",")])
    table = np.array(rows)
    return np.column_stack([table[:, names.index(c)] for c in channels])


def eeg(old, rows):
    root = old / "experiments" / "emc_realworld"
    manifest = json.loads((root / "prepared" / "eeg" / "manifest.json").read_text())
    with np.load(root / "prepared" / "eeg" / "eeg.npz") as z:
        pre = {key: z[key] for key in z.files}
    with np.load(root / "results" / "runs" / "eeg.npz") as z:
        assert np.array_equal(z["observations"], pre["observations"])
        scoring = {key: z[key] for key in z.files if key.startswith(("reference_", "mask_"))}
    bounds, labels = pre["boundaries"], pre["raw_labels"]
    segments = [Segment(int(a), int(b), "Eye open (0)" if labels[a] == 0 else "Eye closed (1)",
                        "initial" if i == 0 else "eye_label_transition")
                for i, (a, b) in enumerate(zip(bounds[:-1], bounds[1:]))]
    raw = None
    arff_path = root / "raw" / "eeg" / "EEG Eye State.arff"
    if arff_path.exists():
        raw = read_arff(arff_path, manifest["channels"])
        assert len(raw) == len(pre["observations"])
    meta = {"channels": manifest["channels"], "rate_hz": manifest["sfreq"],
            "preprocessing": ("8 microstate maps (pycrostates ModKMeans, seed 42) fitted on the whole recording, "
                              "with smoothing; raw label −1 (25 edge samples) is category 7"),
            "noise": "recorded signal, no added noise",
            "reference": "empirical category frequencies of each eye-state segment (EMC primary target). Eye "
                         "labels are not known distribution changes.",
            "raw_available": raw is not None}
    extras = {k: v for k, v in scoring.items() if k not in ("reference_primary_all", "mask_primary_all")}
    save(DATA / "eeg" / "eeg.npz", k=manifest["cardinality"], segments=segments,
         reference=scoring["reference_primary_all"], mask=scoring["mask_primary_all"],
         observations={"recorded": pre["observations"]}, meta=meta, raw=raw,
         channels=np.array(manifest["channels"]), raw_per_input=np.int64(1), timestamps=pre["time_seconds"],
         eye_label=labels, microstate_raw=pre["microstates_raw"], centroids=pre["cluster_centers"], **extras)
    rows.append({"dataset": "EEG", "sequence": "eeg", "subject": "", "condition": "recorded",
                 "k": manifest["cardinality"], "n": len(pre["observations"])})


def main(old):
    old = Path(old).expanduser().resolve()
    rows = []
    for step in (hasc, cwru, eeg):
        step(old, rows)
        print(f"{step.__name__}: done")
    DATA.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(DATA / "catalog.csv", index=False)
    print(f"{len(rows)} sequences/conditions written to {DATA}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "~/workspace/Thesis261118/pearl")
