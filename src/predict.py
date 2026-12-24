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
    model = joblib.load(model_path)
    features, vec = extract_features_from_path(image_path)
    probs = model.predict_proba(vec.reshape(1, -1))[0]
    pred_idx = int(np.argmax(probs))
    pred_class = CLASS_NAMES[pred_idx]

    return {
        "image": str(image_path),
        "predicted_class": pred_class,
        "predicted_label": CLASS_LABELS[pred_class],
        "confidence": round(float(probs[pred_idx]), 4),
        "probabilities": {
            cls: round(float(p), 4) for cls, p in zip(CLASS_NAMES, probs)
        },
        "features": features,
        "advisory": SAFETY_ADVISORIES[pred_class],
        "disclaimer": (
            "Prototype decision-support estimate only; does not replace certified "
            "visibility sensors or official weather advisories."
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Predict road fog severity from an image.")
    parser.add_argument("image", type=Path, help="Path to road image file.")
    parser.add_argument("--json", action="store_true", help="Output result as formatted JSON.")
    args = parser.parse_args()

    result = predict_image(args.image)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"Image       : {result['image']}")
        print(f"Prediction  : {result['predicted_label']} ({result['confidence'] * 100:.1f}% model confidence)")
        print(f"Alert Level : {result['advisory']['alert_level']}")
        print(f"Features    : {result['features']}")


if __name__ == "__main__":
    main()
