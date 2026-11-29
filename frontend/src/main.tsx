import React from "react";
import ReactDOM from "react-dom/client";
import { RoadWatchProvider } from "./RoadWatchContext";
import App from "./App";
import "./index.css";

ReactDOM.createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <RoadWatchProvider>
      <App />
    </RoadWatchProvider>
  </React.StrictMode>,
);
