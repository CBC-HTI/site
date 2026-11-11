# usage: python3 shoot2.py outdir page1,page2 [widths]
import sys,asyncio
from playwright.async_api import async_playwright
out=sys.argv[1]; pages=sys.argv[2].split(','); widths=[int(x) for x in (sys.argv[3] if len(sys.argv)>3 else '1440,390').split(',')]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for w in widths:
            ctx=await b.new_context(viewport={'width':w,'height':900 if w>500 else 844},device_scale_factor=1 if w>500 else 2)
            pg=await ctx.new_page()
            for s in pages:
                await pg.goto(f'http://localhost:8765/{s}/' if s!='home' else 'http://localhost:8765/',wait_until='networkidle')
                await pg.wait_for_timeout(3200)
                await pg.evaluate("""async()=>{for(let y=0;y<document.body.scrollHeight;y+=400){scrollTo(0,y);await new Promise(r=>setTimeout(r,60))}scrollTo(0,0);document.querySelectorAll('.st,.rv,.blk').forEach(e=>e.classList.add('in'));document.querySelectorAll('[data-n]').forEach(e=>{e.textContent=(+e.dataset.n).toLocaleString('fr-FR').replace(/\\u202f|\\u00a0/g,' ')+(e.dataset.s||'')})}""")
                await pg.wait_for_timeout(1200)
                await pg.screenshot(path=f'{out}/{s.replace("/","_")}_{w}.jpg',full_page=True,type='jpeg',quality=70,animations='disabled')
            await ctx.close()
        await b.close()
asyncio.run(main())
