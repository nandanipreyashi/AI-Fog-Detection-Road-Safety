# Viva Questions & Answers — AI-Based Fog Detection and Road Safety System

1. **What problem does your project solve?**
   It automates road visibility assessment from camera imagery by classifying scenes into Clear Road, Moderate Fog, and Heavy Fog and pairing each prediction with actionable road-safety recommendations.

2. **Why did you choose Random Forest instead of a deep CNN initially?**
   Random Forest trains quickly on tabular Computer Vision features, requires far less data than deep CNNs, provides transparent feature importances, resists overfitting via bagging, and exports cleanly to a ~15 KB JSON file for zero-backend browser execution on GitHub Pages.

3. **What are the four core features and four atmospheric features you extract?**
   Core 4: **Brightness** (ITU-R BT.601 luminance mean), **Contrast** (global luminance standard deviation), **Saturation** (mean HSV saturation), and **Edge Density** (Sobel gradient magnitude ratio above threshold). Atmospheric 4: **Dark Channel Prior** (7×7 local min RGB), **Color Attenuation Prior** (`V − S`), **Laplacian Variance**, and **Local 40×40 RMS Contrast**.

4. **Why isn't Brightness alone enough to detect fog?**
   A bright overcast clear afternoon or sun-glared highway can have high brightness while still retaining crisp lane edges and high local contrast. Combining edge density, Dark Channel Prior, and local RMS contrast separates bright clear scenes from washed-out fog.

5. **What is the Dark Channel Prior?**
   Proposed by He et al. (CVPR 2009), in haze-free outdoor scenes most non-sky patches contain at least one color channel with near-zero intensity (dark shadows, foliage, asphalt). Atmospheric airlight adds a bright veil that lifts the dark channel toward 255.

6. **How does the Koschmieder atmospheric scattering model work?**
   $I(x) = J(x)e^{-\beta d(x)} + A(1 - e^{-\beta d(x)})$, where $J(x)$ is the clear scene radiance, $d(x)$ is scene depth, $A$ is atmospheric airlight, and $\beta$ is the extinction coefficient controlling fog density.

7. **Why do you emphasize Heavy Fog Recall over raw Accuracy alone?**
   In road safety, a false negative on Heavy Fog (predicting Clear when dense fog is present) is far more dangerous than a false positive. High Recall on Heavy Fog ensures critical low-visibility conditions are rarely missed.

8. **What is the difference between Model Confidence (`predict_proba`) and real-world fog probability?**
   `predict_proba()` reflects the proportion of decision trees in the Random Forest voting for a class given the extracted features—it is internal ensemble consensus, not a calibrated meteorological probability.

9. **How do you prevent data leakage between training and testing?**
   We deduplicate files first using SHA-256 (exact byte duplicates) and 64-bit perceptual dHash (near-duplicates), then perform a stratified `70 / 15 / 15` train/validation/test split before any hyperparameter tuning, keeping the test split strictly held out until final evaluation.

10. **How does GitHub Pages run your Python-trained ML model without a Python server?**
    After training in Python/scikit-learn, `src/train_model.py` exports every fitted decision tree's split thresholds and normalized leaf probabilities to `model/rf_model.json`. Our browser modules (`js/feature-extractor.js` and `js/rf-inference.js`) replicate the exact preprocessing, feature math, and tree traversal in client-side JavaScript.

11. **How do you verify Python and JavaScript produce identical predictions?**
    `tests/test_pipeline.py` verifies exact numerical parity between scikit-learn's `predict_proba()` and the exported JSON tree traversal, and we cross-check browser Canvas feature extraction against `src/features.py` on the same sample images.

12. **What are the key limitations and future upgrades?**
    Limitations: nighttime glare, heavy rain, and motion blur can mimic low contrast; synthetic training scenes need real-world dashcam fine-tuning (e.g., DAWN / Foggy Cityscapes). Future work: CNN feature comparison, WebRTC live video feeds, and meteorological API fusion.
