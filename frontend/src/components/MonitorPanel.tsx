import { CameraControls } from "./CameraControls";
import { useRef } from "react";
import {
  Camera,
  ChevronDown,
  CloudUpload,
  Crosshair,
  Image as ImageIcon,
  LoaderCircle,
  Play,
  RotateCcw,
  ScanLine,
  Video,
} from "lucide-react";
import { Badge } from "./ui/badge";
import { Button } from "./ui/button";
import {
  Card,
  CardAction,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "./ui/card";

import type { CameraItem, Provider } from "../RoadWatchContext";
type Props = {
  file: File | null;
  preview: string;
  isVideo: boolean;
  busy: boolean;
  status: string;
  network: string;
  providers: Provider[];
  cameras: CameraItem[];
  cameraId: string;
  cameraStatus: string;
  cameraPath: string;
  autoRefresh: boolean;
  onFile: (file?: File) => void;
  onProcess: () => void;
  onReset: () => void;
  onNetwork: (value: string) => void;
  onCamera: (value: string) => void;
  onAutoRefresh: (value: boolean) => void;
  canvasRef: React.RefObject<HTMLCanvasElement>;
  showCameraPanel: boolean;
  setShowCameraPanel: (value: (previous: boolean) => boolean) => void;
  onPointerDown: (event: React.PointerEvent<HTMLCanvasElement>) => void;
  onPointerMove: (event: React.PointerEvent<HTMLCanvasElement>) => void;
  onPointerUp: () => void;
  duration: number;
  currentSecond: number;
  onSeek: (second: number) => void;
};
export function MonitorPanel(p: Props) {
  const picker = useRef<HTMLInputElement>(null);
  return (
    <Card>
      <CardHeader>
        <CardTitle>Visualização da via</CardTitle>
        <CardDescription>
          Carregue mídia e selecione a zona de análise.
        </CardDescription>
        <CardAction className="flex flex-wrap gap-2">
          <input
            ref={picker}
            type="file"
            accept="image/jpeg,image/png,image/webp,video/mp4,video/webm"
            className="hidden"
            onChange={(event) => p.onFile(event.target.files?.[0])}
          />
          <Button
            variant="outline"
            disabled={p.busy}
            onClick={() => picker.current?.click()}
          >
            <CloudUpload />
            Enviar mídia
          </Button>
          <Button onClick={p.onProcess} disabled={!p.file || p.busy}>
            <Play />
            Processar
          </Button>
        </CardAction>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <Badge variant="secondary">
            {p.file ? (
              p.isVideo ? (
                <>
                  <Video />
                  Vídeo
                </>
              ) : (
                <>
                  <ImageIcon />
                  Imagem
                </>
              )
            ) : (
              "Sem mídia"
            )}
          </Badge>
          <div className="flex gap-2">
            <Button
              variant="ghost"
              size="sm"
              onClick={() => p.setShowCameraPanel((value) => !value)}
            >
              <Camera />
              Provedores
              <ChevronDown />
            </Button>
            {p.file && (
              <Button variant="ghost" size="sm" onClick={p.onReset}>
                <RotateCcw />
                Redefinir zona
              </Button>
            )}
          </div>
        </div>
        {p.showCameraPanel && (
          <CameraControls
            autoRefresh={p.autoRefresh}
            busy={p.busy}
            cameraId={p.cameraId}
            cameraPath={p.cameraPath}
            cameraStatus={p.cameraStatus}
            cameras={p.cameras}
            network={p.network}
            onAutoRefresh={p.onAutoRefresh}
            onCamera={p.onCamera}
            onNetwork={p.onNetwork}
            providers={p.providers}
          />
        )}
        <div className="relative flex min-h-[360px] items-center justify-center overflow-hidden rounded-lg border bg-muted sm:min-h-[480px]">
          {!p.preview ? (
            <div className="text-center">
              <ScanLine className="mx-auto mb-3" />
              <p className="font-medium">Nenhuma mídia selecionada</p>
              <p className="text-sm text-muted-foreground">
                Envie imagem ou vídeo, ou selecione uma câmera.
              </p>
              <Button
                variant="outline"
                className="mt-3"
                disabled={p.busy}
                onClick={() => picker.current?.click()}
              >
                Selecionar arquivo
              </Button>
            </div>
          ) : (
            <canvas
              ref={p.canvasRef}
              className="max-h-[68vh] max-w-full cursor-crosshair touch-none object-contain"
              onPointerDown={p.onPointerDown}
              onPointerMove={p.onPointerMove}
              onPointerUp={p.onPointerUp}
              onPointerCancel={p.onPointerUp}
              aria-label="Arraste para marcar a zona de análise."
            />
          )}
          {p.busy && p.preview && (
            <div className="absolute inset-0 grid place-items-center bg-background/70">
              <div className="flex items-center gap-2 rounded-lg border bg-background p-3">
                <LoaderCircle className="animate-spin" />
                Processando mídia…
              </div>
            </div>
          )}
        </div>
        <div className="flex items-center gap-2 text-sm text-muted-foreground">
          <Crosshair />
          {p.status}
          {p.isVideo && p.duration > 0 && (
            <input
              type="range"
              min="0"
              max={p.duration - 1}
              value={Math.min(p.currentSecond, p.duration - 1)}
              onChange={(event) => p.onSeek(Number(event.target.value))}
              className="ml-auto w-32"
            />
          )}
        </div>
      </CardContent>
    </Card>
  );
}
