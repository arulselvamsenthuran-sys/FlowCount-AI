import { useRef } from "react";
import { CircleHelp, X } from "lucide-react";
import { Button } from "../ui/button";

export function Header({ status }: { status: string }) {
  const help = useRef<HTMLDialogElement>(null);
  return (
    <header>
      <div className="wrap flex items-center gap-3 flex-wrap py-5">
        <div className="size-10 bg-[url('/logo.svg')]" />
        <div className="mr-auto">
          <h1 className="font-bold text-xl tracking-tight">
            FlowCount <span className="text-sky-400">AI</span>
          </h1>
          <p className="text-xs">People Detection & Counting</p>
        </div>
        <span
          role="status"
          className={
            "status " +
            (status.endsWith("connected")
              ? "online"
              : status.endsWith("offline")
                ? "offline"
                : "")
          }
        >
          {status}
        </span>
        <Button variant="outline" onClick={() => help.current?.showModal()}>
          <CircleHelp /> Help
        </Button>
        <dialog
          ref={help}
          aria-label="Help"
          className="m-auto max-w-sm p-6 rounded-xl bg-slate-900 text-white backdrop:bg-black/70"
        >
          <h2>
            How to use FlowCount
            <Button
              className="ml-auto"
              variant="ghost"
              aria-label="Close"
              onClick={() => help.current?.close()}
            >
              <X />
            </Button>
          </h2>
          <ol className="list-decimal pl-5 space-y-3 mt-4">
            <li>
              Choose a local MP4, up to 25 MB and 15 seconds. H.264 is
              recommended.
            </li>
            <li>
              Drag the endpoints to align the line with a doorway. Drag the
              middle to move it. You can also focus each part and use arrow
              keys.
            </li>
            <li>
              Reverse direction until the arrow points into the entrance. Left
              and right are relative to the line from start to end.
            </li>
            <li>
              Start analysis sends the clip to the API. Switch between the
              original and annotated video. Changing the line clears the result.
              Counting is pending Phase 3.
            </li>
          </ol>
        </dialog>
      </div>
    </header>
  );
}
