import type { Line } from "@/types";
const api =
  (process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000") +
  "/api/v1/analysis";
type Access = { job_id: string; token: string };
export type Crossing = {
  event_id: number;
  track_id: number;
  direction: "IN" | "OUT";
  timestamp_seconds: number;
  in_total: number;
  out_total: number;
};
export function atTime(events: Crossing[], time: number) {
  let lo = 0,
    hi = events.length;
  while (lo < hi) {
    const mid = (lo + hi) >>> 1;
    if (events[mid].timestamp_seconds <= time + 0.000001) lo = mid + 1;
    else hi = mid;
  }
  return events[lo - 1];
}
export type Status = {
  events?: Crossing[];
  total_in?: number;
  total_out?: number;
  total_crossings?: number;
  video_duration_seconds?: number;
  status:
    | "queued"
    | "validating"
    | "processing"
    | "encoding"
    | "completed"
    | "failed"
    | "cancelled"
    | "uploading"
    | "downloading"
    | "idle";
  progress: number;
  processed_frames: number;
  total_frames: number;
  processing_time_seconds: number;
  error: string | null;
};
export const idle: Status = {
  status: "idle",
  progress: 0,
  processed_frames: 0,
  total_frames: 0,
  processing_time_seconds: 0,
  error: null,
};

async function check(response: Response) {
  if (!response.ok) {
    if (response.status === 429) {
      const seconds = Number(response.headers.get("Retry-After")) || 5;
      throw Error(`Analysis busy. Try again in ${seconds} seconds.`);
    }
    if (response.status === 503)
      throw Error("Service temporarily unavailable. Please retry.");
    const message = (await response.json().catch(() => null))?.error?.message;
    throw Error(message || "Analysis unavailable. Please retry.");
  }
  return response;
}

export async function analyze(
  file: File,
  line: Line,
  signal: AbortSignal,
  update: (s: Status) => void,
) {
  const body = new FormData();
  body.append("video", file);
  body.append("line", JSON.stringify(line));
  const response = await check(
    await fetch(api, { method: "POST", body, signal }),
  );
  const access: Access = await response.json();
  const base = api + "/" + access.job_id;
  const headers = { Authorization: "Bearer " + access.token };
  try {
    while (true) {
      signal.throwIfAborted();
      const s: Status = await (
        await check(
          await fetch(base + "/status", { headers, signal, cache: "no-store" }),
        )
      ).json();
      update(s);
      if (s.status === "failed" || s.status === "cancelled")
        throw Error(s.error || "Analysis stopped.");
      if (s.status === "completed") {
        update({ ...s, status: "downloading" });
        const result = await check(
          await fetch(base + "/result", { headers, signal }),
        );
        const blob = await result.blob();
        return { blob, status: s };
      }
      await new Promise((resolve) => setTimeout(resolve, 500));
    }
  } finally {
    void fetch(base, { method: "DELETE", headers, keepalive: true }).catch(
      () => {},
    );
  }
}
