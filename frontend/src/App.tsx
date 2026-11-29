import { AppShell } from "./components/AppShell";
import { AppHeader } from "./components/AppHeader";
import { Monitor } from "./components/Monitor";
import { ResultsPanel } from "./components/ResultsPanel";

export default function App() {
  return (
    <AppShell>
      <AppHeader />
      <main className="mx-auto max-w-[1440px] space-y-5 px-4 py-7 sm:px-7">
        <h1 className="text-2xl font-bold">Monitoramento viário</h1>
        <div className="grid items-start gap-5 xl:grid-cols-[minmax(0,1fr)_350px]">
          <Monitor />
          <ResultsPanel />
        </div>
      </main>
    </AppShell>
  );
}
