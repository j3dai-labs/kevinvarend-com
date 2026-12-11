import { defineConfig } from "astro/config";

// Static output: every page is finished HTML before anyone visits.
export default defineConfig({
  site: "https://kevinvarend.com",
  trailingSlash: "always",
  output: "static",
  build: { inlineStylesheets: "always" },
});
