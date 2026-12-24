/**
 * Computer Vision Preprocessing & Feature Extraction (Browser Runtime)
 *
 * Mirrors src/features.py mathematically so GitHub Pages client-side
 * predictions stay consistent with the Python scikit-learn training pipeline.
 */

export const MODEL_IMAGE_WIDTH = 320;
export const MODEL_IMAGE_HEIGHT = 240;

const DEFAULT_CONFIG = {
  width: MODEL_IMAGE_WIDTH,
  height: MODEL_IMAGE_HEIGHT,
  sobel_edge_threshold: 80.0,
  dark_channel_radius: 3,
  local_block_size: 40,
};

function clampIndex(val, maxVal) {
  return val < 0 ? 0 : val > maxVal ? maxVal : val;
}

/**
 * Draw an HTMLImageElement or HTMLCanvasElement onto a standardized 320x240 canvas
 * and extract RGBA pixel data.
 */
export function preprocessImageToRGBA(imageSource, width = MODEL_IMAGE_WIDTH, height = MODEL_IMAGE_HEIGHT) {
  const canvas = document.createElement("canvas");
  canvas.width = width;
  canvas.height = height;
  const ctx = canvas.getContext("2d", { willReadFrequently: true });
  ctx.imageSmoothingEnabled = true;
  ctx.imageSmoothingQuality = "high";
  ctx.drawImage(imageSource, 0, 0, width, height);
  return {
    canvas,
    imageData: ctx.getImageData(0, 0, width, height),
  };
}

/**
 * Extract all 8 Computer Vision & Atmospheric Scattering features plus live visual maps.
 *
 * @param {ImageData} imageData - Standardized 320x240 RGBA ImageData
 * @param {Object} config - Preprocessing hyperparameters from model/rf_model.json
 */
export function extractFeaturesAndMaps(imageData, config = DEFAULT_CONFIG) {
  const width = config.width || MODEL_IMAGE_WIDTH;
  const height = config.height || MODEL_IMAGE_HEIGHT;
  const sobelThreshold = config.sobel_edge_threshold ?? DEFAULT_CONFIG.sobel_edge_threshold;
  const dcRadius = config.dark_channel_radius ?? DEFAULT_CONFIG.dark_channel_radius;
  const blockSize = config.local_block_size ?? DEFAULT_CONFIG.local_block_size;

  const data = imageData.data;
  const totalPixels = width * height;

  const gray = new Float32Array(totalPixels);
  const minRgb = new Uint8Array(totalPixels);
  const histogram = new Uint32Array(256);

  let sumGray = 0;
  let sumSat = 0;
  let sumColorAtten = 0;

  for (let i = 0, p = 0; i < data.length; i += 4, p++) {
    const r = data[i];
    const g = data[i + 1];
    const b = data[i + 2];

