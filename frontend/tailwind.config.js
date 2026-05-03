/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        ink: {
          900: "#0b0f14",
          800: "#10161e",
          700: "#161e29",
          600: "#1f2a36",
          500: "#2b3849",
        },
        sky: {
          accent: "#3da9fc",
        },
        signal: {
          ok: "#22c55e",
          warn: "#f59e0b",
          err: "#ef4444",
        },
      },
      fontFamily: {
        mono: ["JetBrains Mono", "Fira Code", "Menlo", "monospace"],
        sans: ["Inter", "Segoe UI", "system-ui", "sans-serif"],
      },
    },
  },
  plugins: [],
};
