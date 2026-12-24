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
        4. edge_density: Fraction of pixels with Sobel gradient magnitude > threshold.
        5. dark_channel_mean: Mean of 7x7 Dark Channel Prior map (He et al.).
        6. color_attenuation: Mean of (Value - Saturation) atmospheric cue (Zhu et al.).
        7. laplacian_variance: Variance of 3x3 Laplacian response (image sharpness).
        8. local_rms_contrast: Mean standard deviation across 40x40 spatial blocks.
    """
    rgb_std = preprocess_rgb_array(rgb)
    gray = compute_grayscale(rgb_std)

    # 1. Brightness & 2. Contrast
    brightness = float(np.mean(gray))
    contrast = float(np.std(gray))

    # 3. Saturation & 6. Color Attenuation Prior (V - S)
    rgb_f = rgb_std.astype(np.float32)
    c_max = np.max(rgb_f, axis=2)
    c_min = np.min(rgb_f, axis=2)
    sat = np.where(c_max > 0.0, 255.0 * (c_max - c_min) / np.maximum(c_max, 1e-6), 0.0)
    saturation = float(np.mean(sat))
    color_attenuation = float(np.mean(c_max - sat))

    # 4. Edge Density via 3x3 Sobel magnitude
    sobel_mag = compute_sobel_magnitude(gray)
    edge_density = float(np.mean(sobel_mag > SOBEL_EDGE_THRESHOLD))

    # 5. Dark Channel Prior
    dark_channel = compute_dark_channel(rgb_std)
    dark_channel_mean = float(np.mean(dark_channel))

    # 7. Laplacian Variance (3x3 kernel [0,1,0; 1,-4,1; 0,1,0])
    lap = cv2.Laplacian(gray, cv2.CV_32F, ksize=1, borderType=cv2.BORDER_REPLICATE)
    laplacian_variance = float(np.var(lap))

    # 8. Local RMS Contrast across 40x40 non-overlapping blocks
    h, w = gray.shape
    block_stds = []
    for y in range(0, h - LOCAL_BLOCK_SIZE + 1, LOCAL_BLOCK_SIZE):
        for x in range(0, w - LOCAL_BLOCK_SIZE + 1, LOCAL_BLOCK_SIZE):
            block_stds.append(float(np.std(gray[y : y + LOCAL_BLOCK_SIZE, x : x + LOCAL_BLOCK_SIZE])))
    local_rms_contrast = float(np.mean(block_stds)) if block_stds else contrast

    features = {
        "brightness": round(brightness, 6),
        "contrast": round(contrast, 6),
        "saturation": round(saturation, 6),
        "edge_density": round(edge_density, 6),
        "dark_channel_mean": round(dark_channel_mean, 6),
        "color_attenuation": round(color_attenuation, 6),
        "laplacian_variance": round(laplacian_variance, 6),
        "local_rms_contrast": round(local_rms_contrast, 6),
    }
    return features


def features_dict_to_vector(features: Dict[str, float]) -> np.ndarray:
    """Convert a feature dictionary into an ordered 1D float32 vector."""
    return np.array([features[name] for name in FEATURE_NAMES], dtype=np.float32)


def extract_features_from_path(image_path: str | Path) -> Tuple[Dict[str, float], np.ndarray]:
    """Load, preprocess, and extract ordered features from an image file path."""
    rgb = load_and_preprocess(image_path)
    feat_dict = extract_features_from_rgb(rgb)
    return feat_dict, features_dict_to_vector(feat_dict)
