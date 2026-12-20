import sys
from playwright.sync_api import sync_playwright
from PIL import Image
name,w,h=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); times=[float(t) for t in sys.argv[4:]]
A='/home/claude/v2/assets/'
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':w,'height':h},device_scale_factor=2)
    ims=[]
    for t in times:
        pg.goto('file://'+A+name+'.svg')
        pg.evaluate(f"document.getAnimations().forEach(a=>{{a.pause();a.currentTime={t*1000}}})")
        pg.screenshot(path=f'/tmp/{name}_{t}.png',omit_background=False); ims.append(Image.open(f'/tmp/{name}_{t}.png').convert('RGB'))
    cols=2 if w<500 else 1
    rows=(len(ims)+cols-1)//cols
    sh=Image.new('RGB',(ims[0].width*cols+10*(cols-1),ims[0].height*rows+10*(rows-1)),(60,60,60))
    for i,im in enumerate(ims): sh.paste(im,((i%cols)*(im.width+10),(i//cols)*(im.height+10)))
    sh.save(f'/tmp/sheet_{name}.png'); print(sh.size)
