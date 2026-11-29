import type { Detection, Zone } from "../RoadWatchContext";

export function drawScene(
  canvas: HTMLCanvasElement,
  source: CanvasImageSource,
  activeZone: Zone,
  objects: Detection[],
) {
  const ctx = canvas.getContext("2d");
  if (!ctx) return;
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  ctx.drawImage(source, 0, 0, canvas.width, canvas.height);
  const zx = activeZone[0] * canvas.width,
    zy = activeZone[1] * canvas.height;
  const zw = (activeZone[2] - activeZone[0]) * canvas.width,
    zh = (activeZone[3] - activeZone[1]) * canvas.height;
  ctx.fillStyle = "rgba(23, 23, 23, 0.08)";
  ctx.fillRect(zx, zy, zw, zh);
  ctx.strokeStyle = "#171717";
  ctx.lineWidth = Math.max(2, canvas.width / 500);
  ctx.setLineDash([9, 6]);
  ctx.strokeRect(zx, zy, zw, zh);
  ctx.setLineDash([]);
  for (const item of objects) {
    const [x1, y1, x2, y2] = item.box.map(
      (v, i) => v * (i % 2 === 0 ? canvas.width : canvas.height),
    );
    const color = item.inside_zone ? "#f59e0b" : "#94a3b8";
    ctx.strokeStyle = color;
    ctx.lineWidth = Math.max(2, canvas.width / 400);
    ctx.strokeRect(x1, y1, x2 - x1, y2 - y1);
    const label = `${item.label} ${Math.round(item.confidence * 100)}%`;
    const font = Math.max(12, canvas.width / 60);
    ctx.font = `600 ${font}px Inter, sans-serif`;
    const tw = ctx.measureText(label).width;
    ctx.fillStyle = color;
    ctx.fillRect(x1, Math.max(0, y1 - font - 7), tw + 12, font + 7);
    ctx.fillStyle = "#102321";
    ctx.fillText(label, x1 + 6, Math.max(font, y1 - 4));
  }
}

export function captureFrame(source: HTMLVideoElement | HTMLImageElement) {
  const [width, height] =
    source instanceof HTMLVideoElement
      ? [source.videoWidth, source.videoHeight]
      : [source.naturalWidth, source.naturalHeight];
  const scale = Math.min(1, 1920 / Math.max(width, height));
  const canvas = document.createElement("canvas");
  canvas.width = Math.max(1, Math.round(width * scale));
  canvas.height = Math.max(1, Math.round(height * scale));
  const context = canvas.getContext("2d");
  if (!context) throw new Error("Canvas indisponível.");
  context.drawImage(source, 0, 0, canvas.width, canvas.height);
  return new Promise<Blob>((resolve, reject) => {
    canvas.toBlob(
      (blob) => {
        if (blob) resolve(blob);
        else reject(new Error("Falha ao preparar quadro."));
      },
      "image/jpeg",
      0.9,
    );
  });
}
