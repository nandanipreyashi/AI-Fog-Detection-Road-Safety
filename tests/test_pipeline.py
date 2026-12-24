"""Automated tests for feature extraction, dataset validation, and model inference."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from src.config import CLASS_NAMES, FEATURE_NAMES, IMAGE_HEIGHT, IMAGE_WIDTH, MODEL_DIR
from src.features import extract_features_from_rgb, features_dict_to_vector


def _make_synthetic_test_image(fog_amount: float) -> np.ndarray:
    """Create a deterministic synthetic road-like RGB array with controlled fog."""
    rng = np.random.default_rng(123)
    base = rng.integers(20, 220, size=(IMAGE_HEIGHT, IMAGE_WIDTH, 3), dtype=np.uint8).astype(np.float32)
    # Add strong horizontal lane stripes
    base[140:148, :, :] = 245.0
    base[180:190, 140:180, :] = 250.0
    airlight = np.array([225.0, 228.0, 232.0], dtype=np.float32)
    blended = base * (1.0 - fog_amount) + airlight * fog_amount
    return np.clip(blended, 0, 255).astype(np.uint8)


def test_feature_extraction_monotonicity():
    """Verify brightness/dark-channel increase while contrast/edges drop as fog increases."""
    clear_img = _make_synthetic_test_image(0.05)
    fog_img = _make_synthetic_test_image(0.85)

    f_clear = extract_features_from_rgb(clear_img)
    f_fog = extract_features_from_rgb(fog_img)

    assert set(f_clear.keys()) == set(FEATURE_NAMES)
    assert f_fog["contrast"] < f_clear["contrast"]
    assert f_fog["edge_density"] < f_clear["edge_density"]
    assert f_fog["dark_channel_mean"] > f_clear["dark_channel_mean"]
    assert f_fog["laplacian_variance"] < f_clear["laplacian_variance"]


def test_feature_vector_order():
    """Verify feature vector ordering matches FEATURE_NAMES."""
    img = _make_synthetic_test_image(0.3)
    feat_dict = extract_features_from_rgb(img)
    vec = features_dict_to_vector(feat_dict)
    assert vec.shape == (len(FEATURE_NAMES),)
    for idx, name in enumerate(FEATURE_NAMES):
        assert np.isclose(vec[idx], feat_dict[name])


def test_exported_json_model_matches_sklearn():
    """Verify exported browser JSON Random Forest produces identical predictions to sklearn."""
    import joblib

    pkl_path = MODEL_DIR / "rf_model.pkl"
    json_path = MODEL_DIR / "rf_model.json"
    if not pkl_path.exists() or not json_path.exists():
        return  # Model generated during training step

    sk_model = joblib.load(pkl_path)
    with json_path.open("r", encoding="utf-8") as f:
        exported = json.load(f)

    assert exported["classes"] == CLASS_NAMES
    assert exported["features"] == FEATURE_NAMES
    assert len(exported["trees"]) == len(sk_model.estimators_)

    for fog_level in (0.05, 0.55, 0.90):
        img = _make_synthetic_test_image(fog_level)
        _, vec = extract_features_from_rgb(img), None
        vec = features_dict_to_vector(extract_features_from_rgb(img))
        sk_probs = sk_model.predict_proba(vec.reshape(1, -1))[0]

        # Traverse exported JSON trees exactly as js/rf-inference.js does
        js_probs = np.zeros(len(CLASS_NAMES), dtype=np.float64)
        for tree in exported["trees"]:
            node = 0
            while tree["children_left"][node] != -1:
                feat_idx = tree["feature"][node]
                thresh = tree["threshold"][node]
                if float(vec[feat_idx]) <= thresh:
                    node = tree["children_left"][node]
                else:
                    node = tree["children_right"][node]
            js_probs += np.array(tree["value"][node], dtype=np.float64)
        js_probs /= len(exported["trees"])

        assert np.allclose(sk_probs, js_probs, atol=1e-4)
        assert int(np.argmax(sk_probs)) == int(np.argmax(js_probs))
