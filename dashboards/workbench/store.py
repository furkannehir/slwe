"""Dedicated run history with atomic metadata and verified run payloads."""

from dataclasses import asdict
from datetime import datetime, timezone
from hashlib import file_digest
import json
import os
from pathlib import Path
import shutil
from tempfile import NamedTemporaryFile
from uuid import UUID, uuid4

import numpy as np

from ..inputs import InputSegment, Study

# Saved dashboard runs (not in git).
DEFAULT_OUTPUT = Path(__file__).resolve().parents[1] / "saved_runs"


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def hash_file(path):
    with path.open("rb") as f:
        return file_digest(f, "sha256").hexdigest()


def atomic_json(path, value):
    with NamedTemporaryFile(dir=path.parent, delete=False, mode="w", encoding="utf-8") as f:
        tmp = Path(f.name)
        try:
            json.dump(value, f, indent=2, ensure_ascii=False, allow_nan=False)
            f.write("\n")
        except BaseException:
            f.close()
            tmp.unlink(missing_ok=True)
            raise
    try:
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def is_run_id(run_id):
    try:
        return isinstance(run_id, str) and UUID(run_id).hex == run_id
    except ValueError:
        return False


class Store:
    def __init__(self, root=DEFAULT_OUTPUT):
        self.root = Path(root).resolve()

    def path(self, run_id):
        if not is_run_id(run_id):
            raise ValueError("Invalid run identifier.")
        result = self.root / run_id
        if result.is_symlink():
            raise ValueError("Run directories cannot be symbolic links.")
        return result

    def get(self, run_id):
        folder = self.path(run_id)
        record = json.loads((folder / "record.json").read_text(encoding="utf-8"))
        if run_id != record["run_id"]:
            raise ValueError("Run directory and metadata ID disagree.")
        return record

    def list(self):
        if not self.root.is_dir():
            return []
        records = [self.get(p.name) for p in self.root.iterdir()
                   if is_run_id(p.name) and p.is_dir() and (p / "record.json").exists()]
        return sorted(records, key=lambda record: record["started_at"], reverse=True)

    def begin(self, study, config, batch, name, source, parent):
        run_id = uuid4().hex
        folder = self.path(run_id)
        folder.mkdir(parents=True, exist_ok=False)
        record = {
            "schema": 1, "run_id": run_id, "name": name or study.info["sequence_id"],
            "started_at": utc_now(), "completed_at": None, "status": "running", "rerun_of": parent,
            "configuration": asdict(config), "cannot_trigger": config.unreachable,
            "batch": batch, "input": study.info, "fingerprints": study.fingerprints,
            "segments": [asdict(s) for s in study.segments], "software": source,
        }
        atomic_json(folder / "record.json", record)
        return record

    def finish(self, record, study, arrays, events, metrics, timing, baseline_source):
        folder = self.path(record["run_id"])
        payload = folder / "trajectory.npz"
        with NamedTemporaryFile(dir=folder, suffix=".npz", delete=False) as f:
            tmp = Path(f.name)
            try:
                np.savez_compressed(f, observations=study.observations, reference=study.reference, mask=study.mask,
                                    noise_flags=study.noise_flags, **arrays)
            except BaseException:
                f.close()
                tmp.unlink(missing_ok=True)
                raise
        try:
            os.replace(tmp, payload)
        finally:
            tmp.unlink(missing_ok=True)
        event_path = folder / "events.json"
        atomic_json(event_path, events)
        ready = {
            **record, "status": "completed", "completed_at": utc_now(), "baseline_source": baseline_source,
            "metrics": metrics, "timing": timing,
            "payload_sha256": {p.name: hash_file(p) for p in (payload, event_path)},
        }
        atomic_json(folder / "record.json", ready)
        return ready

    def fail(self, record, error, interrupted):
        status = "interrupted" if interrupted else "failed"
        atomic_json(self.path(record["run_id"]) / "record.json", {
            **record, "status": status, "completed_at": utc_now(), "error": str(error) or type(error).__name__,
        })

    def open(self, run_id):
        record = self.get(run_id)
        if record["status"] != "completed":
            raise ValueError("Only a completed run has a published trajectory.")
        folder = self.path(run_id)
        for name in ("trajectory.npz", "events.json"):
            if hash_file(folder / name) != record["payload_sha256"][name]:
                raise ValueError(f"Saved run {run_id} failed verification for {name}.")
        with np.load(folder / "trajectory.npz", allow_pickle=False) as z:
            arrays = {name: z[name] for name in z.files}
        events = json.loads((folder / "events.json").read_text(encoding="utf-8"))
        return record, arrays, events

    @staticmethod
    def snapshot(record, arrays):
        study = Study(record["input"], arrays["observations"], arrays["reference"], arrays["mask"],
                      tuple(InputSegment(**s) for s in record["segments"]), arrays["noise_flags"], arrays["baseline"])
        study.validate()
        if study.fingerprints != record["fingerprints"]:
            raise ValueError("Saved input snapshot failed its fingerprint check.")
        return study

    def rename(self, run_id, name):
        record = self.get(run_id)
        if record["status"] == "running":
            raise ValueError("A running or incompletely published record cannot be renamed.")
        name = name.strip()
        if not name or len(name) > 120:
            raise ValueError("Run name must have 1–120 characters.")
        atomic_json(self.path(run_id) / "record.json", {**record, "name": name})

    def delete(self, run_id):
        if self.get(run_id)["status"] == "running":
            raise ValueError("The record is marked running. Delete completed, failed or interrupted records from the dashboard.")
        shutil.rmtree(self.path(run_id))
