// vite.config.js
//
// Standard Vite + React setup. Nothing project-specific here beyond
// the React plugin — API calls go through src/api/axiosClient.js,
// which reads the backend URL from an environment variable, so this
// file doesn't need a dev-server proxy.
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
  },
});
