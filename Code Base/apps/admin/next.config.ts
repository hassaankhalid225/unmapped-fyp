import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  output: "standalone",
  poweredByHeader: false,
  images: {
    remotePatterns: [
      { protocol: "https", hostname: "images.unsplash.com" },
      { protocol: "https", hostname: "upload.wikimedia.org" },
    ],
    unoptimized: true,
  },
  // Old bookmarks: the login page no longer exists.
  async redirects() {
    return [{ source: "/login", destination: "/dashboard", permanent: false }];
  },
};

export default nextConfig;
