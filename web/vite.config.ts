import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import { resolve } from "node:path";

export default defineConfig({
  base: process.env.VITE_BASE || "/",
  plugins: [react()],
  resolve: {
    alias: {
      "@matrix": resolve(__dirname, "../data/derived/land_matrix.json"),
      "@air-matrix": resolve(__dirname, "../data/derived/air_matrix.json"),
      "@navy-matrix": resolve(__dirname, "../data/derived/navy_matrix.json"),
    },
  },
  server: {
    fs: {
      allow: [".."],
    },
  },
});
