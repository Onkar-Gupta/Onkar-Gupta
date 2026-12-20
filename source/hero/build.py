import sys,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1)
MODE=sys.argv[1];NF=150;FPS=15
FD='/home/claude/v2/fonts/'
CREAM=(160,217,244);ORA=(44,121,200);LORA=(72,148,222);NB=(6,11,17);MUT=(132,163,185);LINE=(35,57,77);SOFT=(195,215,227)
if MODE=='desktop':
    W,H=1254,660;U=1.5;S=1254/1280;TY=-28;GAP=190;NAMEM=34
else:
    W,H=832,1000;U=2.0;S=0.95;TY=1000-720*0.95-40
d=np.load('det.npz');F=np.load('frames.npy');IDX=d['idx']
exec(open('refine.py').read().split("if __name__")[0].split("d=np.load")[0])
from refine import refine
# ---------- masks, smoothed detections (source series, k=0..150)
import os
if not os.path.exists('masks.npy'):
    np.save('masks.npy',np.stack([refine(F[IDX[k]],d['mask'][k]) for k in range(151)]))
MK=np.load('masks.npy')
def fillholes(m):
    inv=(1-m).astype(np.uint8);n,lab,st,_=cv2.connectedComponentsWithStats(inv,connectivity=4)
    out=m.copy()
    for i in range(1,n):
        x,y,w,h,a=st[i]
        if a<4000 and x>0 and y>0 and x+w<m.shape[1] and y+h<m.shape[0]:out[lab==i]=1
    return out
if not os.path.exists('masks_f.npy'):np.save('masks_f.npy',np.stack([fillholes(m) for m in MK]))
MK=np.load('masks_f.npy')
def sm(a,n=1):
    a=a.astype(np.float64)
    for _ in range(n):
        p=np.concatenate([a[:1],a,a[-1:]]);a=.25*p[:-2]+.5*p[1:-1]+.25*p[2:]
    return a
body=slice(0,150)
LMk=d['lm'].copy();LMk[:,:,0]*=1280;LMk[:,:,1]*=720
LMs=LMk.copy();LMs[:150]=sm(LMk[:150]);LMs[150]=LMs[0]
BX=d['box'].astype(np.float64);BXs=BX.copy();BXs[:150]=sm(BX[:150]);BXs[150]=BXs[0]
SC=d['score'].astype(np.float64);SCs=SC.copy();SCs[:150]=sm(SC[:150]);SCs[150]=SCs[0]
CX=LMk[:,[11,12,23,24],0].mean(1);CXs=CX.copy();CXs[:150]=sm(CX[:150],4);CXs[150]=CXs[0]
VIS=d['vis']
# ---------- geometry
PADT=int(np.ceil(max(TY,0)/S))+8 if TY>0 else 0
PADB=int(np.ceil(max(-(TY+720*S-H),0)/S))+0 if TY+720*S<H else 0
PADLR=300
def plate(f):
    if PADT:
        strip=f[:28];blk=np.concatenate([strip[::-1],strip],0);reps=int(np.ceil(PADT/56))+1
        top=np.concatenate([blk[:, ::-1] if j%2 else blk for j in range(reps)],0)[:PADT][::-1] if False else np.tile(blk,(reps,1,1))[-PADT:]
        f=np.concatenate([top,f],0)
    p=cv2.copyMakeBorder(f,0,PADB,PADLR,PADLR,cv2.BORDER_REFLECT_101)
    if PADT:
        r=np.linspace(0.3,1,PADT)[:,None,None];p[:PADT]=(p[:PADT]*r).astype(np.uint8)
    return p
def affine(k):
    tx=W/2-S*CXs[k]
    return tx,np.float32([[S,0,tx+S*PADLR*0-S*PADLR*0],[0,S,TY]])
def prep(k):
    tx=W/2-S*CXs[k]
    # plate offset: plate origin is at source (-PADLR,-PADT)
    M=np.float32([[S,0,tx-S*PADLR],[0,S,TY-S*PADT]])
    im=cv2.warpAffine(plate(F[IDX[k]]),M,(W,H),flags=cv2.INTER_AREA if S<1 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    m=cv2.warpAffine(MK[k].astype(np.float32),np.float32([[S,0,tx],[0,S,TY]]),(W,H),flags=cv2.INTER_LINEAR)
    m=cv2.GaussianBlur(m,(0,0),1.0*U/1.5)
    A=lambda p:np.c_[p[:,0]*S+tx,p[:,1]*S+TY]
    bx=BXs[k].reshape(2,2);bx=A(bx).reshape(4)
    return dict(im=im.astype(np.float32),m=m,lm=A(LMs[k]),box=bx,sc=SCs[k],vis=VIS[k])
def blend(a,b,w):
    return dict(im=a['im']*(1-w)+b['im']*w,m=a['m']*(1-w)+b['m']*w,lm=a['lm']*(1-w)+b['lm']*w,box=a['box']*(1-w)+b['box']*w,sc=a['sc']*(1-w)+b['sc']*w,vis=a['vis']*(1-w)+b['vis']*w)
K=12
ease=lambda u:np.where(u<.5,4*u**3,1-(-2*u+2)**3/2)
# ---------- static layers
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
vig=0.62-0.14*np.clip(np.abs(xx-W/2)/(W/2),0,1)**2
G=vig[...,None]
def wtxt(txt,font):return font.getlength(txt)
def textimg(items):
    """items: list of (txt,fontfile,size,xy,anchor) -> alpha map float"""
    pass
fs7=lambda s:ImageFont.truetype(FD+'s7.ttf',int(round(s)))
def name_layer():
    N=Image.new('L',(W,H),0);dr=ImageDraw.Draw(N)
    if MODE=='desktop':
        avail=(W-2*NAMEM-GAP)/2
        f=avail/max(fs7(100).getlength('ONKAR'),fs7(100).getlength('GUPTA'))*100
        font=fs7(f);cy=(219.5+0.3*(422.5-219.5))*S+TY
        bb=font.getbbox('ONKAR',anchor='ls');capc=(bb[1]+bb[3])/2  # relative to baseline
        base=cy-capc
        wo=font.getlength('ONKAR');wg=font.getlength('GUPTA');extra=(wo-wg)/4
        dr.text((NAMEM,base),'ONKAR',font=font,fill=255,anchor='ls')
        gx=W-NAMEM-wo
        for i,ch in enumerate('GUPTA'):
            dr.text((gx+font.getlength('GUPTA'[:i])+i*extra,base),ch,font=font,fill=255,anchor='ls')
        info=(f,base)
    else:
        avail=W-2*30
        f=avail/max(fs7(100).getlength('ONKAR'),fs7(100).getlength('GUPTA'))*100
        font=fs7(f);bb=font.getbbox('ONKAR',anchor='ls');cap=-bb[1]
        top=NAME_TOP;b1=top+cap;b2=b1+cap+int(0.17*cap)
        dr.text((W/2,b1),'ONKAR',font=font,fill=255,anchor='ms')
        dr.text((W/2,b2),'GUPTA',font=font,fill=255,anchor='ms')
        info=(f,b1,b2)
    print('name',info)
    return np.asarray(N,np.float32)/255
NAME_TOP=int(sys.argv[2]) if len(sys.argv)>2 else 50
Nf=name_layer()
Nb=(Nf>.5).astype(np.uint8)
ring=cv2.morphologyEx(Nb,cv2.MORPH_GRADIENT,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(int(2*U)+1,int(2*U)+1)))
Nline=cv2.GaussianBlur(ring.astype(np.float32),(0,0),0.6)
Nline=np.clip(Nline*1.4,0,1)
# bottom text
def fnt(n,s):return ImageFont.truetype(FD+n+'.ttf',int(round(s*U)))
if MODE=='desktop':
    ml=28*U;mb=28*U
    role=('Computer Vision & AI Engineer',fnt('s6',20));tag=('Computer vision, tested before it is trusted.',fnt('s4',14.5))
    ro_font=fnt('m4',13)
    yt=H-mb;yr=yt-15*U*1.7
    items=[(role[0],role[1],(ml,yr)),(tag[0],tag[1],(ml,yt))]
    ro_xy=(W-ml,yt);ro_anchor='rs'
else:
    ml=16*U
    role=('Computer Vision & AI Engineer',fnt('s6',20));tag=('Computer vision, tested before it is trusted.',fnt('s4',15))
    ro_font=fnt('m4',13)
    yb=H-14*U;ro_xy=(W-ml,yb);ro_anchor='rs'
    yt=yb-13*U*1.9;yr=yt-15*U*1.9
    items=[(role[0],role[1],(ml,yr)),(tag[0],tag[1],(ml,yt))]
T=Image.new('L',(W,H),0);dr=ImageDraw.Draw(T)
for t,f,xy in items:dr.text(xy,t,font=f,fill=255,anchor='ls')
Tm=np.asarray(T,np.float32)/255
# gradient
if MODE=='desktop':
    gl=np.clip((yy-(H-260*U/1.5))/(260*U/1.5),0,1)**0.6*np.clip(1.0-(xx/W)/0.75,0,1)**0.6
    gr=np.clip((yy-(H-120*U/1.5))/(120*U/1.5),0,1)*np.clip((xx/W-0.55)/0.45,0,1)*0.8
else:
    gl=np.clip((yy-(H-190))/(190),0,1)**1.3*0.85
    gr=0
GR=np.clip(np.maximum(gl*0.97,gr),0,.95)**1.0
GR=cv2.GaussianBlur(GR.astype(np.float32),(0,0),3)
MODES=['detect / YOLOX-s','pose / MediaPipe','edges / Canny','segment / MediaPipe']
def readimg(txt):
    I=Image.new('L',(W,H),0);dr=ImageDraw.Draw(I);dr.text(ro_xy,txt,font=ro_font,fill=255,anchor=ro_anchor)
    bb=dr.textbbox(ro_xy,txt,font=ro_font,anchor=ro_anchor);return np.asarray(I,np.float32)/255,bb
RO=[readimg(t) for t in MODES]
# rounded corners
def rr_alpha(inset=0.):
    ss=4;I=Image.new('L',(W*ss,H*ss),0);r=14*U*ss
    ImageDraw.Draw(I).rounded_rectangle([inset*ss,inset*ss,W*ss-1-inset*ss,H*ss-1-inset*ss],radius=max(r-inset*ss,1),fill=255)
    return np.asarray(I.resize((W,H),Image.LANCZOS),np.float32)/255
RA=rr_alpha(0);LW=1.5*U;RI=rr_alpha(LW);RING=np.clip(RA-RI,0,1)
# ---------- views
BGD=np.array(NB,np.float32)*1.0
BONES=[(0,1),(1,2),(2,3),(3,7),(0,4),(4,5),(5,6),(6,8),(11,12),(11,13),(13,15),(15,17),(15,19),(15,21),(17,19),(12,14),(14,16),(16,18),(16,20),(16,22),(18,20),(11,23),(12,24),(23,24),(23,25),(24,26),(25,27),(26,28),(27,29),(28,30),(29,31),(30,32),(27,31),(28,32)]
def clean(E,minpx):
    n,lab,st,_=cv2.connectedComponentsWithStats(E,connectivity=8)
    keep=np.zeros(n,np.uint8);keep[1:]=(st[1:,4]>=minpx);return (keep[lab]*255).astype(np.uint8)
def edges(im8,lo,hi,blur=1.0):
    big=cv2.resize(im8,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC)
    g=cv2.cvtColor(big,cv2.COLOR_BGR2GRAY);g=cv2.GaussianBlur(g,(0,0),blur*2)
    E=clean(cv2.Canny(g,lo,hi),int(60*U/1.5))
    E=cv2.dilate(E,np.ones((3,3),np.uint8))
    return cv2.resize(E,(im8.shape[1],im8.shape[0]),interpolation=cv2.INTER_AREA)
def over(base,col,a):
    return base*(1-a[...,None])+np.array(col,np.float32)*a[...,None]
def shadowed(base,m,k=.5,r=9):
    s=cv2.GaussianBlur(m,(0,0),r*U/1.5)
    return base*(1-k*s[...,None])
def view_detect(P):
    im=P['im'];m=P['m'][...,None]
    base=im*G;base=over(base,CREAM,Nf);base=shadowed(base,P['m'],.55)
    out=base*(1-m)+im*m
    return out
def lines(img,pts,thick,col):pass
def draw_box(out,P):
    x1,y1,x2,y2=P['box'];y1=max(y1,3*U/1.5);x1=max(x1,3);x2=min(x2,W-4);y2=min(y2,H-4);c=ORA;L=int(30*U/1.5);t=int(round(3*U/1.5))+1
    o=np.zeros((H,W,4),np.uint8)
    def ln(a,b,col,th):cv2.line(o,(int(a[0]),int(a[1])),(int(b[0]),int(b[1])),col+(255,),th,cv2.LINE_AA)
    # thin line
    th=max(1,int(round(1.0*U/1.5)))
    for a,b in(((x1,y1),(x2,y1)),((x2,y1),(x2,y2)),((x2,y2),(x1,y2)),((x1,y2),(x1,y1))):ln(a,b,ORA,th)
    al=o[...,3:4].astype(np.float32)/255*.55
    out=out*(1-al)+np.array(ORA,np.float32)*al
    o=np.zeros((H,W,4),np.uint8)
    for (cx,cy,sx,sy) in((x1,y1,1,1),(x2,y1,-1,1),(x1,y2,1,-1),(x2,y2,-1,-1)):
        ln((cx,cy),(cx+sx*L,cy),ORA,t);ln((cx,cy),(cx,cy+sy*L),ORA,t)
    al=o[...,3:4].astype(np.float32)/255
    out=out*(1-al)+np.array(ORA,np.float32)*al
    # tag
    txt=f"engineer {P['sc']:.2f}";f=ro_font if False else fnt('m5',13)
    tw=int(f.getlength(txt));pad=int(6*U/1.5);th_=int(23*U/1.5)
    tx0=int(round(x1));ty0=int(round(y1))
    I=Image.new('RGBA',(tw+2*pad,th_),ORA[::-1]+(255,));dr=ImageDraw.Draw(I);dr.text((pad,th_/2+1),txt,font=f,fill=NB[::-1],anchor='lm')
    a=np.asarray(I,np.float32);reg=out[ty0:ty0+th_,tx0:tx0+tw+2*pad]
    out[ty0:ty0+th_,tx0:tx0+tw+2*pad]=a[...,2::-1][...,:3][:reg.shape[0],:reg.shape[1]]
    return out
def view_pose(P):
    im=P['im'];m=P['m'][...,None]
    base=np.ones_like(im)*np.array((8,13,20),np.float32)
    base=over(base,CREAM,Nf*0.92)
    base=shadowed(base,P['m'],.6)
    out=base*(1-m)+(im*0.42+np.array((6,10,14),np.float32))*m
    lm=P['lm'];vis=P['vis']
    lay=np.zeros((H,W,4),np.uint8);dark=np.zeros((H,W),np.uint8)
    th=max(2,int(round(2.4*U/1.5)))
    for a,b in BONES:
        if vis[a]<.25 or vis[b]<.25:continue
        pa=tuple(int(round(v)) for v in lm[a]);pb=tuple(int(round(v)) for v in lm[b])
        cv2.line(dark,pa,pb,255,th+int(3*U/1.5),cv2.LINE_AA);cv2.line(lay,pa,pb,CREAM+(255,),th,cv2.LINE_AA)
    out=out*(1-(dark[...,None].astype(np.float32)/255)*.55)
    al=lay[...,3:4].astype(np.float32)/255;out=out*(1-al)+lay[...,:3].astype(np.float32)*al
    lay=np.zeros((H,W,4),np.uint8);dark=np.zeros((H,W),np.uint8)
    for i in range(33):
        if vis[i]<.25:continue
        r=int(round((4.6 if i in(11,12,13,14,15,16,23,24,25,26,27,28) else 3.0)*U/1.5))
        p=tuple(int(round(v)) for v in lm[i]);cv2.circle(dark,p,r+int(2*U/1.5),255,-1,cv2.LINE_AA);cv2.circle(lay,p,r,ORA+(255,),-1,cv2.LINE_AA)
    out=out*(1-(dark[...,None].astype(np.float32)/255)*.6)
    al=lay[...,3:4].astype(np.float32)/255;out=out*(1-al)+lay[...,:3].astype(np.float32)*al
    return out
AMB=np.array((70,150,225),np.float32)
def view_edges(P):
    im8=P['im'].astype(np.uint8);E=edges(im8,22,60,1.0)
    Ef=np.clip(E.astype(np.float32)/255*1.5,0,1)
    Ef=cv2.GaussianBlur(Ef,(0,0),0.4)
    m=P['m'][...,None]
    base=np.ones_like(P['im'])*np.array((7,11,16),np.float32)
    base=over(base,CREAM,Nline*0.85)
    base=base*(1-m)+np.array((9,14,20),np.float32)*m
    return over(base,tuple(AMB),Ef*.92)
def view_seg(P):
    im8=P['im'].astype(np.uint8);m=P['m'][...,None];mb=(P['m']>.5).astype(np.uint8)
    Eall=edges(im8,22,60,1.0).astype(np.float32)/255
    Eall=np.clip(Eall*1.6,0,1)
    base=np.ones_like(P['im'])*np.array((7,11,16),np.float32)
    base=over(base,tuple(AMB),np.clip(Eall*1.3,0,1)*.28*(1-P['m']))
    base=over(base,CREAM,Nline*0.6)
    base=shadowed(base,P['m'],.5,7)
    g=cv2.cvtColor(im8,cv2.COLOR_BGR2GRAY).astype(np.float32);g=cv2.GaussianBlur(g,(0,0),2.0*U/1.5)
    cols=np.array([(78,118,158),(116,168,206),(160,217,244)],np.float32)
    q=np.digitize(g,[105,170])  # 0 shade,1 mid,2 light
    qs=[cv2.GaussianBlur((q==j).astype(np.float32),(0,0),2.2*U/1.5) for j in range(3)]
    tot=qs[0]+qs[1]+qs[2]+1e-4
    sil=sum(qs[j][...,None]*cols[j] for j in range(3))/tot[...,None]
    er=cv2.erode(mb,np.ones((int(7*U/1.5),)*2,np.uint8)).astype(np.float32)
    Ei=edges(im8,30,75,1.8)[...,].astype(np.float32)/255*er
    Ei=cv2.GaussianBlur(Ei,(0,0),0.5)
    sil=over(sil,(40,66,96),np.clip(Ei*1.2,0,1)*.45)
    return base*(1-m)+sil*m
VIEWS=[view_detect,view_pose,view_edges,view_seg]
def view_img(v,P):
    o=VIEWS[v](P)
    if v==0:o=draw_box(o,P)
    return o
# ---------- timeline
def frame_for(i,P):
    t=i/FPS;k=int(t//2.5)%4;u=(t-2.5*int(t//2.5))/0.9
    BW=max(3,int(round(3*U/1.5)))
    if u<1:
        e=float(ease(np.clip(u,0,1)));xb=-BW+e*(W+2*BW)
        prev=(k-1)%4;xi=int(round(xb))
        A=view_img(k,P);B=view_img(prev,P)
        out=B.copy();x0=max(0,min(W,xi));out[:,:x0]=A[:,:x0]
        rv=k if (xb>(RO[k][1][0]+RO[k][1][2])/2 and True) else prev
        # readout switches as bar crosses its centre
        cxr=(RO[k][1][0]+RO[k][1][2])/2
        rv=k if xb>cxr else prev
        bar=True
    else:
        out=view_img(k,P);rv=k;bar=False;xb=0
    # global overlay: gradient, text
    out=out*(1-GR[...,None])+np.array(NB,np.float32)*GR[...,None]
    out=over(out,CREAM,Tm);r=RO[rv][0];out=over(out,SOFT if False else CREAM,r*0.0)
    out=over(out,MUT if False else SOFT,r)
    if bar:
        x0=int(round(xb-BW/2));
        for x in range(max(0,x0),min(W,x0+BW)):out[:,x]=ORA
        # soft trailing band
        bw=int(14*U/1.5)
        xs=np.arange(max(0,x0-bw),min(W,max(0,x0)))
        if len(xs):
            a=np.linspace(0,.22,len(xs),dtype=np.float32)[None,:,None];out[:,xs]=out[:,xs]*(1-a)+np.array(ORA,np.float32)*a
    return out
def finish(out):
    rgb=np.clip(out,0,255).astype(np.float32)
    rgb=rgb*(1-RING[...,None])+np.array(LINE,np.float32)*RING[...,None]
    rgba=np.dstack([rgb[...,::-1],RA*255]).astype(np.uint8)
    return rgba
if __name__=='__main__':
    import time;os.makedirs(f'fr_{MODE}',exist_ok=True)
    which=[int(a) for a in sys.argv[3].split(',')] if len(sys.argv)>3 else list(range(NF))
    t0=time.time()
    P0=prep(150)
    # source sample for output frame i is k=i
    cache={}
    for i in which:
        P=prep(i)
        if i>=NF-K:
            w=(i-(NF-K)+1)/(K+1);w=float(ease(np.array(w)));P=blend(P,P0,w)
        out=finish(frame_for(i,P))
        Image.fromarray(out).save(f'fr_{MODE}/{i:03d}.png',compress_level=1)
        if i%10==0:print(i,time.time()-t0,flush=True)
