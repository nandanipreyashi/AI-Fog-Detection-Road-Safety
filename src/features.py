"""Computer Vision preprocessing and feature extraction for fog detection.

All mathematical operations are designed to match the browser JavaScript
implementation (js/feature-extractor.js) so Python training and GitHub Pages
client-side inference produce consistent predictions.
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, Tuple

import cv2
import numpy as np

from src.config import (
    DARK_CHANNEL_RADIUS,
    FEATURE_NAMES,
    IMAGE_HEIGHT,
    IMAGE_WIDTH,
    LOCAL_BLOCK_SIZE,
    SOBEL_EDGE_THRESHOLD,
)


def load_and_preprocess(image_path: str | Path) -> np.ndarray:
    """Load an image from disk, validate it, convert to RGB, and resize to 320x240.

    Args:
        image_path: Path to the input road image.

    Returns:
        RGB uint8 numpy array of shape (IMAGE_HEIGHT, IMAGE_WIDTH, 3).

    Raises:
        ValueError: If the file cannot be decoded as a valid non-empty image.
    """
    path = Path(image_path)
    if not path.exists() or not path.is_file():
        raise ValueError(f"Image file does not exist: {path}")

    # Use numpy fromfile + imdecode to support Unicode/space paths safely on Windows
    raw_bytes = np.fromfile(str(path), dtype=np.uint8)
    bgr = cv2.imdecode(raw_bytes, cv2.IMREAD_COLOR)
