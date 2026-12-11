import { defineCollection } from "astro:content";
import { glob } from "astro/loaders";
import { z } from "astro/zod";

// One JSON file per page. The editor at /admin changes exactly these files;
// the build checks them here, so a missing field stops the build instead of breaking the page.
const link = z.object({ label: z.string(), href: z.string() });
const logo = z.object({ name: z.string(), logo: z.string() });
const head = { eyebrow: z.string(), headline: z.string(), accent: z.string() };

const pages = defineCollection({
  loader: glob({ pattern: "*.json", base: "src/content/pages" }),
  schema: z.object({
    seoTitle: z.string(),
    seoDescription: z.string(),
    hero: z.object({ eyebrow: z.string(), first: z.string(), last: z.string(), line: z.string(), primary: link, secondary: link, bases: z.string() }),
    featured: z.object({ eyebrow: z.string(), items: z.array(logo), coverage: z.array(z.object({ outlet: z.string(), title: z.string(), cta: z.string(), href: z.string() })) }),
    about: z.object({ ...head, text: z.string(), stages: z.string(), roles: z.array(z.object({ role: z.string(), org: z.string(), href: z.string() })) }),
    practice: z.object({ ...head, items: z.array(z.object({ title: z.string(), text: z.string() })), statsLabel: z.string(), stats: z.array(z.object({ value: z.string(), label: z.string() })) }),
    works: z.object({ ...head, items: z.array(z.object({ kind: z.string(), year: z.string(), title: z.string(), text: z.string(), cta: z.string(), href: z.string() })), more: z.array(link) }),
    voices: z.object({ eyebrow: z.string(), items: z.array(z.object({ quote: z.string(), name: z.string(), role: z.string() })) }),
    partners: z.object({ eyebrow: z.string(), items: z.array(logo) }),
    contact: z.object({ ...head, text: z.string(), email: z.string(), links: z.array(link) }),
  }),
});

export const collections = { pages };
