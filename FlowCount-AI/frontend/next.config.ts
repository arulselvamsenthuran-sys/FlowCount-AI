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
          "Content-Security-Policy":
            "frame-ancestors 'none'; object-src 'none'; base-uri 'self'; media-src 'self' blob:",
        }).map(([key, value]) => ({ key, value })),
      },
    ];
  },
};

export default config;
