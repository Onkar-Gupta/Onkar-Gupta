from kit import *
ROWS=[['Object detection','YOLO','PyTorch','OpenCV','Thermal imaging','ONNX Runtime','Model evaluation'],
      ['TensorFlow','scikit-learn','LoRA and QLoRA','RAG','Chroma','Ollama'],
      ['Python','FastAPI','Docker','GitHub Actions','pytest','Git']]
FS=28;GAP=20;MK=14;SPEED=36
AL='Toolkit: '+'. '.join(', '.join(r) for r in ROWS)
def mark(x,cy):
    h=MK/2;l=4.5
    return f'<path d="M{x-h} {cy-h+l}V{cy-h}H{x-h+l}M{x+h-l} {cy-h}H{x+h}V{cy-h+l}M{x+h} {cy+h-l}V{cy+h}H{x+h-l}M{x-h+l} {cy+h}H{x-h}V{cy+h-l}" fill="none" stroke="{ORA}" stroke-width="1.8"/>'
def toolkit(name,w,h,cys,alt):
    css='@keyframes l{to{transform:translateX(var(--d))}}.r{animation:l var(--t) linear infinite}'
    defs=f'<clipPath id="cc"><rect width="{w}" height="{h}" rx="14"/></clipPath>'
    defs+=f'<linearGradient id="gl"><stop offset="0" stop-color="{CARD}"/><stop offset="1" stop-color="{CARD}" stop-opacity="0"/></linearGradient><linearGradient id="gr"><stop offset="0" stop-color="{CARD}" stop-opacity="0"/><stop offset="1" stop-color="{CARD}"/></linearGradient>'
    body=f'<rect width="{w}" height="{h}" rx="14" fill="{CARD}"/><g clip-path="url(#cc)">'
    for ri,(words,cy) in enumerate(zip(ROWS,cys)):
        base=cy+FS*.35
        items=list(words)
        if len(items)%2: items=items*2
        x=0;g=''
        for i,wd in enumerate(items):
            ww=width(wd,'s6',FS)
            g+=(T(wd,x,base,'s6',FS,CREAM) if i%2==0 else T(wd,x,base,'s6',FS,'none',extra=f'stroke="{CREAM}" stroke-width="2.6" stroke-linejoin="round"')+T(wd,x,base,'s6',FS,CARD))
            x+=ww+GAP; g+=mark(x+MK/2,cy); x+=MK+GAP
        W=round(x,1)
        defs+=f'<g id="u{ri}">{g}</g>'
        rev=ri%2==1; d=f'{W}px' if rev else f'-{W}px'
        # reverse: animate from -W to 0 by starting offset
        css+=f'.r{ri}{{--t:{W/SPEED:.3f}s;--d:{W}px;{"" if not rev else ""}}}'
        if rev: css+=f'.r{ri}{{animation-direction:reverse}}'
        off=-(ri*W*.37)
        body+=f'<g class="r r{ri}" style="animation-delay:{off/SPEED*-1*-1:.1f}s;--d:-{W}px"><use href="#u{ri}" x="24"/><use href="#u{ri}" x="{24+W}"/></g>'
    body+=f'<rect width="110" height="{h}" fill="url(#gl)"/><rect x="{w-110}" width="110" height="{h}" fill="url(#gr)"/></g>'
    body+=f'<rect x=".75" y=".75" width="{w-1.5}" height="{h-1.5}" rx="14" fill="none" stroke="{LINE}" stroke-width="1.5"/>'
    return svg(name,w,h,alt,css,body,defs)
print(toolkit('toolkit',836,190,[36,95,154],AL))
print(toolkit('toolkit-mobile',416,230,[46,115,184],AL))

# titles
for k,t in(('about','About me'),('work','Selected work'),('experience','Experience'),('toolkit','Toolkit')):
    for th,(tx,ac) in {'dark':(CREAM,ORA),'light':('#2C2016','#B5651D')}.items():
        W=836;H=56;tw=width(t,'s6',30);pad=22;bx=2;bw=tw+2*pad;by=4;bh=48;l=14
        css=('@keyframes dr{from{stroke-dasharray:1;stroke-dashoffset:1}to{stroke-dasharray:1;stroke-dashoffset:0}}@keyframes fi{from{opacity:0;transform:translateY(8px)}}'
             '.d{animation:dr .8s cubic-bezier(.6,0,.2,1) both}.f{animation:fi .7s cubic-bezier(.2,.7,.2,1) .5s both}')
        corners=[f'M{bx} {by+l}V{by}H{bx+l}',f'M{bx+bw-l} {by}H{bx+bw}V{by+l}',f'M{bx+bw} {by+bh-l}V{by+bh}H{bx+bw-l}',f'M{bx+l} {by+bh}H{bx}V{by+bh-l}']
        b=''.join(f'<path class="d" pathLength="1" style="animation-delay:{.08*i:.2f}s" d="{c}" fill="none" stroke="{ac}" stroke-width="2.5"/>' for i,c in enumerate(corners))
        b+=f'<path class="d" pathLength="1" style="animation-delay:.45s;animation-duration:1.1s" d="M{bx+bw+14} 28H834" fill="none" stroke="{ac}" stroke-width="1.5" opacity=".8"/>'
        b+=f'<g class="f">{T(t,bx+pad,39.5,"s6",30,tx)}</g>'
        svg(f'title-{k}-{th}',W,H,t,css,b)
# buttons
for i,t in enumerate(('Portfolio','LinkedIn','Email')):
    tw=width(t,'s6',16);w=round(24+tw+10+12+22);h=46;sol=i==0
    fill=ORA if sol else CARD; tc=PANEL if sol else CREAM; ac=PANEL if sol else ORAL
    css='@keyframes sw{0%{transform:translateX(-60px)}22%,100%{transform:translateX('+str(w+60)+'px)}}.sw{animation:sw 6s cubic-bezier(.4,0,.2,1) infinite}'
    d=f'<clipPath id="c"><rect width="{w}" height="{h}" rx="12"/></clipPath>'
    b=f'<rect x=".75" y=".75" width="{w-1.5}" height="{h-1.5}" rx="12" fill="{fill}" stroke="{ORA if sol else LINE}" stroke-width="1.5"/>'
    b+=T(t,24,29,'s6',16,tc)
    ax=24+tw+10+12; ay=h/2
    b+=f'<path d="M{ax-11} {ay+5.5}L{ax} {ay-5.5}M{ax-9} {ay-5.5}H{ax}V{ay+3.5}" fill="none" stroke="{ac}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
    b+=f'<g clip-path="url(#c)"><g class="sw" transform="translate(-60 0)"><path d="M0 {h}L22 0H40L18 {h}Z" fill="#fff" fill-opacity=".14"/></g></g>'
    svg(f'button-{t.lower()}',w,h,t,css,b,d)
