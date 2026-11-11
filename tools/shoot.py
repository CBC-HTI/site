import sys,asyncio
from playwright.async_api import async_playwright
pages=sys.argv[1].split(',');out='/home/claude/cbc/shots'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for w in (1440,375):
            ctx=await b.new_context(viewport={'width':w,'height':900 if w>400 else 812},device_scale_factor=1 if w>400 else 2)
            pg=await ctx.new_page()
            for s in pages:
                await pg.goto(f'http://localhost:8765/{s}/' if s!='home' else 'http://localhost:8765/',wait_until='networkidle')
                await pg.evaluate("""async()=>{for(let y=0;y<document.body.scrollHeight;y+=400){scrollTo(0,y);await new Promise(r=>setTimeout(r,40))}scrollTo(0,0);document.querySelectorAll('.st,.rv,.blk').forEach(e=>e.classList.add('in'));document.querySelectorAll('[data-n]').forEach(e=>{e.textContent=(+e.dataset.n).toLocaleString('fr-FR').replace(/\\u202f|\\u00a0/g,' ')+(e.dataset.s||'')})}""")
                await pg.wait_for_timeout(1500)
                await pg.screenshot(path=f'{out}/{s}_{w}.jpg',full_page=True,type='jpeg',quality=72)
            await ctx.close()
        await b.close()
asyncio.run(main())
