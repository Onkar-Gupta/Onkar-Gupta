from playwright.sync_api import sync_playwright
import glob,os
fs=sorted(os.path.basename(f) for f in glob.glob('/home/claude/v2/assets/*.svg'))
fs=[f for f in fs if f.startswith(('title','button','toolkit'))]
h='<body style="background:#0d1117;margin:10px">'+''.join(f'<div style="background:{"#fff" if "light" in f else "#0d1117"};margin:4px 0"><img src="file:///home/claude/v2/assets/{f}"></div>' for f in fs)
open('/tmp/p.html','w').write(h)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':860,'height':900});pg.goto('file:///tmp/p.html');pg.wait_for_timeout(3000)
    pg.screenshot(path='/tmp/page.png',full_page=True)
    # reduced motion
    pg2=b.new_page(viewport={'width':860,'height':900},reduced_motion='reduce');pg2.goto('file:///tmp/p.html');pg2.wait_for_timeout(300);pg2.screenshot(path='/tmp/page_rm.png',full_page=True)
