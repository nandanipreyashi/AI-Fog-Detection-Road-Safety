# Slide-by-Slide Speaking Script — Team CHICAGO777

---

### Slide 1 — Title Slide
"Good morning Ma'am and respected faculty members. We are **Team CHICAGO777**, and today we present our project: **AI-Based Fog Detection and Road Safety System**. Using Computer Vision and Machine Learning, our system analyzes road images, classifies visibility into Clear, Moderate Fog, or Heavy Fog, and provides actionable road-safety guidance."

### Slide 2 — The Problem (`WHEN VISIBILITY DROPS, RISK RISES.`)
"As shown in this highway comparison, winter fog reduces contrast, blurs lane markings, and hides vehicles ahead. General city-wide weather reports cannot capture localized fog banks on a specific road segment—creating a gap that camera-based visibility analysis can help address."

### Slide 3 — Why This Project Matters
"Our system turns ordinary road images into structured visibility insights: automated analysis, consistent three-tier classification, and practical driving advice. Importantly, we present this honestly as a **decision-support prototype**—not a certified vehicle sensor or accident-prevention guarantee."

### Slide 4 — Project Objectives
"We structured our work around five objectives: detecting fog from road imagery, classifying visibility into three tiers, extracting quantitative Computer Vision features, generating safety recommendations, and deploying an accessible zero-backend web platform."

### Slide 5 — Proposed Solution
"Here is the 6-stage flow: a user uploads a road image, our preprocessor standardizes it to `320×240` RGB, eight features are extracted, our 75-tree Random Forest predicts the fog class and confidence, and the dashboard displays tailored road-safety guidance."

### Slide 6 — System Architecture
"Our architecture has two clean layers. Offline in Python or Google Colab, we train and tune our Random Forest and export all 75 trees to `model/rf_model.json`. Online on GitHub Pages, JavaScript runs the exact same feature math and tree traversal directly inside the user's browser."

### Slide 7 — Dataset & Classification
"Our supervised dataset covers three balanced categories—Clear Road, Moderate Fog, and Heavy Fog—totaling 360 highway scenes generated via the physical Koschmieder scattering model. Every image passes SHA-256 and perceptual dHash duplicate checks before a stratified `70 / 15 / 15` split."

### Slide 8 — Image Processing
"Before ML classification, images are validated, resized to `320×240`, and transformed into grayscale luminance and Sobel edge maps. Notice in the real outputs on the right how crisp road edge density drops from `22.3%` in clear weather to `6.0%` under fog."

### Slide 9 — Feature Extraction
"We extract four core features—Brightness, Contrast, Saturation, and Sobel Edge Density—plus four atmospheric upgrades: Dark Channel Prior, Color Attenuation (`V − S`), Laplacian Variance, and Local RMS Contrast. Because bright overcast days can look bright without fog, combining these features prevents false alarms."

### Slide 10 — Machine Learning Algorithm (Random Forest)
"Why Random Forest? Instead of relying on one fragile threshold, 75 decision trees vote independently on our eight features. Their averaged leaf votes give stable non-linear classification, interpretable feature importances, and a compact 116.6 KB JSON export."

### Slide 11 — Model Training Pipeline
"To avoid data leakage, our 54-image test split stays strictly isolated until final evaluation. We tune hyperparameters via 5-fold Stratified `GridSearchCV` (`max_depth=12`, `n_estimators=75`, balanced class weights) and verify Python-to-JSON parity using automated `pytest` checks."

### Slide 12 — Prediction & Results
"Here is a real prediction on `heavy_dense.jpg`: Brightness rises to `184.79`, Saturation drops to `18.80`, and Edge Density falls to `0.0189`. All 75 trees vote Heavy Fog (`100.0%` ensemble consensus)—which reflects tree agreement rather than physical weather probability."

### Slide 13 — Road Safety Alert System
"Each prediction maps to a clear safety tier: Green Nominal for Clear, Amber Caution for Moderate Fog, and Red Critical Warning for Heavy Fog—advising reduced speed, larger following gaps, low-beam fog lights instead of high beams, and attention to official advisories."

### Slide 14 — Web Application Interface
"This is our deployed FogGuard AI dashboard on GitHub Pages. Users can upload images or click 9 sample scenes, toggle live Sobel Edge, Dark Channel Haze, and Histogram lenses, export CSV history, and test our interactive Koschmieder Fog Simulator slider." *(Switch to live browser demo here if presenting live!)*

### Slide 15 — Technology Stack
"We combined Python 3.12, OpenCV, NumPy, Pandas, Matplotlib, Seaborn, and Scikit-learn for ML engineering with HTML5, CSS3, ES6 JavaScript, Google Colab, and GitHub Pages for static public deployment."

### Slide 16 — Model Evaluation
"In road safety, missing Heavy Fog is the costliest mistake. On our unseen 54-image test split, Random Forest reached **92.59% accuracy**, **92.68% Macro F1**, and **88.89% Heavy Fog Recall**—with **zero** Heavy Fog scenes misclassified as Clear Road."

### Slide 17 — Limitations
"To be scientifically honest, image quality, camera auto-exposure, shadows, and night glare can affect features. Additionally, our current training relies on Koschmieder-synthesized highway scenes and provides three qualitative tiers rather than exact meter visibility."

### Slide 18 — Future Scope
"In future iterations, we plan to support live WebRTC camera feeds, temporal video smoothing, meteorological weather API fusion, CNN model benchmarking on real dashcam corpora like DAWN, and corridor-level ITS integration."

### Slide 19 — Conclusion
"In summary, FogGuard AI shows how interpretable Computer Vision features and a tuned Random Forest model can turn road images into clear, browser-accessible visibility telemetry and safety guidance."

### Slide 20 — Thank You
"Thank you for your attention! We are Team CHICAGO777, and our code and live GitHub Pages demo are ready for your questions."
