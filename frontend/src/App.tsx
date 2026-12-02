import { AppShell } from "./components/AppShell";
import { AppHeader } from "./components/AppHeader";
import { Monitor } from "./components/Monitor";
import { ResultsPanel } from "./components/ResultsPanel";
import { PerformancePanel } from "./components/PerformancePanel";
import { VehicleChart } from "./components/VehicleChart";
import { HistoryPanel } from "./components/HistoryPanel";

export default function App() {
  return (
    <AppShell>
      <AppHeader />

      <main className="mx-auto max-w-[1440px] space-y-6 px-4 py-7 sm:px-7">

        <div>
          <div className="flex items-center gap-3">
            <h1 className="text-3xl font-bold tracking-tight">
              Monitoramento viário
            </h1>

            <span className="rounded-full bg-emerald-500/10 px-3 py-1 text-xs font-semibold text-emerald-600">
              V2.0
            </span>
          </div>

          <p className="mt-2 text-sm text-muted-foreground">
            Sistema inteligente de detecção e análise de veículos
            utilizando visão computacional.
          </p>
        </div>

        <PerformancePanel />

        <div className="grid items-start gap-5 xl:grid-cols-[minmax(0,1fr)_350px]">
          <Monitor />

          <div className="space-y-5">
            <ResultsPanel />
            <VehicleChart />
          </div>
        </div>

        <HistoryPanel />

        <footer className="border-t py-5 text-center text-xs text-muted-foreground">
          RoadWatch V2 — Inteligência Artificial aplicada ao
          monitoramento viário | YOLO11 · FastAPI · React
        </footer>

      </main>
    </AppShell>
  );
}