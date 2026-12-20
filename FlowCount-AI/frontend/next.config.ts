const api = new URL(process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000");
const local = ["localhost", "127.0.0.1", "[::1]"].includes(api.hostname);
if (
  (api.protocol !== "https:" && !(local && api.protocol === "http:")) ||
  api.username ||
  api.password ||
  api.search ||
  api.hash ||
  api.pathname !== "/"
) {
  throw Error("Use an HTTPS API origin or local development URL");
}
if (process.env.VERCEL && local) {
  throw Error("Set NEXT_PUBLIC_API_URL to the verified HTTPS Space origin.");
}
const config = {
  devIndicators: false,
  async headers() {
    return [
      {
        source: "/:path*",
        headers: Object.entries({
          "X-Content-Type-Options": "nosniff",
          "X-Frame-Options": "DENY",
          "Referrer-Policy": "no-referrer",
          "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
          "Content-Security-Policy": `frame-ancestors 'none'; object-src 'none'; base-uri 'self'; media-src 'self' blob:; form-action 'self'; img-src 'self' data: blob:; font-src 'self'; connect-src 'self' ${api.origin} ${process.env.NODE_ENV === "development" ? "ws://localhost:* ws://127.0.0.1:*" : ""}`,
        }).map(([key, value]) => ({ key, value })),
      },
    ];
  },
};

export default config;
