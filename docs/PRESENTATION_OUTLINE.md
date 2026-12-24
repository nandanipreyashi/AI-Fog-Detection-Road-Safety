# Presentation Deck Outline (10 Slides — College Submission)

1. **Slide 1 — Title Slide:** AI-Based Fog Detection and Road Safety System (FogGuard AI) • Student Name, Department, Guide.
2. **Slide 2 — Problem Statement & Motivation:** Winter highway low-visibility hazards, limitations of coarse weather forecasts vs. camera-level road perception.
3. **Slide 3 — Objectives & Scope:** 3-tier classification (`Clear`, `Moderate Fog`, `Heavy Fog`), real CV feature extraction, safety advisory dashboard, browser deployment.
4. **Slide 4 — System Architecture:** 6-stage pipeline diagram (Input → 320×240 Preprocessing → 8 CV Features → Random Forest → Telemetry → Safety HUD).
5. **Slide 5 — Dataset & Leakage Prevention:** Folder taxonomy, SHA-256 + perceptual dHash deduplication, Koschmieder atmospheric scattering synthesis, stratified 70/15/15 split.
6. **Slide 6 — Computer Vision Feature Engineering:** Brightness, Contrast, Saturation, Sobel Edge Density + Dark Channel Prior, Color Attenuation (`V−S`), Laplacian Variance, Local RMS Contrast.
7. **Slide 7 — Machine Learning & Benchmarking:** Why Random Forest (`n_estimators=75`, `max_depth=12`, balanced weights), 5-fold Stratified CV, comparison with Extra Trees, Gradient Boosting, SVM, Logistic Regression, Decision Tree.
8. **Slide 8 — Evaluation Results:** Confusion Matrix, Per-Class Precision/Recall/F1, emphasis on **Heavy Fog Recall**, and Feature Importance chart.
9. **Slide 9 — Live Web Dashboard & GitHub Pages Architecture:** How `rf_model.json` runs 100% client-side in JS, Sobel & Dark Channel lenses, and the Interactive Koschmieder Fog Simulator Lab.
10. **Slide 10 — Limitations, Conclusion & Future Scope:** Night/rain caveats, decision-support disclaimer, future CNN & live dashcam WebRTC integration.
