"use client";
import { useEffect, useRef, useState } from "react";
import {
  Upload,
  Film,
  SlidersHorizontal,
  RotateCcw,
  ArrowRightLeft,
  Play,
  FileVideo,
  Trash2,
  ShieldCheck,
  ScanLine,
  Info,
} from "lucide-react";
import { Header } from "@/components/layout/Header";
import { Results } from "@/components/dashboard/Results";
import Preview from "@/components/video/Preview";
import { Button } from "@/components/ui/button";
import { initial, type Clip, type Line } from "@/types";
import { inspect } from "@/lib/video";
import { useAnalysis } from "@/hooks/useAnalysis";
import { useHealth } from "@/hooks/useHealth";
export default function Dashboard() {
  const [time, clock] = useState(0);
  const [jump, jumpTo] = useState({ at: 0, key: 0 });
  function seek(at: number) {
    ai.show(true);
    jumpTo((j) => ({ at, key: j.key + 1 }));
  }
  const ai = useAnalysis(),
    health = useHealth();
  function edit(value: Line) {
    if (!ai.busy) {
      ai.reset();
      set(value);
    }
  }
  const [clip, save] = useState<Clip>(),
    [line, set] = useState<Line>(initial),
    [error, warn] = useState(""),
    [busy, wait] = useState(false),
    [over, hover] = useState(false);
  const picker = useRef<HTMLInputElement>(null),
    request = useRef<AbortController | null>(null);
  useEffect(() => () => request.current?.abort(), []);
  useEffect(
    () => () => {
      if (clip) URL.revokeObjectURL(clip.url);
    },
    [clip],
  );
  function clear() {
    ai.reset();
    request.current?.abort();
    save(undefined);
    set(initial);
    warn("");
    wait(false);
  }
  async function load(files: FileList) {
    if (!files.length) return;
    clear();
    if (files.length !== 1) return warn("Choose one video at a time.");
    const controller = new AbortController();
    request.current = controller;
    wait(true);
    try {
      const result = await inspect(files[0], controller.signal);
      if (controller.signal.aborted) URL.revokeObjectURL(result.url);
      else save(result);
    } catch (e) {
      if (!controller.signal.aborted)
        warn(e instanceof Error ? e.message : "Unable to read video.");
    } finally {
      if (!controller.signal.aborted) wait(false);
    }
  }
  const reverse = line.entry === "right";
  return (
    <>
      <Header status={health} />
      <main className="wrap">
        <div className="grid lg:grid-cols-[2.15fr_1fr] gap-5">
          <section
            className="panel flex flex-col"
            onDragOver={(e) => {
              e.preventDefault();
              hover(true);
            }}
            onDragLeave={() => hover(false)}
            onDrop={(e) => {
              e.preventDefault();
              hover(false);
              load(e.dataTransfer.files);
            }}
          >
            <div className="flex items-center mb-5 gap-2">
              <h2 className="mr-auto">
                <Film />
                Video input
              </h2>
              {clip ? (
                <>
                  <Button
                    variant="ghost"
                    onClick={() => picker.current?.click()}
                  >
                    Replace
                  </Button>
                  <Button
                    aria-label="Clear video"
                    variant="outline"
                    onClick={clear}
                  >
                    <Trash2 />
                  </Button>
                </>
              ) : (
                <span className="tag">MP4</span>
              )}
            </div>
            <input
              hidden
              type="file"
              accept=".mp4,video/mp4"
              ref={picker}
              onChange={(e) => {
                if (e.target.files) load(e.target.files);
                e.target.value = "";
              }}
            />
            {clip ? (
              <Preview
                key={ai.processed ? ai.url + jump.key : clip.url}
                clock={clock}
                startAt={ai.processed ? jump.at : 0}
                processed={ai.processed}
                clip={ai.processed ? { ...clip, url: ai.url } : clip}
                line={line}
                set={edit}
                fail={() => {
                  clear();
                  warn("Playback failed. Try an H.264 MP4.");
                }}
              />
            ) : (
              <div className={"drop " + (over ? "active" : "")}>
                <div className="upload">
                  <Upload />
                </div>
                <h3 className="text-lg text-white font-semibold mt-6">
                  {busy ? "Reading video…" : "Drop your video here"}
                </h3>
                <p className="mt-2 mb-6">MP4 · Up to 25 MB · Max 15 seconds</p>
                <Button
                  className="px-6 h-11"
                  onClick={() => picker.current?.click()}
                >
                  <FileVideo />
                  Browse files
                </Button>
                {error && (
                  <p role="alert" className="mt-4 text-rose-300">
                    {error}
                  </p>
                )}
              </div>
            )}
            <p className="flex items-center justify-center gap-2 mt-4 text-xs">
              <ShieldCheck />
              Preview stays local. Analysis uploads a temporary copy for
              processing.
            </p>
          </section>
          <aside className="grid gap-5">
            <section className="panel">
              <h2>
                <SlidersHorizontal />
                Analysis settings
              </h2>
              <hr />
              <div className="flex items-center justify-between">
                <h3>
                  <ScanLine />
                  Counting line
                </h3>
                <Button
                  variant="ghost"
                  className="text-sky-400 h-7"
                  disabled={!clip || ai.busy || ai.processed}
                  onClick={() => edit(initial)}
                >
                  <RotateCcw />
                  Reset
                </Button>
              </div>
              <p className="mt-2 mb-5">
                Drag the endpoints or move the entire line on the video.
              </p>
              <div className="font-medium mb-2">Entry direction</div>
              <Button
                className="w-full justify-between"
                variant="outline"
                disabled={ai.busy || ai.processed}
                aria-label="Reverse entry direction"
                onClick={() =>
                  edit({ ...line, entry: reverse ? "left" : "right" })
                }
              >
                <span>
                  <span className="text-emerald-400">IN</span> ·{" "}
                  {reverse ? "Right" : "Left"} of line
                </span>
                <span className="flex items-center gap-2 text-sky-300">
                  <ArrowRightLeft />
                  Reverse
                </span>
              </Button>
              {ai.url ? (
                <div className="mt-5 flex gap-2">
                  {[false, true].map((value) => (
                    <Button
                      key={String(value)}
                      variant={ai.processed === value ? "default" : "outline"}
                      aria-pressed={ai.processed === value}
                      onClick={() => {
                        jumpTo({ at: 0, key: 0 });
                        ai.show(value);
                      }}
                    >
                      {value ? "Processed" : "Original"}
                    </Button>
                  ))}
                </div>
              ) : ai.busy ? (
                <Button
                  className="mt-5 w-full"
                  variant="outline"
                  onClick={ai.reset}
                >
                  Cancel analysis
                </Button>
              ) : (
                <Button
                  disabled={!clip || health !== "Backend connected"}
                  onClick={() => {
                    jumpTo({ at: 0, key: 0 });
                    if (clip) void ai.start(clip, line);
                  }}
                  className="mt-5 w-full h-11"
                >
                  <Play />
                  {ai.state.error ? "Retry analysis" : "Start analysis"}
                </Button>
              )}
              {ai.state.error && (
                <p role="alert" className="text-rose-300 mt-2">
                  {ai.state.error}
                </p>
              )}
              {ai.busy && (
                <p className="mt-2 capitalize">
                  {ai.state.status} · {ai.state.progress}%
                </p>
              )}
              <p className="mt-3 flex gap-2 items-start text-xs">
                <Info />
                {ai.url
                  ? "Edit the original line to clear this result."
                  : "Count completed crossings in both directions."}
              </p>
            </section>
            <section className="panel">
              <h2>
                <FileVideo />
                File information
              </h2>
              <dl className="mt-4 grid gap-2">
                {Object.entries({
                  "File name": clip?.name,
                  Size: clip && (clip.size / 1e6).toFixed(2) + " MB",
                  Duration: clip && clip.duration.toFixed(2) + " s",
                  Resolution: clip && clip.width + " × " + clip.height,
                }).map(([key, value]) => (
                  <div key={key} className="flex justify-between gap-4">
                    <dt>{key}</dt>
                    <dd className="truncate" title={value}>
                      {value ?? "—"}
                    </dd>
                  </div>
                ))}
              </dl>
            </section>
          </aside>
        </div>
        <Results state={ai.state} time={time} seek={seek} />
      </main>
    </>
  );
}
