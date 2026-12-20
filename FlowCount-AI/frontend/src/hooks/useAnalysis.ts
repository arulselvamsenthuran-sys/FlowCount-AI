import { useRef, useState, useEffect, useCallback } from "react";
import { analyze, idle, type Status } from "@/services/analysis";
import type { Clip, Line } from "@/types";
export function useAnalysis() {
  const controller = useRef<AbortController | null>(null);
  const [state, update] = useState<Status>(idle);
  const [url, result] = useState("");
  const [processed, show] = useState(false);
  useEffect(() => () => controller.current?.abort(), []);
  useEffect(
    () => () => {
      if (url) URL.revokeObjectURL(url);
    },
    [url],
  );
  const reset = useCallback(() => {
    controller.current?.abort();
    controller.current = null;
    result("");
    show(false);
    update(idle);
  }, []);
  async function start(clip: Clip, line: Line) {
    if (controller.current) return;
    reset();
    const request = (controller.current = new AbortController());
    const { signal } = request;
    update({ ...idle, status: "uploading" });
    try {
      const output = await analyze(clip.file, line, signal, (s) => {
        if (!signal.aborted) update(s);
      });
      if (signal.aborted) return;
      result(URL.createObjectURL(output.blob));
      show(true);
      update(output.status);
    } catch (e) {
      if (!signal.aborted)
        update((s) => ({
          ...s,
          status: "failed",
          error:
            e instanceof TypeError
              ? "Backend unreachable. Check the connection and retry."
              : e instanceof Error
                ? e.message
                : "Please retry.",
        }));
    } finally {
      if (controller.current === request) controller.current = null;
    }
  }
  return {
    state,
    start,
    reset,
    url,
    processed,
    show,
    busy: !["idle", "completed", "failed", "cancelled"].includes(state.status),
  };
}
