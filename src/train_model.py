"""Model training, hyperparameter tuning, benchmarking, and browser JSON export."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.ensemble import ExtraTreesClassifier, GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_recall_fscore_support,
)
from sklearn.model_selection import GridSearchCV, StratifiedKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier

from src.config import (
    CHARTS_DIR,
    CLASS_LABELS,
    CLASS_NAMES,
    DARK_CHANNEL_RADIUS,
    DATASET_DIR,
    FEATURE_NAMES,
    IMAGE_HEIGHT,
    IMAGE_WIDTH,
    LOCAL_BLOCK_SIZE,
    MODEL_DIR,
    RANDOM_SEED,
    SOBEL_EDGE_THRESHOLD,
)
from src.dataset_loader import load_and_validate_dataset, split_dataset


def export_tree_to_dict(tree_estimator: DecisionTreeClassifier) -> Dict[str, Any]:
    """Serialize a fitted scikit-learn DecisionTreeClassifier to compact JSON."""
    tree = tree_estimator.tree_
    values: List[List[float]] = []
    for node_idx in range(tree.node_count):
        raw = tree.value[node_idx][0].astype(float)
        total = float(raw.sum())
        probs = (raw / total).tolist() if total > 0 else [1.0 / len(raw)] * len(raw)
        values.append([round(p, 6) for p in probs])

    return {
        "children_left": tree.children_left.tolist(),
        "children_right": tree.children_right.tolist(),
        "feature": tree.feature.tolist(),
        "threshold": [round(float(t), 6) for t in tree.threshold.tolist()],
        "value": values,
    }


def benchmark_models(
    X_train: np.ndarray,
    y_train: np.ndarray,
    X_val: np.ndarray,
    y_val: np.ndarray,
    seed: int = RANDOM_SEED,
) -> List[Dict[str, Any]]:
    """Compare Random Forest against baseline classifiers on the validation set."""
    candidates = {
        "Random Forest": RandomForestClassifier(
            n_estimators=80, max_depth=10, class_weight="balanced", random_state=seed
