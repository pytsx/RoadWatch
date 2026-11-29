import type { ComponentProps } from "react";
import type { MonitorPanel } from "./MonitorPanel";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "./ui/select";

type Props = Pick<
  ComponentProps<typeof MonitorPanel>,
  | "autoRefresh"
  | "busy"
  | "cameraId"
  | "cameraPath"
  | "cameraStatus"
  | "cameras"
  | "network"
  | "onAutoRefresh"
  | "onCamera"
  | "onNetwork"
  | "providers"
>;

export function CameraControls(p: Props) {
  const options = p.providers.flatMap((provider) =>
    Object.entries(provider.groups).map(([id, name]) => ({
      value: `/api/providers/${provider.id}/${id}/cameras`,
      label: `${provider.name} · ${name}`,
    })),
  );
  return (
    <div className="grid gap-3 rounded-lg border bg-muted/50 p-4 md:grid-cols-[1fr_1fr]">
      <label className="space-y-2 text-xs">
        Rede e região
        <Select
          disabled={p.busy}
          value={p.network || null}
          onValueChange={(value) => p.onNetwork(value ?? "")}
        >
          <SelectTrigger className="w-full">
            <SelectValue>
              {options.find((option) => option.value === p.network)?.label ??
                "Selecionar região"}
            </SelectValue>
          </SelectTrigger>
          <SelectContent>
            {options.map((option) => (
              <SelectItem key={option.value} value={option.value}>
                {option.label}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
      </label>
      <label className="space-y-2 text-xs">
        Câmera
        <Select
          value={p.cameraId || null}
          onValueChange={(value) => p.onCamera(value ?? "")}
          disabled={p.busy || !p.cameras.length}
        >
          <SelectTrigger className="w-full">
            <SelectValue>
              {p.cameras.find((camera) => camera.id === p.cameraId)?.name ??
                "Selecionar câmera"}
            </SelectValue>
          </SelectTrigger>
          <SelectContent>
            {p.cameras.map((camera) => (
              <SelectItem key={camera.id} value={camera.id}>
                {camera.name}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
      </label>
      <div className="flex items-center justify-between gap-3 md:col-span-2">
        <label className="flex items-center gap-2 text-xs">
          <input
            type="checkbox"
            checked={p.autoRefresh}
            onChange={(event) => p.onAutoRefresh(event.target.checked)}
            disabled={!p.cameraPath}
          />
          Atualizar a cada minuto
        </label>
        <span className="text-xs text-muted-foreground">
          {p.cameraStatus || "Câmeras públicas Caltrans"}
        </span>
      </div>
    </div>
  );
}
