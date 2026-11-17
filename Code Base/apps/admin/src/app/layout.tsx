import type { Metadata } from "next";
import "@fontsource-variable/plus-jakarta-sans";

import { site } from "@/config/site";
import "./globals.css";

export const metadata: Metadata = {
  title: site.name,
  description: site.tagline,
  icons: {
    icon: [
      { url: "/unmapped-mark.svg", type: "image/svg+xml" },
      { url: "/icon.png", type: "image/png" },
    ],
    apple: "/apple-icon.png",
  },
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="bg-mist font-sans text-ink antialiased">{children}</body>
    </html>
  );
}
