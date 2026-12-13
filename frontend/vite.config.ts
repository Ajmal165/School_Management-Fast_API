import { defineConfig, type ProxyOptions } from "vite";
import react from "@vitejs/plugin-react";

const apiProxy: ProxyOptions = {
  target: "http://127.0.0.1:8000",
  bypass(req) {
    if (req.headers.accept?.includes("text/html")) {
      return "/index.html";
    }
  },
};

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      "/user/": apiProxy,
      "/competition/": apiProxy,
      "/entry/": apiProxy,
      "/course/": apiProxy,
      "/attendance/": apiProxy,
      "/health": "http://127.0.0.1:8000",
    },
  },
});
