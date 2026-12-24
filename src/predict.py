"""CLI prediction utility for road fog detection using the trained Random Forest."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Dict

import joblib
import numpy as np

from src.config import CLASS_LABELS, CLASS_NAMES, MODEL_DIR
from src.features import extract_features_from_path

SAFETY_ADVISORIES = {
    "clear": {
        "alert_level": "NOMINAL",
        "visibility_note": "Visibility appears relatively good along the roadway.",
        "recommendations": [
            "Maintain standard highway speed limits and safe following distance.",
            "Keep windshield clean and headlights ready for sudden weather shifts.",
            "Stay attentive to upcoming road signs and traffic flow.",
        ],
    },
    "moderate_fog": {
        "alert_level": "CAUTION",
        "visibility_note": "Moderate fog detected — distant road features and lane edges are partially obscured.",
        "recommendations": [
            "Reduce speed appropriately and increase following distance to 4+ seconds.",
            "Use low-beam headlights or fog lamps (avoid high beams which scatter light).",
            "Avoid unnecessary lane changes or overtaking.",
        ],
    },
    "heavy_fog": {
        "alert_level": "CRITICAL",
        "visibility_note": "Heavy fog detected — forward visibility appears significantly reduced.",
        "recommendations": [
            "Significantly reduce speed and maintain a large safety buffer.",
            "Activate low-beam headlights and front/rear fog lights; use road edge markings as guides.",
            "Avoid overtaking; if visibility drops near zero, pull safely off the roadway with hazards on.",
            "Follow local traffic advisories and official meteorological warnings.",
        ],
    },
}


def predict_image(image_path: str | Path, model_path: Path = MODEL_DIR / "rf_model.pkl") -> Dict[str, Any]:
    """Run feature extraction and Random Forest inference on a single image."""
