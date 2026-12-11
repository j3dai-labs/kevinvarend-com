"""Link-preview card (1200x630) and icons, rendered with Playwright from the site's own fonts.
Run: python3 scripts/og.py  ->  public/og-image.jpg, favicon.ico, apple-touch-icon.png, icon-192/512.png"""
import asyncio, io, os, subprocess
from PIL import Image
from playwright.async_api import async_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = f"file://{ROOT}/public"
HTML = f"""<html><head><style>
@font-face {{ font-family: C; src: url({P}/fonts/cormorant-garamond-latin-variable.woff2); font-weight: 300 700; }}
@font-face {{ font-family: C; src: url({P}/fonts/cormorant-garamond-latin-italic-variable.woff2); font-style: italic; font-weight: 300 700; }}
@font-face {{ font-family: R; src: url({P}/fonts/roboto-latin-variable.woff2); font-weight: 100 900; }}
body {{ margin: 0; width: 1200px; height: 630px; background: #2a2947; color: #fff; font-family: R; overflow: hidden; position: relative; }}
.glow {{ position: absolute; right: -260px; bottom: -380px; width: 900px; height: 900px; border-radius: 50%; background: radial-gradient(closest-side, rgba(151,124,181,.35), transparent); }}
.txt {{ position: absolute; left: 80px; top: 86px; width: 640px; }}
.eb {{ font-size: 17px; letter-spacing: .3em; text-transform: uppercase; font-weight: 700; color: #b5ddfe; }}
.rule {{ width: 61px; height: 4px; background: #b5ddfe; margin-top: 18px; }}
h1 {{ font-family: C; font-weight: 500; font-size: 132px; line-height: .88; letter-spacing: -.03em; margin: 34px 0 0; }}
h1 i {{ color: #b5ddfe; font-weight: 400; display: block; }}
p {{ font-family: C; font-size: 30px; line-height: 1.25; margin: 30px 0 0; color: rgba(255,255,255,.9); }}
.foot {{ position: absolute; left: 80px; bottom: 54px; font-size: 16px; letter-spacing: .16em; text-transform: uppercase; color: rgba(255,255,255,.7); }}
.foot b {{ color: #ee70c1; }}
.ph {{ position: absolute; right: 80px; top: 86px; width: 340px; height: 340px; }}
.ph img {{ width: 340px; height: 340px; object-fit: cover; border-radius: 20px; position: relative; }}
.ph::before {{ content: ""; position: absolute; inset: 16px -16px -16px 16px; border: 1.5px solid rgba(181,221,254,.5); border-radius: 20px; }}
</style></head><body><div class="glow"></div>
<div class="txt"><div class="eb">Co-Founder and Managing Director, J3D.AI</div><div class="rule"></div>
<h1>Kevin <i>Varend</i></h1><p>Market access advisory, AI readiness and sovereign convening across Europe and Asia.</p></div>
<div class="ph"><img src="{P}/images/portrait/kevin-varend.webp"></div>
<div class="foot">kevinvarend.com &nbsp;<b>·</b>&nbsp; J3D.AI &nbsp;<b>·</b>&nbsp; House of Collaboration, Davos</div>
</body></html>"""

async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        pg = await b.new_page(viewport={"width": 1200, "height": 630})
        tmp = f"{ROOT}/scripts/.og.html"; open(tmp, "w").write(HTML)
        await pg.goto(f"file://{tmp}", wait_until="networkidle")
        await pg.evaluate("document.fonts.ready")
        png = await pg.screenshot()
        await b.close()
        os.remove(tmp)
    Image.open(io.BytesIO(png)).convert("RGB").save(f"{ROOT}/public/og-image.jpg", quality=86, optimize=True, progressive=True)

asyncio.run(main())
svg = f"{ROOT}/public/favicon.svg"
def render(size):
    return Image.open(io.BytesIO(subprocess.run(["rsvg-convert", "-w", str(size), "-h", str(size), svg], capture_output=True, check=True).stdout)).convert("RGBA")
for size, name in [(180, "apple-touch-icon.png"), (192, "icon-192.png"), (512, "icon-512.png")]:
    render(size).save(f"{ROOT}/public/{name}", optimize=True)
render(64).save(f"{ROOT}/public/favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
print("og and icons written")
