from lib import *
import sys, glob
which=sys.argv[1]; mode=sys.argv[2]; q=int(sys.argv[3]) if len(sys.argv)>3 else 60
fr=sorted(glob.glob('/home/claude/src/ppe-compliance-detection/docs/replay/frames/*.webp'))
SRC=[np.asarray(Image.open(f).convert('RGB'))[:,:,::-1].copy() for f in fr]
M=len(SRC); N=6; FPS=12; NF=M-N; T=NF/FPS
SENT="The training data mattered far more than the choice of YOLO version."
L1="swap the dataset: up to 0.40 mAP50"; L2="swap the YOLO version: under 0.02"
def ease_out(x): x=min(max(x,0),1); return 1-(1-x)**3
def ease_io(x): x=min(max(x,0),1); return x*x*(3-2*x)
def prog(t,start):
    # grows from start, retracts at the end of the loop
    g=ease_out((t-start)/1.2); r=1-ease_io((t-(T-0.95))/0.85)
    return g*r
if which=='wide':
    k=1.5; card=Card(836,330,k); W,H=card.w,card.h
    px=int(284*k); pw=W-px
    base=base_img(W,H); d=ImageDraw.Draw(base)
    pad=24*k
    text(d,pad,38*k,'MSc dissertation',font('m4',13*k),MUTE)
    ft=font('s6',22*k); print('title w',tw(ft,'PPE compliance detection')/k)
    text(d,pad,76*k,'PPE compliance detection',ft,CREAM)
    fn=font('s7',52*k); nb=146*k
    text(d,pad,nb,'18',fn,LORG); text(d,pad+tw(fn,'18')+12*k,nb,'training runs',font('s4',15*k),SOFT)
    fs=font('s4',14*k); sy=182*k
    ls=wrap(SENT,fs,300*k)
    for i,l in enumerate(ls): text(d,pad,sy+i*20*k,l,fs,SOFT)
    by=sy+(len(ls)-1)*20*k+36*k
    fl=font('s4',12.5*k)
    text(d,pad,by,L1,fl,SOFT); text(d,pad,by+36*k,L2,fl,SOFT)
    Lmax=290*k; bh=6*k
    bars=[(by+9*k,LORG,.40),(by+45*k,MUTE,.02)]
    for yy,c,v in bars:
        d.rounded_rectangle([pad,yy,pad+Lmax,yy+bh],bh/2,fill=(0x33,0x25,0x16))
    sc=H/370; sw=int(round(800*sc)); x0=int(90*sc)
    ramp=np.clip(np.arange(pw)/(90*k),0,1); ramp=(ramp*ramp*(3-2*ramp))[None,:,None].astype(np.float32)
    # soft dark corner top right
    yy_,xx_=np.mgrid[0:H,0:pw].astype(np.float32)
    dist=np.hypot(pw-xx_,yy_)/(120*k); cor=(0.6*np.clip(1-dist,0,1)**1.5)[...,None]
    def pic(a):
        c=cv2.GaussianBlur(cv2.resize(a[20:390],(sw,H),interpolation=cv2.INTER_CUBIC),(0,0),0.7)[:,x0:x0+pw]
        c=grade(c,dark=.88,sat=.88,warm=(1.03,.97,.88)).astype(np.float32)
        return (c*(1-cor)+np.array(BG[::-1],np.float32)*cor).astype(np.uint8)
    def place(f,p):
        bg=f[:,px:].astype(np.float32)
        f[:,px:]=np.clip(bg+(p.astype(np.float32)-bg)*ramp,0,255).astype(np.uint8)
        pil=Image.fromarray(f[:,:,::-1]); arrow(pil,W-24*k,28*k,13*k,LORG,1.8*k); f[:]=np.asarray(pil)[:,:,::-1]
    def addbars(f,t):
        pil=Image.fromarray(f[:,:,::-1]); dd=ImageDraw.Draw(pil)
        for i,(yy,c,v) in enumerate(bars):
            pr=prog(t,0.35+0.25*i); w=Lmax*(v/.40)*pr
            if w>=1: dd.rounded_rectangle([pad,yy,pad+max(w,bh),yy+bh],bh/2,fill=c)
        f[:]=np.asarray(pil)[:,:,::-1]
else:
    k=2; card=Card(416,470,k); W,H=card.w,card.h; PHh=182*k
    base=base_img(W,H); d=ImageDraw.Draw(base); pad=22*k
    y=182
    text(d,pad,(y+32)*k,'MSc dissertation',font('m4',13*k),MUTE)
    ft=font('s6',24*k); text(d,pad,(y+64)*k,'PPE compliance detection',ft,CREAM)
    fn=font('s7',52*k); nb=(y+124)*k
    text(d,pad,nb,'18',fn,LORG); text(d,pad+tw(fn,'18')+12*k,nb,'training runs',font('s4',15*k),SOFT)
    fs=font('s4',14*k); lines=wrap(SENT,fs,(416-44)*k)
    for i,l in enumerate(lines): text(d,pad,(y+154+i*20)*k,l,fs,SOFT)
    by=(y+154+(len(lines)-1)*20+34)*k
    fl=font('s4',12.5*k); text(d,pad,by,L1,fl,SOFT); text(d,pad,by+38*k,L2,fl,SOFT)
    Lmax=(416-44)*k; bh=6*k
    bars=[(by+9*k,LORG,.40),(by+47*k,MUTE,.02)]
    for yy,c,v in bars: d.rounded_rectangle([pad,yy,pad+Lmax,yy+bh],bh/2,fill=(0x33,0x25,0x16))
    arrow(base,W-pad-6*k,(y+22)*k,13*k,LORG,1.8*k)
    px=0
    fade=np.clip((PHh-np.arange(PHh))/(26*k),0,1); fade=(fade*fade*(3-2*fade))[:,None,None].astype(np.float32)
    def pic(a):
        c=cv2.GaussianBlur(cv2.resize(a[30:380],(W,PHh),interpolation=cv2.INTER_CUBIC),(0,0),0.7)
        return grade(c,dark=.88,sat=.88,warm=(1.03,.97,.88))
    def place(f,p):
        bg=np.array(BG[::-1],np.float32)
        f[:PHh]=np.clip(bg+(p.astype(np.float32)-bg)*fade,0,255).astype(np.uint8)
    def addbars(f,t):
        pil=Image.fromarray(f[PHh:,:,::-1]); dd=ImageDraw.Draw(pil)
        for i,(yy,c,v) in enumerate(bars):
            pr=prog(t,0.35+0.25*i); w=Lmax*(v/.40)*pr
            if w>=1: dd.rounded_rectangle([pad,yy-PHh,pad+max(w,bh),yy-PHh+bh],bh/2,fill=c)
        f[PHh:]=np.asarray(pil)[:,:,::-1]
P=[pic(a) for a in SRC]
bs=np.asarray(base)[:,:,::-1].copy()
def build(j,t):
    if j<N:
        a=(j+1)/(N+1); a=a*a*(3-2*a); p=cv2.addWeighted(P[M-N+j],1-a,P[j],a,0)
    else: p=P[j]
    f=bs.copy(); addbars(f,t); place(f,p); return card.finish(f[:,:,::-1])
if mode=='sheet':
    ids=[int(x) for x in np.linspace(0,NF-1,8)]
    frs=[build(j,j/FPS) for j in ids]; sheet(frs,f'ppe_{which}_sheet.png',6,2 if which=='wide' else 3,sw=800 if which=='wide' else 400); frs[3].save(f'ppe_{which}_full.png')
else:
    frs=[build(j,j/FPS) for j in range(NF)]
    save_webp(frs,OUT+('ppe.webp' if which=='wide' else 'ppe-mobile.webp'),int(round(1000/FPS)),q=q)
    build(100,2.5).save(OUT+('ppe-still.webp' if which=='wide' else 'ppe-mobile-still.webp'),quality=82,alpha_quality=95)
