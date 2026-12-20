import asyncio,re,os
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        for n,w,h,l,rm in(('d',1300,900,0,None),('l',1300,900,1,None),('m',390,844,0,None),('r',1300,900,0,'reduce')):
            c=await b.new_context(viewport={'width':w,'height':h},reduced_motion=rm);g=await c.new_page();await g.goto('file:///home/claude/v2/site/index.html')
            if l: await g.click('#mode')
            await g.wait_for_timeout(2500);H=await g.evaluate('document.documentElement.scrollHeight')
            print(n,H,await g.evaluate('[document.documentElement.scrollWidth,[...document.images].filter(i=>i.complete&&!i.naturalWidth).length]'),await g.evaluate('document.querySelector(".md img").currentSrc.split("/").pop()'))
            if n in 'dlm':
                y=0;i=0
                while y<H:
                    await g.evaluate(f'scrollTo(0,{y})');await g.wait_for_timeout(2600 if i else 300);await g.screenshot(path=f'F{n}{i}.png');i+=1;y+=h
        await b.close()
asyncio.run(main())
from PIL import Image;import glob
for n in 'dlm':
    f=sorted(glob.glob(f'F{n}[0-9].png'));I=[Image.open(x).convert('RGB') for x in f];c=Image.new('RGB',(sum(i.width+12 for i in I),I[0].height));x=0
    for i in I:c.paste(i,(x,0));x+=i.width+12
    c.save(f'F_{n}.jpg',quality=90)
r=open('/home/claude/v2/Onkar-Gupta/README.md').read();ref={x[7:] for x in re.findall(r'assets/[\w-]+\.\w+',r)};have=set(os.listdir('/home/claude/v2/assets'))
print('missing',ref-have,'unused',have-ref,'—' in r,sum(os.path.getsize('/home/claude/v2/assets/'+f) for f in have)//1048576,'MB')
