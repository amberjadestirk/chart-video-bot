import { registerRoot, Composition } from "remotion";
import React from "react";
import { ChartCountdown } from "./ChartVideo";
import chartData from "./chart_data.json";

const totalFrames = Math.max(1, chartData.length * (36 + 165));

export const RemotionRoot: React.FC = () =>
  React.createElement(Composition, {
    id: "ChartCountdown",
    component: ChartCountdown,
    durationInFrames: totalFrames,
    fps: 30,
    width: 1920,
    height: 1080,
  });

registerRoot(RemotionRoot);
