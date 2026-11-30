import type { NextConfig } from "next";

// Server-side URL of the FastAPI backend (Docker: http://api:8000, prod: Fly.io URL).
const API_INTERNAL_URL = process.env.API_INTERNAL_URL ?? "http://localhost:8000";

const nextConfig: NextConfig = {
  output: "standalone",
  poweredByHeader: false,
  // Proxy the API through the Next.js origin: auth cookies stay first-party on Vercel
  // and the browser never needs CORS.
  async rewrites() {
    return [
      { source: "/api/health", destination: `${API_INTERNAL_URL}/healthz` },
      { source: "/api/v1/:path*", destination: `${API_INTERNAL_URL}/api/v1/:path*` },
    ];
  },
};

export default nextConfig;
