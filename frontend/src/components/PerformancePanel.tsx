import { Activity, Timer, Cpu, ScanLine } from "lucide-react";
import { useRoadWatch } from "../RoadWatchContext";

export function PerformancePanel() {
  const {
    state: { analysis },
  } = useRoadWatch();

  const inference = analysis?.inference_time_ms;

  const metrics = [
    {
      label: "Modelo base",
      value: "YOLO11n",
      icon: Cpu,
    },
    {
      label: "Tempo de detecção",
      value:
        inference !== undefined
          ? `${inference.toFixed(1)} ms`
          : "—",
      icon: Timer,
    },
    {
      label: "Taxa estimada de inferência",
      value:
        inference !== undefined && inference > 0
          ? `${(1000 / inference).toFixed(1)} img/s`
          : "—",
      icon: Activity,
    },
    {
      label: "Resolução da imagem",
      value:
        analysis?.image_width && analysis?.image_height
          ? `${analysis.image_width} × ${analysis.image_height}`
          : "—",
      icon: ScanLine,
    },
  ];

  return (
    <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
      {metrics.map(({ label, value, icon: Icon }) => (
        <div
          key={label}
          className="rounded-xl border bg-card p-5 shadow-sm transition-all hover:shadow-md"
        >
          <div className="flex items-center justify-between">
            <span className="text-xs text-muted-foreground">
              {label}
            </span>

            <div className="rounded-lg bg-muted p-2">
              <Icon size={18} />
            </div>
          </div>

          <p className="mt-3 text-2xl font-bold">
            {value}
          </p>
        </div>
      ))}
    </div>
  );
}