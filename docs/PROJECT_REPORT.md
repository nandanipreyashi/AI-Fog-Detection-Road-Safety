# Project Report: AI-Based Fog Detection and Road Safety System

**Author:** Nandani Preyashi  
**Domain:** Artificial Intelligence, Machine Learning, Computer Vision, Web Deployment  

---

## 1. Introduction & Problem Statement

Low-visibility driving caused by dense fog creates acute safety risks on highways and arterial roads. Fog scatters light, washes out color contrast, blurs lane markings, and obscures vehicles ahead. Regional weather bulletins cannot reflect localized fog pockets at specific highway segments.

**FogGuard AI** addresses this by analyzing road camera images using Computer Vision feature extraction and a supervised **Random Forest Classifier** to categorize road visibility into **Clear Road**, **Moderate Fog**, and **Heavy Fog**, accompanied by interpretable metrics and driving-safety guidance.

## 2. Objectives

1. Construct a clean, deduplicated, leakage-free road visibility dataset across three classes.
2. Engineer deterministic Computer Vision and atmospheric scattering features in Python and JavaScript.
3. Train, tune, and benchmark multiple scikit-learn classifiers while prioritizing **Heavy Fog Recall**.
4. Export the trained Random Forest ensemble to JSON for client-side inference hosted on **GitHub Pages**.

## 3. System Architecture

1. **Image Input:** User uploads a road image or selects a dataset sample.
2. **Preprocessing:** Decode, validate, convert to RGB, and resize to `320×240`.
3. **Feature Extraction (8 Metrics):**
   - *Core 4:* Brightness (`Y`), Contrast (`σ`), HSV Saturation (`S`), Sobel Edge Density.
   - *Atmospheric 4:* Dark Channel Prior (7×7 min RGB), Color Attenuation Prior (`V − S`), Laplacian Variance, Local 40×40 RMS Contrast.
4. **Random Forest Inference:** `75` depth-12 decision trees with balanced class weights.
5. **Visualization & Safety HUD:** Radial confidence gauge, Sobel Edge Map, Dark Channel Haze Heatmap, Luminance Histogram, and road-safety guidance.

## 4. Experimental Evaluation (Held-Out Test Split, n = 54)

- **Test Accuracy:** `92.59%`
- **Macro F1-Score:** `92.68%`
- **Heavy Fog Recall:** `88.89%` (Validation Heavy Fog Recall: `94.44%`)
- **Zero Critical Confusion:** `0` Heavy Fog scenes misclassified as Clear Road (`confusion_matrix`: `[[17, 1, 0], [0, 17, 1], [0, 2, 16]]`).

## 5. Limitations & Future Scope

- Prototype decision-support tool; not a certified automotive ADAS sensor.
- Nighttime headlights, rain streaks, and motion blur can resemble low-contrast fog.
- Future upgrades include real-world dashcam fine-tuning (DAWN, Foggy Cityscapes), CNN comparison, and WebRTC live dashcam video streams.
