import numpy as np, cv2, os
from PIL import Image, ImageDraw, ImageFont
FD='/home/claude/v2/fonts/'
OUT='/home/claude/v2/assets/'
def font(n,s): return ImageFont.truetype(FD+n+'.ttf',int(round(s)))
BG=(0x1A,0x12,0x0B); PANEL=(0x11,0x0B,0x06); LINE=(0x4D,0x39,0x23); CREAM=(0xF4,0xD9,0xA0); SOFT=(0xE3,0xD7,0xC3); MUTE=(0xB9,0xA3,0x84); ORG=(0xC8,0x79,0x2C); LORG=(0xDE,0x94,0x48)
def chrome(w,h,r,lw):
    """returns alpha mask (float HxW) and ring alpha (float) at render size, supersampled"""
    S=4
    m=Image.new('L',(w*S,h*S),0); ImageDraw.Draw(m).rounded_rectangle([0,0,w*S-1,h*S-1],r*S,fill=255)
    inner=Image.new('L',(w*S,h*S),0); ImageDraw.Draw(inner).rounded_rectangle([lw*S,lw*S,w*S-1-lw*S,h*S-1-lw*S],(r-lw)*S,fill=255)
    m=np.asarray(m.resize((w,h),Image.LANCZOS),np.float32)/255
    i=np.asarray(inner.resize((w,h),Image.LANCZOS),np.float32)/255
    return m, np.clip(m-i,0,1)
class Card:
    def __init__(s,w,h,k=2,r=14,lw=1.5):
        s.w,s.h,s.k=int(round(w*k)),int(round(h*k)),k
        s.mask,s.ring=chrome(s.w,s.h,r*k,lw*k)
        s.ring3=s.ring[...,None]; s.m8=(s.mask*255).astype(np.uint8)
        s.col=np.array(LINE,np.float32)
    def finish(s,rgb):
        """rgb uint8 HxWx3 -> RGBA PIL"""
        f=rgb.astype(np.float32)*(1-s.ring3)+s.col*s.ring3
        a=np.dstack([np.clip(f,0,255).astype(np.uint8),s.m8])
        return Image.fromarray(a,'RGBA')
def base_img(w,h,col=BG): return Image.new('RGB',(w,h),col)
def tw(f,t): return f.getlength(t)
def text(d,x,y,t,f,fill,anchor='ls'): d.text((x,y),t,font=f,fill=fill,anchor=anchor)
def wrap(t,f,w):
    L=['']
    for q in t.split():
        n=(L[-1]+' '+q).strip()
        if f.getlength(n)<=w: L[-1]=n
        else: L.append(q)
    return L
def arrow(img,cx,cy,size,col,lw):
    """small up-right arrow, supersampled"""
    S=6; n=int((size+lw*2)*S)+6
    p=Image.new('L',(n,n),0); d=ImageDraw.Draw(p)
    a=lw*S/2+3; b=n-a
    L=lw*S
    d.line([(a,b),(b,a)],fill=255,width=int(L))
    hd=size*S*.55
    d.line([(b-hd,a),(b,a)],fill=255,width=int(L)); d.line([(b,a),(b,a+hd)],fill=255,width=int(L))
    for (x,y) in ((a,b),(b,a),(b-hd,a),(b,a+hd)): d.ellipse([x-L/2,y-L/2,x+L/2,y+L/2],fill=255)
    p=p.resize((n//S,n//S),Image.LANCZOS)
    img.paste(Image.new('RGB',p.size,col),(int(cx-p.size[0]/2),int(cy-p.size[1]/2)),p)
def small_card_static(card,title,num,cap):
    k=card.k; W,H=card.w,card.h; img=base_img(W,H); d=ImageDraw.Draw(img)
    y0=168*k; px=22*k
    text(d,px,y0+34*k,title,font('s6',18*k),CREAM)
    fn=font('s7',30*k); fc=font('s4',14*k)
    nb=y0+90*k
    text(d,px,nb,num,fn,LORG)
    cx=px+tw(fn,num)+14*k
    lines=wrap(cap,fc,W-px-cx)
    assert len(lines)<=2,lines
    lh=19*k
    for i,l in enumerate(reversed(lines)): text(d,cx,nb-i*lh,l,fc,SOFT)
    arrow(img,W-px-6*k,y0+26*k,13*k,LORG,1.8*k)
    return img
def grade(a,dark=.9,sat=.85,warm=(1.0,0.97,0.9)):
    """a: BGR uint8. slightly darker, warmer, less saturated"""
    f=a.astype(np.float32)
    g=f.mean(axis=2,keepdims=True)
    f=g+sat*(f-g)
    f*=np.array([warm[2],warm[1],warm[0]],np.float32)*dark   # BGR
    return np.clip(f,0,255).astype(np.uint8)
def save_webp(frames,path,dur,q=65,method=4,alpha_q=90):
    frames[0].save(path,save_all=True,append_images=frames[1:],duration=dur,loop=0,quality=q,method=method,alpha_quality=alpha_q,minimize_size=False)
    print(path,os.path.getsize(path)//1024,'KB',len(frames),'frames')
def sheet(frames,path,n=8,cols=4,sw=420):
    idx=np.linspace(0,len(frames)-1,n).astype(int)
    ims=[frames[i].convert('RGB') if hasattr(frames[i],'convert') else frames[i] for i in idx]
    h=int(ims[0].size[1]*sw/ims[0].size[0]); rows=(n+cols-1)//cols
    S=Image.new('RGB',(cols*sw,rows*h),(60,60,60))
    for j,im in enumerate(ims): 
        bg=Image.new('RGB',im.size,(70,70,70)); 
        S.paste(im.resize((sw,h),Image.LANCZOS),((j%cols)*sw,(j//cols)*h))
    S.save(path)
