import asyncio
from playwright.async_api import async_playwright
A='file:///home/claude/v2/assets/'
H='<body style="background:#0d1117;margin:10px;width:860px">'+''.join(f'<img src="{A}{n}" style="margin:2px">' for n in('rag.svg','scout.svg','toolkit.svg','button-portfolio.svg','button-linkedin.svg','button-email.svg','title-work-dark.svg','title-about-dark.svg'))
open('/home/claude/v2/work/main/sv.html','w').write(H)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        g=await b.new_page(viewport={'width':880,'height':760});await g.goto('file:///home/claude/v2/work/main/sv.html')
        for i,t in enumerate((2200,2000,2000,1600)):
            await g.wait_for_timeout(t);await g.screenshot(path=f'sv{i}.png')
        await b.close()
asyncio.run(main())
from PIL import Image
I=[Image.open(f'sv{i}.png') for i in range(4)];c=Image.new('RGB',(1760,1520))
for i,x in enumerate(I):c.paste(x,(880*(i%2),760*(i//2)))
c.save('sv.png')
