import { useRoadWatch } from "../RoadWatchContext";
import { Activity, CircleHelp } from "lucide-react";
import { Button } from "./ui/button";
export function AppHeader() {
  const {
    state: { health },
  } = useRoadWatch();
  return (
    <header className="sticky top-0 z-20 border-b bg-background/90 backdrop-blur-xl">
      <div className="mx-auto flex h-[68px] max-w-[1440px] items-center justify-between px-4 sm:px-7">
        <a href="#" className="flex items-center gap-3 no-underline">
          <span className="grid size-10 place-items-center rounded-xl bg-muted">
            <Activity size={21} />
          </span>
          <span>
            <span className="block text-[17px] font-bold">RoadWatch</span>
            <span className="block text-[11px] text-muted-foreground">
              Monitoramento viário
            </span>
          </span>
        </a>
        <div className="flex items-center gap-2">
          <span
            className={`size-2 rounded-full ${health === "Modelo carregado" ? "bg-emerald-500" : "bg-amber-500"}`}
          />
          <span className="hidden text-xs text-muted-foreground sm:inline">
            {health}
          </span>
          <Button variant="ghost" size="icon" aria-label="Ajuda">
            <CircleHelp />
          </Button>
        </div>
      </div>
    </header>
  );
}
