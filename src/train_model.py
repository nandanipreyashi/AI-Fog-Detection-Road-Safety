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
        linewidths=1.0,
        linecolor="#1e293b",
        ax=ax,
    )
    ax.set_xlabel("Predicted Visibility Class")
    ax.set_ylabel("True Visibility Class")
    ax.set_title("Random Forest Test Set Confusion Matrix", pad=12, fontweight="bold")
    fig.tight_layout()
    fig.savefig(charts_dir / "confusion_matrix.png", dpi=160)
    plt.close(fig)

    # 2. Feature Importance Bar Chart
    sorted_feats = sorted(feature_importances.items(), key=lambda kv: kv[1], reverse=False)
    names = [k.replace("_", " ").title() for k, _ in sorted_feats]
    vals = [v * 100.0 for _, v in sorted_feats]
    fig, ax = plt.subplots(figsize=(7.5, 4.8))
    bars = ax.barh(names, vals, color="#00d2ff", edgecolor="#38bdf8", height=0.62)
    ax.set_xlabel("Relative Importance (%)")
    ax.set_title("Computer Vision Feature Importance (Random Forest)", pad=12, fontweight="bold")
    ax.grid(axis="x", linestyle="--", alpha=0.25, color="#94a3b8")
    for bar, v in zip(bars, vals):
        ax.text(v + 0.5, bar.get_y() + bar.get_height() / 2, f"{v:.1f}%", va="center", fontsize=9)
    ax.set_xlim(0, max(vals) * 1.18)
    fig.tight_layout()
    fig.savefig(charts_dir / "feature_importance.png", dpi=160)
    plt.close(fig)

    # 3. Model Comparison Chart
    fig, ax = plt.subplots(figsize=(8.0, 4.6))
    m_names = [b["model"] for b in benchmarks]
    accs = [b["accuracy"] * 100.0 for b in benchmarks]
    hf_rec = [b["heavy_fog_recall"] * 100.0 for b in benchmarks]
    x = np.arange(len(m_names))
    w = 0.36
    ax.bar(x - w / 2, accs, width=w, label="Validation Accuracy (%)", color="#38bdf8")
    ax.bar(x + w / 2, hf_rec, width=w, label="Heavy Fog Recall (%)", color="#f59e0b")
    ax.set_xticks(x)
    ax.set_xticklabels(m_names, rotation=18, ha="right")
    ax.set_ylim(0, 112)
    ax.set_ylabel("Score (%)")
    ax.set_title("Classifier Benchmark: Accuracy vs Heavy Fog Recall", pad=12, fontweight="bold")
    ax.legend(frameon=False, loc="lower right")
    ax.grid(axis="y", linestyle="--", alpha=0.25, color="#94a3b8")
    fig.tight_layout()
    fig.savefig(charts_dir / "model_comparison.png", dpi=160)
    plt.close(fig)

    # 4. Feature Distributions across Fog Classes
    core_feats = ["brightness", "contrast", "saturation", "edge_density"]
    fig, axes = plt.subplots(2, 2, figsize=(9.0, 6.4))
    palette = {"clear": "#22c55e", "moderate_fog": "#f59e0b", "heavy_fog": "#ef4444"}
    for ax, feat in zip(axes.flatten(), core_feats):
        sns.boxplot(
            data=df,
            x="label",
            y=feat,
            hue="label",
            order=CLASS_NAMES,
            palette=palette,
            legend=False,
            ax=ax,
        )
        ax.set_title(feat.replace("_", " ").title(), fontweight="bold")
        ax.set_xlabel("")
        ax.set_xticks([0, 1, 2])
        ax.set_xticklabels(["Clear", "Moderate", "Heavy"])
        ax.grid(axis="y", linestyle="--", alpha=0.2, color="#94a3b8")
    fig.suptitle("Core Computer Vision Feature Distributions by Visibility Class", fontweight="bold", y=0.98)
    fig.tight_layout()
    fig.savefig(charts_dir / "feature_distributions.png", dpi=160)
    plt.close(fig)


def train_and_export(dataset_dir: Path = DATASET_DIR, model_dir: Path = MODEL_DIR) -> Dict[str, Any]:
    """Run full ML training, tuning, evaluation, charting, and model export."""
    model_dir.mkdir(parents=True, exist_ok=True)
    df, report = load_and_validate_dataset(dataset_dir, deduplicate=True)
    if df.empty:
        raise RuntimeError(f"No valid images found in {dataset_dir}. Run src/generate_dataset.py first.")

    df.to_csv(dataset_dir / "features_extracted.csv", index=False)
    train_df, val_df, test_df = split_dataset(df, seed=RANDOM_SEED)

    X_train = train_df[FEATURE_NAMES].to_numpy(dtype=np.float32)
    y_train = train_df["label_id"].to_numpy(dtype=np.int64)
    X_val = val_df[FEATURE_NAMES].to_numpy(dtype=np.float32)
    y_val = val_df["label_id"].to_numpy(dtype=np.int64)
    X_test = test_df[FEATURE_NAMES].to_numpy(dtype=np.float32)
    y_test = test_df["label_id"].to_numpy(dtype=np.int64)

    # Benchmark competing classifiers on validation set
    benchmarks = benchmark_models(X_train, y_train, X_val, y_val)

    # Combine train + val for StratifiedKFold GridSearchCV after validation benchmarking,
    # keeping test set strictly held out!
    X_dev = np.vstack([X_train, X_val])
    y_dev = np.concatenate([y_train, y_val])

    param_grid = {
        "n_estimators": [45, 75],
        "max_depth": [8, 12, None],
        "min_samples_leaf": [1, 2],
        "class_weight": ["balanced"],
    }
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_SEED)
    grid = GridSearchCV(
        RandomForestClassifier(random_state=RANDOM_SEED),
        param_grid=param_grid,
        cv=cv,
        scoring="f1_macro",
        n_jobs=-1,
    )
    grid.fit(X_dev, y_dev)
    best_rf: RandomForestClassifier = grid.best_estimator_

    # Final unbiased evaluation on held-out test split
    test_preds = best_rf.predict(X_test)
    test_acc = float(accuracy_score(y_test, test_preds))
    cm = confusion_matrix(y_test, test_preds, labels=[0, 1, 2])
    cls_report = classification_report(
        y_test,
        test_preds,
        labels=[0, 1, 2],
        target_names=CLASS_NAMES,
        output_dict=True,
        zero_division=0,
    )

    feature_importances = {
        name: round(float(imp), 6)
        for name, imp in zip(FEATURE_NAMES, best_rf.feature_importances_)
    }

    # Save charts
    save_evaluation_charts(df, cm, feature_importances, benchmarks)

    # Save joblib pickle for Python CLI
    joblib.dump(best_rf, model_dir / "rf_model.pkl")

    # Export browser-ready JSON Random Forest representation
    export_payload = {
        "model_type": "RandomForestClassifier",
        "version": "1.0.0",
        "trained_at_utc": datetime.now(timezone.utc).isoformat(),
        "classes": CLASS_NAMES,
        "class_labels": CLASS_LABELS,
        "features": FEATURE_NAMES,
        "preprocessing": {
            "width": IMAGE_WIDTH,
            "height": IMAGE_HEIGHT,
            "sobel_edge_threshold": SOBEL_EDGE_THRESHOLD,
            "dark_channel_radius": DARK_CHANNEL_RADIUS,
            "local_block_size": LOCAL_BLOCK_SIZE,
        },
        "hyperparameters": grid.best_params_,
        "cv_macro_f1": round(float(grid.best_score_), 4),
        "dataset_summary": {
            "total_scanned": report.total_files_scanned,
            "valid_images": report.valid_images,
            "exact_duplicates_removed": report.exact_duplicates_removed,
            "near_duplicates_removed": report.near_duplicates_removed,
            "class_counts": report.class_counts,
            "splits": {
                "train": len(train_df),
                "validation": len(val_df),
                "test": len(test_df),
            },
        },
        "evaluation": {
            "test_accuracy": round(test_acc, 4),
            "macro_f1": round(float(cls_report["macro avg"]["f1-score"]), 4),
            "weighted_f1": round(float(cls_report["weighted avg"]["f1-score"]), 4),
            "heavy_fog_recall": round(float(cls_report["heavy_fog"]["recall"]), 4),
            "confusion_matrix": cm.tolist(),
            "per_class": {
                c: {
                    "precision": round(float(cls_report[c]["precision"]), 4),
                    "recall": round(float(cls_report[c]["recall"]), 4),
                    "f1_score": round(float(cls_report[c]["f1-score"]), 4),
                    "support": int(cls_report[c]["support"]),
                }
                for c in CLASS_NAMES
            },
        },
        "benchmarks": benchmarks,
        "feature_importances": feature_importances,
        "trees": [export_tree_to_dict(est) for est in best_rf.estimators_],
    }

    json_path = model_dir / "rf_model.json"
    with json_path.open("w", encoding="utf-8") as f:
        json.dump(export_payload, f, separators=(",", ":"))

    # Also write human-readable metadata summary (without the tree arrays)
    meta_payload = {k: v for k, v in export_payload.items() if k != "trees"}
    meta_payload["n_trees"] = len(export_payload["trees"])
    with (model_dir / "model_metadata.json").open("w", encoding="utf-8") as f:
        json.dump(meta_payload, f, indent=2)

    print(f"Best RF Params: {grid.best_params_} | CV Macro F1: {grid.best_score_:.4f}")
    print(f"Held-out Test Accuracy: {test_acc:.4f} | Heavy Fog Recall: {cls_report['heavy_fog']['recall']:.4f}")
    print(f"Exported browser model ({json_path.stat().st_size / 1024:.1f} KB) to {json_path}")
    return meta_payload


if __name__ == "__main__":
    train_and_export()
