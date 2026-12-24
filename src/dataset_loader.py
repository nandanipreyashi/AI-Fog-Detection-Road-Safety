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
