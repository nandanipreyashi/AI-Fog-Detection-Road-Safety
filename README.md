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
