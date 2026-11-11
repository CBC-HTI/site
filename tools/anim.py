import sys,asyncio
from playwright.async_api import async_playwright
w=int(sys.argv[1]); rm=sys.argv[2] if len(sys.argv)>2 else 'no-preference'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        ctx=await b.new_context(viewport={'width':w,'height':900 if w>500 else 844},device_scale_factor=1,reduced_motion=rm)
        pg=await ctx.new_page()
        await pg.goto('http://localhost:8765/',wait_until='commit')
        t=0
        for ms in [300,600,900,1200,1500,1800,2200,3200]:
            await pg.wait_for_timeout(ms-t); t=ms
            await pg.screenshot(path=f'shots/anim_{w}_{rm}_{ms}.jpg',type='jpeg',quality=60)
        await b.close()
asyncio.run(main())
