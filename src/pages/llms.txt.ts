import type { APIRoute } from "astro";
import { getEntry } from "astro:content";

// A plain summary for AI assistants, built from the same content as the page.
export const GET: APIRoute = async ({ site }) => {
  const p = (await getEntry("pages", "home"))!.data;
  const list = (xs: string[]) => xs.map((x) => `- ${x}`).join("\n");
  const body = `# Kevin Varend

> ${p.seoDescription}

Kevin Varend is Co-Founder and Managing Director of J3D.AI (J3D.AI Labs OÜ, Tallinn, Estonia). Bases: ${p.hero.bases.replaceAll(" · ", ", ")}.

## About
${p.about.text} ${p.about.stages}

## Current roles
${list(p.about.roles.map((r) => `${r.role}, ${r.org}`))}

## What he does
${list(p.practice.items.map((c) => `${c.title}: ${c.text}`))}

## ${p.practice.statsLabel}
${list(p.practice.stats.map((s) => `${s.value} ${s.label.toLowerCase()}`))}

## Selected highlights
${list(p.works.items.map((w) => `${w.title} (${w.kind}, ${w.year}): ${w.text}${w.href ? ` ${w.href}` : ""}`))}
${list(p.works.more.map((m) => `${m.label}: ${m.href}`))}

## Featured in
${list(p.featured.items.map((f) => f.name))}

## Selected coverage
${list(p.featured.coverage.map((c) => `${c.outlet}: ${c.title} ${c.href}`))}

## Partners and clients
${list(p.partners.items.map((o) => o.name))}

## Links
- Website: ${new URL("/", site).href}
- J3D.AI: https://j3d.ai/
- House of Collaboration: https://j3d.ai/hoc/
${list(p.contact.links.map((l) => `${l.label}: ${l.href}`))}
- Email: ${p.contact.email}
`;
  return new Response(body, { headers: { "Content-Type": "text/plain; charset=utf-8" } });
};
