import uharfbuzz as hb, html
FD='/home/claude/v2/fonts/'; OUT='/home/claude/v2/assets/'
F={n:hb.Font(hb.Face(hb.Blob.from_file_path(FD+f'{n}.ttf'))) for n in('s4','s6','s7','m4','m5')}
def shape(t,f):
    b=hb.Buffer();b.add_str(t);b.guess_segment_properties();hb.shape(F[f],b,{'kern':True,'liga':False});return b
def width(t,f,s): return sum(p.x_advance for p in shape(t,f).glyph_positions)*s/F[f].face.upem
def T(t,x,y,f,s,fill,anchor='s',extra=''):
    if anchor=='e': x-=width(t,f,s)
    if anchor=='m': x-=width(t,f,s)/2
    k=s/F[f].face.upem; b=shape(t,f); d=[]; cx=0
    r=lambda v:f'{v:.1f}'.rstrip('0').rstrip('.')
    for i,p in zip(b.glyph_infos,b.glyph_positions):
        ox=x+cx*k
        P=lambda a,c:f'{r(ox+a*k)} {r(y-c*k)}'
        df=hb.DrawFuncs()
        df.set_move_to_func(lambda a,c,_:d.append('M'+P(a,c)))
        df.set_line_to_func(lambda a,c,_:d.append('L'+P(a,c)))
        df.set_quadratic_to_func(lambda a,c,e,g,_:d.append('Q'+P(a,c)+' '+P(e,g)))
        df.set_cubic_to_func(lambda a,c,e,g,h,j,_:d.append('C'+P(a,c)+' '+P(e,g)+' '+P(h,j)))
        df.set_close_path_func(lambda _:d.append('Z'))
        F[f].draw_glyph(i.codepoint,df)
        cx+=p.x_advance
    return f'<path fill="{fill}" {extra} d="{"".join(d)}"/>'
def wrap(t,f,s,w):
    L=['']
    for q in t.split():
        n=(L[-1]+' '+q).strip()
        if width(n,f,s)<=w: L[-1]=n
        else: L.append(q)
    return L
RM='@media(prefers-reduced-motion:reduce){*{animation:none!important}}'
def svg(name,w,h,title,css,body,defs=''):
    s=(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img"><title>{html.escape(title)}</title>'
       f'<style>{css}{RM}</style>{"<defs>"+defs+"</defs>" if defs else ""}{body}</svg>')
    open(OUT+name+'.svg','w').write(s); return len(s.encode())
LOOP=9.0
def pc(s): return f'{s/LOOP*100:.2f}%'
def kf(name,frames,loop=LOOP):
    """frames: [(sec, 'css props')...]; first = state at loop start and end, last held until the fade, then reset"""
    P=lambda s:f'{s/loop*100:.2f}%'
    o=''.join(f'{P(s)}{{{p}}}' for s,p in frames)
    o+=f'{P(8.74)}{{{frames[-1][1]}}}{P(8.9)},100%{{{frames[0][1]}}}'
    return f'@keyframes {name}{{{o}}}'
CARD='#1A120B';PANEL='#110B06';LINE='#4D3923';CREAM='#F4D9A0';SOFT='#E3D7C3';MUTE='#B9A384';ORA='#C8792C';ORAL='#DE9448'
FADE=f'@keyframes fade{{0%{{opacity:0}}3%{{opacity:1}}90%{{opacity:1}}97%,100%{{opacity:0}}}}.fade{{animation:fade 9s ease-in-out infinite}}'
def card(name,title,num,cap,pic,css,defs='',alt=''):
    nx=22; nw=width(num,'s7',30); cx=nx+nw+14
    lines=wrap(cap,'s4',14,416-22-cx)
    assert len(lines)<=2,(name,lines)
    base=256; y0=base-10-(len(lines)-1)*9.5
    o=f'<rect width="416" height="290" rx="14" fill="{CARD}"/><g clip-path="url(#cc)"><rect width="416" height="168" fill="{PANEL}"/>{pic}</g>'
    o+=T(title,22,204,'s6',18,CREAM)+T(num,nx,base,'s7',30,ORAL)
    for i,l in enumerate(lines): o+=T(l,cx,y0+i*19,'s4',14,SOFT)
    o+=f'<path d="M383 197L394 186M385 186H394V195" fill="none" stroke="{ORAL}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
    o+=f'<rect x=".75" y=".75" width="414.5" height="288.5" rx="14" fill="none" stroke="{LINE}" stroke-width="1.5"/>'
    return svg(name,416,290,alt or f'{title}: {num} {cap}',css,o,'<clipPath id="cc"><rect width="416" height="290" rx="14"/></clipPath>'+defs)
