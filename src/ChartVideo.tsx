import React from "react";
import {
  AbsoluteFill,
  Img,
  interpolate,
  Sequence,
  staticFile,
  useCurrentFrame,
  Video,
} from "remotion";
import chartData from "./chart_data.json";

type SongItem = (typeof chartData)[number];

const TRANSITION_FRAMES = 36;
const SONG_FRAMES = 165;

const TransitionScreen: React.FC<{ rank: number }> = ({ rank }) => {
  const frame = useCurrentFrame();
  const wipeX = interpolate(
    frame,
    Array.of(0, 10, 26, 36),
    Array.of(-100, 0, 0, -100),
    { extrapolateRight: "clamp" }
  );
  const solidX = interpolate(frame, Array.of(0, 36), Array.of(40, -20));
  const outlineX = interpolate(frame, Array.of(0, 36), Array.of(-40, 20));

  return (
    <AbsoluteFill
      style={{
        backgroundColor: "#111318",
        overflow: "hidden",
        fontFamily: "sans-serif",
      }}
    >
      <div
        style={{
          position: "absolute",
          top: "32%",
          left: "34%",
          fontSize: 220,
          fontWeight: 900,
          color: "transparent",
          WebkitTextStroke: "2px #265D66",
          transform: "translateX(" + outlineX + "px)",
        }}
      >
        #{rank}
      </div>
      <div
        style={{
          position: "absolute",
          top: "32%",
          left: "42%",
          fontSize: 220,
          fontWeight: 900,
          color: "#3597A6",
          transform: "translateX(" + solidX + "px)",
        }}
      >
        #{rank}
      </div>
      <div
        style={{
          position: "absolute",
          inset: 0,
          backgroundColor: "#3597A6",
          clipPath: "polygon(0 0, 28% 0, 18% 100%, 0% 100%)",
          transform: "translateX(" + wipeX + "%)",
        }}
      />
    </AbsoluteFill>
  );
};

const SongCard: React.FC<{ song: SongItem }> = ({ song }) => {
  const frame = useCurrentFrame();
  const volume = interpolate(
    frame,
    Array.of(0, 9, SONG_FRAMES - 12, SONG_FRAMES),
    Array.of(0, 1, 1, 0),
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );

  const stats = Array.of(
    { label: "LAST WEEK", val: song.last_week },
    { label: "PEAK", val: song.peak },
    { label: "WEEKS", val: song.weeks }
  );

  return (
    <AbsoluteFill
      style={{
        backgroundColor: "#0B0D12",
        color: "white",
        fontFamily: "Arial, sans-serif",
      }}
    >
      {song.clip ? (
        <Video
          src={staticFile(song.clip)}
          volume={volume}
          style={{ width: "100%", height: "100%", objectFit: "cover" }}
        />
      ) : (
        song.cover && (
          <Img
            src={song.cover}
            style={{
              width: "100%",
              height: "100%",
              objectFit: "cover",
              filter: "blur(35px) brightness(0.45)",
              transform: "scale(1.1)",
            }}
          />
        )
      )}

      <AbsoluteFill
        style={{
          background:
            "linear-gradient(180deg, rgba(0,0,0,0.55) 0%, rgba(0,0,0,0.1) 40%, rgba(0,0,0,0.92) 100%)",
        }}
      />

      <div
        style={{
          position: "absolute",
          top: 32,
          left: 48,
          right: 48,
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
        }}
      >
        <div style={{ fontSize: 26, fontWeight: 900, letterSpacing: 1 }}>
          {song.chart_name}
        </div>
        <div style={{ fontSize: 20, fontWeight: 700, opacity: 0.85 }}>
          {song.progress} | NEXT: {song.next_rank}
        </div>
      </div>

      <div
        style={{
          position: "absolute",
          bottom: 150,
          left: 48,
          display: "flex",
          alignItems: "center",
          gap: 28,
        }}
      >
        <div style={{ fontSize: 165, fontWeight: 900, lineHeight: 0.9 }}>
          {song.rank}
        </div>
        {song.cover && (
          <Img
            src={song.cover}
            style={{
              width: 145,
              height: 145,
              borderRadius: 8,
              boxShadow: "0 10px 30px rgba(0,0,0,0.6)",
            }}
          />
        )}
        <div>
          <div
            style={{
              fontSize: 56,
              fontWeight: 900,
              textTransform: "uppercase",
              lineHeight: 1.05,
            }}
          >
            {song.title}
          </div>
          <div
            style={{
              fontSize: 32,
              fontWeight: 600,
              opacity: 0.9,
              marginTop: 6,
            }}
          >
            {song.artist}
          </div>
          <div style={{ fontSize: 18, opacity: 0.65, marginTop: 4 }}>
            {song.album}
          </div>
        </div>
      </div>

      <div
        style={{
          position: "absolute",
          bottom: 36,
          left: 48,
          display: "flex",
          gap: 14,
        }}
      >
        {stats.map((st) => (
          <div
            key={st.label}
            style={{
              width: 115,
              padding: "10px 0",
              backgroundColor: "rgba(25, 28, 36, 0.85)",
              borderRadius: 6,
              textAlign: "center",
              border: "1px solid rgba(255,255,255,0.1)",
            }}
          >
            <div style={{ fontSize: 34, fontWeight: 900 }}>{st.val}</div>
            <div
              style={{
                fontSize: 11,
                letterSpacing: 1,
                opacity: 0.6,
                marginTop: 2,
              }}
            >
              {st.label}
            </div>
          </div>
        ))}
      </div>
    </AbsoluteFill>
  );
};

export const ChartCountdown: React.FC = () => {
  const blockLength = TRANSITION_FRAMES + SONG_FRAMES;
  return (
    <AbsoluteFill>
      {chartData.map((song, idx) => {
        const startFrame = idx * blockLength;
        return (
          <React.Fragment key={song.rank}>
            <Sequence from={startFrame} durationInFrames={TRANSITION_FRAMES}>
              <TransitionScreen rank={song.rank} />
            </Sequence>
            <Sequence
              from={startFrame + TRANSITION_FRAMES}
              durationInFrames={SONG_FRAMES}
            >
              <SongCard song={song} />
            </Sequence>
          </React.Fragment>
        );
      })}
    </AbsoluteFill>
  );
};
