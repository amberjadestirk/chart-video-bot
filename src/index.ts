import { registerRoot, Composition } from "remotion";
import React from "react";
import { ChartCountdown } from "./ChartVideo";
import chartData from "./chart_data.json";

const totalFrames = chartData.length * (36 + 165);

export const RemotionRoot: React.FC = () => (
  <Composition
    id="ChartCountdown"
    component={ChartCountdown}
    durationInFrames={Math.max(1, totalFrames)}
    fps={30}
    width={1920}
    height={1080}
  />
);

registerRoot(RemotionRoot);
