const byId = (id) => document.getElementById(id);
const input = byId("media");
const button = byId("analyze");
const reset = byId("reset");
const screen = byId("screen");
const ctx = screen.getContext("2d");
const frame = document.createElement("canvas");
const status = byId("status");
const fullZone = [0, 0, 1, 1];
let zone = fullZone;
let media;
let objectUrl;
let start;
let result;
let busy = false;

fetch("/api/health").then((response) => response.json()).then(({model_ready}) => {
  byId("health").textContent = model_ready ? "Modelo carregado" : "Aguardando best.pt";
}).catch(() => { byId("health").textContent = "API indisponível"; });

function setBusy(value) {
  busy = value;
  input.disabled = value;
  byId("mode").disabled = value;
  byId("remote").disabled = value;
  button.disabled = value || !media;
  reset.disabled = value || !media;
}

function showResult(data) {
  result = data;
  byId("total").textContent = data?.total ?? "—";
  const alert = byId("alert");
  alert.textContent = data ? (data.alert ? "Limite atingido" : "Abaixo do limite") : "";
  alert.classList.toggle("warning", Boolean(data?.alert));
  byId("counts").replaceChildren(...Object.entries(data?.counts ?? {}).map(([label, count]) => {
    const row = document.createElement("div");
    const term = document.createElement("dt");
    const value = document.createElement("dd");
    term.textContent = label;
    value.textContent = count;
    row.append(term, value);
    return row;
  }));
}

function drawBox(box, color, text) {
  const [left, top, right, bottom] = box;
  const x = left * screen.width, y = top * screen.height;
  ctx.lineWidth = Math.max(2, screen.width / 400);
  ctx.strokeStyle = color;
  ctx.strokeRect(x, y, (right - left) * screen.width, (bottom - top) * screen.height);
  if (text) {
    const size = Math.max(15, screen.width / 45);
    ctx.font = `bold ${size}px system-ui`;
    ctx.fillStyle = color;
    ctx.fillRect(x, Math.max(0, y - size - 5), ctx.measureText(text).width + 10, size + 5);
    ctx.fillStyle = "#101b1c";
    ctx.fillText(text, x + 5, Math.max(size, y - 4));
  }
}

function render() {
  ctx.drawImage(frame, 0, 0);
  drawBox(zone, "#78efd4");
  for (const item of result?.objects ?? []) {
    drawBox(item.box, item.inside_zone ? "#ffcb72" : "#b3c5cf",
      `${item.label} ${Math.round(item.confidence * 100)}%`);
  }
}

function capture() {
  frame.getContext("2d").drawImage(media, 0, 0, frame.width, frame.height);
  render();
}

function waitForMedia(element, event, action) {
  return new Promise((resolve, reject) => {
    const controller = new AbortController();
    const timer = setTimeout(() => finish(new Error("Tempo de leitura da mídia excedido.")), 10000);
    function finish(error) {
      clearTimeout(timer);
      controller.abort();
      if (error) reject(error);
      else resolve();
    }
    element.addEventListener(event, () => finish(), {signal: controller.signal});
    element.addEventListener("error", () => finish(new Error("Formato de mídia inválido ou incompatível.")),
      {signal: controller.signal});
    action();
  });
}

input.addEventListener("change", async () => {
  const file = input.files[0];
  if (!file) return;
  byId("auto-refresh").checked = false;
  activeCamera = "";
  await loadMedia(file, false);
});

async function loadMedia(file, preserveZone) {
  setBusy(true);
  try {
    if (objectUrl) URL.revokeObjectURL(objectUrl);
    objectUrl = URL.createObjectURL(file);
    const isVideo = file.type.startsWith("video/") || /\.(mp4|webm)$/i.test(file.name);
    const selected = isVideo ? document.createElement("video") : new Image();
    await waitForMedia(selected, isVideo ? "loadeddata" : "load", () => { selected.src = objectUrl; });
    media = selected;
    const width = isVideo ? media.videoWidth : media.naturalWidth;
    const height = isVideo ? media.videoHeight : media.naturalHeight;
    const scale = Math.min(1, 1920 / Math.max(width, height));
    frame.width = screen.width = Math.max(1, Math.round(width * scale));
    frame.height = screen.height = Math.max(1, Math.round(height * scale));
    screen.hidden = false;
    byId("empty").hidden = true;
    if (!preserveZone) zone = fullZone;
    showResult(null);
    capture();
    status.textContent = "Arraste sobre a cena para definir a zona.";
  } catch (error) {
    media = undefined;
    screen.hidden = true;
    byId("empty").hidden = false;
    showResult(null);
    status.textContent = error.message;
  } finally {
    setBusy(false);
  }
}

function point(event) {
  const bounds = screen.getBoundingClientRect();
  const clamp = (value) => Math.min(1, Math.max(0, value));
  return [clamp((event.clientX - bounds.left) / bounds.width),
    clamp((event.clientY - bounds.top) / bounds.height)];
}

screen.addEventListener("pointerdown", (event) => {
  if (busy || !media) return;
  start = point(event);
  screen.setPointerCapture(event.pointerId);
});
screen.addEventListener("pointercancel", () => { start = undefined; });
screen.addEventListener("pointerup", (event) => {
  if (!start || busy) return;
  const [x, y] = point(event);
  const [x0, y0] = start;
  start = undefined;
  if (Math.abs(x - x0) < 0.01 || Math.abs(y - y0) < 0.01) return;
  zone = [Math.min(x, x0), Math.min(y, y0), Math.max(x, x0), Math.max(y, y0)];
  showResult(null);
  render();
  status.textContent = "Zona definida. Clique em Processar.";
});
reset.addEventListener("click", () => {
  zone = fullZone;
  showResult(null);
  render();
  status.textContent = "Zona redefinida para a cena inteira.";
});

async function analyzeFrame(limit, confidence) {
  showResult(null);
  capture();
  const blob = await new Promise((resolve) => frame.toBlob(resolve, "image/jpeg", 0.9));
  const data = new FormData();
  data.append("file", blob, "frame.jpg");
  const [left, top, right, bottom] = zone;
  const query = new URLSearchParams({left, top, right, bottom, limit, confidence, mode: byId("mode").value});
  const response = await fetch(`/api/analyze?${query}`, {method: "POST", body: data,
    signal: AbortSignal.timeout(60000)});
  const payload = await response.json();
  if (!response.ok) throw new Error(typeof payload.detail === "string" ? payload.detail : "Falha na análise.");
  showResult(payload);
  render();
}

button.addEventListener("click", async () => {
  const inputs = [byId("limit"), byId("confidence")];
  if (!inputs.every((field) => field.value && field.reportValidity())) {
    status.textContent = "Preencha o limite de alerta e a confiança mínima.";
    return;
  }
  const [limit, percent] = inputs.map((field) => Number(field.value));
  setBusy(true);
  inputs.forEach((field) => { field.disabled = true; });
  try {
    const isVideo = media instanceof HTMLVideoElement;
    const duration = isVideo ? Math.min(30, media.duration) : 1;
    if (!Number.isFinite(duration) || duration <= 0) throw new Error("Duração de vídeo inválida.");
    let peak = 0;
    let alerts = 0;
    for (let second = 0; second < duration; second++) {
      status.textContent = isVideo ? `Analisando quadro de ${second}s…` : "Analisando imagem…";
      if (isVideo && Math.abs(media.currentTime - second) > 0.001) {
        await waitForMedia(media, "seeked", () => { media.currentTime = second; });
      }
      await analyzeFrame(limit, percent / 100);
      peak = Math.max(peak, result.total);
      alerts += Number(result.alert);
    }
    const vehicles = peak === 1 ? "veículo" : "veículos";
    const frames = alerts === 1 ? "quadro" : "quadros";
    status.textContent = isVideo
      ? `${Math.ceil(duration)} quadros · pico de ${peak} ${vehicles} na zona · ${alerts} ${frames} em alerta.`
      : "Imagem processada. Caixas amarelas indicam veículos dentro da zona.";
  } catch (error) {
    status.textContent = error.message;
  } finally {
    inputs.forEach((field) => { field.disabled = false; });
    setBusy(false);
  }
});

const network = byId("network");
const cameras = byId("camera");
const snapshot = byId("snapshot");
const cameraStatus = byId("camera-status");
let activeCamera = "";

async function api(path) {
  const response = await fetch(path, {signal: AbortSignal.timeout(35000)});
  if (!response.ok) throw new Error((await response.json()).detail);
  return response;
}

async function loadNetworks() {
  try {
    const providers = await (await api("/api/providers")).json();
    for (const provider of providers) {
      for (const [id, name] of Object.entries(provider.groups)) {
        network.add(new Option(provider.name + " · " + name,
          "/api/providers/" + encodeURIComponent(provider.id) + "/" + encodeURIComponent(id) + "/cameras"));
      }
    }
  } catch (error) {
    cameraStatus.textContent = "Falha ao consultar as redes de câmeras.";
  }
}
loadNetworks();

network.addEventListener("change", async () => {
  const path = network.value;
  cameras.replaceChildren();
  snapshot.disabled = true;
  cameraStatus.textContent = "";
  if (!path) return;
  cameraStatus.textContent = "Buscando câmeras…";
  try {
    const items = await (await api(path)).json();
    if (network.value !== path) return;
    cameras.replaceChildren(...items.map(item => new Option(item.name, item.id)));
    snapshot.disabled = !items.length;
    cameraStatus.textContent = items.length ? "" : "Nenhuma câmera disponível nesta região.";
  } catch (error) {
    if (network.value === path) cameraStatus.textContent = error.message;
  }
});

async function refreshCamera() {
  const path = network.value + "/" + encodeURIComponent(cameras.value) + "/snapshot";
  setBusy(true);
  cameraStatus.textContent = "Carregando imagem…";
  try {
    const blob = await (await api(path)).blob();
    await loadMedia(blob, path === activeCamera);
    activeCamera = media ? path : "";
    if (media) input.value = "";
    cameraStatus.textContent = media ? "Imagem recebida às " + new Date().toLocaleTimeString() : "";
  } catch (error) {
    cameraStatus.textContent = error.message;
  } finally {
    setBusy(false);
  }
}

snapshot.addEventListener("click", refreshCamera);
setInterval(() => {
  if (byId("auto-refresh").checked && !busy && !start && !snapshot.disabled && !document.hidden) {
    refreshCamera();
  }
}, 60000);
