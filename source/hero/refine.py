import numpy as np,cv2
d=np.load('det.npz');F=np.load('frames.npy')
def refine(f,m):
    mm=(m>100).astype(np.uint8)
    k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(61,61))
    near=cv2.dilate((m>40).astype(np.uint8),k)
    hsv=cv2.cvtColor(f,cv2.COLOR_BGR2HSV).astype(np.float32);S=hsv[...,1]/255;V=hsv[...,2]
    b,g,r=[f[...,i].astype(np.int16) for i in(0,1,2)]
    fg=(((V>95)&(S<0.42))|((b>r+6)&(V>40)))
    fg=fg.astype(np.uint8)&near
    fg=cv2.morphologyEx(fg,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    u=np.maximum(mm,fg)
    u=cv2.morphologyEx(u,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)))
    # keep components touching the model mask
    n,lab,st,_=cv2.connectedComponentsWithStats(u)
    keep=np.zeros_like(u)
    for i in range(1,n):
        if st[i,4]>150 and (mm[lab==i].any()):keep[lab==i]=1
    return keep
if __name__=='__main__':
    ims=[]
    for k in [0,15,30,45,60,75,90,105,120,135,150,10]:
        r=refine(F[d['idx'][k]],d['mask'][k]);f=F[d['idx'][k]].copy()
        f[r==0]=(f[r==0]*0.35).astype(np.uint8);ims.append(cv2.resize(f,(427,240)))
    cv2.imwrite('ref_sheet.jpg',np.vstack([np.hstack(ims[i:i+4]) for i in(0,4,8)]))
