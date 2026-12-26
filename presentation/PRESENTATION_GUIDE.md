# Presentation Guide — Team CHICAGO777

**Deck:** `AI_Fog_Detection_Road_Safety_CHICAGO777.pptx` (and `.pdf`)  
**Total Slides:** 20 (16:9 Widescreen)  
**Target Duration:** 10–12 minutes + 3-minute live demo & Q&A

---

## 1. Pre-Presentation Checklist (5 Minutes Before)
1. **Open the Live Website Tab:** Open `https://nandanipreyashi.github.io/AI-Fog-Detection-Road-Safety/` (or run `python -m http.server 8000` locally as an offline backup).
2. **Verify Model Status Pill:** Confirm the top-right status pill says **`RF Online • 75 Trees`** in green.
3. **Open the Deck:** Launch `AI_Fog_Detection_Road_Safety_CHICAGO777.pptx` in Presenter View (so you can see the built-in speaker notes on your laptop while the projector displays only the slides). Keep the `.pdf` ready as a zero-formatting-drift backup.
4. **Test 1-Click Sample & Fog Lab:** Click `Heavy Fog` once and scroll to the Koschmieder Fog Simulator Lab so you can jump straight into it during Slide 14.

---

## 2. Pacing Breakdown
- **Slides 1–4 (Problem & Objectives):** ~2 minutes — Set the motivation clearly without overclaiming accident prevention.
- **Slides 5–11 (Architecture, CV Features & Random Forest):** ~4.5 minutes — Emphasize *why* 8 features beat Brightness alone and *how* 70/15/15 prevents leakage.
- **Slides 12–16 (Results, Safety HUD, Live Website & Evaluation):** ~3.5 minutes — Highlight **88.89% Heavy Fog Recall (Test)**, **0 Heavy→Clear errors**, and switch to the browser for a 45-second live demo!
- **Slides 17–20 (Limitations, Future Scope & Conclusion):** ~2 minutes — Examiners love honest technical constraints.

---

## 3. Top Tips for Impressing Your Examiner / Ma'am
- **Show the `Sobel Edge Map` lens live:** Visually seeing road edges vanish in fog explains the entire Computer Vision concept in 5 seconds.
- **Explain Confidence Honestly:** Always note that `100.0%` confidence means *all 75 decision trees voted for that class*, not a physical weather probability.
- **Highlight Zero-Backend Architecture:** Mention that GitHub Pages runs static files only, so exporting `model/rf_model.json` lets the browser execute real scikit-learn trees with no Python server.
