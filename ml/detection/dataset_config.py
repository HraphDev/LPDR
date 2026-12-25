"""Resolve project-relative dataset manifests for Ultralytics runtime use."""

from __future__ import annotations

import tempfile
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

import yaml


@contextmanager
def resolved_dataset_yaml(dataset_path: Path) -> Iterator[Path]:
    """Yield a temporary dataset YAML with absolute paths resolved from itself."""
    with dataset_path.open(encoding="utf-8") as stream:
        dataset = yaml.safe_load(stream)
    if not isinstance(dataset, dict):
        raise TypeError(f"Configuration dataset invalide : {dataset_path}")

    data_root = Path(dataset["path"])
    if not data_root.is_absolute():
        data_root = (dataset_path.resolve().parent / data_root).resolve()
    dataset["path"] = str(data_root)
    for split in ("train", "val", "test"):
        value = dataset.get(split)
        if value:
            split_path = Path(value)
            dataset[split] = str(split_path if split_path.is_absolute() else data_root / split_path)

    with tempfile.TemporaryDirectory(prefix="malpr-dataset-") as temp_dir:
        temp_root = Path(temp_dir)
        for split in ("train", "val", "test"):
            value = dataset.get(split)
            if not value:
                continue
            manifest = Path(value)
            if not manifest.is_absolute():
                manifest = data_root / manifest
            if not manifest.is_file():
                continue
            resolved_entries = []
            for line in manifest.read_text(encoding="utf-8").splitlines():
                entry = line.strip()
                if not entry:
                    continue
                image_path = Path(entry)
                if not image_path.is_absolute():
                    image_path = data_root / image_path
                resolved_entries.append(str(image_path.resolve()))
            runtime_manifest = temp_root / f"{split}.txt"
            runtime_manifest.write_text("\n".join(resolved_entries) + "\n", encoding="utf-8")
            dataset[split] = str(runtime_manifest)

        runtime_path = temp_root / dataset_path.name
        runtime_path.write_text(yaml.safe_dump(dataset, sort_keys=False), encoding="utf-8")
        yield runtime_path
