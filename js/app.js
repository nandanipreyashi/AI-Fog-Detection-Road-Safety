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
