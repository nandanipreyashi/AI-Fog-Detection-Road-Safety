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
  let maxBin = 1;
  for (let i = 0; i < 256; i++) {
    if (hist[i] > maxBin) maxBin = hist[i];
  }

  const padL = 22;
  const padR = 18;
  const padT = 28;
  const padB = 34;
  const plotW = width - padL - padR;
  const plotH = height - padT - padB;

  const grad = ctx.createLinearGradient(0, padT, 0, height - padB);
  grad.addColorStop(0, "rgba(0, 229, 255, 0.92)");
  grad.addColorStop(1, "rgba(56, 189, 248, 0.18)");
  ctx.fillStyle = grad;

  for (let i = 0; i < 256; i++) {
    const barH = (hist[i] / maxBin) * plotH;
    const x = padL + (i / 256) * plotW;
    const w = Math.max(1, plotW / 256);
    ctx.fillRect(x, height - padB - barH, w, barH);
  }

  // Mean brightness marker
  const meanX = padL + (Math.min(255, Math.max(0, brightnessMean)) / 255) * plotW;
  ctx.strokeStyle = "#f59e0b";
  ctx.setLineDash([4, 3]);
  ctx.beginPath();
  ctx.moveTo(meanX, padT - 6);
  ctx.lineTo(meanX, height - padB);
  ctx.stroke();
  ctx.setLineDash([]);

  ctx.fillStyle = "#f59e0b";
  ctx.font = "11px monospace";
  ctx.fillText(`Mean Y = ${brightnessMean.toFixed(1)}`, Math.min(meanX + 6, width - 108), padT + 8);

  ctx.fillStyle = "#94a3b8";
  ctx.font = "10px monospace";
  ctx.fillText("0 (Dark)", padL, height - 12);
  ctx.fillText("128", padL + plotW * 0.47, height - 12);
  ctx.fillText("255 (Bright)", width - 78, height - 12);
}

/**
 * Apply depth-dependent Koschmieder atmospheric fog to a 320x240 ImageData buffer.
 * Assumes horizon near y = 0.40 * height and road foreground at bottom.
 */
export function applyKoschmiederFog(sourceImageData, beta, airlight = 228) {
  const { width, height, data } = sourceImageData;
  const out = new ImageData(width, height);
  const dst = out.data;
  const horizonY = height * 0.4;

  for (let y = 0; y < height; y++) {
    let depth = 1.0;
    if (y >= horizonY) {
      const t = (y - horizonY) / Math.max(height - horizonY - 1, 1);
      depth = Math.max(0.08, Math.min(1.0, 1.0 - 0.9 * Math.pow(t, 0.75)));
    }
    const trans = Math.exp(-beta * depth);
    const invTrans = 1.0 - trans;
    const rowOff = y * width * 4;

    for (let x = 0; x < width; x++) {
      const p = rowOff + x * 4;
      dst[p] = Math.min(255, Math.max(0, Math.round(data[p] * trans + airlight * invTrans)));
      dst[p + 1] = Math.min(255, Math.max(0, Math.round(data[p + 1] * trans + airlight * invTrans)));
      dst[p + 2] = Math.min(255, Math.max(0, Math.round(data[p + 2] * trans + (airlight + 4) * invTrans)));
      dst[p + 3] = 255;
    }
  }
  return out;
}

/**
 * Subtle drifting fog particle canvas background.
 */
export function startAmbientCanvas(canvas) {
  if (!canvas) return;
  const ctx = canvas.getContext("2d");
  let width = (canvas.width = window.innerWidth);
  let height = (canvas.height = window.innerHeight);

  const particles = Array.from({ length: 24 }, () => ({
    x: Math.random() * width,
    y: Math.random() * height,
    r: 90 + Math.random() * 180,
    vx: (Math.random() - 0.5) * 0.35,
    vy: (Math.random() - 0.5) * 0.18,
    alpha: 0.018 + Math.random() * 0.025,
  }));

  window.addEventListener("resize", () => {
    width = canvas.width = window.innerWidth;
    height = canvas.height = window.innerHeight;
  });

  function frame() {
    ctx.clearRect(0, 0, width, height);
    for (const p of particles) {
      p.x += p.vx;
      p.y += p.vy;
      if (p.x < -p.r) p.x = width + p.r;
      if (p.x > width + p.r) p.x = -p.r;
      if (p.y < -p.r) p.y = height + p.r;
      if (p.y > height + p.r) p.y = -p.r;

      const grad = ctx.createRadialGradient(p.x, p.y, 0, p.x, p.y, p.r);
      grad.addColorStop(0, `rgba(56, 189, 248, ${p.alpha})`);
      grad.addColorStop(1, "rgba(5, 9, 18, 0)");
      ctx.fillStyle = grad;
      ctx.beginPath();
      ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
      ctx.fill();
    }
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
}
