from lib import *
import sys, glob, math
card=Card(416,290); W,H=card.w,card.h; PH=336
base=small_card_static(card,'Recommendation engine','0.296','NDCG@10 on MovieLens, against 0.225 for the SVD baseline')
base=np.asarray(base)[:,:,::-1].copy()
fs=sorted(glob.glob('/home/claude/src/recommendation-engine/rec_engine/static/genres/*.png'))
TW,TH=240,260   # pitch
def tile(f):
    im=np.asarray(Image.open(f).convert('RGB').resize((219,240),Image.LANCZOS))[:,:,::-1].copy()
    # grade toward palette: warm, darker
    t=grade(im,dark=.92,sat=.72,warm=(1.05,.95,.8))
    # rounded tile with 10px pad, on panel colour
    T=np.zeros((TH,TW,3),np.uint8); T[:]=BG[::-1]
    T[10:10+240,10:10+219]=t[:, :]  # 240 high ->10..250
    m=Image.new('L',(TW*3,TH*3),0); ImageDraw.Draw(m).rounded_rectangle([6*3,6*3,(TW-7)*3,(TH-7)*3],16*3,fill=255)
    m=np.asarray(m.resize((TW,TH),Image.LANCZOS),np.float32)/255
    return T,m
tiles=[tile(f) for f in fs]
NG=18; COLS,ROWS=24,14
# endless lattice: genre idx=(c+5r)%18 ; drift (-5 cols,+1 row) per loop is identity
tex=np.zeros((ROWS*TH,COLS*TW,3),np.float32)
texm=np.zeros((ROWS*TH,COLS*TW),np.float32)
for r in range(ROWS):
    for c in range(COLS):
        T,m=tiles[(c+5*r)%NG]
        tex[r*TH:(r+1)*TH,c*TW:(c+1)*TW]=T; texm[r*TH:(r+1)*TH,c*TW:(c+1)*TW]=m
tex8=np.clip(tex,0,255).astype(np.uint8)
bgc=np.array(PANEL[::-1],np.float32)
FPS=10; LOOP=9.0; NF=int(round(FPS*LOOP))
S0,TH_,PHI,F_,D_=0.6,math.radians(-24),math.radians(56),700.0,700.0
def render(u,_=None):
    sx=5*TW*u; sy=-TH*u
    cx=3*TW+sx+1600; cy=4*TH+sy+1200
    c,s_=math.cos(TH_),math.sin(TH_)
    # tex -> plane (X,Y,1)
    A=np.array([[S0*c,-S0*s_,0],[S0*s_,S0*c,0],[0,0,1]])@np.array([[1,0,-cx],[0,1,-cy],[0,0,1]])
    sp,cp=math.sin(PHI),math.cos(PHI); v0=PH*0.5; u0=W/2
    Pm=np.array([[F_,-u0*sp,u0*D_],[0,F_*cp-v0*sp,v0*D_],[0,-sp,D_]])
    return Pm@A
def draw(fi,part=None):
    u=fi/NF; t=u*LOOP
    Hm=render(u,None)
    img=cv2.warpPerspective(tex8,Hm,(W,PH),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT).astype(np.float32)
    msk=cv2.warpPerspective(texm,Hm,(W,PH),flags=cv2.INTER_LINEAR)[...,None]
    # depth shading: darker toward top
    yy=np.linspace(0,1,PH,dtype=np.float32)[:,None,None]
    depth=0.5+0.5*np.clip(yy*1.3,0,1)
    xx=np.linspace(-1,1,W,dtype=np.float32)[None,:,None]
    vig=1-0.25*np.abs(xx)**2
    # highlight timeline
    ev=[(1.3,0),(4.3,1),(7.3,2)]
    k=0.0; cur=None
    for (t0,idx) in ev:
        d=t-t0
        if -0.1<=d<=1.9:
            e=smooth(np.clip(d/.55,0,1))*(1-smooth(np.clip((d-1.3)/.55,0,1)))
            if e>k: k=e;cur=idx
    dim=0.68-0.28*k
    out=bgc+(img-bgc)*msk
    out=out*dim*depth*vig
    out=cv2.GaussianBlur(np.clip(out,0,255),(0,0),1.5)
    if cur is not None and k>0:
        out=lift(out,u,cur,k,Hm)
    return out.astype(np.uint8)
def smooth(x): return x*x*(3-2*x)
TARGETS=[(0.38,0.52),(0.64,0.50),(0.5,0.46)]
def lift(out,u,cur,k,Hm):
    # choose tile (fixed by event time so it is stable): find tile nearest target using the event-time homography
    t0=[1.3,4.3,7.3][cur]+0.9; u0=t0/LOOP
    H0=render(u0,None); Hi0=np.linalg.inv(H0)
    tx,ty=TARGETS[cur]
    p=Hi0@np.array([tx*W,ty*PH,1.0]); p=p[:2]/p[2]
    c=int(p[0]//TW); r=int(p[1]//TH)
    # tile (c,r) in texture coords; its position now depends on u via the same texture coords (window moves) -> use current Hm
    T,m=tiles[(c+5*r)%NG]
    x0,y0=c*TW,r*TH
    q=np.float32([[x0,y0],[x0+TW,y0],[x0+TW,y0+TH],[x0,y0+TH]]).reshape(-1,1,2)
    sq=cv2.perspectiveTransform(q,Hm).reshape(4,2)
    ctr=sq.mean(0)
    scale=1+0.42*k
    sq2=ctr+(sq-ctr)*scale; sq2[:,1]-=26*k
    # shadow
    sh=np.zeros((PH,W),np.float32); cv2.fillConvexPoly(sh,(sq2+np.float32([0,16*k])).astype(np.int32),1.0,cv2.LINE_AA)
    sh=cv2.GaussianBlur(sh,(0,0),14)[...,None]
    out=out*(1-0.55*k*sh)
    srcq=np.float32([[0,0],[TW,0],[TW,TH],[0,TH]])
    Ht=cv2.getPerspectiveTransform(srcq,sq2.astype(np.float32))
    tb=cv2.warpPerspective(T,Ht,(W,PH),flags=cv2.INTER_LINEAR).astype(np.float32)*(0.9+0.1*k)
    tb=np.clip(tb,0,255)
    tm=cv2.warpPerspective(m,Ht,(W,PH),flags=cv2.INTER_LINEAR)[...,None]
    # outline: ring of the mask
    mk=(tm[...,0]*255).astype(np.uint8)
    er=cv2.erode(mk,np.ones((7,7),np.uint8)); ring=((mk.astype(np.float32)-er.astype(np.float32))/255)[...,None]
    ring=cv2.GaussianBlur(ring,(0,0),0.7)[...,None]
    out=out*(1-tm)+tb*tm
    oc=np.array(ORG[::-1],np.float32)
    ra=np.clip(ring*1.6,0,1)*min(1,k*2)
    out=out*(1-ra)+oc*ra
    return out
if __name__=='__main__':
    frames=[]
    sel=sys.argv[1] if len(sys.argv)>1 else 'sheet'
    ids=range(NF) if sel=='all' else [int(x) for x in np.linspace(0,NF-1,8)]
    def comp(p):
        f=base.copy(); f[:PH]=grade(p,1.0,1.0,(1,1,1)); return f
    fr=[card.finish(comp(draw(i))[:,:,::-1]) for i in ids]
    if sel=='all':
        sheet(fr,'rec_sheet.png',8,4)
        save_webp(fr,OUT+'recommender.webp',int(1000/FPS),q=int(sys.argv[2]) if len(sys.argv)>2 else 50)
        # still: mid highlight of event 1
        card.finish(comp(draw(int((4.3+0.9)*FPS)))[:,:,::-1]).save(OUT+'recommender-still.webp',quality=82,alpha_quality=95)
    else: sheet(fr,'rec_sheet.png',8,4)
