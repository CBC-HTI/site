import asyncio, urllib.parse
from playwright.async_api import async_playwright
P='home,cbc,histoire,vision-et-mission,monde-de-bien-etre,notre-equipe,controle-de-qualite,communaute,produits,culligan,brizz,frooty,active,travailler-a-la-cbc,media,contact'.split(',')
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); links=set(); errs=[]
        for w in (1440,390):
            pg=await b.new_page(viewport={'width':w,'height':900})
            pg.on('pageerror',lambda e: errs.append(str(e)))
            for s in P:
                u='http://localhost:8765/' if s=='home' else f'http://localhost:8765/{s}/'
                await pg.goto(u,wait_until='load')
                r=await pg.evaluate("""()=>{const W=document.documentElement.clientWidth;const over=[...document.querySelectorAll('body *')].filter(e=>{const r=e.getBoundingClientRect();const cs=getComputedStyle(e);return r.width>0&&r.right>W+1&&!e.closest('.track,.ribbon,.rib-wrap,.dd-p,nav.main,.marq')}).slice(0,4).map(e=>e.tagName+'.'+e.className+' '+Math.round(e.getBoundingClientRect().right));
                 return {sw:document.documentElement.scrollWidth,W,over,links:[...document.querySelectorAll('a[href]')].map(a=>a.href),imgs:[...document.images].filter(i=>i.complete&&i.naturalWidth===0).map(i=>i.src)}}""")
                if r['sw']>r['W'] or r['over']: print(w,s,'OVERFLOW',r['sw'],r['W'],r['over'])
                if r['imgs']: print(w,s,'BROKEN IMG',r['imgs'])
                links.update(r['links'])
            await pg.close()
        pg=await b.new_page()
        for l in sorted(links):
            if not l.startswith('http://localhost'): continue
            path=urllib.parse.urlsplit(l).path
            resp=await pg.request.get('http://localhost:8765'+path)
            if resp.status!=200: print('BAD LINK',l,resp.status)
            frag=urllib.parse.urlsplit(l).fragment
            if frag and frag not in ('',):
                await pg.goto(l); ok=await pg.evaluate(f"!!document.getElementById({frag!r})")
                if not ok: print('MISSING ANCHOR',l)
        print('links checked',len(links),'js errors',errs)
        await b.close()
asyncio.run(main())
