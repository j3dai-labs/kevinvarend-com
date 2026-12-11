"""Smoke test in Chromium and WebKit at 390, 820 and 1440: script errors, broken images,
sideways scroll, dead anchors, layout shift (CLS), anchor scrolling, logo back to top,
mobile menu (opens, closes on link tap, on Escape, on scroll).
Needs `astro preview --port 4329`. Optional BASE env to test another server."""
import asyncio, os, sys
from playwright.async_api import async_playwright

BASE = os.environ.get("BASE", "http://localhost:4329/")
OUT = os.environ.get("SHOTS", "/tmp/kv-shots")
os.makedirs(OUT, exist_ok=True)
problems, report = [], []
CLS_JS = """new Promise(r=>{let c=0;new PerformanceObserver(l=>{for(const e of l.getEntries()) if(!e.hadRecentInput) c+=e.value}).observe({type:'layout-shift',buffered:true});
window.scrollTo(0,document.body.scrollHeight);setTimeout(()=>{window.scrollTo(0,0);setTimeout(()=>r(c),500)},900)})"""
ANCHORS = ["top", "about", "roles", "stages", "practice", "works", "voices", "media", "orgs", "contact"]

async def menu_open(pg):
    return await pg.evaluate("document.getElementById('menu-toggle').checked")

async def run(engine):
    b = await engine.launch()
    for w in (390, 820, 1440):
        pg = await b.new_page(viewport={"width": w, "height": 900})
        # Cookie choice made up front (Reject), so the banner does not cover the UI under test; scripts/test-consent.py covers the banner.
        await pg.add_init_script("try{localStorage.setItem('j3d_consent',JSON.stringify({analytics:false,t:Date.now()}))}catch(e){}")
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
        pg.on("console", lambda m: errs.append(m.text[:160]) if m.type == "error" else None)
        pg.on("requestfailed", lambda r: errs.append(f"request failed {r.url}"))
        for path in ["", "404.html"]:
            errs.clear()
            tag = f"{engine.name} {w} /{path}"
            await pg.goto(BASE + path, wait_until="networkidle")
            cls = await pg.evaluate(CLS_JS) if engine.name == "chromium" else None
            await pg.evaluate("Promise.all([...document.images].map(i=>{i.loading='eager';return i.decode().catch(()=>{})}))")
            broken = await pg.evaluate("[...document.images].filter(i=>!i.naturalWidth).map(i=>i.getAttribute('src'))")
            dead = await pg.evaluate("[...document.querySelectorAll('a[href*=\"#\"]')].map(a=>new URL(a.href)).filter(u=>u.pathname===location.pathname&&u.hash.length>1&&!document.getElementById(u.hash.slice(1))).map(u=>u.hash)")
            sw = await pg.evaluate("Math.max(document.documentElement.scrollWidth, document.body.scrollWidth)")
            if sw > w + 1: problems.append(f"{tag}: sideways scroll {sw}px")
            for x in broken: problems.append(f"{tag}: broken image {x}")
            for x in dead: problems.append(f"{tag}: dead anchor {x}")
            if cls is not None and cls > 0.01: problems.append(f"{tag}: CLS {cls:.3f}")
            if path == "":
                missing = await pg.evaluate(f"{ANCHORS!r}.filter(id=>!document.getElementById(id))")
                for x in missing: problems.append(f"{tag}: old anchor #{x} missing")
                await pg.evaluate("document.documentElement.classList.remove('motion')")
                await pg.screenshot(path=f"{OUT}/{engine.name}-{w}.png", full_page=True)
                # Direct load with a hash lands on the section, below the fixed header.
                for a in ("contact", "works", "orgs"):
                    await pg.goto(BASE + "#" + a, wait_until="networkidle"); await pg.wait_for_timeout(300)
                    top = await pg.evaluate(f"document.getElementById('{a}').getBoundingClientRect().top")
                    if not (-2 <= top <= 140) and not await pg.evaluate("innerHeight+scrollY>=document.documentElement.scrollHeight-2"):
                        problems.append(f"{tag}: #{a} lands at {top:.0f}px")
                await pg.goto(BASE, wait_until="networkidle")
                # Menu and nav anchors
                if w < 900:
                    await pg.click("label.burger-btn")
                    if not await menu_open(pg): problems.append(f"{tag}: menu does not open")
                    await pg.click("#main-menu a[href$='#about']"); await pg.wait_for_timeout(900)
                    if await menu_open(pg): problems.append(f"{tag}: menu stays open after link tap")
                    y = await pg.evaluate("document.getElementById('about').getBoundingClientRect().top")
                    if not (-2 <= y <= 140): problems.append(f"{tag}: menu link to #about lands at {y:.0f}px")
                    await pg.click("label.burger-btn"); await pg.keyboard.press("Escape")
                    if await menu_open(pg): problems.append(f"{tag}: Escape does not close menu")
                    await pg.click("label.burger-btn"); await pg.mouse.wheel(0, 600); await pg.wait_for_timeout(500)
                    if await menu_open(pg): problems.append(f"{tag}: scroll does not close menu")
                    await pg.click("label.burger-btn"); await pg.mouse.click(w // 2, 700); await pg.wait_for_timeout(200)
                    if await menu_open(pg): problems.append(f"{tag}: outside tap does not close menu")
                else:
                    for a in ("works", "media", "orgs", "about"):
                        await pg.click(f"#main-menu a[href$='#{a}']"); await pg.wait_for_timeout(900)
                        y = await pg.evaluate(f"document.getElementById('{a}').getBoundingClientRect().top")
                        if not (-2 <= y <= 140): problems.append(f"{tag}: nav #{a} lands at {y:.0f}px")
                # Logo / Home back to top
                await pg.evaluate("window.scrollTo(0, 2500)"); await pg.wait_for_timeout(200)
                await pg.click("a.brand"); await pg.wait_for_timeout(1200)
                sy = await pg.evaluate("scrollY")
                if sy > 2: problems.append(f"{tag}: Home does not return to top (scrollY {sy})")
                if await pg.evaluate("location.hash"): problems.append(f"{tag}: Home leaves a hash")
            for x in errs: problems.append(f"{tag}: error {x}")
            report.append(f"{tag}: width {sw}, images {len(broken)} broken, CLS {cls if cls is None else round(cls, 4)}")
        await pg.close()
    await b.close()

async def main():
    async with async_playwright() as pw:
        for e in (pw.chromium, pw.webkit): await run(e)
    print("\n".join(report))
    for x in sorted(set(problems)): print("PROBLEM", x)
    print("OK" if not problems else f"{len(set(problems))} problems")
    sys.exit(1 if problems else 0)
asyncio.run(main())
