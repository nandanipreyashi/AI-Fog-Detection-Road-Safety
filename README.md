# 🌫️ FogGuard AI — AI-Based Fog Detection & Road Safety System

> **An end-to-end Artificial Intelligence, Computer Vision, and Machine Learning prototype that analyzes road imagery to detect fog severity (`Clear Road`, `Moderate Fog`, `Heavy Fog`) and delivers real-time road-safety telemetry directly in the browser.**

[![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-Random%20Forest-F7931E?logo=scikit-learn&logoColor=white)](https://scikit-learn.org/)
[![OpenCV](https://img.shields.io/badge/OpenCV-Computer%20Vision-5C3EE8?logo=opencv&logoColor=white)](https://opencv.org/)
[![GitHub Pages](https://img.shields.io/badge/Hosted%20on-GitHub%20Pages-00e5ff?logo=github&logoColor=black)](https://nandanipreyashi.github.io/AI-Fog-Detection-Road-Safety/)

---

## 📋 Table of Contents
1. [Project Overview](#-project-overview)
2. [System Architecture](#-system-architecture)
3. [Computer Vision Features & Physics](#-computer-vision-features--physics)
4. [Machine Learning Pipeline & Benchmarks](#-machine-learning-pipeline--benchmarks)
5. [Interactive Web Dashboard Features](#-interactive-web-dashboard-features)
6. [Repository Structure](#-repository-structure)
7. [Quickstart (Local & Google Colab)](#-quickstart-local--google-colab)
8. [GitHub Pages Zero-Backend Architecture](#-github-pages-zero-backend-architecture)
9. [Limitations & Future Scope](#-limitations--future-scope)

---

## 🎯 Project Overview

Winter fog severely degrades highway visibility—reducing object contrast, washing out lane markings, and shrinking driver reaction windows. **FogGuard AI** demonstrates how Computer Vision and Supervised Machine Learning can automatically classify road scenes into three actionable visibility tiers:

| Visibility Class | Alert Tier | Typical Scene Characteristics | Safety Guidance Summary |
| :--- | :--- | :--- | :--- |
| **Clear Road** | `NOMINAL` | High local contrast, crisp Sobel road edges, low Dark Channel veil | Standard speed limit & normal following gap |
| **Moderate Fog** | `CAUTION` | Distant features softened, elevated airlight, reduced color saturation | Reduce speed 25–35%, use low-beam / front fog lamps |
| **Heavy Fog** | `CRITICAL` | Dense atmospheric veil, faint lane edges, sharp drop in Laplacian variance | Crawl speed, front + rear fog lights, exit safely if near zero |

> **Prototype Disclaimer:** FogGuard AI is an educational decision-support prototype. Model confidence (`predict_proba`) reflects Random Forest tree vote consensus—not a calibrated meteorological probability—and never replaces certified vehicle sensors or official weather warnings.

---

## 🏗️ System Architecture

```mermaid
flowchart LR
    A["1. Road Image Input<br/>(Upload or Sample)"] --> B["2. Preprocessing<br/>(Validate & Resize 320×240 RGB)"]
    B --> C["3. CV Feature Extraction<br/>(4 Core + 4 Atmospheric Features)"]
    C --> D["4. Random Forest Classifier<br/>(75 Tuned Decision Trees)"]
    D --> E["5. Telemetry & Lenses<br/>(Sobel Map, Dark Channel, Histogram)"]
    E --> F["6. Road Safety HUD<br/>(Category, Confidence & Advice)"]
```

---

## 🔬 Computer Vision Features & Physics

Both Python (`src/features.py`) and browser JavaScript (`js/feature-extractor.js`) implement the **exact same mathematical pipeline** on `320×240` RGB frames:

### Core 4 Features
1. **Brightness (`brightness`)** — Mean ITU-R BT.601 luminance: $Y = 0.299R + 0.587G + 0.114B$.
2. **Contrast (`contrast`)** — Global standard deviation $\sigma(Y)$ across all pixels.
3. **Saturation (`saturation`)** — Mean HSV saturation scaled to $[0, 255]$.
4. **Edge Density (`edge_density`)** — Fraction of pixels where 3×3 Sobel gradient magnitude $\sqrt{G_x^2 + G_y^2} > 80.0$.

### Atmospheric Scattering Features (Bonus CV Cues)
5. **Dark Channel Prior (`dark_channel_mean`)** — Mean of 7×7 local minimum across RGB channels (He et al., CVPR 2009); lifts toward airlight $A$ as fog thickens.
6. **Color Attenuation Prior (`color_attenuation`)** — Mean of $(V - S)$ (Zhu et al., IEEE TIP 2015); grows as fog raises brightness while desaturating colors.
7. **Laplacian Variance (`laplacian_variance`)** — High-frequency sharpness via $\text{Var}(\nabla^2 Y)$.
8. **Local RMS Contrast (`local_rms_contrast`)** — Mean luminance standard deviation across $40 \times 40$ spatial blocks (distinguishes bright overcast clear roads from uniform fog).

---

## 📊 Machine Learning Pipeline & Benchmarks

- **Dataset Pipeline (`src/dataset_loader.py` & `src/generate_dataset.py`):**
  - Physically grounded **Koschmieder atmospheric scattering** synthesizer ($I(x) = J(x)e^{-\beta d(x)} + A(1 - e^{-\beta d(x)})$) generating **360 labeled road scenes** (120 per class) across sunny, overcast, dawn, and twilight lighting with camera gamma jitter.
  - Leakage prevention via **SHA-256** exact duplicate removal, **64-bit perceptual dHash** near-duplicate removal, and stratified `70 / 15 / 15` Train / Validation / Test splits (`252 / 54 / 54`).
- **Training & Tuning (`src/train_model.py`):**
  - Tuned via 5-fold `StratifiedKFold` `GridSearchCV` (`n_estimators=75`, `max_depth=12`, `class_weight='balanced'`).
  - **Held-Out Test Accuracy:** **92.59%** | **Macro F1:** **92.68%** | **Heavy Fog Recall:** **88.89%** (`0` Heavy Fog scenes misclassified as Clear Road!).

| Confusion Matrix (Test Set, n = 54) | Feature Importance (Random Forest) |
| :---: | :---: |
| ![Confusion Matrix](assets/charts/confusion_matrix.png) | ![Feature Importance](assets/charts/feature_importance.png) |

| Classifier Benchmark (Validation) | Feature Distributions by Class |
| :---: | :---: |
| ![Model Comparison](assets/charts/model_comparison.png) | ![Feature Distributions](assets/charts/feature_distributions.png) |

---

## 🖥️ Interactive Web Dashboard Features

- **Real In-Browser ML Inference:** Loads the exported `model/rf_model.json` (75 real decision trees) and traverses them in JavaScript with zero server backend.
- **4-Lens Computer Vision Inspector:** Switch live between `Original RGB`, `Sobel Edge Map`, `Dark Channel Haze Veil`, and `Luminance Histogram`.
- **Koschmieder Fog Simulator Lab:** Drag atmospheric extinction ($\beta$) and airlight ($A$) sliders in real time to watch the Random Forest transition live from `Clear Road` → `Moderate Fog` → `Heavy Fog`.
- **Persistent Analysis History:** Saves predictions in `localStorage` with class filtering and one-click CSV export.
- **Technical Theory Portal (`about.html`):** Interactive SVG architecture diagram, mathematical derivations, and viva-ready explanations.

---

## 📁 Repository Structure

```text
Ai -fog project clg/
├── index.html                        # Interactive FogGuard AI Dashboard
├── about.html                        # Technical Theory & Architecture Portal
├── css/
│   └── styles.css                    # Dark cyber-atmospheric HUD design system
├── js/
│   ├── feature-extractor.js          # Browser 8-feature CV engine (matches Python)
│   ├── rf-inference.js               # Client-side Random Forest tree ensemble
│   ├── cv-visualizer.js              # Sobel, Dark Channel, Histogram & Fog Lab
│   └── app.js                        # Dashboard state, history & chart bindings
├── model/
│   ├── rf_model.json                 # Exported 75-tree Random Forest for browser
│   ├── rf_model.pkl                  # Scikit-learn model for Python CLI
│   └── model_metadata.json           # Metrics, benchmarks & preprocessing config
├── src/
│   ├── config.py                     # Shared constants & feature taxonomy
│   ├── features.py                   # OpenCV/NumPy feature extraction
│   ├── dataset_loader.py             # SHA-256 + dHash validation & 70/15/15 split
│   ├── generate_dataset.py           # Koschmieder road scene dataset generator
│   ├── train_model.py                # GridSearchCV, benchmarks, charts & JSON export
│   └── predict.py                    # Single-image CLI inference tool
├── notebooks/
│   └── Fog_Detection_ML_Pipeline.ipynb
├── tests/
│   └── test_pipeline.py              # Pytest parity & monotonicity test suite
├── assets/
│   ├── samples/                      # 9 curated 1-click road sample images
│   └── charts/                       # Generated evaluation plots
├── docs/                             # College report, abstract, viva Q&A & PPT outline
├── requirements.txt
└── pyproject.toml
```

---

## ⚡ Quickstart (Local & Google Colab)

### 1. Run the Python ML Pipeline & Tests
```bash
python -m venv .venv
.venv\Scripts\activate        # On Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt

python -m src.generate_dataset
python -m src.train_model
pytest -v
```

### 2. Predict on Any Road Image via CLI
```bash
python -m src.predict assets/samples/heavy_dense.jpg --json
```

### 3. Launch the Interactive Web Dashboard Locally
```bash
python -m http.server 8000
```
Open **http://localhost:8000** in your browser. *(Use an HTTP server rather than `file://` so `fetch('./model/rf_model.json')` works smoothly.)*

### 4. Run in Google Colab
Open `notebooks/Fog_Detection_ML_Pipeline.ipynb` in Google Colab to execute the complete pipeline cell by cell.

---

## 🌐 GitHub Pages Zero-Backend Architecture

GitHub Pages serves static assets only and cannot run a Python/Flask backend. To bridge Python ML training with static hosting:
1. Train and evaluate the `RandomForestClassifier` in Python (`src/train_model.py`).
2. Serialize every fitted tree's split feature, threshold, and normalized leaf probabilities into `model/rf_model.json`.
3. Run equivalent preprocessing, feature extraction, and tree voting in `js/feature-extractor.js` and `js/rf-inference.js` using relative `./` paths.

---

## 🔭 Limitations & Future Scope

- **Limitations:** Nighttime headlight glare, heavy rain, and camera motion blur can lower contrast and edge density independently of fog; initial training uses Koschmieder-synthesized highway scenes and benefits from fine-tuning on real dashcam datasets (DAWN, Foggy Cityscapes).
- **Future Scope:** Live WebRTC dashcam stream inference, OpenWeatherMap/METAR meteorological fusion, calibrated visibility-meter distance estimation, and CNN (MobileNet) vs. Random Forest benchmarking.
