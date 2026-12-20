import { ArrowDownLeft, ArrowUpRight, Activity, Timer } from "lucide-react";
import { atTime, type Status } from "@/services/analysis";
export function Results({
  state,
  time,
  seek,
}: {
  state: Status;
  time: number;
  seek: (t: number) => void;
}) {
  const events = state.status === "completed" ? (state.events ?? []) : [];
  const now = atTime(events, time),
    last = events.at(-1);
  return (
    <>
      <section className="panel results" aria-label="Analysis results">
        {[true, false].map((enter) => (
          <div
            key={String(enter)}
            className={
              "flex items-center gap-4 " +
              (enter ? "text-emerald-400" : "text-rose-400")
            }
          >
            <span className="badge">
              {enter ? <ArrowDownLeft /> : <ArrowUpRight />}
            </span>
            <div>
              <strong>Playback {enter ? "IN" : "OUT"}</strong>
              <p>Final {(enter ? last?.in_total : last?.out_total) ?? 0}</p>
              <div className="text-3xl font-semibold mt-1">
                {(enter ? now?.in_total : now?.out_total) ?? 0}
              </div>
            </div>
          </div>
        ))}
        <div className="space-y-3">
          <h3>
            <Activity />
            Processing status
          </h3>
          <div className="flex justify-between text-sm">
            <span role="status" className="capitalize">
              {state.status}
            </span>
            <span>{state.progress}%</span>
          </div>
          <progress
            aria-label="Analysis progress"
            value={state.progress}
            max={100}
          />
        </div>
        <div className="space-y-3">
          <h3>
            <Timer />
            Processing time
          </h3>
          <b className="text-xl">
            {state.processing_time_seconds.toFixed(1)} s
          </b>
          <p>
            {state.processed_frames} / {state.total_frames} frames
          </p>
        </div>
      </section>
      {state.status === "completed" && (
        <details className="panel mt-4">
          <summary className="cursor-pointer">
            Total crossings {events.length} · Playback {now?.event_id ?? 0} ·
            Event log
          </summary>
          <div className="max-h-56 overflow-auto mt-3 text-sm tabular-nums">
            <div className="grid grid-cols-6">
              <span>#</span>
              <span>Time</span>
              <span>ID</span>
              <span>Way</span>
              <span>IN</span>
              <span>OUT</span>
            </div>
            {events.map((e) => (
              <button
                key={e.event_id}
                className="grid grid-cols-6 text-left w-full hover:bg-slate-800 py-2"
                onClick={() => seek(Math.max(0, e.timestamp_seconds - 0.35))}
              >
                <span>{e.event_id}</span>
                <span>{e.timestamp_seconds.toFixed(2)}s</span>
                <span>{e.track_id}</span>
                <span
                  className={
                    e.direction === "IN" ? "text-emerald-400" : "text-rose-400"
                  }
                >
                  {e.direction}
                </span>
                <span>{e.in_total}</span>
                <span>{e.out_total}</span>
              </button>
            ))}
          </div>
        </details>
      )}
    </>
  );
}
