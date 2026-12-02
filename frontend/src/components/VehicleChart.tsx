import { BarChart3 } from "lucide-react";
import { useRoadWatch } from "../RoadWatchContext";

const categories = [
  { name: "carro", color: "bg-blue-500" },
  { name: "motocicleta", color: "bg-violet-500" },
  { name: "ônibus", color: "bg-amber-500" },
  { name: "caminhão", color: "bg-emerald-500" },
  { name: "bicicleta", color: "bg-rose-500" },
];

export function VehicleChart() {
  const {
    state: { analysis },
  } = useRoadWatch();

  const total = analysis?.total ?? 0;

  return (
    <div className="rounded-xl border bg-card p-5 shadow-sm">
      <div className="mb-5 flex items-center justify-between">
        <div>
          <h2 className="font-semibold">
            Distribuição de veículos
          </h2>

          <p className="text-xs text-muted-foreground">
            Composição da cena analisada
          </p>
        </div>

        <BarChart3 size={20} />
      </div>

      <div className="space-y-4">
        {categories.map(({ name, color }) => {
          const count = analysis?.counts[name] ?? 0;

          const percentage =
            total > 0 ? (count / total) * 100 : 0;

          return (
            <div key={name}>
              <div className="mb-2 flex justify-between text-xs">
                <span className="capitalize">{name}</span>

                <span className="font-medium">
                  {count} · {percentage.toFixed(1)}%
                </span>
              </div>

              <div className="h-2.5 overflow-hidden rounded-full bg-muted">
                <div
                  className={`h-full rounded-full transition-all duration-500 ${color}`}
                  style={{ width: `${percentage}%` }}
                />
              </div>
            </div>
          );
        })}
      </div>

      {total === 0 && (
        <p className="mt-5 text-center text-xs text-muted-foreground">
          Nenhum veículo contabilizado na zona.
        </p>
      )}
    </div>
  );
}