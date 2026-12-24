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
    lane_col = (228.0, 226.0, 215.0)
    cv2.line(img, (vanishing_x - road_top_half + 2, horizon_y), (width // 2 - road_bot_half + 12, height), lane_col, 2)
    cv2.line(img, (vanishing_x + road_top_half - 2, horizon_y), (width // 2 + road_bot_half - 12, height), lane_col, 2)

    # Dashed center lane markings
    for seg in range(7):
        t0 = 0.08 + seg * 0.13
        t1 = t0 + 0.065
        if t1 > 1.0:
            break
        y0 = int(horizon_y + (height - horizon_y) * (t0 ** 1.4))
        y1 = int(horizon_y + (height - horizon_y) * (t1 ** 1.4))
        x0 = int(vanishing_x + (width // 2 - vanishing_x) * (t0 ** 1.4))
        x1 = int(vanishing_x + (width // 2 - vanishing_x) * (t1 ** 1.4))
        thick = max(1, int(1 + 3 * t0))
        cv2.line(img, (x0, y0), (x1, y1), (242.0, 215.0, 95.0), thick)

    # 5. Roadside trees / utility poles with depth cues
    num_objects = int(rng.integers(4, 9))
    for i in range(num_objects):
        side = -1 if i % 2 == 0 else 1
        t = rng.uniform(0.18, 0.88)
        y_base = int(horizon_y + (height - horizon_y) * (t ** 1.3))
        road_edge_x = int(vanishing_x + side * (road_top_half + (road_bot_half - road_top_half) * (t ** 1.25)))
        obj_x = int(np.clip(road_edge_x + side * rng.integers(14, 38), 10, width - 10))
        tree_h = int(16 + 44 * t)
        tree_r = int(8 + 18 * t)
        obj_depth = float(np.clip(1.0 - 0.88 * (t ** 0.75), 0.10, 0.92))

        # Trunk / pole
        cv2.rectangle(img, (obj_x - 2, y_base - tree_h // 2), (obj_x + 2, y_base), (78.0, 56.0, 42.0), -1)
        # Canopy
        green = (float(rng.uniform(30, 62)), float(rng.uniform(82, 132)), float(rng.uniform(32, 65)))
        cv2.circle(img, (obj_x, y_base - tree_h // 2 - tree_r // 2), tree_r, green, -1)
        cv2.circle(depth, (obj_x, y_base - tree_h // 2 - tree_r // 2), tree_r + 2, obj_depth, -1)

    # 6. Occasional vehicles ahead on the road
    num_cars = int(rng.integers(0, 3))
    for _ in range(num_cars):
        t = rng.uniform(0.22, 0.72)
        cy = int(horizon_y + (height - horizon_y) * (t ** 1.3))
        cx = int(vanishing_x + (width // 2 - vanishing_x) * (t ** 1.3) + rng.uniform(-18, 18) * t)
        cw = int(14 + 34 * t)
        ch = int(9 + 20 * t)
        car_col = (float(rng.uniform(45, 195)), float(rng.uniform(45, 185)), float(rng.uniform(55, 205)))
        cv2.rectangle(img, (cx - cw // 2, cy - ch), (cx + cw // 2, cy), car_col, -1)
        # Tail lights
        light_r = max(1, int(2 + 2 * t))
        cv2.circle(img, (cx - cw // 3, cy - ch // 3), light_r, (235.0, 45.0, 40.0), -1)
        cv2.circle(img, (cx + cw // 3, cy - ch // 3), light_r, (235.0, 45.0, 40.0), -1)
        car_depth = float(np.clip(1.0 - 0.88 * (t ** 0.75), 0.12, 0.90))
        cv2.rectangle(depth, (cx - cw // 2, cy - ch), (cx + cw // 2, cy), car_depth, -1)

    # Subtle asphalt & foliage grain
    noise = rng.normal(0.0, 5.5, size=(height, width, 3)).astype(np.float32)
    img = np.clip(img + noise, 0.0, 255.0)
    return img, depth


def apply_koschmieder_fog(
    scene_rgb: np.ndarray,
    depth_map: np.ndarray,
    beta: float,
    airlight: np.ndarray,
) -> np.ndarray:
    """Apply Koschmieder atmospheric scattering model to a clean road scene."""
    transmission = np.exp(-beta * depth_map)[:, :, np.newaxis]
    foggy = scene_rgb * transmission + airlight * (1.0 - transmission)
    return np.clip(foggy, 0, 255).astype(np.uint8)


def generate_dataset(
    images_per_class: int = 120,
    output_dir: Path = DATASET_DIR,
    samples_dir: Path = SAMPLES_DIR,
    seed: int = RANDOM_SEED,
) -> None:
    """Generate labeled road dataset and copy curated samples for web demo."""
    rng = np.random.default_rng(seed)
    samples_dir.mkdir(parents=True, exist_ok=True)

    sample_picks = {
        "clear": ["clear_highway.jpg", "clear_overcast.jpg", "clear_dawn.jpg"],
        "moderate_fog": ["moderate_mist.jpg", "moderate_road.jpg", "moderate_traffic.jpg"],
        "heavy_fog": ["heavy_dense.jpg", "heavy_highway.jpg", "heavy_whiteout.jpg"],
    }

    for class_name, (beta_min, beta_max) in CLASS_BETA_RANGES.items():
        class_dir = output_dir / class_name
        class_dir.mkdir(parents=True, exist_ok=True)

        for idx in range(images_per_class):
            scene_rgb, depth_map = _render_road_scene(rng)
            beta = float(rng.uniform(beta_min, beta_max))
            airlight_val = rng.uniform(202, 242)
            airlight = np.array([
                airlight_val + rng.uniform(-6, 6),
                airlight_val + rng.uniform(-4, 6),
                airlight_val + rng.uniform(-2, 10),
            ], dtype=np.float32)

            foggy_rgb = apply_koschmieder_fog(scene_rgb, depth_map, beta, airlight)
            # Add realistic camera exposure/gamma variation so brightness alone cannot cheat
            gamma = float(rng.uniform(0.86, 1.15))
            foggy_rgb = np.clip(255.0 * ((foggy_rgb.astype(np.float32) / 255.0) ** gamma), 0, 255).astype(np.uint8)
            foggy_bgr = cv2.cvtColor(foggy_rgb, cv2.COLOR_RGB2BGR)

            out_path = class_dir / f"{class_name}_{idx:03d}.jpg"
            cv2.imwrite(str(out_path), foggy_bgr, [int(cv2.IMWRITE_JPEG_QUALITY), 92])

            if idx < len(sample_picks[class_name]):
                sample_target = samples_dir / sample_picks[class_name][idx]
                shutil.copy2(out_path, sample_target)

    print(f"Generated {images_per_class * 3} labeled images in {output_dir}")
    print(f"Exported {sum(len(v) for v in sample_picks.values())} showcase samples to {samples_dir}")


if __name__ == "__main__":
    generate_dataset()
