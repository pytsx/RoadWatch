import { saveHistory } from "../lib/history";
import { useCallback, useEffect, useRef, useState } from "react";
import {
  FULL,
  useRoadWatch,
  type Analysis,
  type Zone,
} from "../RoadWatchContext";
import { captureFrame, drawScene } from "../lib/scene";
import { MonitorPanel } from "./MonitorPanel";

export function Monitor() {
  const { state, update } = useRoadWatch();
  const {
    file,
    preview,
    isVideo,
    duration,
    currentSecond,
    zone,
    analysis,
    busy,
    status,
    limit,
    confidence,
    providers,
    network,
    cameras,
    cameraId,
    cameraStatus,
    cameraPath,
    autoRefresh,
  } = state;
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [readyImage, setReadyImage] = useState("");
  const processedImage = useRef("");
  const imageRef = useRef<HTMLImageElement | null>(null);
  const videoRef = useRef<HTMLVideoElement | null>(null);
  const sourceRef = useRef<CanvasImageSource | null>(null);
  const pointerStart = useRef<[number, number] | null>(null);
  const objectUrl = useRef<string | null>(null);
  const [dragZone, setDragZone] = useState<Zone | null>(null);
  const [showCameraPanel, setShowCameraPanel] = useState(false);

  useEffect(() => {
    fetch("/api/health")
      .then((r) => r.json())
      .then((d) =>
        update({
          health: d.model_ready ? "Modelo carregado" : "Modelo indisponível",
        }),
      )
      .catch(() => update({ health: "API indisponível" }));
    fetch("/api/providers")
      .then((r) => r.json())
      .then((value) => update({ providers: value }))
      .catch(() => {});
  }, []);

  useEffect(() => {
    if (!network) {
      update({ cameras: [] });
      update({ cameraId: "" });
      return;
    }
    const controller = new AbortController();
    update({ cameraStatus: "Buscando câmeras…" });
    update({ cameras: [] });
    update({ cameraId: "" });
    fetch(network, { signal: controller.signal })
      .then(async (response) => {
        if (!response.ok)
          throw new Error("Não foi possível carregar as câmeras.");
        const items = await response.json();
        update({ cameras: items });
        update({ cameraId: items[0]?.id ?? "" });
        update({
          cameraStatus: items.length
            ? ""
            : "Nenhuma câmera disponível nesta região.",
        });
      })
      .catch((error) => {
        if (error.name !== "AbortError")
          update({ cameraStatus: error.message });
      });
    return () => controller.abort();
  }, [network]);

  const draw = useCallback(() => {
    const canvas = canvasRef.current;
    const source = sourceRef.current;
    if (!canvas || !source) return;
    drawScene(canvas, source, dragZone ?? zone, analysis?.objects ?? []);
  }, [analysis, dragZone, zone]);
  useEffect(() => {
    draw();
  }, [draw, preview]);

  const installFile = useCallback(
    (nextFile: File, keepZone = false, path = "") => {
      setReadyImage("");
      imageRef.current = null;
      sourceRef.current = null;
      if (objectUrl.current) URL.revokeObjectURL(objectUrl.current);
      const url = URL.createObjectURL(nextFile);
      objectUrl.current = url;
      const video =
        nextFile.type.startsWith("video/") ||
        /\.(mp4|webm)$/i.test(nextFile.name);
      update({
        file: nextFile,
        preview: url,
        isVideo: video,
        analysis: null,
        cameraPath: path,
      });
      if (!keepZone) update({ zone: FULL });
      if (video) {
        const element = document.createElement("video");
        element.preload = "metadata";
        element.muted = true;
        element.src = url;
        element.onloadedmetadata = () => {
          update({ duration: Math.min(30, Math.floor(element.duration)) });
          element.currentTime = 0;
        };
        element.onseeked = () => {
          videoRef.current = element;
          sourceRef.current = element;
          update({ currentSecond: element.currentTime });
          draw();
        };
        videoRef.current = element;
      } else {
        const element = new Image();
        element.onload = () => {
          if (objectUrl.current !== url) return;
          imageRef.current = element;
          sourceRef.current = element;
          const scale = Math.min(
            1,
            1920 / Math.max(element.naturalWidth, element.naturalHeight),
          );
          const canvas = canvasRef.current;
          if (canvas) {
            canvas.width = Math.max(
              1,
              Math.round(element.naturalWidth * scale),
            );
            canvas.height = Math.max(
              1,
              Math.round(element.naturalHeight * scale),
            );
          }
          update({ duration: 0 });
          setReadyImage(url);
          draw();
        };
        element.onerror = () => {
          if (objectUrl.current === url)
            update({ status: "Não foi possível abrir a imagem." });
        };
        element.src = url;
      }
      update({ status: "Arraste na imagem para marcar a zona de contagem." });
    },
    [draw],
  );

  const chooseFile = (next?: File) => {
    if (next) {
      update({ autoRefresh: false, cameraId: "" });
      installFile(next);
    }
  };

  const loadSnapshot = async (signal: AbortSignal) => {
    if (!network || !cameraId || busy) return;
    const path = `${network}/${encodeURIComponent(cameraId)}/snapshot`;
    update({ cameraStatus: "Carregando imagem atual…" });
    update({ busy: true });
    try {
      const response = await fetch(path, {
        signal: AbortSignal.any([signal, AbortSignal.timeout(35000)]),
      });
      if (!response.ok) {
        const body = await response.json();
        throw new Error(body.detail ?? "Imagem indisponível.");
      }
      const blob = await response.blob();
      if (signal.aborted) return;
      installFile(
        new File([blob], "camera.jpg", { type: "image/jpeg" }),
        path === cameraPath,
        path,
      );
      update({
        cameraStatus: `Imagem atualizada às ${new Date().toLocaleTimeString()}`,
      });
    } catch (error) {
      if (signal.aborted) return;
      update({
        cameraStatus:
          error instanceof Error ? error.message : "Falha ao carregar imagem.",
      });
    } finally {
      update({ busy: false });
    }
  };

  const snapshotRequest = useRef(loadSnapshot);
  useEffect(() => {
    snapshotRequest.current = loadSnapshot;
  });
  useEffect(() => {
    if (!network || !cameraId) return;
    const controller = new AbortController();
    void snapshotRequest.current(controller.signal);
    return () => controller.abort();
  }, [network, cameraId]);

  useEffect(() => {
    if (!autoRefresh || !cameraPath || !cameraId) return;
    const controller = new AbortController();
    const timer = window.setInterval(() => {
      if (!document.hidden) void snapshotRequest.current(controller.signal);
    }, 60000);
    return () => {
      window.clearInterval(timer);
      controller.abort();
    };
  }, [autoRefresh, cameraPath, cameraId]);

  const coords = (event: React.PointerEvent<HTMLCanvasElement>) => {
    const rect = event.currentTarget.getBoundingClientRect();
    return [
      Math.min(1, Math.max(0, (event.clientX - rect.left) / rect.width)),
      Math.min(1, Math.max(0, (event.clientY - rect.top) / rect.height)),
    ] as [number, number];
  };
  const pointerDown = (event: React.PointerEvent<HTMLCanvasElement>) => {
    pointerStart.current = coords(event);
    event.currentTarget.setPointerCapture(event.pointerId);
  };
  const pointerMove = (event: React.PointerEvent<HTMLCanvasElement>) => {
    if (!pointerStart.current) return;
    const [x, y] = coords(event),
      [sx, sy] = pointerStart.current;
    setDragZone([
      Math.min(x, sx),
      Math.min(y, sy),
      Math.max(x, sx),
      Math.max(y, sy),
    ]);
  };
  const pointerUp = () => {
    if (
      !dragZone ||
      dragZone[2] - dragZone[0] < 0.01 ||
      dragZone[3] - dragZone[1] < 0.01
    ) {
      setDragZone(null);
      pointerStart.current = null;
      return;
    }
    update({ zone: dragZone });
    setDragZone(null);
    pointerStart.current = null;
    update({ analysis: null });
    update({ status: "Zona definida. Execute a análise." });
  };

  const analyze = useCallback(
    async (second?: number) => {
      if (!file) return null;
      const source = isVideo ? videoRef.current : imageRef.current;
      if (!source) return null;
      if (
        source instanceof HTMLVideoElement &&
        second !== undefined &&
        source.currentTime !== second
      ) {
        await new Promise<void>((resolve) => {
          const v = videoRef.current!;
          const done = () => resolve();
          v.addEventListener("seeked", done, { once: true });
          v.currentTime = second;
        });
      }
      const blob = await captureFrame(source);
      const data = new FormData();
      data.append("file", blob, "frame.jpg");
      const params = new URLSearchParams({
        left: String(zone[0]),
        top: String(zone[1]),
        right: String(zone[2]),
        bottom: String(zone[3]),
        limit: String(limit),
        confidence: String(confidence / 100),
      });
      const response = await fetch(`/api/analyze?${params}`, {
        method: "POST",
        body: data,
        signal: AbortSignal.timeout(60000),
      });
      const result = await response.json();
      if (!response.ok) throw new Error(result.detail ?? "Falha na análise.");
      return result as Analysis;
    },
    [file, isVideo, zone, limit, confidence],
  );

  const process = async () => {
    if (!file || busy || (!isVideo && !imageRef.current)) return;

    update({ busy: true });
    update({ analysis: null });

    try {
      if (isVideo) {
        let peak = 0;
        let alerts = 0;
        let peakResult: Analysis | null = null;

        const frames = Math.max(
          1,
          Math.min(30, duration || 1)
        );

        for (let second = 0; second < frames; second++) {
          update({
            status: `Analisando quadro ${second + 1} de ${frames}…`,
          });

          const result = await analyze(second);

          if (result) {
            update({ analysis: result });

            if (!peakResult || result.total > peak) {
              peakResult = result;
              peak = result.total;
            }

            alerts += Number(result.alert);
          }
        }

        if (peakResult) {
          saveHistory(peakResult, "Vídeo", alerts > 0);
        }

        update({
          status: `Pico de ${peak} veículos na zona · ${alerts} quadros em alerta.`,
        });

      } else {
        update({ status: "Analisando imagem…" });

        const result = await analyze();

        if (result) {
          update({ analysis: result });

          saveHistory(
            result,
            cameraPath ? "Câmera" : "Imagem"
          );

          update({
            status:
              "Imagem processada. Caixas amarelas estão na zona selecionada.",
          });
        }
      }

    } catch (error) {
      update({
        status:
          error instanceof Error
            ? error.message
            : "Falha na análise.",
      });

    } finally {
      update({ busy: false });
    }
  };

  useEffect(() => {
    if (
      busy ||
      !readyImage ||
      readyImage !== preview ||
      processedImage.current === readyImage
    )
      return;
    processedImage.current = readyImage;
    void process();
  });

  const resetZone = () => {
    update({
      zone: FULL,
      analysis: null,
      status: "Zona redefinida para a cena inteira.",
    });
  };

  return (
    <MonitorPanel
      file={file}
      preview={preview}
      isVideo={isVideo}
      busy={busy}
      status={status}
      network={network}
      providers={providers}
      cameras={cameras}
      cameraId={cameraId}
      cameraStatus={cameraStatus}
      cameraPath={cameraPath}
      autoRefresh={autoRefresh}
      onFile={chooseFile}
      onProcess={process}
      onReset={resetZone}
      onNetwork={(value) =>
        update({ network: value, cameraId: "", cameras: [] })
      }
      onCamera={(value) => update({ cameraId: value })}
      onAutoRefresh={(value) => update({ autoRefresh: value })}
      canvasRef={canvasRef}
      showCameraPanel={showCameraPanel}
      setShowCameraPanel={setShowCameraPanel}
      onPointerDown={pointerDown}
      onPointerMove={pointerMove}
      onPointerUp={pointerUp}
      duration={duration}
      currentSecond={currentSecond}
      onSeek={(second) => {
        if (videoRef.current) videoRef.current.currentTime = second;
      }}
    />
  );
}
