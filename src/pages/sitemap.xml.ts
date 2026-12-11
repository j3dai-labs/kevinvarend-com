import type { APIRoute } from "astro";

const today = new Date().toISOString().slice(0, 10);
export const GET: APIRoute = ({ site }) => new Response(
  `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">
  <url>
    <loc>${new URL("/", site).href}</loc>
    <lastmod>${today}</lastmod>
    <image:image><image:loc>${new URL("/images/portrait/kevin-varend.webp", site).href}</image:loc></image:image>
  </url>
</urlset>
`,
  { headers: { "Content-Type": "application/xml" } },
);
