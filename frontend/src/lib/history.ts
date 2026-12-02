import type { Analysis } from "../RoadWatchContext";

export type HistoryEntry = {
  id: string;
  timestamp: string;
  source: "Imagem" | "Vídeo" | "Câmera";
  total: number;
  counts: Record<string, number>;
  inference: number;
  alert: boolean;
};

const STORAGE_KEY = "roadwatch_history_v2";

export function getHistory(): HistoryEntry[] {
  try {
    const data = JSON.parse(
      localStorage.getItem(STORAGE_KEY) ?? "[]"
    );

    return Array.isArray(data) ? data : [];
  } catch {
    return [];
  }
}

export function saveHistory(
  analysis: Analysis,
  source: HistoryEntry["source"],
  alert = analysis.alert
) {
  const entry: HistoryEntry = {
    id: crypto.randomUUID(),
    timestamp: new Date().toISOString(),
    source,
    total: analysis.total,
    counts: analysis.counts,
    inference: analysis.inference_time_ms ?? 0,
    alert,
  };

  try {
    const history = [entry, ...getHistory()].slice(0, 100);

    localStorage.setItem(
      STORAGE_KEY,
      JSON.stringify(history)
    );

    window.dispatchEvent(new Event("roadwatch-history"));
  } catch (error) {
    console.warn("Não foi possível salvar o histórico.", error);
  }
}

export function clearHistory() {
  localStorage.removeItem(STORAGE_KEY);
  window.dispatchEvent(new Event("roadwatch-history"));
}

export function exportHistory() {
  const history = getHistory();

  const headers = [
    "Data e hora",
    "Origem",
    "Total",
    "Carros",
    "Motocicletas",
    "Onibus",
    "Caminhoes",
    "Bicicletas",
    "Inferencia (ms)",
    "Alerta",
  ];

  const rows = history.map((entry) => [
    new Date(entry.timestamp).toLocaleString("pt-BR"),
    entry.source,
    entry.total,
    entry.counts["carro"] ?? 0,
    entry.counts["motocicleta"] ?? 0,
    entry.counts["ônibus"] ?? 0,
    entry.counts["caminhão"] ?? 0,
    entry.counts["bicicleta"] ?? 0,
    entry.inference.toFixed(2),
    entry.alert ? "Sim" : "Não",
  ]);

  const csv = [headers, ...rows]
  .map((row) =>
    row
      .map((value) =>
        `"${String(value).replace(/"/g, '""')}"`
      )
      .join(",")
  )
  .join("\r\n");

  const blob = new Blob(["\uFEFF", csv], {
    type: "text/csv;charset=utf-8;",
  });

  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");

  link.href = url;
  link.download = `roadwatch_${new Date()
    .toISOString()
    .slice(0, 10)}.csv`;

  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}