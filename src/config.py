"""Central configuration for the AI-Based Fog Detection and Road Safety System."""

from pathlib import Path

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATASET_DIR = PROJECT_ROOT / "dataset"
MODEL_DIR = PROJECT_ROOT / "model"
ASSETS_DIR = PROJECT_ROOT / "assets"
SAMPLES_DIR = ASSETS_DIR / "samples"
CHARTS_DIR = ASSETS_DIR / "charts"

# Classification taxonomy (ordered by severity)
CLASS_NAMES = ["clear", "moderate_fog", "heavy_fog"]
CLASS_LABELS = {
    "clear": "Clear Road",
    "moderate_fog": "Moderate Fog",
    "heavy_fog": "Heavy Fog",
}

# Preprocessing target dimensions (must match js/feature-extractor.js)
IMAGE_WIDTH = 320
IMAGE_HEIGHT = 240
SUPPORTED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}

# Ordered list of extracted Computer Vision features
