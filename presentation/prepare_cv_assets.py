"""Generate genuine Computer Vision visual assets from real project modules and samples."""

from __future__ import annotations

from pathlib import Path
import shutil

import cv2
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from src.features import (
    compute_dark_channel,
    compute_grayscale,
    compute_sobel_magnitude,
    extract_features_from_path,
    load_and_preprocess,
)

ROOT = Path(r"C:\Users\nanda\Ai -fog project clg")
OUT = ROOT / "presentation" / "assets"
OUT.mkdir(parents=True, exist_ok=True)


def save_cv_pipeline_visuals() -> None:
    """Create crisp CV transformation maps from real project sample images."""
    clear_rgb = load_and_preprocess(ROOT / "assets/samples/clear_highway.jpg")
    heavy_rgb = load_and_preprocess(ROOT / "assets/samples/heavy_dense.jpg")

    # 1. Grayscale, Sobel Edge Map, and Dark Channel for Clear vs Heavy Fog
    for tag, rgb in [("clear", clear_rgb), ("heavy", heavy_rgb)]:
        gray = compute_grayscale(rgb)
        sobel = compute_sobel_magnitude(gray)
        dc = compute_dark_channel(rgb)

        # Save Grayscale
        cv2.imwrite(str(OUT / f"{tag}_gray.png"), gray.astype(np.uint8))

        # Save Neon Cyan Sobel Edge Map
        edge_vis = np.zeros((*sobel.shape, 3), dtype=np.uint8)
        strong = sobel > 80.0
        norm = np.clip((sobel / 260.0) * 255.0, 0, 255).astype(np.uint8)
        edge_vis[strong, 0] = 255  # B (OpenCV BGR)
        edge_vis[strong, 1] = np.clip(165 + norm[strong] * 0.35, 0, 255).astype(np.uint8)
        edge_vis[strong, 2] = np.clip(norm[strong] * 0.25, 0, 255).astype(np.uint8)
        edge_vis[~strong, 0] = np.clip(norm[~strong] * 0.32, 0, 255).astype(np.uint8)
        edge_vis[~strong, 1] = np.clip(norm[~strong] * 0.18, 0, 255).astype(np.uint8)
        edge_vis[~strong, 2] = np.clip(norm[~strong] * 0.12, 0, 255).astype(np.uint8)
        cv2.imwrite(str(OUT / f"{tag}_sobel.png"), edge_vis)

        # Save Thermal Dark Channel Haze Map
        dc_colored = cv2.applyColorMap(dc, cv2.COLORMAP_INFERNO)
        cv2.imwrite(str(OUT / f"{tag}_dark_channel.png"), dc_colored)

    # 2. Copy existing real evaluation charts into presentation/assets for self-containment
    for chart in (ROOT / "assets/charts").glob("*.png"):
        shutil.copy2(chart, OUT / chart.name)

    # 3. Copy real 3-category showcase samples
    for s in ["clear_highway.jpg", "moderate_mist.jpg", "heavy_dense.jpg"]:
        shutil.copy2(ROOT / "assets/samples" / s, OUT / s)

    # 4. Generate a clean Brightness & Contrast Comparison Histogram (Clear vs Heavy Fog)
    plt.rcParams.update({
        "figure.facecolor": "#0b1220",
        "axes.facecolor": "#111a2e",
        "axes.edgecolor": "#2a3b5c",
        "axes.labelcolor": "#e2e8f0",
        "xtick.color": "#cbd5e1",
        "ytick.color": "#cbd5e1",
        "text.color": "#f8fafc",
    })
    fig, ax = plt.subplots(figsize=(6.2, 3.2))
    g_clear = compute_grayscale(clear_rgb).ravel()
    g_heavy = compute_grayscale(heavy_rgb).ravel()
    ax.hist(g_clear, bins=48, range=(0, 255), alpha=0.65, color="#10b981", label="Clear Road (Wide Spread)")
    ax.hist(g_heavy, bins=48, range=(0, 255), alpha=0.70, color="#ef4444", label="Heavy Fog (Compressed High Peak)")
    ax.set_xlabel("Pixel Luminance (0–255)")
    ax.set_ylabel("Pixel Count")
    ax.set_title("Luminance Distribution Shift Under Dense Fog", fontweight="bold", fontsize=11)
    ax.legend(frameon=False, fontsize=9)
    ax.grid(axis="y", linestyle="--", alpha=0.2)
    fig.tight_layout()
    fig.savefig(OUT / "luminance_shift.png", dpi=160)
    plt.close(fig)

    # 5. Synthesize matching Moderate Fog version from real_clear_highway.jpg & generate real CV maps
    real_clear_path = OUT / "real_clear_highway.jpg"
    real_fog_path = OUT / "real_fog_highway.jpg"
    if real_clear_path.exists() and real_fog_path.exists():
        bgr = cv2.imread(str(real_clear_path))
        h, w = bgr.shape[:2]
        depth = np.ones((h, w), dtype=np.float32)
        hor = int(h * 0.42)
        for y in range(hor, h):
            t = (y - hor) / max(h - hor - 1, 1)
            depth[y, :] = np.clip(1.0 - 0.88 * (t ** 0.75), 0.10, 1.0)
        trans = np.exp(-1.25 * depth)[:, :, None]
        air = np.array([224.0, 224.0, 222.0], dtype=np.float32)
        mod_bgr = np.clip(bgr.astype(np.float32) * trans + air * (1.0 - trans), 0, 255).astype(np.uint8)
        cv2.imwrite(str(OUT / "real_moderate_highway.jpg"), mod_bgr, [int(cv2.IMWRITE_JPEG_QUALITY), 92])

        for tag, fname in [("real_clear", "real_clear_highway.jpg"), ("real_fog", "real_fog_highway.jpg")]:
            rgb = load_and_preprocess(OUT / fname)
            gray = compute_grayscale(rgb)
            sobel = compute_sobel_magnitude(gray)
            dc = compute_dark_channel(rgb)
            cv2.imwrite(str(OUT / f"{tag}_resized.png"), cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR))
            cv2.imwrite(str(OUT / f"{tag}_gray.png"), gray.astype(np.uint8))
            edge_vis = np.zeros((*sobel.shape, 3), dtype=np.uint8)
            strong = sobel > 80.0
            norm = np.clip((sobel / 260.0) * 255.0, 0, 255).astype(np.uint8)
            edge_vis[strong, 0] = 255
            edge_vis[strong, 1] = 210
            edge_vis[strong, 2] = 40
            edge_vis[~strong, 0] = np.clip(norm[~strong] * 0.3, 0, 255).astype(np.uint8)
            cv2.imwrite(str(OUT / f"{tag}_sobel.png"), edge_vis)
            cv2.imwrite(str(OUT / f"{tag}_dc.png"), cv2.applyColorMap(dc, cv2.COLORMAP_INFERNO))

    # 6. Print real feature values & predictions for slide accuracy
    from src.predict import predict_image
    for sample_name in ["real_clear_highway.jpg", "real_moderate_highway.jpg", "real_fog_highway.jpg", "heavy_dense.jpg"]:
        p = OUT / sample_name
        if p.exists():
            res = predict_image(p)
            print(sample_name, "->", res["predicted_label"], f"{res['confidence']*100:.1f}%", res["features"])


if __name__ == "__main__":
    save_cv_pipeline_visuals()
