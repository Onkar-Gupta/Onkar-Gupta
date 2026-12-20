from lib import *
import sys
card=Card(416,290); W,H=card.w,card.h; PH=336
base=small_card_static(card,'Object tracking counter','19 fps','on a laptop CPU, checked against 146 true crossings')
base=np.asarray(base)[:,:,::-1].copy()  # BGR
g=Image.open('/home/claude/src/object-tracking-counter/docs/demo.gif')
src=[]
for i in range(g.n_frames):
    g.seek(i); src.append(np.asarray(g.convert('RGB'))[:,:,::-1].copy())
sc=W/560; ch=int(round(PH/sc))
def pic(a):
    c=cv2.GaussianBlur(a[0:ch],(0,0),0.9)
    c=cv2.resize(c,(W,PH),interpolation=cv2.INTER_CUBIC)
    return grade(c,dark=.88,sat=.82,warm=(1.03,.97,.86))
P=[pic(a) for a in src]
M=len(P); N=6
out=[]
for j in range(M-N):
    if j<N:
        a=(j+1)/(N+1); a=a*a*(3-2*a)
        p=cv2.addWeighted(P[M-N+j],1-a,P[j],a,0)   # tail dissolving into head
    else: p=P[j]
    out.append(p)
def comp(p):
    f=base.copy(); f[:PH]=p; return card.finish(f[:,:,::-1])
fr=[comp(p) for p in out]
sheet(fr,'tracker_sheet.png',8,4)
best=comp(P[45]); best.save(OUT+'tracker-still.webp',quality=82,alpha_quality=95); print(os.path.getsize(OUT+'tracker-still.webp')//1024)
q=int(sys.argv[1]) if len(sys.argv)>1 else 55
save_webp(fr,OUT+"tracker.webp",91,q=q,method=int(sys.argv[2]) if len(sys.argv)>2 else 4)
