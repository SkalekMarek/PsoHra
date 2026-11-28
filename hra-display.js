(() => {
  "use strict";

  const labels = new Map();
  const clamp = (value, lo, hi) => Math.max(lo, Math.min(hi, value));

  function viewport(canvas, width, height, closeup = false) {
    const screenWidth = document.documentElement.clientWidth;
    const screenHeight = document.documentElement.clientHeight;
    const sx = screenWidth / width;
    const sy = screenHeight / height;
    const scale = closeup
      ? Math.max(1, Math.min(Math.ceil(Math.max(sx, sy)), Math.floor(screenWidth / 100), Math.floor(screenHeight / 78)))
      : Math.max(1, Math.round(Math.min(sx, sy)));
    canvas.width = Math.ceil(screenWidth / scale);
    canvas.height = Math.ceil(screenHeight / scale);
    canvas.style.width = `${canvas.width * scale}px`;
    canvas.style.height = `${canvas.height * scale}px`;
    canvas.getContext("2d").imageSmoothingEnabled = false;
    return {
      width: canvas.width, height: canvas.height,
      x: Math.floor((canvas.width - width) / 2),
      y: Math.floor((canvas.height - height) / 2),
    };
  }

  function follow(view, worldWidth, worldHeight, [x, y]) {
    if (view.width < 349) view.x = clamp(Math.round(view.width / 2 - x), view.width - worldWidth, 0);
    if (view.height < 207) view.y = clamp(Math.round(view.height / 2 - y), view.height - worldHeight, 0);
  }

  function outside(ctx, view) {
    ctx.fillStyle = "#5e4448";
    ctx.fillRect(0, 0, view.width, view.height);
    const row = ((view.y % 12) + 12) % 12;
    const col = ((view.x % 28) + 28) % 28;
    for (let y = row - 12; y < view.height; y += 12) {
      ctx.fillStyle = "#4d373e";
      ctx.fillRect(0, y + 10, view.width, 2);
      ctx.fillStyle = "#694c4e";
      ctx.fillRect(0, y, view.width, 1);
      const stagger = Math.abs(Math.round((y - row) / 12) % 2) * 14;
      for (let x = col - 28 + stagger; x < view.width; x += 28) {
        ctx.fillStyle = "#4d373e";
        ctx.fillRect(x, y + 1, 1, 9);
        ctx.fillStyle = "#694c4e";
        ctx.fillRect(x + 3, y + 4, 4, 1);
      }
    }
  }

  // Extend the edge pixels of the illustration when the screen has a different aspect ratio.
  function closeup(ctx, image, view) {
    const { x, y, width, height } = view;
    const w = image.width;
    const h = image.height;
    ctx.drawImage(image, x, y);
    if (x > 0) ctx.drawImage(image, 0, 0, 1, h, 0, y, x, h);
    if (x + w < width) ctx.drawImage(image, w - 1, 0, 1, h, x + w, y, width - x - w, h);
    if (y > 0) ctx.drawImage(ctx.canvas, 0, y, width, 1, 0, 0, width, y);
    if (y + h < height) ctx.drawImage(ctx.canvas, 0, y + h - 1, width, 1, 0, y + h, width, height - y - h);
  }

  function bitmapLabel(text, color) {
    const key = `${color}:${text}`;
    if (!labels.has(key)) {
      const surface = document.createElement("canvas");
      surface.width = Array.from(text).length * 8;
      surface.height = 12;
      const pen = surface.getContext("2d", { willReadFrequently: true });
      pen.font = '8px "Press Start 2P"';
      pen.fillStyle = color;
      pen.fillText(text, 0, 9);
      const image = pen.getImageData(0, 0, surface.width, surface.height);
      for (let i = 3; i < image.data.length; i += 4) image.data[i] = image.data[i] >= 100 ? 255 : 0;
      pen.putImageData(image, 0, 0);
      labels.set(key, surface);
    }
    return labels.get(key);
  }

  window.PSOHRA_DISPLAY = { viewport, follow, outside, closeup, bitmapLabel };
})();
