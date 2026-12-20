import { useEffect } from "react";
import { useRef, useState } from "react";
import { Play, Pause } from "lucide-react";
import type { Clip, Line, Point } from "@/types";
type Target = "start" | "end" | "line";
const clamp = (v: number, min = 0, max = 1) => Math.max(min, Math.min(max, v));
export function move(line: Line, target: Target, dx: number, dy: number) {
  const { start: a, end: b } = line;
  if (target === "line") {
    dx = clamp(dx, -Math.min(a.x, b.x), 1 - Math.max(a.x, b.x));
    dy = clamp(dy, -Math.min(a.y, b.y), 1 - Math.max(a.y, b.y));
    const shift = (p: Point) => ({ x: clamp(p.x + dx), y: clamp(p.y + dy) });
    return { ...line, start: shift(a), end: shift(b) };
  }
  const p = line[target],
    other = target === "start" ? b : a;
  const x = clamp(p.x + dx),
    y = clamp(p.y + dy);
  return Math.hypot(x - other.x, y - other.y) < 0.055
    ? line
    : { ...line, [target]: { x, y } };
}
export default function Preview({
  clip,
  line,
  set,
  fail,
  processed = false,
  clock,
  startAt,
}: {
  clip: Clip;
  line: Line;
  set: (l: Line) => void;
  fail: () => void;
  processed?: boolean;
  clock: (t: number) => void;
  startAt: number;
}) {
  const video = useRef<HTMLVideoElement>(null),
    drag = useRef<{
      line: Line;
      target: Target;
      x: number;
      y: number;
      id: number;
    } | null>(null);
  const [playing, play] = useState(false),
    [time, seek] = useState(0);
  useEffect(() => {
    const v = video.current!;
    let id: number;
    function tick() {
      clock(v.currentTime);
      id = requestAnimationFrame(tick);
    }
    id = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(id);
  }, [clock]);
  const { start: a, end: b } = line;
  // Compute the normal in video pixels so it stays perpendicular on non-square clips.
  const angle =
    Math.atan2((b.y - a.y) * clip.height, (b.x - a.x) * clip.width) +
    ((line.entry === "left" ? -1 : 1) * Math.PI) / 2;
  function events(target: Target) {
    return {
      onPointerDown(e: React.PointerEvent) {
        if (!e.isPrimary) return;
        e.currentTarget.setPointerCapture(e.pointerId);
        drag.current = {
          target,
          line,
          x: e.clientX,
          y: e.clientY,
          id: e.pointerId,
        };
      },
      onKeyDown(e: React.KeyboardEvent) {
        const delta: Record<string, number[]> = {
          ArrowUp: [0, -1],
          ArrowDown: [0, 1],
          ArrowLeft: [-1, 0],
          ArrowRight: [1, 0],
        };
        if (delta[e.key]) {
          e.preventDefault();
          const [x, y] = delta[e.key];
          set(move(line, target, x * 0.01, y * 0.01));
        }
      },
    };
  }
  return (
    <div className="flex flex-col h-full">
      <div className="flex-1 flex items-center justify-center bg-black rounded-lg overflow-hidden">
        <div
          className="relative touch-none select-none"
          style={{
            width: "100%",
            maxWidth: (420 * clip.width) / clip.height,
            aspectRatio: clip.width + "/" + clip.height,
          }}
          onLostPointerCapture={() => (drag.current = null)}
          onPointerMove={(e) => {
            const d = drag.current;
            if (!d || d.id !== e.pointerId) return;
            const r = e.currentTarget.getBoundingClientRect();
            set(
              move(
                d.line,
                d.target,
                (e.clientX - d.x) / r.width,
                (e.clientY - d.y) / r.height,
              ),
            );
          }}
        >
          <video
            className="absolute size-full"
            ref={video}
            src={clip.url}
            muted
            playsInline
            onError={fail}
            onPlay={() => play(true)}
            onPause={() => play(false)}
            onLoadedMetadata={(e) => {
              e.currentTarget.currentTime = startAt;
            }}
            onSeeked={(e) => clock(e.currentTarget.currentTime)}
            onTimeUpdate={(e) => {
              seek(e.currentTarget.currentTime);
              clock(e.currentTarget.currentTime);
            }}
          />
          {!processed && (
            <>
              <svg className="absolute inset-0 size-full overflow-visible">
                {[6, 3, 26].map((width, i) => (
                  <line
                    key={width}
                    x1={a.x * 100 + "%"}
                    y1={a.y * 100 + "%"}
                    x2={b.x * 100 + "%"}
                    y2={b.y * 100 + "%"}
                    stroke={["#00162e", "#35dbff", "transparent"][i]}
                    strokeWidth={width}
                    {...(i === 2
                      ? {
                          ...events("line"),
                          role: "button",
                          tabIndex: 0,
                          "aria-label": "Move line",
                          className: "cursor-move",
                        }
                      : {})}
                  />
                ))}
              </svg>
              {(["start", "end"] as const).map((k) => (
                <button
                  key={k}
                  aria-label={"Move " + k}
                  {...events(k)}
                  style={{
                    left: line[k].x * 100 + "%",
                    top: line[k].y * 100 + "%",
                  }}
                  className="absolute size-9 -translate-1/2 cursor-grab grid place-items-center"
                >
                  <span className="size-4 rounded-full bg-cyan-400 border-2 border-white shadow" />
                </button>
              ))}
              {[1, -1].map((i) => (
                <span
                  key={i}
                  className={
                    "absolute pointer-events-none -translate-1/2 text-xs font-bold px-1 rounded bg-black/85 " +
                    (i === 1 ? "text-emerald-300" : "text-red-300")
                  }
                  style={{
                    left:
                      "clamp(18px, calc(" +
                      (a.x + b.x) * 50 +
                      "% + " +
                      i * 42 * Math.cos(angle) +
                      "px), 100% - 18px)",
                    top:
                      "clamp(10px, calc(" +
                      (a.y + b.y) * 50 +
                      "% + " +
                      i * 42 * Math.sin(angle) +
                      "px), 100% - 10px)",
                  }}
                >
                  {i === 1 ? "IN" : "OUT"}
                </span>
              ))}
              <span
                className="absolute pointer-events-none -translate-1/2 bg-black/90 rounded-full text-xl px-1 text-emerald-300"
                style={{
                  left: (a.x + b.x) * 50 + "%",
                  top: (a.y + b.y) * 50 + "%",
                  transform: "rotate(" + angle + "rad)",
                }}
              >
                →
              </span>
            </>
          )}
        </div>
      </div>
      <div className="flex gap-3 items-center pt-3">
        <button
          aria-label={playing ? "Pause" : "Play"}
          onClick={() => {
            const v = video.current!;
            if (v.paused) v.play().catch(fail);
            else v.pause();
          }}
        >
          {playing ? <Pause /> : <Play />}
        </button>
        <input
          className="flex-1 min-w-0"
          aria-label="Seek"
          type="range"
          min={0}
          max={clip.duration}
          step=".01"
          value={time}
          onChange={(e) => {
            video.current!.currentTime = e.target.valueAsNumber;
            seek(e.target.valueAsNumber);
          }}
        />
        {time.toFixed(1)} / {clip.duration.toFixed(1)}s
      </div>
    </div>
  );
}
