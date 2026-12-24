"""Dataset loading, validation, duplicate removal, and leakage-free splitting."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Tuple

import cv2
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

from src.config import (
    CLASS_NAMES,
    DATASET_DIR,
    FEATURE_NAMES,
    RANDOM_SEED,
    SUPPORTED_EXTENSIONS,
    TEST_RATIO,
    TRAIN_RATIO,
    VAL_RATIO,
)
from src.features import extract_features_from_path


@dataclass
class DatasetReport:
    total_files_scanned: int
    valid_images: int
    corrupted_files: List[str]
    exact_duplicates_removed: int
    near_duplicates_removed: int
    class_counts: Dict[str, int]


def compute_sha256(path: Path) -> str:
    """Compute SHA-256 hash of raw file bytes to detect exact duplicates."""
    hasher = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def compute_dhash(path: Path, hash_size: int = 8) -> str | None:
    """Compute 64-bit difference hash (dHash) to detect near-duplicate images."""
    raw_bytes = np.fromfile(str(path), dtype=np.uint8)
    img = cv2.imdecode(raw_bytes, cv2.IMREAD_GRAYSCALE)
    if img is None or img.size == 0:
        return None
    resized = cv2.resize(img, (hash_size + 1, hash_size), interpolation=cv2.INTER_AREA)
    diff = resized[:, 1:] > resized[:, :-1]
    bits = "".join("1" if bit else "0" for bit in diff.flatten())
    return f"{int(bits, 2):016x}"


def load_and_validate_dataset(
    dataset_dir: Path = DATASET_DIR,
    deduplicate: bool = True,
) -> Tuple[pd.DataFrame, DatasetReport]:
    """Scan class folders, validate images, remove duplicates, and extract features."""
    records: List[Dict[str, object]] = []
    corrupted: List[str] = []
    seen_sha256: set[str] = set()
    seen_dhash: set[str] = set()
    exact_dups = 0
    near_dups = 0
    total_scanned = 0

    for class_idx, class_name in enumerate(CLASS_NAMES):
        class_dir = dataset_dir / class_name
        if not class_dir.exists():
            continue

        files = sorted(
            p for p in class_dir.iterdir()
            if p.is_file() and p.suffix.lower() in SUPPORTED_EXTENSIONS
        )
        for img_path in files:
            total_scanned += 1
            if deduplicate:
                sha = compute_sha256(img_path)
                if sha in seen_sha256:
                    exact_dups += 1
                    continue
                dhash = compute_dhash(img_path)
                if dhash is None:
                    corrupted.append(str(img_path))
                    continue
                if dhash in seen_dhash:
                    near_dups += 1
                    continue
                seen_sha256.add(sha)
                seen_dhash.add(dhash)

            try:
                feat_dict, _ = extract_features_from_path(img_path)
            except ValueError:
                corrupted.append(str(img_path))
                continue

            row: Dict[str, object] = {
                "filename": img_path.name,
                "filepath": str(img_path.relative_to(dataset_dir)),
                "label": class_name,
                "label_id": class_idx,
            }
            row.update(feat_dict)
            records.append(row)

    df = pd.DataFrame(records)
    class_counts = (
        df["label"].value_counts().reindex(CLASS_NAMES, fill_value=0).to_dict()
        if not df.empty
        else {c: 0 for c in CLASS_NAMES}
    )

    report = DatasetReport(
        total_files_scanned=total_scanned,
        valid_images=len(df),
        corrupted_files=corrupted,
        exact_duplicates_removed=exact_dups,
        near_duplicates_removed=near_dups,
        class_counts=class_counts,
    )
    return df, report


def split_dataset(
    df: pd.DataFrame,
    seed: int = RANDOM_SEED,
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Perform a stratified 70/15/15 train/validation/test split without leakage."""
    if df.empty:
        raise ValueError("Cannot split an empty dataset.")

    train_df, temp_df = train_test_split(
        df,
        test_size=(VAL_RATIO + TEST_RATIO),
        stratify=df["label_id"],
        random_state=seed,
    )
    relative_test_size = TEST_RATIO / (VAL_RATIO + TEST_RATIO)
    val_df, test_df = train_test_split(
        temp_df,
        test_size=relative_test_size,
        stratify=temp_df["label_id"],
        random_state=seed,
    )
    return train_df.reset_index(drop=True), val_df.reset_index(drop=True), test_df.reset_index(drop=True)
