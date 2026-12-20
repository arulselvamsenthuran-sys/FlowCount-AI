export async function connected() {
  try {
    const res = await fetch(
      (process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000") +
        "/api/v1/health",
      { cache: "no-store", signal: AbortSignal.timeout(4500) },
    );
    return res.ok && (await res.json()).status === "ok";
  } catch {
    return false;
  }
}
