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
        ),
        "Extra Trees": ExtraTreesClassifier(
            n_estimators=80, max_depth=10, class_weight="balanced", random_state=seed
        ),
        "Gradient Boosting": GradientBoostingClassifier(
            n_estimators=80, max_depth=4, random_state=seed
        ),
        "SVM (RBF)": Pipeline([
            ("scaler", StandardScaler()),
            ("clf", SVC(kernel="rbf", C=2.0, class_weight="balanced", random_state=seed)),
        ]),
        "Logistic Regression": Pipeline([
            ("scaler", StandardScaler()),
            ("clf", LogisticRegression(max_iter=1000, class_weight="balanced", random_state=seed)),
        ]),
        "Decision Tree": DecisionTreeClassifier(
            max_depth=8, class_weight="balanced", random_state=seed
        ),
    }

    results: List[Dict[str, Any]] = []
    for name, model in candidates.items():
        model.fit(X_train, y_train)
        preds = model.predict(X_val)
        acc = float(accuracy_score(y_val, preds))
        macro_f1 = float(f1_score(y_val, preds, average="macro", zero_division=0))
        _, recall_per_cls, _, _ = precision_recall_fscore_support(
            y_val, preds, labels=[0, 1, 2], average=None, zero_division=0
        )
        results.append({
            "model": name,
            "accuracy": round(acc, 4),
            "macro_f1": round(macro_f1, 4),
            "heavy_fog_recall": round(float(recall_per_cls[2]), 4),
        })

    results.sort(key=lambda r: (r["heavy_fog_recall"], r["macro_f1"]), reverse=True)
    return results


def save_evaluation_charts(
    df: pd.DataFrame,
    cm: np.ndarray,
    feature_importances: Dict[str, float],
    benchmarks: List[Dict[str, Any]],
    charts_dir: Path = CHARTS_DIR,
) -> None:
    """Generate dark-themed publication charts for README and web analytics."""
    charts_dir.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({
        "figure.facecolor": "#0b1220",
        "axes.facecolor": "#111a2e",
        "axes.edgecolor": "#2a3b5c",
        "axes.labelcolor": "#e2e8f0",
        "xtick.color": "#cbd5e1",
        "ytick.color": "#cbd5e1",
        "text.color": "#f8fafc",
        "font.size": 10,
    })

    # 1. Confusion Matrix Heatmap
    fig, ax = plt.subplots(figsize=(6.5, 5.2))
    labels = [CLASS_LABELS[c] for c in CLASS_NAMES]
    sns.heatmap(
        cm,
        annot=True,
        fmt="d",
        cmap="Blues",
        xticklabels=labels,
        yticklabels=labels,
        cbar=False,
