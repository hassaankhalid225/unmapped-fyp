import type { Config } from "tailwindcss";

// Colors mirror App Design/design-tokens.json
export default {
  content: ["./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        pine: { DEFAULT: "#0F5A47", dark: "#0A3F32", light: "#D5EDE4" },
        ember: { DEFAULT: "#E8762D", light: "#FCE7D7" },
        glacier: "#2F7FD1",
        ink: "#0E1B17",
        slate2: "#4A5A55",
        line: "#E2E8E5",
        mist: "#F4F7F5",
        success: "#2E9E6A",
        warning: "#E3A008",
        danger: "#D64545",
      },
      fontFamily: { sans: ["\"Plus Jakarta Sans Variable\"", "system-ui", "sans-serif"] },
      borderRadius: { card: "16px" },
    },
  },
  plugins: [],
} satisfies Config;
