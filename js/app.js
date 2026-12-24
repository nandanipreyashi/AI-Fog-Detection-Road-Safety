/**
 * FogGuard AI — Main Dashboard Controller
 */

import {
  extractFeaturesAndMaps,
  MODEL_IMAGE_HEIGHT,
  MODEL_IMAGE_WIDTH,
  preprocessImageToRGBA,
} from "./feature-extractor.js";
import { RandomForestBrowserModel } from "./rf-inference.js";
import {
  applyKoschmiederFog,
  renderDarkChannelCanvas,
  renderHistogramCanvas,
  renderSobelCanvas,
  startAmbientCanvas,
} from "./cv-visualizer.js";

const SAMPLE_SCENES = [
  { id: "clear_highway", label: "Clear Highway", src: "./assets/samples/clear_highway.jpg" },
  { id: "clear_overcast", label: "Overcast Clear", src: "./assets/samples/clear_overcast.jpg" },
  { id: "clear_dawn", label: "Dawn Clear", src: "./assets/samples/clear_dawn.jpg" },
  { id: "moderate_mist", label: "Moderate Mist", src: "./assets/samples/moderate_mist.jpg" },
  { id: "moderate_road", label: "Moderate Haze", src: "./assets/samples/moderate_road.jpg" },
  { id: "moderate_traffic", label: "Foggy Traffic", src: "./assets/samples/moderate_traffic.jpg" },
  { id: "heavy_dense", label: "Heavy Fog", src: "./assets/samples/heavy_dense.jpg" },
  { id: "heavy_highway", label: "Dense Highway", src: "./assets/samples/heavy_highway.jpg" },
  { id: "heavy_whiteout", label: "Near Whiteout", src: "./assets/samples/heavy_whiteout.jpg" },
];

const FEATURE_META = [
  { key: "brightness", label: "Brightness (Luminance)", max: 255, core: true, fmt: (v) => v.toFixed(2) },
  { key: "contrast", label: "Contrast (Global Std)", max: 90, core: true, fmt: (v) => v.toFixed(2) },
  { key: "saturation", label: "Saturation (HSV)", max: 160, core: true, fmt: (v) => v.toFixed(2) },
  { key: "edge_density", label: "Edge Density (Sobel)", max: 0.25, core: true, fmt: (v) => v.toFixed(4) },
  { key: "dark_channel_mean", label: "Dark Channel Prior", max: 255, core: false, fmt: (v) => v.toFixed(2) },
  { key: "color_attenuation", label: "Color Attenuation (V-S)", max: 230, core: false, fmt: (v) => v.toFixed(2) },
  { key: "laplacian_variance", label: "Laplacian Sharpness", max: 1200, core: false, fmt: (v) => v.toFixed(1) },
  { key: "local_rms_contrast", label: "Local RMS Contrast", max: 50, core: false, fmt: (v) => v.toFixed(2) },
];

const HISTORY_KEY = "fogguard_prediction_history_v1";

const state = {
  model: null,
  currentSource: null,
  currentName: "clear_highway.jpg",
  currentImageData: null,
  currentMaps: null,
  currentFeatures: null,
  activeLens: "original",
  historyFilter: "all",
  labBaseImageData: null,
};

function $(id) {
  return document.getElementById(id);
}

function getHistory() {
  try {
    return JSON.parse(localStorage.getItem(HISTORY_KEY) || "[]");
  } catch {
    return [];
  }
}

function saveHistory(items) {
  try {
    localStorage.setItem(HISTORY_KEY, JSON.stringify(items.slice(0, 25)));
  } catch {
    // Ignore storage quota errors gracefully
  }
}

function addToHistory(entry) {
  const items = getHistory();
  items.unshift(entry);
  saveHistory(items);
  renderHistory();
}

function makeThumbnailDataUrl(imageData) {
  const c = document.createElement("canvas");
  c.width = 96;
  c.height = 72;
  const srcC = document.createElement("canvas");
  srcC.width = imageData.width;
  srcC.height = imageData.height;
  srcC.getContext("2d").putImageData(imageData, 0, 0);
  c.getContext("2d").drawImage(srcC, 0, 0, 96, 72);
  return c.toDataURL("image/jpeg", 0.72);
}

function renderStageLens() {
  const canvas = $("inspector-canvas");
  const caption = $("canvas-caption");
  if (!canvas || !state.currentImageData || !state.currentMaps) return;

  if (state.activeLens === "original") {
    canvas.width = MODEL_IMAGE_WIDTH;
    canvas.height = MODEL_IMAGE_HEIGHT;
    canvas.getContext("2d").putImageData(state.currentImageData, 0, 0);
    caption.textContent = "Original Preprocessed Input (320×240 RGB)";
  } else if (state.activeLens === "sobel") {
    renderSobelCanvas(canvas, state.currentMaps);
    caption.textContent = `Sobel 3×3 Edge Map • Edge Density = ${(state.currentFeatures.edge_density * 100).toFixed(2)}%`;
  } else if (state.activeLens === "dark_channel") {
    renderDarkChannelCanvas(canvas, state.currentMaps);
    caption.textContent = `Dark Channel Haze Veil • Mean = ${state.currentFeatures.dark_channel_mean.toFixed(1)}`;
  } else if (state.activeLens === "histogram") {
    renderHistogramCanvas(canvas, state.currentMaps, state.currentFeatures.brightness);
    caption.textContent = `Luminance Histogram • Contrast σ = ${state.currentFeatures.contrast.toFixed(2)}`;
  }
}

function updateResultsHUD(prediction, features) {
  const { guidance, confidence, probabilities } = prediction;

  const banner = $("severity-banner");
  banner.className = `severity-banner ${guidance.severityClass}`;
  $("alert-tag").textContent = guidance.alertLevel;
  $("predicted-label").textContent = guidance.label;
  $("predicted-summary").textContent = guidance.summary;

  // Radial SVG Gauge
  const pct = Math.round(confidence * 100);
  const circle = $("gauge-fill");
  const radius = 38;
  const circumference = 2 * Math.PI * radius;
  circle.style.strokeDasharray = `${circumference}`;
  circle.style.strokeDashoffset = `${circumference * (1 - confidence)}`;
  circle.style.stroke =
    prediction.predictedClass === "clear"
      ? "var(--clear-color)"
      : prediction.predictedClass === "moderate_fog"
        ? "var(--moderate-color)"
        : "var(--heavy-color)";
  $("gauge-pct").textContent = `${pct}%`;

  // Class Probability Bars
  const pClear = Math.round((probabilities.clear || 0) * 100);
  const pMod = Math.round((probabilities.moderate_fog || 0) * 100);
  const pHeavy = Math.round((probabilities.heavy_fog || 0) * 100);
  $("prob-clear-bar").style.width = `${pClear}%`;
  $("prob-clear-val").textContent = `${pClear}%`;
  $("prob-moderate-bar").style.width = `${pMod}%`;
  $("prob-moderate-val").textContent = `${pMod}%`;
  $("prob-heavy-bar").style.width = `${pHeavy}%`;
  $("prob-heavy-val").textContent = `${pHeavy}%`;

  // Advisory Telemetry
  $("advisory-visibility").textContent = guidance.visibilityEstimate;
  $("advisory-speed").textContent = guidance.speedAdvice;
  $("advisory-lights").textContent = guidance.headlightAdvice;

  const recList = $("safety-recommendations");
  recList.innerHTML = guidance.recommendations.map((r) => `<li>${r}</li>`).join("");

  // 8 Extracted Features
  const featGrid = $("features-grid");
  featGrid.innerHTML = FEATURE_META.map((meta) => {
    const raw = features[meta.key];
    const pctBar = Math.min(100, Math.max(3, (Math.max(0, raw) / meta.max) * 100));
    return `
      <div class="feature-card ${meta.core ? "core" : ""}">
        <div class="feature-top">
          <span class="feature-name">${meta.label}</span>
          <span class="feature-val">${meta.fmt(raw)}</span>
        </div>
        <div class="feature-bar"><span style="width:${pctBar.toFixed(1)}%"></span></div>
      </div>
    `;
  }).join("");
}

function analyzeCurrentImage({ recordHistory = true } = {}) {
  if (!state.model || !state.currentImageData) return;

  const { features, maps } = extractFeaturesAndMaps(
    state.currentImageData,
    state.model.preprocessing
  );
  const prediction = state.model.predict(features);

  state.currentFeatures = features;
  state.currentMaps = maps;

  renderStageLens();
  updateResultsHUD(prediction, features);

  if (recordHistory) {
    addToHistory({
      id: Date.now(),
      name: state.currentName,
      predictedClass: prediction.predictedClass,
      label: prediction.guidance.label,
      confidence: prediction.confidence,
      brightness: features.brightness,
      contrast: features.contrast,
      edgeDensity: features.edge_density,
      timestamp: new Date().toLocaleString(),
      thumb: makeThumbnailDataUrl(state.currentImageData),
    });
  }
}

function loadImageElement(src, displayName, { autoAnalyze = true, recordHistory = true } = {}) {
  const img = new Image();
  img.crossOrigin = "anonymous";
  img.onload = () => {
    const { imageData } = preprocessImageToRGBA(img, MODEL_IMAGE_WIDTH, MODEL_IMAGE_HEIGHT);
    state.currentImageData = imageData;
    state.currentName = displayName;
    $("file-meta").textContent = `${displayName} • ${img.naturalWidth}×${img.naturalHeight} → 320×240`;
    if (autoAnalyze) {
      analyzeCurrentImage({ recordHistory });
    }
  };
  img.src = src;
}

function renderSampleGallery() {
  const grid = $("samples-grid");
  if (!grid) return;

  grid.innerHTML = SAMPLE_SCENES.map(
    (s, idx) => `
      <button type="button" class="sample-chip ${idx === 0 ? "selected" : ""}" data-sample-id="${s.id}">
        <img src="${s.src}" alt="${s.label}" loading="lazy" />
        <span>${s.label}</span>
      </button>
    `
  ).join("");

  grid.querySelectorAll(".sample-chip").forEach((btn) => {
    btn.addEventListener("click", () => {
      grid.querySelectorAll(".sample-chip").forEach((b) => b.classList.remove("selected"));
      btn.classList.add("selected");
      const sample = SAMPLE_SCENES.find((s) => s.id === btn.dataset.sampleId);
      if (sample) {
        loadImageElement(sample.src, `${sample.id}.jpg`, { autoAnalyze: true, recordHistory: true });
      }
    });
  });
}

function renderHistory() {
  const container = $("history-list");
  if (!container) return;

  const allItems = getHistory();
  const filtered =
    state.historyFilter === "all"
      ? allItems
      : allItems.filter((item) => item.predictedClass === state.historyFilter);

  if (filtered.length === 0) {
    container.innerHTML = `<div class="history-empty">No road analyses recorded yet for this filter. Upload or select a road image above!</div>`;
    return;
  }

  container.innerHTML = filtered
    .map((item) => {
      const badgeClass =
        item.predictedClass === "clear"
          ? "badge-clear"
          : item.predictedClass === "moderate_fog"
            ? "badge-moderate"
            : "badge-heavy";
      return `
        <div class="history-item">
          <img class="history-thumb" src="${item.thumb}" alt="${item.name}" />
          <div>
            <strong>${item.name}</strong>
            <div style="font-size:0.76rem;color:var(--text-muted);">${item.timestamp}</div>
          </div>
          <div><span class="badge-pill ${badgeClass}">${item.label}</span></div>
          <div style="font-family:var(--font-mono);font-size:0.8rem;">
            Conf: ${(item.confidence * 100).toFixed(1)}%<br />
            <span style="color:var(--text-muted);">Edges: ${(item.edgeDensity * 100).toFixed(2)}%</span>
          </div>
          <div style="font-family:var(--font-mono);font-size:0.76rem;color:var(--text-secondary);">
            Y=${item.brightness.toFixed(1)} | σ=${item.contrast.toFixed(1)}
          </div>
        </div>
      `;
    })
    .join("");
}

function populateAnalytics(modelData) {
  const evalData = modelData.evaluation;
  const ds = modelData.dataset_summary;

  // Hero Telemetry KPIs
  $("kpi-accuracy").textContent = `${(evalData.test_accuracy * 100).toFixed(1)}%`;
  $("kpi-heavy-recall").textContent = `${(evalData.heavy_fog_recall * 100).toFixed(1)}%`;
  $("kpi-trees").textContent = `${modelData.trees.length}`;
  $("kpi-dataset").textContent = `${ds.valid_images}`;

  const statusPill = $("model-status-pill");
  statusPill.classList.remove("loading");
  statusPill.innerHTML = `<span class="status-dot"></span> RF Online • ${modelData.trees.length} Trees`;

  // Per-class metrics table
  const tbody = $("per-class-tbody");
  tbody.innerHTML = modelData.classes
    .map((cls) => {
      const m = evalData.per_class[cls];
      const badge =
        cls === "clear" ? "badge-clear" : cls === "moderate_fog" ? "badge-moderate" : "badge-heavy";
      return `
        <tr>
          <td><span class="badge-pill ${badge}">${modelData.class_labels[cls]}</span></td>
          <td>${(m.precision * 100).toFixed(1)}%</td>
          <td><strong>${(m.recall * 100).toFixed(1)}%</strong></td>
          <td>${(m.f1_score * 100).toFixed(1)}%</td>
          <td>${m.support}</td>
        </tr>
      `;
    })
    .join("");

  // Classifier Benchmark table
  const benchBody = $("benchmark-tbody");
  benchBody.innerHTML = modelData.benchmarks
    .map(
      (b) => `
      <tr>
        <td><strong>${b.model}</strong></td>
        <td>${(b.accuracy * 100).toFixed(1)}%</td>
        <td>${(b.macro_f1 * 100).toFixed(1)}%</td>
        <td>${(b.heavy_fog_recall * 100).toFixed(1)}%</td>
      </tr>
    `
    )
    .join("");
}

function initFogLab() {
  const betaSlider = $("lab-beta-slider");
  const airSlider = $("lab-airlight-slider");
  const labCanvas = $("lab-canvas");
  if (!betaSlider || !airSlider || !labCanvas) return;

  const baseImg = new Image();
  baseImg.crossOrigin = "anonymous";
  baseImg.onload = () => {
    const { imageData } = preprocessImageToRGBA(baseImg, MODEL_IMAGE_WIDTH, MODEL_IMAGE_HEIGHT);
    state.labBaseImageData = imageData;
    updateLabFrame();
  };
  baseImg.src = "./assets/samples/clear_highway.jpg";

  function updateLabFrame() {
    if (!state.labBaseImageData || !state.model) return;
    const beta = parseFloat(betaSlider.value);
    const airlight = parseInt(airSlider.value, 10);
    $("lab-beta-val").textContent = `β = ${beta.toFixed(2)}`;
    $("lab-airlight-val").textContent = `A = ${airlight}`;

    const foggyData = applyKoschmiederFog(state.labBaseImageData, beta, airlight);
    labCanvas.width = MODEL_IMAGE_WIDTH;
    labCanvas.height = MODEL_IMAGE_HEIGHT;
    labCanvas.getContext("2d").putImageData(foggyData, 0, 0);

    const { features } = extractFeaturesAndMaps(foggyData, state.model.preprocessing);
    const pred = state.model.predict(features);

    const badge = $("lab-pred-badge");
    badge.textContent = `${pred.guidance.label} (${(pred.confidence * 100).toFixed(1)}%)`;
    badge.className = `badge-pill ${
      pred.predictedClass === "clear"
        ? "badge-clear"
        : pred.predictedClass === "moderate_fog"
          ? "badge-moderate"
          : "badge-heavy"
    }`;

    $("lab-metrics-line").textContent =
      `Brightness: ${features.brightness.toFixed(1)} • Contrast: ${features.contrast.toFixed(1)} • Edge Density: ${(features.edge_density * 100).toFixed(2)}% • Dark Channel: ${features.dark_channel_mean.toFixed(1)}`;
  }

  betaSlider.addEventListener("input", updateLabFrame);
  airSlider.addEventListener("input", updateLabFrame);
}

function bindEvents() {
  const dropzone = $("dropzone");
  const fileInput = $("file-input");

  dropzone.addEventListener("click", () => fileInput.click());
  dropzone.addEventListener("dragover", (e) => {
    e.preventDefault();
    dropzone.classList.add("drag-over");
  });
  dropzone.addEventListener("dragleave", () => dropzone.classList.remove("drag-over"));
  dropzone.addEventListener("drop", (e) => {
    e.preventDefault();
    dropzone.classList.remove("drag-over");
    const file = e.dataTransfer.files?.[0];
    if (file) handleUploadedFile(file);
  });

  fileInput.addEventListener("change", (e) => {
    const file = e.target.files?.[0];
    if (file) handleUploadedFile(file);
  });

  function handleUploadedFile(file) {
    if (!file.type.startsWith("image/")) {
      alert("Please upload a valid image file (JPG, PNG, WebP, BMP).");
      return;
    }
    const reader = new FileReader();
    reader.onload = (evt) => {
      document.querySelectorAll(".sample-chip").forEach((b) => b.classList.remove("selected"));
      loadImageElement(evt.target.result, file.name, { autoAnalyze: true, recordHistory: true });
    };
    reader.readAsDataURL(file);
  }

  $("analyze-btn").addEventListener("click", () => analyzeCurrentImage({ recordHistory: true }));

  document.querySelectorAll(".lens-tab").forEach((tab) => {
    tab.addEventListener("click", () => {
      document.querySelectorAll(".lens-tab").forEach((t) => t.classList.remove("active"));
      tab.classList.add("active");
      state.activeLens = tab.dataset.lens;
      renderStageLens();
    });
  });

  document.querySelectorAll("[data-history-filter]").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll("[data-history-filter]").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      state.historyFilter = btn.dataset.historyFilter;
      renderHistory();
    });
  });

  $("clear-history-btn").addEventListener("click", () => {
    localStorage.removeItem(HISTORY_KEY);
    renderHistory();
  });

  $("export-history-btn").addEventListener("click", () => {
    const items = getHistory();
    if (!items.length) return;
    const header = "timestamp,image,prediction,confidence,brightness,contrast,edge_density\n";
    const rows = items
      .map(
        (i) =>
          `"${i.timestamp}","${i.name}","${i.label}",${i.confidence},${i.brightness},${i.contrast},${i.edgeDensity}`
      )
      .join("\n");
    const blob = new Blob([header + rows], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "fogguard_history.csv";
    a.click();
    URL.revokeObjectURL(url);
  });
}

async function bootstrap() {
  startAmbientCanvas($("ambient-canvas"));
  renderSampleGallery();
  renderHistory();
  bindEvents();

  try {
    state.model = await RandomForestBrowserModel.load("./model/rf_model.json");
    populateAnalytics(state.model.modelData);
    loadImageElement(SAMPLE_SCENES[0].src, `${SAMPLE_SCENES[0].id}.jpg`, {
      autoAnalyze: true,
      recordHistory: false,
    });
    initFogLab();
  } catch (err) {
    console.error(err);
    const pill = $("model-status-pill");
    pill.textContent = "Model Load Error";
  }
}

document.addEventListener("DOMContentLoaded", bootstrap);
