import { useState } from "react";
import { AlertTriangle, CarFront, Check, Gauge, Wifi } from "lucide-react";
import { Button } from "./ui/button";
import {
  Card,
  CardAction,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "./ui/card";
import { useRoadWatch } from "../RoadWatchContext";
export function ResultsPanel() {
  const {
    state: { analysis, limit, confidence },
    update,
  } = useRoadWatch();
  const [showSettings, setShowSettings] = useState(false);
  const onLimit = (limit: number) => update({ limit });
  const onConfidence = (confidence: number) => update({ confidence });
  const count =
    analysis?.objects.filter((item) => item.inside_zone).length ?? 0;
  const classes = analysis?.counts ?? {
    bicicleta: 0,
    carro: 0,
    motocicleta: 0,
    ônibus: 0,
    caminhão: 0,
  };
  return (
    <div className="space-y-5">
      <Card>
        <CardHeader>
          <CardTitle>Veículos na zona</CardTitle>
          <CardDescription>Resultado da análise atual</CardDescription>
          <CardAction>
            <CarFront size={16} />
          </CardAction>
        </CardHeader>
        <CardContent>
          <div className="flex items-end gap-2">
            <span className="text-5xl font-bold">{analysis?.total ?? "—"}</span>
            <span className="text-xs text-muted-foreground">
              {analysis
                ? count === 1
                  ? "veículo detectado"
                  : "veículos detectados"
                : "aguardando análise"}
            </span>
          </div>
          <div className="mt-4 flex items-center gap-2 rounded-lg bg-muted p-3 text-xs">
            {analysis?.alert ? <AlertTriangle /> : <Check />}
            {analysis
              ? analysis.alert
                ? "Limite de alerta atingido"
                : "Abaixo do limite configurado"
              : "Processe uma cena para ver o resultado"}
          </div>
          <div className="mt-4 space-y-2">
            {Object.entries(classes).map(([name, value]) => (
              <div key={name} className="flex justify-between text-xs">
                <span className="capitalize text-muted-foreground">{name}</span>
                <span>{value}</span>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
      <Card>
        <CardHeader>
          <CardTitle>Parâmetros</CardTitle>
          <CardDescription>Configure a análise da zona.</CardDescription>
          <CardAction>
            <Button
              variant="ghost"
              size="icon"
              aria-label="Mostrar parâmetros"
              onClick={() => setShowSettings((value) => !value)}
            >
              <Gauge />
            </Button>
          </CardAction>
        </CardHeader>
        {showSettings && (
          <CardContent className="space-y-4">
            <label className="block space-y-2 text-xs">
              Limite de alerta
              <div className="flex gap-3">
                <input
                  type="range"
                  min="1"
                  max="20"
                  value={limit}
                  onChange={(event) => onLimit(Number(event.target.value))}
                  className="w-full"
                />
                <span>{limit}</span>
              </div>
            </label>
            <label className="block space-y-2 text-xs">
              Confiança mínima
              <div className="flex gap-3">
                <input
                  type="range"
                  min="10"
                  max="90"
                  step="5"
                  value={confidence}
                  onChange={(event) => onConfidence(Number(event.target.value))}
                  className="w-full"
                />
                <span>{confidence}%</span>
              </div>
            </label>
          </CardContent>
        )}
      </Card>
      <div className="flex gap-2 rounded-lg border bg-muted p-3 text-xs text-muted-foreground">
        <Wifi size={16} />
        <p>
          As imagens Caltrans são capturas estáticas, atualizadas conforme a
          frequência de cada câmera.
        </p>
      </div>
    </div>
  );
}
