"""Synthetic road-scene dataset generator using Koschmieder atmospheric scattering.

Generates diverse labeled road images across three visibility classes:
    - clear
    - moderate_fog
    - heavy_fog

Uses physical depth-dependent atmospheric scattering:
    I(x) = J(x) * exp(-beta * d(x)) + A * (1 - exp(-beta * d(x)))
where d(x) is the perspective scene depth map and beta is the extinction coefficient.
Also exports curated sample images to assets/samples/ for the web dashboard.
"""

from __future__ import annotations

import shutil
from pathlib import Path
from typing import Tuple

import cv2
import numpy as np

from src.config import DATASET_DIR, IMAGE_HEIGHT, IMAGE_WIDTH, RANDOM_SEED, SAMPLES_DIR

CLASS_BETA_RANGES = {
    "clear": (0.00, 0.42),
    "moderate_fog": (0.48, 1.65),
    "heavy_fog": (1.60, 4.20),
}

SKY_PALETTES = [
    # (top_rgb, horizon_rgb)
    ((65, 130, 215), (175, 215, 245)),   # Bright blue day
    ((155, 168, 182), (210, 216, 222)),  # Overcast daylight (harder clear case!)
    ((85, 105, 155), (225, 175, 140)),   # Golden hour / dawn
    ((55, 72, 105), (135, 150, 175)),    # Cool twilight
]


def _render_road_scene(rng: np.random.Generator, width: int = IMAGE_WIDTH, height: int = IMAGE_HEIGHT) -> Tuple[np.ndarray, np.ndarray]:
    """Render a synthetic perspective road scene (RGB uint8) and depth map [0.05, 1.0]."""
    img = np.zeros((height, width, 3), dtype=np.float32)
    horizon_y = int(rng.integers(int(height * 0.36), int(height * 0.46)))

    # 1. Sky gradient
    top_rgb, hor_rgb = SKY_PALETTES[int(rng.integers(0, len(SKY_PALETTES)))]
    top_c = np.array(top_rgb, dtype=np.float32)
    hor_c = np.array(hor_rgb, dtype=np.float32)
    for y in range(horizon_y):
        t = y / max(horizon_y - 1, 1)
        img[y, :] = top_c * (1.0 - t) + hor_c * t

    # 2. Ground / grass / shoulder texture below horizon
    ground_base = np.array([
        rng.uniform(45, 90),
        rng.uniform(70, 120),
        rng.uniform(35, 70),
    ], dtype=np.float32)
    for y in range(horizon_y, height):
        t = (y - horizon_y) / max(height - horizon_y - 1, 1)
        shade = 0.72 + 0.35 * t
        img[y, :] = ground_base * shade

    # Depth map: sky is far (1.0), bottom of road is near (0.08)
    depth = np.ones((height, width), dtype=np.float32)
    for y in range(horizon_y, height):
        t = (y - horizon_y) / max(height - horizon_y - 1, 1)
        depth[y, :] = np.clip(1.0 - 0.90 * (t ** 0.75), 0.08, 1.0)

    # 3. Distant treeline / city hills along horizon
    num_silhouettes = int(rng.integers(8, 18))
    for _ in range(num_silhouettes):
        cx = int(rng.integers(0, width))
        rw = int(rng.integers(14, 42))
        rh = int(rng.integers(10, 34))
        sil_color = (
            float(rng.uniform(35, 70)),
            float(rng.uniform(55, 95)),
            float(rng.uniform(35, 65)),
        )
        cv2.ellipse(img, (cx, horizon_y), (rw, rh), 0, 180, 360, sil_color, -1)
        cv2.ellipse(depth, (cx, horizon_y), (rw, rh), 0, 180, 360, 0.85, -1)

    # 4. Perspective asphalt road trapezoid
    vanishing_x = int(width * rng.uniform(0.42, 0.58))
    road_top_half = int(rng.integers(10, 18))
    road_bot_half = int(rng.integers(115, 150))
    road_pts = np.array([
        [vanishing_x - road_top_half, horizon_y],
        [vanishing_x + road_top_half, horizon_y],
        [width // 2 + road_bot_half, height],
        [width // 2 - road_bot_half, height],
    ], dtype=np.int32)
    asphalt_val = float(rng.uniform(52, 88))
    cv2.fillPoly(img, [road_pts], (asphalt_val, asphalt_val + 2, asphalt_val + 6))

    # Shoulder lines
