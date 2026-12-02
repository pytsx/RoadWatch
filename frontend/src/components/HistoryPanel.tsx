import { useEffect, useState } from "react";
import {
  History,
  Download,
  Trash2,
  AlertTriangle,
  CheckCircle2,
} from "lucide-react";

import { Button } from "./ui/button";

import {
  getHistory,
  clearHistory,
  exportHistory,
} from "../lib/history";

export function HistoryPanel() {
  const [history, setHistory] = useState(getHistory);

  useEffect(() => {
    const refresh = () => setHistory(getHistory());

    window.addEventListener(
      "roadwatch-history",
      refresh
    );

    return () => {
      window.removeEventListener(
        "roadwatch-history",
        refresh
      );
    };
  }, []);

  const alerts = history.filter(
    (entry) => entry.alert
  ).length;

  const average = history.length
    ? history.reduce(
        (sum, entry) => sum + entry.inference,
        0
      ) / history.length
    : 0;

  return (
    <section className="rounded-xl border bg-card p-5 shadow-sm">

      <div className="flex flex-wrap items-center justify-between gap-4">

        <div className="flex items-center gap-3">
          <History size={22} />

          <div>
            <h2 className="text-lg font-semibold">
              Histórico de monitoramento
            </h2>

            <p className="text-xs text-muted-foreground">
              Últimas 100 análises realizadas neste navegador.
            </p>
          </div>
        </div>

        <div className="flex gap-2">

          <Button
            variant="outline"
            disabled={!history.length}
            onClick={exportHistory}
          >
            <Download size={16} />
            Exportar CSV
          </Button>

          <Button
            variant="outline"
            disabled={!history.length}
            onClick={() => {
              if (
                window.confirm(
                  "Deseja apagar todo o histórico?"
                )
              ) {
                clearHistory();
              }
            }}
          >
            <Trash2 size={16} />
            Limpar
          </Button>

        </div>
      </div>

      <div className="my-5 grid gap-4 sm:grid-cols-3">

        <div className="rounded-lg border p-4">
          <p className="text-xs text-muted-foreground">
            Análises registradas
          </p>
          <p className="mt-2 text-2xl font-bold">
            {history.length}
          </p>
        </div>

        <div className="rounded-lg border p-4">
          <p className="text-xs text-muted-foreground">
            Análises em alerta
          </p>
          <p className="mt-2 text-2xl font-bold text-amber-500">
            {alerts}
          </p>
        </div>

        <div className="rounded-lg border p-4">
          <p className="text-xs text-muted-foreground">
            Inferência média dos registros
          </p>
          <p className="mt-2 text-2xl font-bold">
            {average.toFixed(1)} ms
          </p>
        </div>

      </div>

      <div className="max-h-96 overflow-auto rounded-lg border">

        <table className="w-full whitespace-nowrap text-left text-sm">

          <thead className="sticky top-0 bg-muted">
            <tr>
              <th className="p-3">Data e hora</th>
              <th className="p-3">Origem</th>
              <th className="p-3">Veículos / Pico</th>
              <th className="p-3">Inferência</th>
              <th className="p-3">Status</th>
            </tr>
          </thead>

          <tbody>

            {history.map((entry) => (
              <tr
                key={entry.id}
                className="border-t hover:bg-muted/50"
              >
                <td className="p-3">
                  {new Date(
                    entry.timestamp
                  ).toLocaleString("pt-BR")}
                </td>

                <td className="p-3">
                  {entry.source}
                </td>

                <td className="p-3 font-semibold">
                  {entry.total}
                </td>

                <td className="p-3">
                  {entry.inference.toFixed(1)} ms
                </td>

                <td className="p-3">

                  {entry.alert ? (
                    <span className="flex items-center gap-2 text-amber-600">
                      <AlertTriangle size={15} />
                      Alerta
                    </span>
                  ) : (
                    <span className="flex items-center gap-2 text-emerald-600">
                      <CheckCircle2 size={15} />
                      Normal
                    </span>
                  )}

                </td>
              </tr>
            ))}

            {!history.length && (
              <tr>
                <td
                  colSpan={5}
                  className="p-8 text-center text-muted-foreground"
                >
                  Nenhuma análise registrada.
                  Processe uma imagem, vídeo ou câmera.
                </td>
              </tr>
            )}

          </tbody>
        </table>
      </div>

    </section>
  );
}