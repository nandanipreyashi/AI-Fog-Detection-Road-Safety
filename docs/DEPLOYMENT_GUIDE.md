# Deployment Guide — Google Colab & GitHub Pages

## 1. Local & Google Colab Model Training

```bash
pip install -r requirements.txt
python -m src.generate_dataset
python -m src.train_model
pytest -v
```

This generates:
- `model/rf_model.pkl` (scikit-learn pickle for Python CLI)
- `model/rf_model.json` (browser-compatible decision tree ensemble + metrics)
- `model/model_metadata.json` (human-readable benchmark & evaluation report)
- `assets/charts/*.png` (confusion matrix, feature importance, model comparison, feature distributions)

To test single-image CLI inference in Python:
```bash
python -m src.predict assets/samples/heavy_dense.jpg --json
```

## 2. GitHub Pages Static Hosting

Because GitHub Pages serves static files (HTML, CSS, JS, JSON, images) without executing Python:
1. Ensure `model/rf_model.json` and `assets/` are committed to the `main` branch.
2. All frontend paths in `index.html`, `about.html`, and `js/*.js` use relative `./` paths so the site works cleanly both locally and under `https://nandanipreyashi.github.io/<repo-name>/`.
3. In the repository **Settings → Pages**:
   - **Source**: Deploy from a branch
   - **Branch**: `main` / `/ (root)`
4. Wait ~1–2 minutes for the GitHub Pages workflow to build and publish.

## 3. Troubleshooting Common Issues
- **Opening `index.html` via `file://` fails `fetch('./model/rf_model.json')`:** Browsers block `fetch()` over `file://` CORS. Always test locally with a static HTTP server:
  ```bash
  python -m http.server 8000
  ```
  Then visit `http://localhost:8000`.
- **404 on GitHub Pages subpath:** Never use leading `/model/...` absolute paths; always keep `./model/...` relative paths.
