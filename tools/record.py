# Scroll videos, one per page: python3 tools/record.py page1,page2  (needs the site served on :8765)
import sys,asyncio,os,subprocess,glob,shutil
from playwright.async_api import async_playwright
pages=sys.argv[1].split(',');out='/home/claude/cbc/videos';os.makedirs(out,exist_ok=True)
SCROLL="""async()=>{const H=document.documentElement.scrollHeight-innerHeight;let y=0;await new Promise(r=>setTimeout(r,1400));
while(y<H){y=Math.min(H,y+6);scrollTo(0,y);await new Promise(r=>requestAnimationFrame(()=>r()))}
await new Promise(r=>setTimeout(r,1200))}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for s in pages:
            tmp=f'/tmp/claude-0/rec_{s}';shutil.rmtree(tmp,ignore_errors=True)
            ctx=await b.new_context(viewport={'width':1440,'height':900},record_video_dir=tmp,record_video_size={'width':1440,'height':900})
            pg=await ctx.new_page()
            await pg.goto(f'http://localhost:8765/{s}/',wait_until='networkidle')
            await pg.evaluate(SCROLL)
            await ctx.close()
            webm=glob.glob(tmp+'/*.webm')[0]
            subprocess.run(['ffmpeg','-y','-loglevel','error','-i',webm,'-vf','scale=1280:-2','-c:v','libx264','-crf','26','-preset','veryfast','-pix_fmt','yuv420p','-movflags','+faststart',f'{out}/CBC_FR_{s}.mp4'],check=True)
            print(s,'ok')
        await b.close()
asyncio.run(main())
