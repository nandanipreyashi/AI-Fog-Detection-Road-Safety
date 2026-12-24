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
    if bgr is None or bgr.size == 0:
        raise ValueError(f"Failed to decode image (corrupted or unsupported): {path}")

    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    return preprocess_rgb_array(rgb)


def preprocess_rgb_array(rgb: np.ndarray) -> np.ndarray:
    """Resize an RGB image array to the standard model input dimensions."""
    if rgb.ndim != 3 or rgb.shape[2] < 3:
        raise ValueError(f"Expected 3-channel RGB image, got shape {rgb.shape}")
    rgb_3ch = rgb[:, :, :3]
    if rgb_3ch.shape[1] != IMAGE_WIDTH or rgb_3ch.shape[0] != IMAGE_HEIGHT:
        rgb_3ch = cv2.resize(
            rgb_3ch,
            (IMAGE_WIDTH, IMAGE_HEIGHT),
            interpolation=cv2.INTER_LINEAR,
        )
    return rgb_3ch.astype(np.uint8, copy=False)


def compute_grayscale(rgb: np.ndarray) -> np.ndarray:
    """Compute ITU-R BT.601 luminance Y in float32 [0, 255]."""
    r = rgb[:, :, 0].astype(np.float32)
    g = rgb[:, :, 1].astype(np.float32)
    b = rgb[:, :, 2].astype(np.float32)
    return 0.299 * r + 0.587 * g + 0.114 * b


def compute_sobel_magnitude(gray: np.ndarray) -> np.ndarray:
    """Compute 3x3 Sobel gradient magnitude matching JS border-clamped convolution."""
    gx = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3, borderType=cv2.BORDER_REPLICATE)
    gy = cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3, borderType=cv2.BORDER_REPLICATE)
    return np.sqrt(gx * gx + gy * gy)


def compute_dark_channel(rgb: np.ndarray, radius: int = DARK_CHANNEL_RADIUS) -> np.ndarray:
    """Compute Dark Channel Prior map (min over RGB channels, then local min filter)."""
    min_rgb = np.min(rgb, axis=2).astype(np.uint8)
    kernel_size = 2 * radius + 1
    kernel = np.ones((kernel_size, kernel_size), dtype=np.uint8)
    return cv2.erode(min_rgb, kernel, borderType=cv2.BORDER_REPLICATE)


def extract_features_from_rgb(rgb: np.ndarray) -> Dict[str, float]:
    """Extract all 8 Computer Vision & atmospheric fog features from a 320x240 RGB image.

    Features:
        1. brightness: Mean ITU-R BT.601 luminance [0, 255].
        2. contrast: Global standard deviation of luminance.
        3. saturation: Mean HSV saturation scaled to [0, 255].
