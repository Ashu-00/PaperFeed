// frontend/vite.config.ts
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: { proxy: { "/feed": "http://localhost:8000", "/paper": "http://localhost:8000",
                     "/signal": "http://localhost:8000", "/onboard": "http://localhost:8000" } },
  test: {
    globals: true,
    environment: "jsdom",
    setupFiles: ["./src/test-setup.ts"],
  },
});
