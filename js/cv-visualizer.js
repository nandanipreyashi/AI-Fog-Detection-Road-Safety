/**
 * Computer Vision Visualizers & Real-Time Koschmieder Fog Simulator
 */

export function renderSobelCanvas(canvas, maps) {
  const { width, height, sobelMap, sobelThreshold } = maps;
  canvas.width = width;
  canvas.height = height;
  const ctx = canvas.getContext("2d");
  const out = ctx.createImageData(width, height);
  const dst = out.data;

  for (let i = 0; i < sobelMap.length; i++) {
    const mag = sobelMap[i];
    const norm = Math.min(255, Math.round((mag / 260.0) * 255));
    const isStrong = mag > sobelThreshold;
    const p = i * 4;
    if (isStrong) {
      dst[p] = Math.min(255, Math.round(norm * 0.25));
      dst[p + 1] = Math.min(255, 165 + Math.round(norm * 0.35));
      dst[p + 2] = 255;
    } else {
      dst[p] = Math.round(norm * 0.12);
      dst[p + 1] = Math.round(norm * 0.18);
      dst[p + 2] = Math.round(norm * 0.32);
    }
    dst[p + 3] = 255;
  }
  ctx.putImageData(out, 0, 0);
}

export function renderDarkChannelCanvas(canvas, maps) {
  const { width, height, darkChannel } = maps;
  canvas.width = width;
  canvas.height = height;
  const ctx = canvas.getContext("2d");
  const out = ctx.createImageData(width, height);
  const dst = out.data;

  for (let i = 0; i < darkChannel.length; i++) {
    const v = darkChannel[i]; // 0 = clear dark shadow, 255 = dense airlight veil
    const p = i * 4;
    const t = v / 255.0;
    // Deep navy -> Cyan -> Amber -> Crimson thermal haze palette
    if (t < 0.35) {
      const k = t / 0.35;
      dst[p] = Math.round(8 + 18 * k);
      dst[p + 1] = Math.round(20 + 170 * k);
      dst[p + 2] = Math.round(45 + 190 * k);
    } else if (t < 0.68) {
      const k = (t - 0.35) / 0.33;
      dst[p] = Math.round(26 + 219 * k);
      dst[p + 1] = Math.round(190 - 32 * k);
      dst[p + 2] = Math.round(235 - 210 * k);
    } else {
      const k = (t - 0.68) / 0.32;
      dst[p] = Math.round(245);
      dst[p + 1] = Math.round(158 - 95 * k);
      dst[p + 2] = Math.round(25 + 45 * k);
    }
    dst[p + 3] = 255;
  }
  ctx.putImageData(out, 0, 0);
}

export function renderHistogramCanvas(canvas, maps, brightnessMean) {
  const width = 320;
  const height = 240;
  canvas.width = width;
  canvas.height = height;
  const ctx = canvas.getContext("2d");

  ctx.fillStyle = "#060b16";
  ctx.fillRect(0, 0, width, height);

  // Subtle horizontal grid
  ctx.strokeStyle = "rgba(148, 163, 184, 0.12)";
  ctx.lineWidth = 1;
  for (let gy = 40; gy < height - 28; gy += 40) {
    ctx.beginPath();
    ctx.moveTo(16, gy);
    ctx.lineTo(width - 16, gy);
    ctx.stroke();
  }

  const hist = maps.histogram;
