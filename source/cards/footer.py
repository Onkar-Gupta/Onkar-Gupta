from lib import *
import sys, subprocess, math
which=sys.argv[1]; mode=sys.argv[2]; q=int(sys.argv[3]) if len(sys.argv)>3 else 50
MIRROR=True
T0,T1=10.4,12.0
cache='b1seg2.npy'
if not os.path.exists(cache):
    raw=subprocess.run(['ffmpeg','-v','error','-ss',str(T0-0.05),'-t',str(T1-T0+0.2),'-i','/home/claude/src/portfolio/media/film-b1.mp4','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
    arr=np.frombuffer(raw,np.uint8).reshape(-1,720,1280,3); np.save(cache,arr)
SEG=np.load(cache); print(SEG.shape)
OFF=0.05  # seg index 0 is at T0-0.05
def srcframe(t):
    p=(t-(T0-0.05))*24; p=min(max(p,0),len(SEG)-1.001); i=int(p); f=p-i
    return cv2.addWeighted(SEG[i],1-f,SEG[i+1],f,0) if f>0.02 else SEG[i]
# tracking keys (unmirrored cx, cy as fractions of source)
KT=[10.4,11.0,11.5,12.0]; KX=[.40,.47,.52,.54]; KY=[.40,.54,.63,.68]
def track(t):
    cx=np.interp(t,KT,KX); cy=np.interp(t,KT,KY)
    cx=np.convolve  # placeholder
    return None
def keys(t):
    return float(np.interp(t,KT,KX)),float(np.interp(t,KT,KY))
if which=='wide':
    k=1.5; card=Card(836,260,k); W,H=card.w,card.h; FPS=10; LOOP=7.0; zoom=1.12; ax=.78; ay=.50
    TS=34; ES=16
else:
    k=2; card=Card(416,300,k); W,H=card.w,card.h; FPS=10; LOOP=8.0; zoom=1.45; ax=.5; ay=.36
    TS=24; ES=15
Wc=1280/zoom; Hc=Wc*H/W
def crop(img,t):
    cx,cy=keys(t)
    if MIRROR: cx=1-cx
    x0=min(max(cx*1280-ax*Wc,0),1280-Wc); y0=min(max(cy*720-ay*Hc,0),720-Hc)
    if MIRROR: img=img[:,::-1]
    M=np.float32([[W/Wc,0,-x0*W/Wc],[0,H/Hc,-y0*H/Hc]])
    return cv2.warpAffine(np.ascontiguousarray(img),M,(W,H),flags=cv2.INTER_AREA if False else cv2.INTER_CUBIC)
# overlay: gradient + text
ov=Image.new('RGBA',(W,H),(0,0,0,0))
bg=np.array(PANEL[::-1],np.float32)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
if which=='wide':
    a=np.clip(1-(xx/W-0.10)/0.55,0,1); a=0.93*a*a*(3-2*a)   # soft dark gradient left
else:
    a=np.clip((yy/H-0.30)/0.55,0,1); a=0.92*a*a*(3-2*a)
A=a[...,None]
txt=Image.new('L',(W,H),0)
tl=Image.new('RGB',(W,H),(0,0,0)); d=ImageDraw.Draw(tl)
ft=font('s7',TS*k); fe=font('m5',ES*k)
if which=='wide':
    lines=['Let\'s build something','that works.']; x=34*k; lh=42*k
    y0=(260/2-34)*k   # block centred
    ys=[y0+0*lh,y0+lh]; ye=y0+lh+36*k
else:
    lines=['Let\'s build something','that works.']; x=22*k; lh=30*k
    ye=(300-26)*k; ys=[ye-34*k-lh,ye-34*k]
    # ensure fit
for l,yb in zip(lines,ys): d.text((x,yb),l,font=ft,fill=CREAM,anchor='ls')
d.text((x,ye),'onkar.gupta.ai@gmail.com',font=fe,fill=LORG,anchor='ls')
print('title w',[ft.getlength(l)/k for l in lines],'email w',fe.getlength('onkar.gupta.ai@gmail.com')/k)
tmask=Image.new('L',(W,H),0); dm=ImageDraw.Draw(tmask)
for l,yb in zip(lines,ys): dm.text((x,yb),l,font=ft,fill=255,anchor='ls')
dm.text((x,ye),'onkar.gupta.ai@gmail.com',font=fe,fill=255,anchor='ls')
tarr=np.asarray(tl)[:,:,::-1].astype(np.float32); tm=(np.asarray(tmask,np.float32)/255)[...,None]
NF=int(LOOP*FPS)
def build(j):
    u=j/NF; s=(1-math.cos(2*math.pi*u))/2; t=T0+(T1-T0)*s
    f=crop(srcframe(t),t)
    f=cv2.GaussianBlur(f,(0,0),0.8)
    f=grade(f,dark=.9,sat=.9,warm=(1.02,.97,.9)).astype(np.float32)
    f=f*(1-A)+bg*A
    f=f*(1-tm)+tarr*tm
    return card.finish(np.clip(f,0,255).astype(np.uint8)[:,:,::-1])
name='footer' if which=='wide' else 'footer-mobile'
if mode=='sheet':
    ids=[int(x) for x in np.linspace(0,NF-1,NF//2,endpoint=False)][:8] if False else [0,10,20,30,40,50,60,70]
    frs=[build(j) for j in ids]; sheet(frs,f'footer_{which}_sheet.png',8,2 if which=='wide' else 4,sw=800 if which=='wide' else 400)
else:
    frs=[build(j) for j in range(NF)]
    save_webp(frs,OUT+name+'.webp',int(1000/FPS),q=q)
    build(int(NF*0.27)).save(OUT+name+'-still.webp',quality=82,alpha_quality=95)
