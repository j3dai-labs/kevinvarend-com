import type { APIRoute } from "astro";

// Search engines and AI assistants are welcome on every public page. Each named
// crawler group repeats the private paths, because a crawler follows only the
// most specific group that names it and would otherwise ignore the * rules.
const PRIVATE = ["Disallow: /admin/", "Disallow: /api/"];
const AI = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "Claude-User", "PerplexityBot", "Perplexity-User", "Google-Extended", "Applebot-Extended", "Bingbot"];

export const GET: APIRoute = ({ site }) => new Response(
  [
    "User-agent: *", "Allow: /", ...PRIVATE, "",
    ...AI.flatMap((bot) => [`User-agent: ${bot}`, "Allow: /", ...PRIVATE, ""]),
    `Sitemap: ${new URL("/sitemap.xml", site).href}`,
    `# AI summary: ${new URL("/llms.txt", site).href}`,
  ].join("\n"),
  { headers: { "Content-Type": "text/plain" } },
);
