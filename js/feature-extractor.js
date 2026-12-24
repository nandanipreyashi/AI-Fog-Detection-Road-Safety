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

    const y = 0.299 * r + 0.587 * g + 0.114 * b;
    gray[p] = y;
    sumGray += y;

    const bin = Math.min(255, Math.max(0, Math.round(y)));
    histogram[bin]++;

    const cMax = r > g ? (r > b ? r : b) : (g > b ? g : b);
    const cMin = r < g ? (r < b ? r : b) : (g < b ? g : b);
    minRgb[p] = cMin;

    const sat = cMax > 0 ? (255.0 * (cMax - cMin)) / cMax : 0.0;
    sumSat += sat;
    sumColorAtten += cMax - sat;
  }

  const brightness = sumGray / totalPixels;
  const saturation = sumSat / totalPixels;
  const colorAttenuation = sumColorAtten / totalPixels;

  // Global luminance standard deviation (contrast)
  let sumSqDiff = 0;
  for (let p = 0; p < totalPixels; p++) {
    const diff = gray[p] - brightness;
    sumSqDiff += diff * diff;
  }
  const contrast = Math.sqrt(sumSqDiff / totalPixels);

  // 3x3 Sobel Edge Magnitude + 3x3 Laplacian (replicate border clamping)
  const sobelMap = new Float32Array(totalPixels);
  const lapValues = new Float32Array(totalPixels);
  let edgeCount = 0;
  let lapSum = 0;

  const maxX = width - 1;
  const maxY = height - 1;

  for (let y = 0; y < height; y++) {
    const ym1 = clampIndex(y - 1, maxY) * width;
    const y0 = y * width;
    const yp1 = clampIndex(y + 1, maxY) * width;

    for (let x = 0; x < width; x++) {
      const xm1 = clampIndex(x - 1, maxX);
      const xp1 = clampIndex(x + 1, maxX);

      const p00 = gray[ym1 + xm1];
      const p01 = gray[ym1 + x];
      const p02 = gray[ym1 + xp1];
      const p10 = gray[y0 + xm1];
      const p11 = gray[y0 + x];
      const p12 = gray[y0 + xp1];
      const p20 = gray[yp1 + xm1];
      const p21 = gray[yp1 + x];
      const p22 = gray[yp1 + xp1];

      const gx = -p00 + p02 - 2 * p10 + 2 * p12 - p20 + p22;
      const gy = -p00 - 2 * p01 - p02 + p20 + 2 * p21 + p22;
      const mag = Math.hypot(gx, gy);
      const idx = y0 + x;
      sobelMap[idx] = mag;
      if (mag > sobelThreshold) {
        edgeCount++;
      }

      const lap = p01 + p10 + p12 + p21 - 4 * p11;
      lapValues[idx] = lap;
      lapSum += lap;
    }
  }

  const edgeDensity = edgeCount / totalPixels;
  const lapMean = lapSum / totalPixels;
  let lapVarSum = 0;
  for (let p = 0; p < totalPixels; p++) {
    const d = lapValues[p] - lapMean;
    lapVarSum += d * d;
  }
  const laplacianVariance = lapVarSum / totalPixels;

  // Separable 2D Minimum Filter for 7x7 Dark Channel Prior (O(W*H*K) instead of O(W*H*K^2))
  const rowMin = new Uint8Array(totalPixels);
  for (let y = 0; y < height; y++) {
    const rowOff = y * width;
    for (let x = 0; x < width; x++) {
      let m = 255;
      for (let dx = -dcRadius; dx <= dcRadius; dx++) {
        const val = minRgb[rowOff + clampIndex(x + dx, maxX)];
        if (val < m) m = val;
      }
      rowMin[rowOff + x] = m;
    }
  }

  const darkChannel = new Uint8Array(totalPixels);
  let darkSum = 0;
  for (let y = 0; y < height; y++) {
    const rowOff = y * width;
    for (let x = 0; x < width; x++) {
      let m = 255;
      for (let dy = -dcRadius; dy <= dcRadius; dy++) {
        const val = rowMin[clampIndex(y + dy, maxY) * width + x];
        if (val < m) m = val;
      }
      darkChannel[rowOff + x] = m;
      darkSum += m;
    }
  }
  const darkChannelMean = darkSum / totalPixels;

  // Local RMS Contrast across 40x40 spatial blocks
  let blockStdSum = 0;
  let blockCount = 0;
  const blockPixels = blockSize * blockSize;
  for (let by = 0; by <= height - blockSize; by += blockSize) {
    for (let bx = 0; bx <= width - blockSize; bx += blockSize) {
      let bSum = 0;
      for (let dy = 0; dy < blockSize; dy++) {
        const rowOff = (by + dy) * width + bx;
        for (let dx = 0; dx < blockSize; dx++) {
          bSum += gray[rowOff + dx];
        }
      }
      const bMean = bSum / blockPixels;
      let bSq = 0;
      for (let dy = 0; dy < blockSize; dy++) {
        const rowOff = (by + dy) * width + bx;
        for (let dx = 0; dx < blockSize; dx++) {
          const diff = gray[rowOff + dx] - bMean;
          bSq += diff * diff;
        }
      }
      blockStdSum += Math.sqrt(bSq / blockPixels);
      blockCount++;
    }
  }
  const localRmsContrast = blockCount > 0 ? blockStdSum / blockCount : contrast;

  const features = {
    brightness: Number(brightness.toFixed(6)),
    contrast: Number(contrast.toFixed(6)),
    saturation: Number(saturation.toFixed(6)),
    edge_density: Number(edgeDensity.toFixed(6)),
    dark_channel_mean: Number(darkChannelMean.toFixed(6)),
    color_attenuation: Number(colorAttenuation.toFixed(6)),
    laplacian_variance: Number(laplacianVariance.toFixed(6)),
    local_rms_contrast: Number(localRmsContrast.toFixed(6)),
  };

  return {
    features,
    maps: {
      width,
      height,
      sobelMap,
      sobelThreshold,
      darkChannel,
      histogram,
    },
  };
}
