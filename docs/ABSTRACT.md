# Project Abstract

**Title:** AI-Based Fog Detection and Road Safety System (FogGuard AI)

## Abstract

Adverse winter fog is a leading contributor to low-visibility highway collisions, drastically reducing driver reaction time, lane legibility, and forward object contrast. Traditional meteorological advisories operate at coarse regional scales and fail to capture localized micro-climate fog banks visible to roadside cameras or vehicle dashcams.

This project presents **FogGuard AI**, an end-to-end Artificial Intelligence and Computer Vision prototype that analyzes road imagery to classify visibility conditions into three actionable severity tiers: **Clear Road**, **Moderate Fog**, and **Heavy Fog**. The system standardizes input frames to `320×240` RGB and extracts eight physically grounded visibility cues: **Brightness**, **Global Contrast**, **HSV Saturation**, **Sobel Edge Density**, **Dark Channel Prior (DCP)**, **Color Attenuation Prior (CAP)**, **Laplacian Sharpness Variance**, and **Local Block RMS Contrast**.

A **Random Forest Classifier**, tuned via 5-fold stratified cross-validation with balanced class weights and benchmarked against five baseline classifiers (Extra Trees, Gradient Boosting, RBF-SVM, Logistic Regression, and Decision Tree), learns the non-linear relationships across these features with special emphasis on **Heavy Fog Recall** to minimize missed critical low-visibility alerts. Furthermore, the trained ensemble is serialized into a lightweight, browser-compatible JSON tree representation (`model/rf_model.json`), enabling 100% client-side JavaScript inference with live Sobel edge maps, Dark Channel haze heatmaps, and an interactive Koschmieder atmospheric scattering simulator hosted statically on **GitHub Pages**.

*Note: FogGuard AI is a decision-support prototype for academic demonstration and does not replace certified automotive visibility sensors or official meteorological warnings.*
