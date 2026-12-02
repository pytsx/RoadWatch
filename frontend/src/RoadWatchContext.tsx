import {
  createContext,
  useContext,
  useReducer,
  type Dispatch,
  type ReactNode,
} from "react";
import { produce } from "immer";

export type CameraItem = { id: string; name: string };
export type Provider = {
  id: string;
  name: string;
  groups: Record<string, string>;
};
export type Detection = {
  label: string;
  confidence: number;
  box: [number, number, number, number];
  inside_zone: boolean;
};
export type Analysis = {
  objects: Detection[];
  counts: Record<string, number>;
  total: number;
  alert: boolean;
  inference_time_ms?: number;
  image_width?: number;
  image_height?: number;
  confidence_threshold?: number;
  alert_limit?: number;
};
export type Zone = [number, number, number, number];
export const FULL: Zone = [0, 0, 1, 1];

type State = {
  file: File | null;
  preview: string;
  isVideo: boolean;
  duration: number;
  currentSecond: number;
  zone: Zone;
  analysis: Analysis | null;
  health: string;
  busy: boolean;
  status: string;
  limit: number;
  confidence: number;
  providers: Provider[];
  network: string;
  cameras: CameraItem[];
  cameraId: string;
  cameraStatus: string;
  cameraPath: string;
  autoRefresh: boolean;
};

const initialState: State = {
  file: null,
  preview: "",
  isVideo: false,
  duration: 0,
  currentSecond: 0,
  zone: FULL,
  analysis: null,
  health: "Verificando modelo",
  busy: false,
  status: "Selecione uma imagem, vídeo ou câmera para começar.",
  limit: 5,
  confidence: 35,
  providers: [],
  network: "",
  cameras: [],
  cameraId: "",
  cameraStatus: "",
  cameraPath: "",
  autoRefresh: false,
};

type Update = Partial<State>;

function reducer(state: State, changes: Update): State {
  return produce(state, (draft) => {
    Object.assign(draft, changes);
  });
}

const RoadWatchContext = createContext<{
  state: State;
  update: Dispatch<Update>;
} | null>(null);

export function RoadWatchProvider({ children }: { children: ReactNode }) {
  const [state, update] = useReducer(reducer, initialState);
  return (
    <RoadWatchContext.Provider value={{ state, update }}>
      {children}
    </RoadWatchContext.Provider>
  );
}

export function useRoadWatch() {
  const context = useContext(RoadWatchContext);
  if (!context) throw new Error("useRoadWatch exige RoadWatchProvider.");
  return context;
}
