import type { Clip } from "@/types";
export async function inspect(file: File, signal: AbortSignal): Promise<Clip> {
  if (!/\.mp4$/i.test(file.name) || (file.type && file.type !== "video/mp4"))
    throw Error("Choose an MP4 video.");
  if (file.size > 25000000) throw Error("Choose a video of 25 MB or less.");
  const header = await file.slice(0, 12).text();
  if (!header.includes("ftyp") || header.endsWith("qt  "))
    throw Error("Invalid MP4 file.");
  signal.throwIfAborted();
  const url = URL.createObjectURL(file),
    v = document.createElement("video");
  try {
    await new Promise<void>((resolve, reject) => {
      const fail = () =>
        reject(Error("Cannot decode this video. Try an H.264 MP4."));
      const timer = setTimeout(fail, 15000);
      signal.onabort = fail;
      v.onloadeddata = () => resolve();
      v.onerror = fail;
      v.preload = "auto";
      v.muted = true;
      v.playsInline = true;
      v.src = url;
      v.addEventListener("emptied", () => clearTimeout(timer));
    });
    if (
      !v.videoWidth ||
      !v.videoHeight ||
      !Number.isFinite(v.duration) ||
      v.duration <= 0
    )
      throw Error("Missing video metadata.");
    if (v.duration > 15) throw Error("Choose a clip of 15 seconds or less.");
    return {
      file,
      url,
      name: file.name,
      size: file.size,
      duration: v.duration,
      width: v.videoWidth,
      height: v.videoHeight,
    };
  } catch (e) {
    URL.revokeObjectURL(url);
    throw e;
  } finally {
    signal.onabort = null;
    v.removeAttribute("src");
    v.load();
  }
}
